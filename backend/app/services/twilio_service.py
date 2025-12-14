from twilio.rest import Client
from app.config import settings
from typing import Optional

class TwilioService:
    def __init__(self):
        self.client = Client(
            settings.TWILIO_ACCOUNT_SID,
            settings.TWILIO_AUTH_TOKEN
        )
        self.from_number = settings.TWILIO_PHONE_NUMBER
    
    def send_sms(self, to: str, message: str) -> dict:
        """Send SMS to customer"""
        try:
            msg = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to
            )
            return {
                "success": True,
                "sid": msg.sid,
                "status": msg.status
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def send_appointment_confirmation(
        self,
        to: str,
        customer_name: str,
        appointment_date: str,
        service_type: Optional[str] = None
    ) -> dict:
        """Send appointment confirmation SMS"""
        service_text = f" for {service_type}" if service_type else ""
        message = f"""Hi {customer_name}! 

Your appointment{service_text} is confirmed for {appointment_date}.

Reply CANCEL to cancel, or call us if you need to reschedule.

{settings.BUSINESS_NAME}"""
        
        return self.send_sms(to, message)
    
    def send_call_summary(self, to: str, summary: str, call_type: str) -> dict:
        """Send call summary to business owner"""
        message = f"""📞 New Call Summary
Type: {call_type.upper()}
From: {to}

{summary}

View full details in your dashboard."""
        
        return self.send_sms(to, message)
    
    def transfer_call(self, call_sid: str, to_number: str) -> dict:
        """Transfer an active call to another number"""
        try:
            call = self.client.calls(call_sid).update(
                twiml=f'<Response><Dial>{to_number}</Dial></Response>'
            )
            return {
                "success": True,
                "status": call.status
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

twilio_service = TwilioService()