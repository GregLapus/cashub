from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Sum, Q
from accounts.models import CASUser, AuditLog, PROGRAM_CHOICES, YEAR_LEVEL_CHOICES
from organizations.models import Organization, Membership
from events.models import Event
from finances.models import FinancialRecord
from documents.models import Document
from announcements.models import Announcement
from org_portal.models import OrgDocument
from django import forms
import secrets
import string


def admin_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if not (request.user.is_superuser or request.user.role == 'admin'):
            messages.error(request, 'Admin access required.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def generate_password(length=10):
    chars = string.ascii_letters + string.digits + '@#!'
    return ''.join(secrets.choice(chars) for _ in range(length))


# ── DASHBOARD ──────────────────────────────────────────────────
@admin_required
def admin_dashboard(request):
    total_students = CASUser.objects.filter(is_superuser=False, role='student').count()
    active_students = CASUser.objects.filter(is_superuser=False, role='student', is_active_student=True).count()
    total_orgs = Organization.objects.filter(is_active=True).count()
    pending_events = Event.objects.filter(status='pending').count()
    approved_events = Event.objects.filter(status='approved').count()
    total_docs = Document.objects.count()
    total_budget = FinancialRecord.objects.filter(record_type='budget').aggregate(t=Sum('amount'))['t'] or 0
    total_expense = FinancialRecord.objects.filter(record_type='expense').aggregate(t=Sum('amount'))['t'] or 0
    recent_logs = AuditLog.objects.select_related('user').all()[:10]
    recent_students = CASUser.objects.filter(role='student').order_by('-date_added')[:5]
    upcoming_events = Event.objects.filter(status='approved', event_date__gte=timezone.now().date()).order_by('event_date')[:5]
    orgs_by_members = Organization.objects.filter(is_active=True).annotate(mc=Count('membership')).order_by('-mc')[:5]
    bsit_count = CASUser.objects.filter(role='student', program='BSIT').count()
    bscs_count = CASUser.objects.filter(role='student', program='BSCS').count()

    return render(request, 'admin_portal/dashboard.html', {
        'total_students': total_students,
        'active_students': active_students,
        'total_orgs': total_orgs,
        'pending_events': pending_events,
        'approved_events': approved_events,
        'total_docs': total_docs,
        'total_budget': total_budget,
        'total_expense': total_expense,
        'net_balance': total_budget - total_expense,
        'recent_logs': recent_logs,
        'recent_students': recent_students,
        'upcoming_events': upcoming_events,
        'orgs_by_members': orgs_by_members,
        'bsit_count': bsit_count,
        'bscs_count': bscs_count,
    })


# ── STUDENT MANAGEMENT ─────────────────────────────────────────
@admin_required
def student_list(request):
    search = request.GET.get('q', '')
    program_filter = request.GET.get('program', '')
    year_filter = request.GET.get('year', '')
    status_filter = request.GET.get('status', 'active')

    students = CASUser.objects.filter(role='student').order_by('full_name')
    if search:
        students = students.filter(Q(full_name__icontains=search) | Q(student_id__icontains=search))
    if program_filter:
        students = students.filter(program=program_filter)
    if year_filter:
        students = students.filter(year_level=year_filter)
    if status_filter == 'active':
        students = students.filter(is_active_student=True)
    elif status_filter == 'inactive':
        students = students.filter(is_active_student=False)

    return render(request, 'admin_portal/students/list.html', {
        'students': students,
        'search': search,
        'program_filter': program_filter,
        'year_filter': year_filter,
        'status_filter': status_filter,
        'program_choices': PROGRAM_CHOICES,
        'year_choices': YEAR_LEVEL_CHOICES,
        'total': students.count(),
    })


@admin_required
def student_add(request):
    if request.method == 'POST':
        student_id = request.POST.get('student_id', '').strip()
        full_name = request.POST.get('full_name', '').strip()
        year_level = request.POST.get('year_level')
        program = request.POST.get('program', '').strip()
        custom_password = request.POST.get('password', '').strip()

        # Validate
        errors = []
        if not student_id:
            errors.append('Student ID is required.')
        if not full_name:
            errors.append('Full Name is required.')
        if not program:
            errors.append('Program is required.')
        if not year_level:
            errors.append('Year Level is required.')
        if CASUser.objects.filter(student_id=student_id).exists():
            errors.append(f'Student ID {student_id} already exists.')

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, 'admin_portal/students/add.html', {
                'program_choices': PROGRAM_CHOICES,
                'year_choices': YEAR_LEVEL_CHOICES,
                'post': request.POST,
            })

        # Auto-generate password = student_id by default, or custom
        password = custom_password if custom_password else student_id

        user = CASUser.objects.create_user(
            username=student_id,
            password=password,
            full_name=full_name,
            student_id=student_id,
            year_level=int(year_level),
            program=program,
            role='student',
            is_active_student=True,
        )
        # Split name for Django's first/last name
        parts = full_name.strip().split()
        user.first_name = parts[0] if parts else ''
        user.last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''
        user.save()

        AuditLog.objects.create(user=request.user, action='add_student',
            description=f'Added student: {full_name} ({student_id})')
        messages.success(request, f'Student {full_name} added. Default password: {password}')
        return redirect('admin_portal:student_list')

    return render(request, 'admin_portal/students/add.html', {
        'program_choices': PROGRAM_CHOICES,
        'year_choices': YEAR_LEVEL_CHOICES,
        'post': {},
    })


