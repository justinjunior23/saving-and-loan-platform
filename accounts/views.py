import base64
import anthropic
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import User
from .decorators import role_required
from django.contrib import messages
from django.urls import reverse


def register_view(request):
    error = None
    if request.method == 'POST':
        national_id = request.POST.get('national_id')
        first_name  = request.POST.get('first_name')
        last_name   = request.POST.get('last_name')
        email       = request.POST.get('email')
        phone       = request.POST.get('phone_number')
        password    = request.POST.get('password')
        password2   = request.POST.get('password2')
        id_image    = request.FILES.get('id_image')

        if password != password2:
            error = 'Passwords do not match'
        elif not national_id or not national_id.isdigit() or len(national_id) != 16:
            error = 'National ID must be exactly 16 digits'
        elif not id_image:
            error = 'Please upload your National ID image'
        elif User.objects.filter(username=national_id).exists():
            error = 'National ID already registered'
        elif User.objects.filter(email=email).exists():
            error = 'Email already registered'
        else:
            User.objects.create_user(
                username=national_id,
                password=password,
                national_id=national_id,
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone_number=phone,
                role='member',
                is_verified=False,
                id_image=id_image,
            )
            return redirect('login')

    return render(request, 'accounts/register.html', {'error': error})

def login_view(request):
    error = None
    if request.method == 'POST':
        national_id = request.POST.get('national_id')
        password    = request.POST.get('password')

        user = authenticate(request, username=national_id, password=password)

        if user is None:
            error = 'Invalid National ID or password'
        else:
            login(request, user)
            if user.role == 'admin':
                return redirect('admin_dashboard')
            elif user.role == 'staff':
                return redirect('staff_dashboard')
            else:
                return redirect('member_dashboard')  # verified or not, go here

    return render(request, 'accounts/login.html', {'error': error})

    return render(request, 'accounts/login.html', {'error': error})
def logout_view(request):
    logout(request)
    return redirect('home')



def verify_id_image(image_file, national_id_input):
    image_data = base64.b64encode(image_file.read()).decode('utf-8')
    client = anthropic.Anthropic()
    response = client.messages.create(
        model='claude-opus-4-6',
        max_tokens=100,
        messages=[{
            'role': 'user',
            'content': [
                {
                    'type': 'image',
                    'source': {
                        'type': 'base64',
                        'media_type': 'image/jpeg',
                        'data': image_data,
                    }
                },
                {
                    'type': 'text',
                    'text': 'Extract only the ID number from this Rwandan national ID card. Return only the 16-digit number, nothing else.'
                }
            ]
        }]
    )
    extracted_id = response.content[0].text.strip()
    return extracted_id == national_id_input


# ─── ADMIN VIEWS ──────────────────────────────────────────────

@login_required
@role_required('admin')
def verify_member(request, user_id):
    user = User.objects.get(id=user_id)
    action = request.POST.get('action')
    if action == 'approve':
        user.is_verified = True
        user.save()
    elif action == 'reject':
        user.delete()
    return redirect('admin_dashboard')


@login_required
@role_required('admin')
def change_role(request, user_id):
    user = User.objects.get(id=user_id)
    user.role = request.POST.get('role')
    user.save()
    return redirect('admin_dashboard')



@login_required
@role_required('admin')
def admin_dashboard(request):
    pending_members = User.objects.filter(is_verified=False, role='member')
    recent_members  = User.objects.filter(role='member').order_by('-date_joined')[:10]
    return render(request, 'accounts/dashboard/admin_dashboard.html', {
        'pending_members': pending_members,
        'recent_members':  recent_members,
        'total_members':   User.objects.filter(role='member').count(),
    })

@login_required
@role_required('staff')
def staff_dashboard(request):
    return render(request, 'accounts/dashboard/staff_dashboard.html')

@login_required
def member_dashboard(request):
    return render(request, 'accounts/dashboard/member_dashboard.html', {
        'user': request.user
    })

@login_required
@role_required('admin')
def pending_members(request):
    members = User.objects.filter(is_verified=False, role='member').order_by('-date_joined')
    return render(request, 'accounts/dashboard/pending_members.html', {
        'pending_members': members,
    })


@login_required
@role_required('admin')
def member_detail(request):
    national_id = request.GET.get('national_id')
    member = None

    if national_id:
        member = User.objects.filter(national_id=national_id, role='member').first()

    if request.method == 'POST' and member:
        member.first_name   = request.POST.get('first_name', member.first_name)
        member.last_name    = request.POST.get('last_name', member.last_name)
        member.email        = request.POST.get('email', member.email)
        member.phone_number = request.POST.get('phone_number', member.phone_number)
        member.national_id  = request.POST.get('national_id', member.national_id)
        if request.FILES.get('id_image'):
            member.id_image = request.FILES['id_image']
        member.save()
        messages.success(request, f"{member.first_name}'s details updated successfully.")
        return redirect(f"{reverse('detail')}?national_id={member.national_id}")

    return render(request, 'dashboard/member_detail.html', {'member': member})

@login_required
@role_required('admin')
def add_member(request):
    if request.method == 'POST':
        first_name   = request.POST.get('first_name')
        last_name    = request.POST.get('last_name')
        email        = request.POST.get('email')
        phone_number = request.POST.get('phone_number')
        national_id  = request.POST.get('national_id')
        password     = request.POST.get('password')
        id_image     = request.FILES.get('id_image')

        # Validation
        if User.objects.filter(email=email).exists():
            return render(request, 'dashboard/add_member.html', {'error': 'A user with this email already exists.'})
        if User.objects.filter(national_id=national_id).exists():
            return render(request, 'dashboard/add_member.html', {'error': 'A user with this National ID already exists.'})

        user = User.objects.create_user(
            username=national_id,  # use national_id as username
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
        user.phone_number = phone_number
        user.national_id  = national_id
        user.role         = 'member'
        user.is_verified  = True   # admin-created members are auto-verified
        if id_image:
            user.id_image = id_image
        user.save()

        messages.success(request, f"{first_name} {last_name} has been added successfully.")
        return redirect('admin_dashboard')

    return render(request, 'dashboard/add_member.html')
    


def about(request):
    return render(request, 'about.html')


def contact_view(request):
    return render(request, 'contact.html')