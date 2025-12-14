from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # VAPI
    VAPI_API_KEY: str
    VAPI_PHONE_NUMBER_ID: Optional[str] = None
    VAPI_BASE_URL: str = "https://api.vapi.ai"
    
    # OpenAI
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    
    # Twilio
    TWILIO_ACCOUNT_SID: str
    TWILIO_AUTH_TOKEN: str
    TWILIO_PHONE_NUMBER: str
    
    # Supabase (optional - will use SQLite if not provided)
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None
    
    # Google Calendar (optional)
    GOOGLE_CALENDAR_CREDENTIALS: Optional[str] = None
    
    # App Settings
    BACKEND_URL: str = "http://localhost:8000"
    DATABASE_URL: str = "sqlite:///./phone_agent.db"
    
    # Business Settings (can be updated via API)
    BUSINESS_NAME: str = "AI Phone Agent"
    BUSINESS_HOURS: str = "9 AM - 5 PM, Monday to Friday"
    EMERGENCY_CONTACT: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "allow"    

settings = Settings()