from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings # To link models to the User
from django.utils import timezone

# --- 1. The Custom User (We created this in Phase 1) ---
class CustomUser(AbstractUser):
    phone_number = models.CharField(max_length=15, unique=True, help_text="Format: +919999999999")
    otp = models.CharField(max_length=6, blank=True, null=True)
    is_phone_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.username} - {self.phone_number}"

# --- 2. Staff Member Model ---
class StaffMember(models.Model):
    # Roles for the dropdown menu
    ROLE_CHOICES = [
        ('MAID', 'House Maid'),
        ('DRIVER', 'Driver'),
        ('COOK', 'Cook'),
        ('GARDENER', 'Gardener'),
        ('NANNY', 'Nanny'),
        ('OTHER', 'Other'),
    ]

    # Link staff to a specific Owner (User)
    # on_delete=models.CASCADE means if User is deleted, their staff is also deleted
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='MAID')
    monthly_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    date_joined = models.DateField(default=timezone.now)
    is_active = models.BooleanField(default=True) # If they quit, mark False instead of deleting

    def __str__(self):
        return f"{self.name} ({self.role})"

# --- 3. Attendance Model ---
class Attendance(models.Model):
    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('HALF', 'Half Day'),
    ]

    staff = models.ForeignKey(StaffMember, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    
    # Check constraint to prevent marking attendance twice for same person on same day
    class Meta:
        unique_together = ['staff', 'date']

    def __str__(self):
        return f"{self.staff.name} - {self.date} - {self.status}"

# --- 4. Advance (Salary Advance) Model ---
class Advance(models.Model):
    staff = models.ForeignKey(StaffMember, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date_given = models.DateField(default=timezone.now)
    description = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.staff.name} - ₹{self.amount}"
    
    