@admin_required
def student_edit(request, user_id):
    student = get_object_or_404(CASUser, id=user_id, role='student')
    if request.method == 'POST':
        action = request.POST.get('action', 'edit')

        if action == 'toggle_status':
            student.is_active_student = not student.is_active_student
            student.save()
            status = 'activated' if student.is_active_student else 'deactivated'
            AuditLog.objects.create(user=request.user, action='deactivate_student',
                description=f'{status.capitalize()} student: {student.full_name}')
            messages.success(request, f'{student.full_name} {status}.')
            return redirect('admin_portal:student_list')

        if action == 'reset_password':
            new_pw = request.POST.get('new_password', student.student_id)
            student.set_password(new_pw)
            student.save()
            messages.success(request, f'Password reset for {student.full_name}. New password: {new_pw}')
            return redirect('admin_portal:student_edit', user_id=user_id)

        # Edit details
        student.full_name = request.POST.get('full_name', student.full_name).strip()
        student.student_id = request.POST.get('student_id', student.student_id).strip()
        student.year_level = int(request.POST.get('year_level', student.year_level))
        student.program = request.POST.get('program', student.program)
        parts = student.full_name.split()
        student.first_name = parts[0] if parts else ''
        student.last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''
        student.save()
        AuditLog.objects.create(user=request.user, action='edit_student',
            description=f'Edited student: {student.full_name} ({student.student_id})')
        messages.success(request, f'{student.full_name} updated.')
        return redirect('admin_portal:student_list')

    memberships = Membership.objects.filter(user=student, is_active=True).select_related('organization')
    return render(request, 'admin_portal/students/edit.html', {
        'student': student,
        'program_choices': PROGRAM_CHOICES,
        'year_choices': YEAR_LEVEL_CHOICES,
        'memberships': memberships,
    })


# ── ORGANIZATION MANAGEMENT ────────────────────────────────────
@admin_required
def org_list(request):
    orgs = Organization.objects.annotate(mc=Count('membership')).order_by('name')
    return render(request, 'admin_portal/orgs/list.html', {'orgs': orgs})


class OrgForm(forms.ModelForm):
    class Meta:
        model = Organization
        fields = ['name', 'abbreviation', 'description', 'logo', 'founded_date', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'ap-input'}),
            'abbreviation': forms.TextInput(attrs={'class': 'ap-input'}),
            'description': forms.Textarea(attrs={'class': 'ap-input', 'rows': 3}),
            'logo': forms.FileInput(attrs={'class': 'ap-input'}),
            'founded_date': forms.DateInput(attrs={'class': 'ap-input', 'type': 'date'}),
        }


