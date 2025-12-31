from datetime import timedelta, date
import calendar
from django.db.models import Q
from decimal import Decimal  # <--- हे नवीन Import महत्त्वाचे आहे!
from .models import Attendance

# --- PDF IMPORTS ---
from io import BytesIO
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa

def process_attendance_string(user, text):
    """
    Parses strings like "Raju P, Sunita A, Amit H" and marks attendance.
    """
    if not text:
        return ["❌ No text provided."]

    # 1. Clean the text
    text = text.replace('\n', ',').replace(';', ',')
    parts = [p.strip() for p in text.split(',') if p.strip()]
    
    logs = []
    today = date.today()

    # Mapping shortcuts to full status
    status_map = {
        'P': 'PRESENT',
        'A': 'ABSENT',
        'H': 'HALF'
    }

    for part in parts:
        try:
            # Split by last space to separate Name and Status
            name_part, status_code = part.rsplit(' ', 1)
            name_part = name_part.strip()
            status_code = status_code.upper()

            if status_code not in status_map:
                logs.append(f"❌ Invalid status '{status_code}' for {name_part}. Use P, A, or H.")
                continue
            
            # Find the staff member
            from .models import StaffMember
            staff = StaffMember.objects.filter(owner=user, name__iexact=name_part).first()

            if not staff:
                logs.append(f"❌ Staff '{name_part}' not found.")
                continue

            # Mark Attendance
            Attendance.objects.update_or_create(
                staff=staff,
                date=today,
                defaults={'status': status_map[status_code]}
            )
            logs.append(f"✅ Marked {staff.name} as {status_map[status_code]}")

        except ValueError:
            logs.append(f"❌ Could not parse '{part}'. Format should be 'Name Status' (e.g. Raju P)")
    
    return logs

def calculate_salary_report(staff, year, month):
    """
    Calculates salary based on Present/Absent/Half days for a specific month.
    """
    # 1. Get total days in month
    _, num_days = calendar.monthrange(year, month)
    
    # 2. Count statuses
    attendances = Attendance.objects.filter(
        staff=staff,
        date__year=year,
        date__month=month
    )
    
    p_count = attendances.filter(status='PRESENT').count()
    h_count = attendances.filter(status='HALF').count()
    a_count = attendances.filter(status='ABSENT').count()
    
    # 3. Calculate Effective Days (Present + 0.5 * Half)
    # --- FIX: Convert everything to Decimal ---
    effective_days = Decimal(p_count) + (Decimal(h_count) * Decimal('0.5'))
    
    # 4. Calculate Salary
    # Per day salary = Monthly Salary / 30
    per_day_salary = staff.monthly_salary / Decimal('30') 
    
    calculated_salary = effective_days * per_day_salary
    
    return {
        'staff': staff,
        'present': p_count,
        'half': h_count,
        'absent': a_count,
        'total_days': num_days,
        'effective_days': effective_days,
        'salary': round(calculated_salary, 2)
    }

def render_to_pdf(template_src, context_dict={}):
    """
    Helper function to generate PDF from HTML template
    """
    template = get_template(template_src)
    html  = template.render(context_dict)
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("ISO-8859-1")), result)
    if not pdf.err:
        return HttpResponse(result.getvalue(), content_type='application/pdf')
    return None