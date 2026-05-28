from .models import OrgDocument


def org_portal_counts(request):
    if request.user.is_authenticated and getattr(request.user, 'role', '') == 'org_president':
        try:
            org = request.user.president_of
            return {
                'pending_org_docs': OrgDocument.objects.filter(organization=org, status='pending').count(),
            }
        except Exception:
            pass
    return {}
