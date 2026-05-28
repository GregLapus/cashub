from django.urls import path
from . import views

app_name = 'admin_portal'

urlpatterns = [
    path('', views.admin_dashboard, name='dashboard'),
    # Students
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.student_add, name='student_add'),
    path('students/<int:user_id>/edit/', views.student_edit, name='student_edit'),
    # Organizations
    path('organizations/', views.org_list, name='org_list'),
    path('organizations/create/', views.org_create, name='org_create'),
    path('organizations/credentials/', views.org_credentials, name='org_credentials'),
    path('organizations/<int:pk>/edit/', views.org_edit, name='org_edit'),
    path('organizations/<int:pk>/manage/', views.org_manage, name='org_manage'),
    path('organizations/<int:pk>/delete/', views.org_delete, name='org_delete'),
    # Events
    path('events/', views.event_list, name='event_list'),
    path('events/add/', views.event_add, name='event_add'),
    path('events/<int:pk>/edit/', views.event_edit, name='event_edit'),
    path('events/<int:pk>/delete/', views.event_delete, name='event_delete'),
    path('events/<int:pk>/review/', views.event_review, name='event_review'),
    path('events/<int:pk>/attendance/upload/', views.event_attendance_upload, name='event_attendance_upload'),
    # Finances
    path('finances/', views.finance_overview, name='finance_overview'),
    path('finances/general/add/', views.finance_add, name='finance_add_general'),
    path('finances/<int:org_pk>/add/', views.finance_add, name='finance_add'),
    # Documents
    path('documents/', views.document_list, name='document_list'),
    path('documents/upload/', views.document_upload, name='document_upload'),
    # Org Documents (submitted by presidents)
    path('org-documents/', views.org_document_list, name='org_document_list'),
    path('org-documents/<int:pk>/review/', views.org_document_review, name='org_document_review'),
    # Announcements
    path('announcements/', views.announcement_list, name='announcement_list'),
    path('announcements/post/', views.announcement_post, name='announcement_post'),
    path('announcements/<int:pk>/delete/', views.announcement_delete, name='announcement_delete'),
    # Audit Log
    path('audit-log/', views.audit_log, name='audit_log'),
]
