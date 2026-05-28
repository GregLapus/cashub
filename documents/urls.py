from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    path('', views.doc_list, name='list'),
]
