from openai import AsyncOpenAI
from app.config import settings
from typing import Optional

class OpenAIService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def generate_call_summary(
        self,
        transcript: str,
        call_type: str
    ) -> dict:
        """Generate a summary and sentiment analysis of the call"""
        prompt = f"""Analyze this phone call transcript and provide:
1. A brief summary (2-3 sentences)
2. Sentiment (positive/neutral/negative)
3. Key points or action items
4. Any concerns or follow-ups needed

Call Type: {call_type}

Transcript:
{transcript}

Respond in JSON format:
{{
  "summary": "brief summary here",
  "sentiment": "positive/neutral/negative",
  "key_points": ["point 1", "point 2"],
  "action_items": ["action 1", "action 2"],
  "concerns": ["concern 1"] or []
}}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that analyzes phone call transcripts."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            return {
                "summary": f"Error generating summary: {str(e)}",
                "sentiment": "neutral",
                "key_points": [],
                "action_items": [],
                "concerns": []
            }
    
    async def extract_appointment_details(self, text: str) -> Optional[dict]:
        """Extract appointment details from natural language"""
        prompt = f"""Extract appointment booking details from this text.

Text: {text}

Respond in JSON format with these fields (use null if not found):
{{
  "customer_name": "name or null",
  "customer_phone": "phone or null",
  "customer_email": "email or null",
  "preferred_date": "date in YYYY-MM-DD format or null",
  "preferred_time": "time in HH:MM format or null",
  "service_type": "service type or null",
  "notes": "any additional notes or null"
}}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that extracts structured data from text."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            print(f"Error extracting appointment details: {e}")
            return None

openai_service = OpenAIService()