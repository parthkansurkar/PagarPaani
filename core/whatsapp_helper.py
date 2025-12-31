from django.conf import settings
from twilio.rest import Client

def send_whatsapp_message(to_number, body_text):
    """
    Sends a WhatsApp message using Twilio API.
    Works on Servers (PythonAnywhere/Heroku) without Browser.
    """
    try:
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        
        # Twilio requires 'whatsapp:' prefix for numbers
        if not to_number.startswith('whatsapp:'):
            to_number = f"whatsapp:{to_number}"
            
        message = client.messages.create(
            from_=settings.TWILIO_WHATSAPP_NUMBER,
            body=body_text,
            to=to_number
        )
        print(f"✅ Message sent! SID: {message.sid}")
        return True
    except Exception as e:
        print(f"❌ Twilio Error: {e}")
        return False
    
    