from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # --- Dashboard & Core ---
    path('', views.dashboard, name='dashboard'),
    
    # --- Staff Management ---
    path('add-staff/', views.add_staff, name='add_staff'),
    path('mark-attendance/<int:staff_id>/<str:status>/', views.mark_attendance, name='mark_attendance'),
    
    # urlpatterns list मध्ये हे add करा:
    path('download-slip/<int:staff_id>/', views.download_salary_pdf, name='download_salary_pdf'),

    # --- Reports ---
    path('salary-report/', views.salary_report, name='salary_report'),
    
    # --- Registration & OTP ---
    path('register/', views.register_view, name='register'),
    path('verify-otp/<int:user_id>/', views.verify_otp_view, name='verify_otp'),

    # --- PASSWORD RESET URLS (Forgot Password) ---
    path('reset_password/', 
         auth_views.PasswordResetView.as_view(template_name="registration/password_reset.html"), 
         name="reset_password"),

    path('reset_password_sent/', 
         auth_views.PasswordResetDoneView.as_view(template_name="registration/password_reset_sent.html"), 
         name="password_reset_done"),

    path('reset/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(template_name="registration/password_reset_form.html"), 
         name="password_reset_confirm"),

    path('reset_password_complete/', 
         auth_views.PasswordResetCompleteView.as_view(template_name="registration/password_reset_done.html"), 
         name="password_reset_complete"),


]