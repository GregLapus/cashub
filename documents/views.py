from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Document
from accounts.models import AuditLog


@login_required
def doc_list(request):
    if request.user.is_superuser or request.user.role == 'admin':
        return redirect('admin_portal:dashboard')
    docs = Document.objects.filter(is_public=True).select_related('organization', 'uploaded_by').order_by('-uploaded_at')
    type_filter = request.GET.get('type', '')
    if type_filter:
        docs = docs.filter(doc_type=type_filter)
    return render(request, 'documents/list.html', {
        'documents': docs,
        'type_choices': Document.TYPE_CHOICES,
        'type_filter': type_filter,
    })
