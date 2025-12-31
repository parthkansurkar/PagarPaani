from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth import login
from django.core.mail import send_mail
from django.conf import settings
from django.http import HttpResponse  # <--- हे Import मिसिंग होते, आता ॲड केले आहे.
import random

# --- IMPORTS FROM OUR APP ---
from .models import StaffMember, Attendance, CustomUser 
from .utils import process_attendance_string, calculate_salary_report, render_to_pdf # <--- render_to_pdf इथे आहे ना?
from .forms import RegistrationForm, OTPForm, StaffMemberForm

# --- DASHBOARD & ATTENDANCE VIEWS ---

@login_required
def dashboard(request):
    today = timezone.now().date()
    
    # 1. Get all active staff for this user
    staff_list = StaffMember.objects.filter(owner=request.user, is_active=True)
    
    # 2. Attach today's status to each staff member
    for staff in staff_list:
        attendance = Attendance.objects.filter(staff=staff, date=today).first()
        staff.today_status = attendance.status if attendance else None

    context = {
        'staff_list': staff_list,
        'today': today,
    }
    return render(request, 'core/dashboard.html', context)

@login_required
def add_staff(request):
    if request.method == 'POST':
        form = StaffMemberForm(request.POST)
        if form.is_valid():
            staff = form.save(commit=False)
            staff.owner = request.user
            staff.save()
            messages.success(request, f"New staff '{staff.name}' added successfully!")
            return redirect('dashboard')
    else:
        form = StaffMemberForm()
    
    return render(request, 'core/add_staff.html', {'form': form})

@login_required
def mark_attendance(request, staff_id, status):
    staff = get_object_or_404(StaffMember, id=staff_id, owner=request.user)
    today = timezone.now().date()

    Attendance.objects.update_or_create(
        staff=staff,
        date=today,
        defaults={'status': status}
    )
    
    messages.success(request, f"Attendance marked: {staff.name} is {status}")
    return redirect('dashboard')

@login_required
def salary_report(request):
    today = timezone.now()
    current_month = today.month
    current_year = today.year
    
    staff_list = StaffMember.objects.filter(owner=request.user, is_active=True)
    
    reports = []
    for staff in staff_list:
        data = calculate_salary_report(staff, current_year, current_month)
        reports.append(data)
        
    context = {
        'reports': reports,
        'month_name': today.strftime('%B %Y')
    }
    return render(request, 'core/salary_report.html', context)

# --- REGISTRATION & OTP VIEWS (EMAIL VERSION) ---

def register_view(request):
    if request.method == 'POST':
        # --- CLEANUP LOGIC ---
        entered_username = request.POST.get('username')
        try:
            existing_user = CustomUser.objects.filter(username=entered_username).first()
            if existing_user and not existing_user.is_phone_verified:
                 print(f"--- Deleting unverified user: {existing_user.username} ---")
                 existing_user.delete()
        except:
            pass
        # ---------------------

        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  
            user.is_phone_verified = False
            
            # Generate OTP
            otp_code = str(random.randint(100000, 999999))
            user.otp = otp_code
            user.save()

            # --- SEND EMAIL OTP ---
            print(f"--- Sending Email to {user.email} ---")
            try:
                send_mail(
                    subject='🔐 PagarPaani Verification OTP',
                    message=f'Namaskar {user.username},\n\nWelcome to PagarPaani!\n\nYour Verification Code is: {otp_code}\n\nPlease enter this on the website to activate your account.\n\n- Team PagarPaani',
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                print("--- Email Sent Successfully ---")
            except Exception as e:
                print(f"--- EMAIL FAILED: {e} ---")
            # ----------------------

            return redirect('verify_otp', user_id=user.id)
            
    else:
        form = RegistrationForm()
    
    return render(request, 'registration/register.html', {'form': form})

def verify_otp_view(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    
    if request.method == 'POST':
        form = OTPForm(request.POST)
        if form.is_valid():
            entered_otp = form.cleaned_data['otp']
            
            if entered_otp == user.otp:
                user.is_active = True
                user.is_phone_verified = True
                user.otp = None
                user.save()
                
                login(request, user)
                messages.success(request, "Account Verified! Welcome to PagarPaani.")
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid OTP. Please try again.")
    else:
        form = OTPForm()

    return render(request, 'registration/verify_otp.html', {'form': form})

# --- PDF GENERATION VIEW (NEW) ---
@login_required
def download_salary_pdf(request, staff_id):
    staff = get_object_or_404(StaffMember, id=staff_id, owner=request.user)
    
    today = timezone.now()
    # Calculate salary for current month
    report_data = calculate_salary_report(staff, today.year, today.month)
    
    context = {
        'report': report_data,
        'date': today,
        'company_name': 'PagarPaani', 
    }
    
    pdf = render_to_pdf('core/pdf_salary_slip.html', context)
    if pdf:
        # Browser madhe PDF open karnyasathi:
        response = HttpResponse(pdf, content_type='application/pdf')
        filename = f"Salary_Slip_{staff.name}_{today.strftime('%b_%Y')}.pdf"
        content = f"attachment; filename={filename}"
        response['Content-Disposition'] = content
        return response
    return HttpResponse("Not found")