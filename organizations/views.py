from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Organization, Membership


@login_required
def org_list(request):
    # Block admin from student UI
    if request.user.is_superuser or request.user.role == 'admin':
        return redirect('admin_portal:org_list')
    orgs = Organization.objects.filter(is_active=True)
    return render(request, 'organizations/list.html', {'organizations': orgs})


@login_required
def org_detail(request, pk):
    if request.user.is_superuser or request.user.role == 'admin':
        return redirect('admin_portal:org_list')
    from django.db.models import Sum
    from finances.models import FinancialRecord
    org = get_object_or_404(Organization, pk=pk)
    members = org.membership_set.filter(is_active=True).select_related('user').order_by('role', 'user__full_name')
    my_membership = Membership.objects.filter(organization=org, user=request.user, is_active=True).first()
    budget = FinancialRecord.objects.filter(organization=org, record_type='budget').aggregate(t=Sum('amount'))['t'] or 0
    expense = FinancialRecord.objects.filter(organization=org, record_type='expense').aggregate(t=Sum('amount'))['t'] or 0
    recent_transactions = FinancialRecord.objects.filter(organization=org).order_by('-date')[:10]
    return render(request, 'organizations/detail.html', {
        'org': org,
        'members': members,
        'my_membership': my_membership,
        'budget': budget,
        'expense': expense,
        'balance': budget - expense,
        'recent_transactions': recent_transactions,
    })
