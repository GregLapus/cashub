from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Event
from accounts.models import AuditLog


@login_required
def event_list(request):
    if request.user.is_superuser or request.user.role == 'admin':
        return redirect('admin_portal:event_list')
    events = Event.objects.filter(status='approved').select_related('organization').order_by('event_date')
    return render(request, 'events/list.html', {'events': events})


@login_required
def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    attendance_files = event.attendance_files.all()
    return render(request, 'events/detail.html', {'event': event, 'attendance_files': attendance_files})


@login_required
def calendar_view(request):
    if request.user.is_superuser or request.user.role == 'admin':
        return redirect('admin_portal:event_list')
    # All events visible to students - past and future approved ones
    all_events = Event.objects.filter(status='approved').order_by('event_date')
    return render(request, 'events/calendar.html', {'events': all_events})


# Fix: pass today's date for "past" indicator in calendar
from django.views.decorators.http import require_GET

@login_required
def calendar_view_fixed(request):
    if request.user.is_superuser or request.user.role == 'admin':
        return redirect('admin_portal:event_list')
    from datetime import date
    all_events = Event.objects.filter(status='approved').order_by('event_date')
    return render(request, 'events/calendar.html', {
        'events': all_events,
        'today': date.today(),
    })
