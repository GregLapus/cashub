from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CASUser, AuditLog, PROGRAM_CHOICES, YEAR_LEVEL_CHOICES
from organizations.models import Membership
from events.models import Event
from announcements.models import Announcement


def login_view(request):
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)

    if request.method == 'POST':
        student_id = request.POST.get('student_id', '').strip()
        password = request.POST.get('password', '').strip()

        if not student_id or not password:
            messages.error(request, 'Please enter your Student ID / Username and password.')
            return render(request, 'accounts/login.html')

        # Try finding by student_id first, then username
        user_obj = None
        try:
            user_obj = CASUser.objects.get(student_id=student_id)
        except CASUser.DoesNotExist:
            try:
                user_obj = CASUser.objects.get(username=student_id)
            except CASUser.DoesNotExist:
                pass

        if user_obj is None:
            messages.error(request, 'Account not found. Please check your ID or username.')
            return render(request, 'accounts/login.html')

        if not user_obj.check_password(password):
            messages.error(request, 'Incorrect password.')
            return render(request, 'accounts/login.html')

        if not user_obj.is_active_student and not user_obj.is_superuser and user_obj.role not in ('admin', 'org_president'):
            messages.error(request, 'Your account has been deactivated. Contact the admin.')
            return render(request, 'accounts/login.html')

        login(request, user_obj, backend='django.contrib.auth.backends.ModelBackend')
        AuditLog.objects.create(user=user_obj, action='login',
            description=f'{user_obj.get_display_name()} logged in.')
        return _redirect_by_role(user_obj)

    return render(request, 'accounts/login.html')


def _redirect_by_role(user):
    if user.is_superuser or user.role == 'admin':
        return redirect('admin_portal:dashboard')
    if user.role == 'org_president':
        return redirect('org_portal:dashboard')
    return redirect('dashboard')


def logout_view(request):
    logout(request)
    return redirect('accounts:login')


def register_view(request):
    """Student self-registration: student ID becomes username."""
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)

    if request.method == 'POST':
        student_id = request.POST.get('student_id', '').strip()
        full_name = request.POST.get('full_name', '').strip()
        program = request.POST.get('program', '').strip()
        year_level = request.POST.get('year_level', '').strip()
        password = request.POST.get('password', '').strip()
        confirm_password = request.POST.get('confirm_password', '').strip()

        errors = []

        if not student_id:
            errors.append('Student ID is required.')
        if not full_name:
            errors.append('Full name is required.')
        if not program:
            errors.append('Program is required.')
        if not year_level:
            errors.append('Year level is required.')
        if not password:
            errors.append('Password is required.')
        elif len(password) < 8:
            errors.append('Password must be at least 8 characters.')
        if password != confirm_password:
            errors.append('Passwords do not match.')

        if student_id and CASUser.objects.filter(student_id=student_id).exists():
            errors.append(f'Student ID "{student_id}" is already registered.')
        if student_id and CASUser.objects.filter(username=student_id).exists():
            errors.append(f'This Student ID is already taken as a username.')

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, 'accounts/register.html', {
                'program_choices': PROGRAM_CHOICES,
                'year_choices': YEAR_LEVEL_CHOICES,
                'post': request.POST,
            })

        # Create user — student_id IS the username
        user = CASUser.objects.create_user(
            username=student_id,
            password=password,
            student_id=student_id,
            full_name=full_name,
            program=program,
            year_level=int(year_level),
            role='student',
            is_active_student=True,
        )
        parts = full_name.strip().split()
        user.first_name = parts[0] if parts else ''
        user.last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''
        user.save()

        AuditLog.objects.create(user=user, action='register',
            description=f'New student registered: {full_name} ({student_id})')

        messages.success(request, 'Account created successfully! You can now log in.')
        return redirect('accounts:login')

    return render(request, 'accounts/register.html', {
        'program_choices': PROGRAM_CHOICES,
        'year_choices': YEAR_LEVEL_CHOICES,
        'post': {},
    })


@login_required
def dashboard_view(request):
    if request.user.is_superuser or request.user.role == 'admin':
        return redirect('admin_portal:dashboard')
    if request.user.role == 'org_president':
        return redirect('org_portal:dashboard')

    context = {
        'announcements': Announcement.objects.filter(is_active=True).order_by('-created_at')[:5],
        'upcoming_events': Event.objects.filter(status='approved').order_by('event_date')[:6],
        'my_orgs': Membership.objects.filter(user=request.user, is_active=True).select_related('organization'),
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    if request.user.is_superuser or request.user.role == 'admin':
        return redirect('admin_portal:dashboard')
    if request.user.role == 'org_president':
        return redirect('org_portal:dashboard')
    return render(request, 'accounts/profile.html')