def generate_org_credentials(org_name):
    """Generate username and password for org president account."""
    abbr = ''.join(c for c in org_name if c.isalpha())[:6].lower()
    username = f"pres_{abbr}"
    # Ensure username is unique
    base = username
    counter = 1
    while CASUser.objects.filter(username=username).exists():
        username = f"{base}{counter}"
        counter += 1
    # Generate a readable password: 3 words style
    chars = string.ascii_letters + string.digits
    password = ''.join(secrets.choice(chars) for _ in range(10))
    return username, password


@admin_required
def org_create(request):
    if request.method == 'POST':
        form = OrgForm(request.POST, request.FILES)
        if form.is_valid():
            org = form.save(commit=False)
            # Generate president account
            username, plain_pw = generate_org_credentials(org.name)
            president = CASUser.objects.create_user(
                username=username,
                password=plain_pw,
                full_name=f"President — {org.name}",
                role='org_president',
                is_active_student=True,
            )
            org.president_account = president
            org.president_username = username
            org.president_plain_password = plain_pw
            org.save()
            AuditLog.objects.create(user=request.user, action='create_org',
                description=f'Created organization: {org.name}')
            messages.success(request, f'Organization "{org.name}" created.')
            # Show credentials in session so we can display them once
            request.session['new_org_credentials'] = {
                'org_name': org.name,
                'username': username,
                'password': plain_pw,
                'org_pk': org.pk,
            }
            return redirect('admin_portal:org_credentials')
    else:
        form = OrgForm()
    return render(request, 'admin_portal/orgs/form.html', {'form': form, 'action': 'Create'})


@admin_required
def org_credentials(request):
    """Show generated president credentials once after org creation."""
    creds = request.session.pop('new_org_credentials', None)
    if not creds:
        return redirect('admin_portal:org_list')
    return render(request, 'admin_portal/orgs/credentials.html', {'creds': creds})


@admin_required
def org_delete(request, pk):
    org = get_object_or_404(Organization, pk=pk)
    if request.method == 'POST':
        org_name = org.name
        # Delete president account too
        if org.president_account:
            org.president_account.delete()
        org.delete()
        AuditLog.objects.create(user=request.user, action='delete_org',
            description=f'Deleted organization: {org_name}')
        messages.success(request, f'Organization "{org_name}" and its president account have been deleted.')
        return redirect('admin_portal:org_list')
    return render(request, 'admin_portal/orgs/confirm_delete.html', {'org': org})


@admin_required
def org_edit(request, pk):
    org = get_object_or_404(Organization, pk=pk)
    if request.method == 'POST':
        form = OrgForm(request.POST, request.FILES, instance=org)
        if form.is_valid():
            form.save()
            messages.success(request, f'Organization "{org.name}" updated.')
            return redirect('admin_portal:org_list')
    else:
        form = OrgForm(instance=org)
    return render(request, 'admin_portal/orgs/form.html', {'form': form, 'action': 'Edit', 'org': org})


@admin_required
def org_manage(request, pk):
    """Manage members + roles for an organization."""
    org = get_object_or_404(Organization, pk=pk)
    members = Membership.objects.filter(organization=org, is_active=True).select_related('user').order_by('role')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_member':
            student_id = request.POST.get('student_id', '').strip()
            role = request.POST.get('role', 'member')
            try:
                student = CASUser.objects.get(student_id=student_id, role='student', is_active_student=True)
                m, created = Membership.objects.get_or_create(
                    organization=org, user=student,
                    defaults={'role': role, 'is_active': True}
                )
                if not created:
                    m.is_active = True
                    m.role = role
                    m.save()
                AuditLog.objects.create(user=request.user, action='add_member',
                    description=f'Added {student.full_name} to {org.name} as {role}')
                messages.success(request, f'{student.full_name} added as {role}.')
            except CASUser.DoesNotExist:
                messages.error(request, f'Student ID "{student_id}" not found or inactive.')

        elif action == 'update_role':
            member_id = request.POST.get('member_id')
            new_role = request.POST.get('role')
            m = get_object_or_404(Membership, id=member_id, organization=org)
            m.role = new_role
            m.save()
            messages.success(request, f'Role updated to {new_role}.')

        elif action == 'remove_member':
            member_id = request.POST.get('member_id')
            m = get_object_or_404(Membership, id=member_id, organization=org)
            name = m.user.full_name
            m.is_active = False
            m.save()
            AuditLog.objects.create(user=request.user, action='remove_member',
                description=f'Removed {name} from {org.name}')
            messages.success(request, f'{name} removed.')

        return redirect('admin_portal:org_manage', pk=pk)

    return render(request, 'admin_portal/orgs/manage.html', {
        'org': org,
        'members': members,
        'role_choices': Membership.ROLE_CHOICES,
    })


