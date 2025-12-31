from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, StaffMember

class RegistrationForm(UserCreationForm):
    # Email Field ॲड केले आहे OTP साठी
    email = forms.EmailField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Email for OTP'})
    )
    
    phone_number = forms.CharField(
        max_length=15, 
        help_text="Format: +919999999999",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91...'})
    )

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'phone_number']

class OTPForm(forms.Form):
    otp = forms.CharField(
        max_length=6,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter 6-digit OTP'})
    )

class StaffMemberForm(forms.ModelForm):
    class Meta:
        model = StaffMember
        fields = ['name', 'role', 'monthly_salary']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Sunita'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'monthly_salary': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 5000'}),
        }