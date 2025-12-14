from openai import AsyncOpenAI
from app.config import settings
from app.models.schemas import CallType, EmergencyDetection
from typing import Dict, Any, Tuple
from loguru import logger

class CallAnalyzer:
    """Analyzes call content to detect type and emergencies"""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def detect_call_type(self, transcript: str) -> CallType:
        """Detect the type of call from transcript"""
        
        prompt = f"""
Analyze this phone call transcript and classify it into ONE of these categories:
- emergency: Urgent situations requiring immediate attention
- appointment: Customer wants to book/modify/cancel an appointment
- faq: General questions about services, hours, pricing
- quote_request: Customer requesting a price estimate
- follow_up: Following up on previous work/appointment
- other: Anything else

Transcript:
{transcript}

Respond with ONLY the category name, nothing else.
"""
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a call classification expert. Respond with only one word."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                max_tokens=10
            )
            
            call_type_str = response.choices[0].message.content.strip().lower()
            
            # Map to enum
            try:
                call_type = CallType(call_type_str)
            except ValueError:
                call_type = CallType.OTHER
            
            logger.info(f"Detected call type: {call_type}")
            return call_type
            
        except Exception as e:
            logger.error(f"Error detecting call type: {e}")
            return CallType.OTHER
    
    async def detect_emergency(self, transcript: str) -> EmergencyDetection:
        """Detect if call is an emergency"""
        
        emergency_keywords = [
            "urgence", "urgent", "immédiat", "maintenant",
            "fuite", "inondation", "gaz", "électrique",
            "danger", "risque", "panne", "cassé",
            "emergency", "urgent", "leak", "flood"
        ]
        
        # Quick keyword check
        transcript_lower = transcript.lower()
        keywords_found = [kw for kw in emergency_keywords if kw in transcript_lower]
        
        if not keywords_found:
            return EmergencyDetection(
                is_emergency=False,
                confidence=0.9,
                keywords_detected=[]
            )
        
        # Use AI for deeper analysis
        prompt = f"""
Analyze this call transcript and determine if it's an EMERGENCY situation requiring immediate attention.

Consider as emergency:
- Water leaks, floods
- Gas leaks
- Electrical hazards
- Immediate safety risks
- Service failures causing danger

NOT an emergency:
- Regular appointments
- General questions
- Non-urgent repairs

Transcript:
{transcript}

Respond in JSON format:
{{
    "is_emergency": true/false,
    "confidence": 0.0 to 1.0,
    "reason": "brief explanation"
}}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an emergency detection expert. Respond only in JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                max_tokens=150,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            
            return EmergencyDetection(
                is_emergency=result.get("is_emergency", False),
                confidence=result.get("confidence", 0.5),
                reason=result.get("reason"),
                keywords_detected=keywords_found
            )
            
        except Exception as e:
            logger.error(f"Error detecting emergency: {e}")
            return EmergencyDetection(
                is_emergency=len(keywords_found) >= 2,
                confidence=0.5,
                keywords_detected=keywords_found,
                reason="AI analysis failed, using keyword detection"
            )
    
    async def extract_appointment_info(
        self,
        transcript: str
    ) -> Dict[str, Any]:
        """Extract appointment details from transcript"""
        
        prompt = f"""
Extract appointment information from this call transcript.

Transcript:
{transcript}

Extract and return in JSON format:
{{
    "customer_name": "name or null",
    "preferred_date": "date mentioned or null",
    "preferred_time": "time mentioned or null",
    "service_type": "type of service needed",
    "phone_number": "phone if mentioned or null",
    "email": "email if mentioned or null",
    "notes": "any additional relevant details"
}}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You extract structured data from conversations. Respond only in JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
            
            import json
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Error extracting appointment info: {e}")
            return {}
    
    async def analyze_sentiment(self, transcript: str) -> str:
        """Analyze customer sentiment"""
        
        prompt = f"""
Analyze the sentiment of this call. Respond with ONE word only:
- positive
- neutral
- negative
- frustrated

Transcript:
{transcript}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You analyze customer sentiment. Respond with only one word."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                max_tokens=10
            )
            
            sentiment = response.choices[0].message.content.strip().lower()
            return sentiment
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return "neutral"

# Global instance
call_analyzer = CallAnalyzer()