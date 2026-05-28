from django.urls import path
from . import views

app_name = 'announcements'

urlpatterns = [
    path('', views.announcement_list, name='list'),
    path('post/', views.post_announcement, name='post'),
    path('<int:pk>/delete/', views.delete_announcement, name='delete'),
]
