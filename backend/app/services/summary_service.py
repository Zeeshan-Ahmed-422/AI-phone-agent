from openai import AsyncOpenAI
from app.config import settings
from app.models.schemas import CallType, CallSummary
from typing import List
from loguru import logger
import os

class SummaryService:
    """Generate call summaries"""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.load_prompts()
    
    def load_prompts(self):
        """Load prompts from files"""
        try:
            with open('app/prompts/summary_prompt.txt', 'r', encoding='utf-8') as f:
                self.summary_prompt_template = f.read()
        except:
            self.summary_prompt_template = """
Résumez cet appel téléphonique de manière concise et professionnelle.

Incluez:
1. Type d'appel
2. Points clés discutés
3. Actions à entreprendre
4. Niveau d'urgence

Transcription:
{transcript}
"""
    
    async def generate_summary(
        self,
        call_id: str,
        transcript: str,
        call_type: CallType
    ) -> CallSummary:
        """Generate comprehensive call summary"""
        
        prompt = self.summary_prompt_template.format(transcript=transcript)
        
        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "Vous êtes un assistant qui résume les appels téléphoniques de manière professionnelle en français."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            summary_text = response.choices[0].message.content
            
            # Extract structured information
            key_points = await self._extract_key_points(transcript)
            action_items = await self._extract_action_items(transcript)
            sentiment = await self._analyze_sentiment(transcript)
            urgency = await self._determine_urgency(transcript, call_type)
            
            return CallSummary(
                call_id=call_id,
                call_type=call_type,
                summary=summary_text,
                key_points=key_points,
                action_items=action_items,
                sentiment=sentiment,
                urgency=urgency
            )
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return CallSummary(
                call_id=call_id,
                call_type=call_type,
                summary="Erreur lors de la génération du résumé",
                key_points=[],
                action_items=[],
                sentiment="neutral",
                urgency="normal"
            )
    
    async def _extract_key_points(self, transcript: str) -> List[str]:
        """Extract key discussion points"""
        
        prompt = f"""
Extract 3-5 key points from this call transcript.
Return as a JSON array of strings.

Transcript:
{transcript}

Example response:
["Point 1", "Point 2", "Point 3"]
"""
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "Extract key points. Respond only in JSON array format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            return result.get("points", [])
            
        except Exception as e:
            logger.error(f"Error extracting key points: {e}")
            return []
    
    async def _extract_action_items(self, transcript: str) -> List[str]:
        """Extract action items"""
        
        prompt = f"""
Extract action items and next steps from this call.
Return as a JSON array of strings.

Transcript:
{transcript}

Example response:
["Call back customer", "Schedule appointment", "Send quote"]
"""
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "Extract action items. Respond only in JSON array format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            return result.get("actions", [])
            
        except Exception as e:
            logger.error(f"Error extracting action items: {e}")
            return []
    
    async def _analyze_sentiment(self, transcript: str) -> str:
        """Analyze overall sentiment"""
        
        prompt = f"""
Analyze sentiment. Respond with ONE word only:
positive, neutral, negative, or frustrated

Transcript:
{transcript}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "Analyze sentiment. One word only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                max_tokens=10
            )
            
            return response.choices[0].message.content.strip().lower()
            
        except:
            return "neutral"
    
    async def _determine_urgency(self, transcript: str, call_type: CallType) -> str:
        """Determine urgency level"""
        
        if call_type == CallType.EMERGENCY:
            return "critical"
        
        urgency_keywords = {
            "critical": ["urgence", "immédiat", "tout de suite", "maintenant"],
            "high": ["rapide", "bientôt", "urgent"],
            "normal": ["quand possible", "pas urgent"]
        }
        
        transcript_lower = transcript.lower()
        
        for level, keywords in urgency_keywords.items():
            if any(kw in transcript_lower for kw in keywords):
                return level
        
        return "normal"

# Global instance
summary_service = SummaryService()