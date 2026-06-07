from django.db import models
from django.contrib.auth.models import AbstractUser




class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('member', 'Member'),
        ('staff', 'Staff'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES,default='member')
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='Profile_pictures/',blank=True, null=True)

    def is_admin(self):
        return self.role == 'admin'
    
    def is_member(self):
        return self.role == 'member'
    
    def _staff(self):
      return self.role == 'staff'