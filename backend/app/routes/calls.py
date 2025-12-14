from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Call
from app.schemas import CallResponse, CallCreate, CallUpdate
from app.services.vapi_service import vapi_service
from app.services.twilio_service import twilio_service
from app.services.openai_service import openai_service
from app.config import settings
from typing import List
from datetime import datetime

router = APIRouter(prefix="/api/calls", tags=["calls"])

@router.post("/webhook")
async def vapi_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle VAPI webhooks for call events"""
    try:
        data = await request.json()
        event_type = data.get("type")
        
        if event_type == "call-started":
            # Create new call record
            call = Call(
                call_id=data["call"]["id"],
                caller_phone=data["call"]["customer"]["number"],
                status="active"
            )
            db.add(call)
            db.commit()
            
            return {"status": "call_started", "call_id": call.call_id}
        
        elif event_type == "function-call":
            # Handle function calls from VAPI
            function_name = data["functionCall"]["name"]
            parameters = data["functionCall"]["parameters"]
            call_id = data["call"]["id"]
            
            if function_name == "detect_call_type":
                # Update call type
                call = db.query(Call).filter(Call.call_id == call_id).first()
                if call:
                    call.call_type = parameters.get("call_type")
                    call.metadata = {"urgency": parameters.get("urgency")}
                    db.commit()
                
                return {"result": "Call type detected"}
            
            elif function_name == "book_appointment":
                # Import here to avoid circular dependency
                from app.routes.appointments import create_appointment_from_call
                result = await create_appointment_from_call(call_id, parameters, db)
                return {"result": result}
            
            elif function_name == "transfer_to_human":
                # Transfer call if emergency contact is set
                if settings.EMERGENCY_CONTACT:
                    twilio_service.transfer_call(
                        data["call"]["twilioCallSid"],
                        settings.EMERGENCY_CONTACT
                    )
                    return {"result": "Transferring call"}
                return {"result": "No emergency contact configured"}
        
        elif event_type == "call-ended":
            # Update call with final details
            call_data = data["call"]
            call = db.query(Call).filter(Call.call_id == call_data["id"]).first()
            
            if call:
                transcript = " ".join([
                    msg.get("content", "") 
                    for msg in call_data.get("messages", [])
                ])
                
                call.status = "completed"
                call.duration = call_data.get("duration")
                call.transcript = transcript
                
                # Generate AI summary
                if transcript:
                    summary_data = await openai_service.generate_call_summary(
                        transcript,
                        call.call_type or "general"
                    )
                    call.summary = summary_data.get("summary")
                    call.sentiment = summary_data.get("sentiment")
                
                db.commit()
                
                # Send SMS summary to business owner if configured
                if settings.EMERGENCY_CONTACT and call.summary:
                    twilio_service.send_call_summary(
                        settings.EMERGENCY_CONTACT,
                        call.summary,
                        call.call_type or "general"
                    )
        
        return {"status": "processed"}
    
    except Exception as e:
        print(f"Webhook error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=List[CallResponse])
def get_calls(
    skip: int = 0,
    limit: int = 50,
    call_type: str = None,
    db: Session = Depends(get_db)
):
    """Get all calls with optional filtering"""
    query = db.query(Call)
    
    if call_type:
        query = query.filter(Call.call_type == call_type)
    
    calls = query.order_by(Call.created_at.desc()).offset(skip).limit(limit).all()
    return calls

@router.get("/{call_id}", response_model=CallResponse)
def get_call(call_id: str, db: Session = Depends(get_db)):
    """Get a specific call by ID"""
    call = db.query(Call).filter(Call.call_id == call_id).first()
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    return call

@router.get("/stats/summary")
def get_call_stats(db: Session = Depends(get_db)):
    """Get call statistics"""
    total_calls = db.query(Call).count()
    
    calls_by_type = {}
    for call_type in ["emergency", "appointment", "faq", "other"]:
        count = db.query(Call).filter(Call.call_type == call_type).count()
        calls_by_type[call_type] = count
    
    avg_duration = db.query(Call).filter(Call.duration.isnot(None)).all()
    avg_duration_sec = sum(c.duration for c in avg_duration) / len(avg_duration) if avg_duration else 0
    
    return {
        "total_calls": total_calls,
        "calls_by_type": calls_by_type,
        "average_duration_seconds": avg_duration_sec
    }