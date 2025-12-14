from google.oauth2.credentials import Credentials
from google.oauth2 import service_account
from googleapiclient.discovery import build
from datetime import datetime, timedelta
from app.config import settings
from typing import Optional, Dict, Any
import json

class CalendarService:
    def __init__(self):
        self.service = None
        if settings.GOOGLE_CALENDAR_CREDENTIALS:
            try:
                creds = service_account.Credentials.from_service_account_file(
                    settings.GOOGLE_CALENDAR_CREDENTIALS,
                    scopes=['https://www.googleapis.com/auth/calendar']
                )
                self.service = build('calendar', 'v3', credentials=creds)
            except Exception as e:
                print(f"Calendar service initialization failed: {e}")
    
    def create_event(
        self,
        summary: str,
        start_time: datetime,
        duration_minutes: int = 60,
        description: Optional[str] = None,
        attendee_email: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Create a calendar event"""
        if not self.service:
            return None
        
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        event = {
            'summary': summary,
            'description': description or '',
            'start': {
                'dateTime': start_time.isoformat(),
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': end_time.isoformat(),
                'timeZone': 'UTC',
            },
            'reminders': {
                'useDefault': False,
                'overrides': [
                    {'method': 'email', 'minutes': 24 * 60},
                    {'method': 'popup', 'minutes': 30},
                ],
            },
        }
        
        if attendee_email:
            event['attendees'] = [{'email': attendee_email}]
        
        try:
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event
            ).execute()
            return created_event
        except Exception as e:
            print(f"Error creating calendar event: {e}")
            return None
    
    def update_event(
        self,
        event_id: str,
        start_time: Optional[datetime] = None,
        summary: Optional[str] = None,
        description: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Update an existing calendar event"""
        if not self.service:
            return None
        
        try:
            event = self.service.events().get(
                calendarId='primary',
                eventId=event_id
            ).execute()
            
            if start_time:
                duration = datetime.fromisoformat(event['end']['dateTime'].replace('Z', '+00:00')) - \
                          datetime.fromisoformat(event['start']['dateTime'].replace('Z', '+00:00'))
                event['start']['dateTime'] = start_time.isoformat()
                event['end']['dateTime'] = (start_time + duration).isoformat()
            
            if summary:
                event['summary'] = summary
            
            if description:
                event['description'] = description
            
            updated_event = self.service.events().update(
                calendarId='primary',
                eventId=event_id,
                body=event
            ).execute()
            return updated_event
        except Exception as e:
            print(f"Error updating calendar event: {e}")
            return None
    
    def delete_event(self, event_id: str) -> bool:
        """Delete a calendar event"""
        if not self.service:
            return False
        
        try:
            self.service.events().delete(
                calendarId='primary',
                eventId=event_id
            ).execute()
            return True
        except Exception as e:
            print(f"Error deleting calendar event: {e}")
            return False
    
    def get_available_slots(
        self,
        date: datetime,
        duration_minutes: int = 60
    ) -> list:
        """Get available time slots for a given date"""
        if not self.service:
            return []
        
        start_of_day = date.replace(hour=9, minute=0, second=0, microsecond=0)
        end_of_day = date.replace(hour=17, minute=0, second=0, microsecond=0)
        
        try:
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=start_of_day.isoformat() + 'Z',
                timeMax=end_of_day.isoformat() + 'Z',
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            # Simple slot generation (9 AM - 5 PM, hourly)
            available_slots = []
            current_time = start_of_day
            
            while current_time < end_of_day:
                slot_end = current_time + timedelta(minutes=duration_minutes)
                
                # Check if slot overlaps with any event
                is_available = True
                for event in events:
                    event_start = datetime.fromisoformat(event['start'].get('dateTime', event['start'].get('date')).replace('Z', '+00:00'))
                    event_end = datetime.fromisoformat(event['end'].get('dateTime', event['end'].get('date')).replace('Z', '+00:00'))
                    
                    if not (slot_end <= event_start or current_time >= event_end):
                        is_available = False
                        break
                
                if is_available:
                    available_slots.append(current_time.strftime("%I:%M %p"))
                
                current_time += timedelta(minutes=duration_minutes)
            
            return available_slots
        except Exception as e:
            print(f"Error getting available slots: {e}")
            return []

calendar_service = CalendarService()