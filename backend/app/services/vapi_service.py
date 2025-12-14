import httpx
from app.config import settings
from typing import Dict, Any, Optional

class VAPIService:
    def __init__(self):
        self.base_url = settings.VAPI_BASE_URL
        self.api_key = settings.VAPI_API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def create_assistant(self, business_name: str, business_hours: str) -> Dict[str, Any]:
        """Create a VAPI assistant with the business configuration"""
        payload = {
            "name": f"{business_name} Phone Agent",
            "model": {
                "provider": "openai",
                "model": "gpt-4-turbo-preview",
                "temperature": 0.7,
                "systemPrompt": f"""You are a helpful AI phone assistant for {business_name}.

Business Hours: {business_hours}

Your responsibilities:
1. Answer customer questions professionally
2. Detect emergencies and offer to transfer calls
3. Book appointments when requested
4. Provide information about services

Call Types:
- EMERGENCY: Customer mentions urgent, emergency, immediate help needed
- APPOINTMENT: Customer wants to schedule/book/arrange a visit
- FAQ: General questions about services, hours, pricing
- OTHER: Anything else

Always be polite, clear, and efficient. Ask for necessary details like name, phone, preferred date/time for appointments.

If emergency detected, say: "This sounds urgent. Would you like me to transfer you to our emergency line right away?"
"""
            },
            "voice": {
                "provider": "11labs",
                "voiceId": "21m00Tcm4TlvDq8ikWAM",  # Rachel voice
                "stability": 0.5,
                "similarityBoost": 0.75
            },
            "functions": [
                {
                    "name": "detect_call_type",
                    "description": "Detects what type of call this is",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "call_type": {
                                "type": "string",
                                "enum": ["emergency", "appointment", "faq", "other"],
                                "description": "The type of call"
                            },
                            "urgency": {
                                "type": "string",
                                "enum": ["low", "medium", "high"],
                                "description": "Urgency level"
                            }
                        },
                        "required": ["call_type"]
                    }
                },
                {
                    "name": "book_appointment",
                    "description": "Books an appointment with customer details",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "customer_name": {"type": "string"},
                            "customer_phone": {"type": "string"},
                            "customer_email": {"type": "string"},
                            "preferred_date": {"type": "string"},
                            "preferred_time": {"type": "string"},
                            "service_type": {"type": "string"},
                            "notes": {"type": "string"}
                        },
                        "required": ["customer_name", "customer_phone", "preferred_date"]
                    }
                },
                {
                    "name": "transfer_to_human",
                    "description": "Transfers call to human agent",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "reason": {"type": "string"}
                        },
                        "required": ["reason"]
                    }
                }
            ],
            "endCallFunctionEnabled": True,
            "recordingEnabled": True,
            "voicemailDetectionEnabled": True,
            "serverUrl": f"{settings.BACKEND_URL}/api/calls/webhook"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/assistant",
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            return response.json()
    
    async def create_phone_number(self, assistant_id: str, phone_number: Optional[str] = None) -> Dict[str, Any]:
        """Create or import a phone number and link to assistant"""
        payload = {
            "assistantId": assistant_id,
            "number": phone_number or settings.TWILIO_PHONE_NUMBER,
            "twilioAccountSid": settings.TWILIO_ACCOUNT_SID,
            "twilioAuthToken": settings.TWILIO_AUTH_TOKEN
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/phone-number",
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            return response.json()
    
    async def update_assistant(self, assistant_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update assistant configuration"""
        async with httpx.AsyncClient() as client:
            response = await client.patch(
                f"{self.base_url}/assistant/{assistant_id}",
                headers=self.headers,
                json=updates
            )
            response.raise_for_status()
            return response.json()
    
    async def get_call_details(self, call_id: str) -> Dict[str, Any]:
        """Get details of a specific call"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/call/{call_id}",
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()

vapi_service = VAPIService()