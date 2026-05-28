from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('organizations/', include('organizations.urls')),
    path('events/', include('events.urls')),
    path('finances/', include('finances.urls')),
    path('documents/', include('documents.urls')),
    path('announcements/', include('announcements.urls')),
    path('dashboard/', include('accounts.dashboard_urls')),
    path('admin-panel/', include('admin_portal.urls')),
    path('org-portal/', include('org_portal.urls')),
    path('', RedirectView.as_view(url='/accounts/login/', permanent=False)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
