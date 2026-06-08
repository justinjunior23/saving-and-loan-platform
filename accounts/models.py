from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator


class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('member', 'Member'),
        ('staff', 'Staff'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    national_id = models.CharField(
        max_length=16,
        unique=True,
        default='',
        validators=[RegexValidator(r'^\d{16}$', 'National ID must be exactly 16 digits')]
    )
    is_verified = models.BooleanField(default=False)
    id_image = models.ImageField(upload_to='id_images/', blank=True, null=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, default='')
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)