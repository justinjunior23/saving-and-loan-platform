from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('staff/dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('member/dashboard/', views.member_dashboard, name='member_dashboard'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('logout/', views.logout_view, name='logout'),
    path('change-role/', views.change_role, name='change_role'),
    path('verify-member/<int:user_id>/', views.verify_member, name='verify_member'),
    path('dashboard/admin/pending-members/', views.pending_members, name='pending_members'),
    path('detail/', views.member_detail, name='detail'),
    path('admin/add-member/', views.add_member, name='add_member'),
]