# ── EVENT MANAGEMENT ───────────────────────────────────────────
@admin_required
def event_list(request):
    status = request.GET.get('status', '')
    events = Event.objects.select_related('organization', 'proposed_by').order_by('-created_at')
    if status:
        events = events.filter(status=status)
    return render(request, 'admin_portal/events/list.html', {'events': events, 'status_filter': status})


@admin_required
def event_edit(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            AuditLog.objects.create(user=request.user, action='approve_event',
                description=f'Updated event: {event.title}')
            messages.success(request, f'Event "{event.title}" updated.')
            return redirect('admin_portal:event_list')
    else:
        form = EventForm(instance=event)
    return render(request, 'admin_portal/events/form.html', {'form': form, 'action': 'Edit', 'event': event})


@admin_required
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        title = event.title
        event.delete()
        AuditLog.objects.create(user=request.user, action='approve_event',
            description=f'Deleted event: {title}')
        messages.success(request, f'Event "{title}" deleted.')
    return redirect('admin_portal:event_list')


@admin_required
def event_attendance_upload(request, pk):
    from events.models import EventAttendance
    from datetime import date
    event = get_object_or_404(Event, pk=pk)
    today = date.today()

    # Restrict: can only upload on or after the event date
    if today < event.event_date:
        messages.error(request, f'Attendance can only be uploaded on or after the event date ({event.event_date.strftime("%B %d, %Y")}).')
        return redirect('admin_portal:event_review', pk=pk)

    if request.method == 'POST':
        file = request.FILES.get('attendance_file')
        label = request.POST.get('label', '').strip() or f'Attendance - {event.title}'
        if file:
            allowed_exts = ('.pdf', '.docx', '.doc')
            if not any(file.name.lower().endswith(ext) for ext in allowed_exts):
                messages.error(request, 'Only PDF or DOCX files are allowed.')
            else:
                EventAttendance.objects.create(event=event, file=file, label=label, uploaded_by=request.user)
                AuditLog.objects.create(user=request.user, action='document_upload',
                    description=f'Uploaded attendance for: {event.title}')
                messages.success(request, 'Attendance file uploaded successfully.')
        else:
            messages.error(request, 'Please select a file.')
    return redirect('admin_portal:event_review', pk=pk)


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['organization', 'title', 'description', 'event_date', 'end_date',
                  'time_start', 'time_end', 'venue', 'budget', 'expected_participants']
        widgets = {
            'organization': forms.Select(attrs={'class': 'ap-input'}),
            'title': forms.TextInput(attrs={'class': 'ap-input'}),
            'description': forms.Textarea(attrs={'class': 'ap-input', 'rows': 4}),
            'event_date': forms.DateInput(attrs={'class': 'ap-input', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'ap-input', 'type': 'date'}),
            'time_start': forms.TimeInput(attrs={'class': 'ap-input', 'type': 'time'}),
            'time_end': forms.TimeInput(attrs={'class': 'ap-input', 'type': 'time'}),
            'venue': forms.TextInput(attrs={'class': 'ap-input'}),
            'budget': forms.NumberInput(attrs={'class': 'ap-input'}),
            'expected_participants': forms.NumberInput(attrs={'class': 'ap-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make organization optional — allow "No Organization (CAS General Activity)"
        self.fields['organization'].required = False
        self.fields['organization'].empty_label = '— No Organization (CAS General Activity) —'


@admin_required
def event_add(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.proposed_by = request.user
            event.status = 'approved'  # Admin-added events are auto-approved
            event.reviewed_by = request.user
            event.reviewed_at = timezone.now()
            event.save()
            AuditLog.objects.create(user=request.user, action='approve_event',
                description=f'Admin added event: {event.title}')
            messages.success(request, f'Event "{event.title}" added and approved.')
            return redirect('admin_portal:event_list')
    else:
        form = EventForm()
    return render(request, 'admin_portal/events/form.html', {'form': form, 'action': 'Add'})


@admin_required
def event_review(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        feedback = request.POST.get('feedback', '')
        event.admin_feedback = feedback
        event.reviewed_by = request.user
        event.reviewed_at = timezone.now()
        if action == 'approve':
            event.status = 'approved'
            AuditLog.objects.create(user=request.user, action='approve_event',
                description=f'Approved: {event.title}')
            messages.success(request, f'Event "{event.title}" approved.')
        elif action == 'reject':
            event.status = 'rejected'
            AuditLog.objects.create(user=request.user, action='reject_event',
                description=f'Rejected: {event.title}')
            messages.warning(request, f'Event "{event.title}" rejected.')
        event.save()
        return redirect('admin_portal:event_list')
    return render(request, 'admin_portal/events/review.html', {
        'event': event,
        'attendance_files': event.attendance_files.all(),
        'can_upload_attendance': timezone.now().date() >= event.event_date,
    })


# ── FINANCE OVERVIEW ───────────────────────────────────────────
@admin_required
def finance_overview(request):
    orgs = Organization.objects.filter(is_active=True)
    org_summaries = []
    for org in orgs:
        budget = FinancialRecord.objects.filter(organization=org, record_type='budget').aggregate(t=Sum('amount'))['t'] or 0
        expense = FinancialRecord.objects.filter(organization=org, record_type='expense').aggregate(t=Sum('amount'))['t'] or 0
        records = FinancialRecord.objects.filter(organization=org).order_by('-date')[:20]
        org_summaries.append({'org': org, 'budget': budget, 'expense': expense, 'balance': budget - expense, 'records': records})

    # CAS General (org-less) records
    general_records = FinancialRecord.objects.filter(organization__isnull=True).order_by('-date')
    general_budget = general_records.filter(record_type='budget').aggregate(t=Sum('amount'))['t'] or 0
    general_expense = general_records.filter(record_type='expense').aggregate(t=Sum('amount'))['t'] or 0

    total_budget = FinancialRecord.objects.filter(record_type='budget').aggregate(t=Sum('amount'))['t'] or 0
    total_expense = FinancialRecord.objects.filter(record_type='expense').aggregate(t=Sum('amount'))['t'] or 0
    recent = FinancialRecord.objects.select_related('organization', 'logged_by').order_by('-created_at')[:15]

    return render(request, 'admin_portal/finances/overview.html', {
        'org_summaries': org_summaries,
        'general_records': general_records[:20],
        'general_budget': general_budget,
        'general_expense': general_expense,
        'general_balance': general_budget - general_expense,
        'total_budget': total_budget,
        'total_expense': total_expense,
        'net': total_budget - total_expense,
        'recent': recent,
    })


# ── DOCUMENT MANAGEMENT ────────────────────────────────────────
@admin_required
def document_list(request):
    docs = Document.objects.select_related('organization', 'uploaded_by').order_by('-uploaded_at')
    return render(request, 'admin_portal/documents/list.html', {'docs': docs})


class DocForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ['title', 'doc_type', 'description', 'file', 'organization', 'is_public']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'ap-input'}),
            'doc_type': forms.Select(attrs={'class': 'ap-input'}),
            'description': forms.Textarea(attrs={'class': 'ap-input', 'rows': 3}),
            'organization': forms.Select(attrs={'class': 'ap-input'}),
        }


@admin_required
def document_upload(request):
    if request.method == 'POST':
        form = DocForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.uploaded_by = request.user
            doc.save()
            AuditLog.objects.create(user=request.user, action='document_upload',
                description=f'Uploaded: {doc.title}')
            messages.success(request, 'Document uploaded.')
            return redirect('admin_portal:document_list')
    else:
        form = DocForm()
    return render(request, 'admin_portal/documents/upload.html', {'form': form})


# ── ANNOUNCEMENT MANAGEMENT ────────────────────────────────────
@admin_required
def announcement_list(request):
    anns = Announcement.objects.select_related('posted_by', 'organization').order_by('-created_at')
    return render(request, 'admin_portal/announcements/list.html', {'announcements': anns})


class AnnForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'content', 'organization', 'audience', 'is_pinned']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'ap-input'}),
            'content': forms.Textarea(attrs={'class': 'ap-input', 'rows': 5}),
            'organization': forms.Select(attrs={'class': 'ap-input'}),
            'audience': forms.Select(attrs={'class': 'ap-input'}),
        }


