from django.urls import path
from . import views

app_name = 'org_portal'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('documents/', views.document_list, name='document_list'),
    path('documents/submit/', views.document_submit, name='document_submit'),
    path('members/', views.member_list, name='member_list'),
    path('finances/', views.finance_view, name='finance_view'),
    path('events/', views.event_list, name='event_list'),
]
