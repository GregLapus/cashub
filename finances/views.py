from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import FinancialRecord
from .forms import FinancialRecordForm
from organizations.models import Organization
from events.models import Event


@login_required
def finance_list(request, org_pk):
    org = get_object_or_404(Organization, pk=org_pk)
    records = FinancialRecord.objects.filter(organization=org).select_related('event', 'logged_by')
    total_budget = records.filter(record_type='budget').aggregate(t=Sum('amount'))['t'] or 0
    total_expense = records.filter(record_type='expense').aggregate(t=Sum('amount'))['t'] or 0
    balance = total_budget - total_expense

    events = Event.objects.filter(organization=org, status='approved')
    event_summaries = []
    for e in events:
        eb = records.filter(event=e, record_type='budget').aggregate(t=Sum('amount'))['t'] or 0
        ee = records.filter(event=e, record_type='expense').aggregate(t=Sum('amount'))['t'] or 0
        event_summaries.append({'event': e, 'budget': eb, 'expense': ee, 'balance': eb - ee})

    return render(request, 'finances/list.html', {
        'org': org, 'records': records,
        'total_budget': total_budget, 'total_expense': total_expense,
        'balance': balance, 'event_summaries': event_summaries,
    })