@admin_required
def announcement_post(request):
    if request.method == 'POST':
        form = AnnForm(request.POST)
        if form.is_valid():
            ann = form.save(commit=False)
            ann.posted_by = request.user
            ann.save()
            messages.success(request, 'Announcement posted.')
            return redirect('admin_portal:announcement_list')
    else:
        form = AnnForm()
    return render(request, 'admin_portal/announcements/post.html', {'form': form})


@admin_required
def announcement_delete(request, pk):
    ann = get_object_or_404(Announcement, pk=pk)
    ann.is_active = False
    ann.save()
    messages.success(request, 'Announcement removed.')
    return redirect('admin_portal:announcement_list')


# ── FINANCE ADD RECORD ─────────────────────────────────────────
@admin_required
def finance_add(request, org_pk=None):
    from finances.models import FinancialRecord
    from finances.forms import FinancialRecordForm
    from organizations.models import Organization
    org = get_object_or_404(Organization, pk=org_pk) if org_pk else None
    if request.method == 'POST':
        form = FinancialRecordForm(request.POST, request.FILES, org=org)
        if form.is_valid():
            record = form.save(commit=False)
            record.organization = org  # None for CAS General
            record.logged_by = request.user
            record.save()
            org_label = org.name if org else 'CAS General'
            AuditLog.objects.create(user=request.user, action='finance_update',
                description=f'Logged {record.record_type} ₱{record.amount} for {org_label}')
            messages.success(request, 'Financial record added.')
            return redirect('admin_portal:finance_overview')
    else:
        form = FinancialRecordForm(org=org)
    return render(request, 'admin_portal/finances/add.html', {'form': form, 'org': org})




