from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum
from .models import OrgDocument
from organizations.models import Organization, Membership
from finances.models import FinancialRecord
from events.models import Event
from accounts.models import AuditLog


def president_required(view_func):
    """Decorator: only org_president accounts can access."""
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'org_president':
            messages.error(request, 'Organization President access required.')
            return redirect('accounts:login')
        # Ensure the president has an org
        try:
            request.president_org = request.user.president_of
        except Organization.DoesNotExist:
            messages.error(request, 'No organization is linked to your account.')
            return redirect('accounts:login')
        return view_func(request, *args, **kwargs)
    return wrapper


@president_required
def dashboard(request):
    org = request.president_org
    pending_docs = OrgDocument.objects.filter(organization=org, status='pending').count()
    approved_docs = OrgDocument.objects.filter(organization=org, status='approved').count()
    total_members = Membership.objects.filter(organization=org, is_active=True).count()
    budget = FinancialRecord.objects.filter(organization=org, record_type='budget').aggregate(t=Sum('amount'))['t'] or 0
    expense = FinancialRecord.objects.filter(organization=org, record_type='expense').aggregate(t=Sum('amount'))['t'] or 0
    recent_docs = OrgDocument.objects.filter(organization=org).order_by('-submitted_at')[:5]
    upcoming_events = Event.objects.filter(organization=org, status='approved').order_by('event_date')[:5]

    return render(request, 'org_portal/dashboard.html', {
        'org': org,
        'pending_docs': pending_docs,
        'approved_docs': approved_docs,
        'total_members': total_members,
        'budget': budget,
        'expense': expense,
        'balance': budget - expense,
        'recent_docs': recent_docs,
        'upcoming_events': upcoming_events,
    })


@president_required
def document_list(request):
    org = request.president_org
    status_filter = request.GET.get('status', '')
    docs = OrgDocument.objects.filter(organization=org)
    if status_filter:
        docs = docs.filter(status=status_filter)
    return render(request, 'org_portal/documents/list.html', {
        'org': org, 'docs': docs, 'status_filter': status_filter,
    })


@president_required
def document_submit(request):
    org = request.president_org
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        doc_type = request.POST.get('doc_type', 'activity_proposal')
        description = request.POST.get('description', '').strip()
        file = request.FILES.get('file')

        if not title:
            messages.error(request, 'Document title is required.')
        elif not file:
            messages.error(request, 'Please attach a file.')
        else:
            doc = OrgDocument.objects.create(
                organization=org,
                submitted_by=request.user,
                title=title,
                doc_type=doc_type,
                description=description,
                file=file,
            )
            AuditLog.objects.create(
                user=request.user, action='document_upload',
                description=f'President submitted document: {title} for {org.name}'
            )
            messages.success(request, f'Document "{title}" submitted for admin review.')
            return redirect('org_portal:document_list')

    return render(request, 'org_portal/documents/submit.html', {
        'org': org,
        'type_choices': OrgDocument.TYPE_CHOICES,
    })


@president_required
def member_list(request):
    org = request.president_org
    members = Membership.objects.filter(organization=org, is_active=True).select_related('user').order_by('role', 'user__full_name')
    return render(request, 'org_portal/members.html', {'org': org, 'members': members})


@president_required
def finance_view(request):
    org = request.president_org
    budget = FinancialRecord.objects.filter(organization=org, record_type='budget').aggregate(t=Sum('amount'))['t'] or 0
    expense = FinancialRecord.objects.filter(organization=org, record_type='expense').aggregate(t=Sum('amount'))['t'] or 0
    records = FinancialRecord.objects.filter(organization=org).order_by('-date')
    return render(request, 'org_portal/finances.html', {
        'org': org,
        'budget': budget,
        'expense': expense,
        'balance': budget - expense,
        'records': records,
    })


@president_required
def event_list(request):
    org = request.president_org
    events = Event.objects.filter(organization=org).order_by('-event_date')
    return render(request, 'org_portal/events.html', {'org': org, 'events': events})
