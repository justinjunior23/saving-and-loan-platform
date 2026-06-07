from urllib import request
from django.shortcuts import render
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from .models import User

def login_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.role == 'admin':
                return redirect('admin_dashboard')
            elif user.role == 'staff':
                return redirect('staff_dashboard')
            else:
                return redirect('member_dashboard')
        else:
            error = 'Invalid credentials'

    return render(request, 'accounts/login.html', {'error': error})  # ✅ outside the if block
def register_view(request):
    error = None
    if request.method == 'POST':
        uname = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')

        if User.objects.filter(username=uname).exists():
            error = 'Username already taken'
        else:
            User.objects.create_user(username=uname, password=password, role=role)
            return redirect('login')

    return render(request, 'accounts/register.html', {'error': error})

def role_required(role):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if request.user.role != role:
                return redirect('login')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


@login_required
@role_required('admin')
def admin_dashboard(request):
    return render(request, 'accounts/dashboard/admin_dashboard.html')


@login_required
@role_required('staff')
def staff_dashboard(request):
    return render(request, 'accounts/dashboard/staff_dashboard.html')


@login_required
@role_required('member')
def member_dashboard(request):
    return render(request, 'accounts/dashboard/member_dashboard.html')