from django.urls import path
from . import views

urlpatterns = [
    path('member/', views.member_dashboard, name='member_dashboard'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
]