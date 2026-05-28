from events.models import Event


def admin_counts(request):
    if request.user.is_authenticated and (request.user.is_superuser or getattr(request.user, 'role', '') == 'admin'):
        from org_portal.models import OrgDocument
        return {
            'pending_events_count': Event.objects.filter(status='pending').count(),
            'pending_org_docs_count': OrgDocument.objects.filter(status='pending').count(),
        }
    return {}
