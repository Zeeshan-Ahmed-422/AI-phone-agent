from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, Dict, Any

# Call Schemas
class CallBase(BaseModel):
    call_id: str
    caller_phone: str
    call_type: Optional[str] = None
    status: str = "active"

class CallCreate(CallBase):
    pass

class CallUpdate(BaseModel):
    call_type: Optional[str] = None
    status: Optional[str] = None
    duration: Optional[int] = None
    transcript: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class CallResponse(CallBase):
    id: int
    duration: Optional[int] = None
    transcript: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    created_at: datetime
    metadata: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True

# Appointment Schemas
class AppointmentBase(BaseModel):
    customer_name: str
    customer_phone: str
    customer_email: Optional[EmailStr] = None
    appointment_date: datetime
    service_type: Optional[str] = None
    notes: Optional[str] = None

class AppointmentCreate(AppointmentBase):
    call_id: Optional[str] = None

class AppointmentUpdate(BaseModel):
    status: Optional[str] = None
    appointment_date: Optional[datetime] = None
    notes: Optional[str] = None

class AppointmentResponse(AppointmentBase):
    id: int
    status: str
    calendar_event_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# VAPI Webhook Schemas
class VAPICallStarted(BaseModel):
    call_id: str
    phone_number: str
    timestamp: datetime

class VAPICallEnded(BaseModel):
    call_id: str
    duration: int
    transcript: str
    ended_reason: str

class VAPIFunctionCall(BaseModel):
    call_id: str
    function_name: str
    parameters: Dict[str, Any]

# Business Settings
class SettingUpdate(BaseModel):
    key: str
    value: str

class SettingResponse(BaseModel):
    key: str
    value: str
    updated_at: datetime
    
    class Config:
        from_attributes = True