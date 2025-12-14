from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Appointment
from app.schemas import AppointmentCreate, AppointmentUpdate, AppointmentResponse
from app.services.calendar_service import calendar_service
from app.services.twilio_service import twilio_service
from typing import List
from datetime import datetime

router = APIRouter(prefix="/api/appointments", tags=["appointments"])

async def create_appointment_from_call(call_id: str, parameters: dict, db: Session):
    """Helper function to create appointment from VAPI function call"""
    try:
        # Parse date and time
        date_str = parameters.get("preferred_date")
        time_str = parameters.get("preferred_time", "09:00")
        
        # Combine date and time
        appointment_datetime = datetime.strptime(
            f"{date_str} {time_str}",
            "%Y-%m-%d %H:%M"
        )
        
        # Create appointment
        appointment = Appointment(
            call_id=call_id,
            customer_name=parameters.get("customer_name"),
            customer_phone=parameters.get("customer_phone"),
            customer_email=parameters.get("customer_email"),
            appointment_date=appointment_datetime,
            service_type=parameters.get("service_type"),
            notes=parameters.get("notes"),
            status="scheduled"
        )
        
        # Create calendar event if calendar service is available
        if calendar_service.service:
            event = calendar_service.create_event(
                summary=f"Appointment: {appointment.customer_name}",
                start_time=appointment_datetime,
                description=f"Service: {appointment.service_type}\nNotes: {appointment.notes}",
                attendee_email=appointment.customer_email
            )
            if event:
                appointment.calendar_event_id = event.get("id")
        
        db.add(appointment)
        db.commit()
        
        # Send confirmation SMS
        twilio_service.send_appointment_confirmation(
            appointment.customer_phone,
            appointment.customer_name,
            appointment_datetime.strftime("%B %d, %Y at %I:%M %p"),
            appointment.service_type
        )
        
        return f"Appointment booked for {appointment.customer_name} on {appointment_datetime.strftime('%B %d at %I:%M %p')}"
    
    except Exception as e:
        return f"Error booking appointment: {str(e)}"

@router.post("/", response_model=AppointmentResponse)
async def create_appointment(
    appointment: AppointmentCreate,
    db: Session = Depends(get_db)
):
    """Create a new appointment manually"""
    new_appointment = Appointment(**appointment.dict())
    
    # Create calendar event
    if calendar_service.service:
        event = calendar_service.create_event(
            summary=f"Appointment: {new_appointment.customer_name}",
            start_time=new_appointment.appointment_date,
            description=f"Service: {new_appointment.service_type}\nNotes: {new_appointment.notes}",
            attendee_email=new_appointment.customer_email
        )
        if event:
            new_appointment.calendar_event_id = event.get("id")
    
    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)
    
    # Send confirmation
    twilio_service.send_appointment_confirmation(
        new_appointment.customer_phone,
        new_appointment.customer_name,
        new_appointment.appointment_date.strftime("%B %d, %Y at %I:%M %p"),
        new_appointment.service_type
    )
    
    return new_appointment

@router.get("/", response_model=List[AppointmentResponse])
def get_appointments(
    skip: int = 0,
    limit: int = 50,
    status: str = None,
    db: Session = Depends(get_db)
):
    """Get all appointments with optional filtering"""
    query = db.query(Appointment)
    
    if status:
        query = query.filter(Appointment.status == status)
    
    appointments = query.order_by(Appointment.appointment_date.desc()).offset(skip).limit(limit).all()
    return appointments

@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Get a specific appointment"""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appointment

@router.patch("/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: int,
    update: AppointmentUpdate,
    db: Session = Depends(get_db)
):
    """Update an appointment"""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Update fields
    for key, value in update.dict(exclude_unset=True).items():
        setattr(appointment, key, value)
    
    # Update calendar event if date changed
    if update.appointment_date and appointment.calendar_event_id:
        calendar_service.update_event(
            appointment.calendar_event_id,
            start_time=update.appointment_date
        )
    
    db.commit()
    db.refresh(appointment)
    return appointment

@router.delete("/{appointment_id}")
async def cancel_appointment(appointment_id: int, db: Session = Depends(get_db)):
    """Cancel an appointment"""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Delete from calendar
    if appointment.calendar_event_id:
        calendar_service.delete_event(appointment.calendar_event_id)
    
    # Update status instead of deleting
    appointment.status = "cancelled"
    db.commit()
    
    # Send cancellation SMS
    twilio_service.send_sms(
        appointment.customer_phone,
        f"Hi {appointment.customer_name}, your appointment for {appointment.appointment_date.strftime('%B %d')} has been cancelled. Call us to reschedule!"
    )
    
    return {"message": "Appointment cancelled successfully"}