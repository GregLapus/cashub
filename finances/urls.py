from django.urls import path
from . import views

app_name = 'finances'

urlpatterns = [
    path('<int:org_pk>/', views.finance_list, name='list'),
]
