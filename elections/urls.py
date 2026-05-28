from django.urls import path
from . import views

app_name = 'elections'

urlpatterns = [
    path('', views.election_list, name='list'),
    path('<int:pk>/', views.election_detail, name='detail'),
    path('<int:election_pk>/vote/<int:position_pk>/', views.cast_vote, name='cast_vote'),
    path('<int:pk>/results/', views.results, name='results'),
]