# ── ORG DOCUMENT REVIEW ────────────────────────────────────────
@admin_required
def org_document_list(request):
    status_filter = request.GET.get('status', '')
    docs = OrgDocument.objects.select_related('organization', 'submitted_by').order_by('-submitted_at')
    if status_filter:
        docs = docs.filter(status=status_filter)
    pending_count = OrgDocument.objects.filter(status='pending').count()
    return render(request, 'admin_portal/org_documents/list.html', {
        'docs': docs, 'status_filter': status_filter, 'pending_count': pending_count,
    })


@admin_required
def org_document_review(request, pk):
    doc = get_object_or_404(OrgDocument, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        remarks = request.POST.get('remarks', '').strip()
        doc.admin_remarks = remarks
        doc.reviewed_by = request.user
        doc.reviewed_at = timezone.now()
        if action == 'approve':
            doc.status = 'approved'
            AuditLog.objects.create(user=request.user, action='approve_document',
                description=f'Approved document: {doc.title} from {doc.organization.name}')
            messages.success(request, f'Document "{doc.title}" approved.')
        elif action == 'reject':
            doc.status = 'rejected'
            AuditLog.objects.create(user=request.user, action='reject_document',
                description=f'Rejected document: {doc.title} from {doc.organization.name}')
            messages.warning(request, f'Document "{doc.title}" rejected.')
        doc.save()
        return redirect('admin_portal:org_document_list')
    return render(request, 'admin_portal/org_documents/review.html', {'doc': doc})

# ── AUDIT LOG ──────────────────────────────────────────────────
@admin_required
def audit_log(request):
    action_filter = request.GET.get('action', '')
    search = request.GET.get('q', '')
    logs = AuditLog.objects.select_related('user').order_by('-timestamp')
    if action_filter:
        logs = logs.filter(action=action_filter)
    if search:
        logs = logs.filter(
            Q(user__full_name__icontains=search) |
            Q(description__icontains=search)
        )
    return render(request, 'admin_portal/audit_log.html', {
        'logs': logs[:300],
        'action_filter': action_filter,
        'search': search,
        'action_choices': AuditLog.ACTION_CHOICES,
    })
