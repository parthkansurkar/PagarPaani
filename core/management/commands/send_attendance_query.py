from django.core.management.base import BaseCommand
from core.models import CustomUser, StaffMember
from core.whatsapp_helper import send_whatsapp_message # Import helper
from datetime import datetime

class Command(BaseCommand):
    help = 'Sends daily attendance WhatsApp query via Twilio'

    def handle(self, *args, **kwargs):
        self.stdout.write("Starting WhatsApp Service (Server Mode)...")
        
        users = CustomUser.objects.all()

        for user in users:
            if not user.phone_number:
                continue

            staff_list = StaffMember.objects.filter(owner=user, is_active=True)
            if not staff_list.exists():
                continue

            # Build Message
            msg = f"👋 Namaskar {user.username}!\n"
            msg += f"📅 {datetime.now().strftime('%d-%b-%Y')}\n"
            msg += "Attendance Dya:\n"
            for staff in staff_list:
                msg += f"- {staff.name} ({staff.role})\n"
            msg += "\nReply Example: 'Sunita=Yes'"

            self.stdout.write(f"Sending to {user.username}...")
            
            # --- SEND VIA TWILIO ---
            send_whatsapp_message(user.phone_number, msg)
            # -----------------------
            
        self.stdout.write(self.style.SUCCESS("✅ All messages sent!"))
        