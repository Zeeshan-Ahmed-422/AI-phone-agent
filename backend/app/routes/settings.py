from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import BusinessSettings
from app.schemas import SettingUpdate, SettingResponse
from typing import List

router = APIRouter(prefix="/api/settings", tags=["settings"])

@router.get("/", response_model=List[SettingResponse])
def get_all_settings(db: Session = Depends(get_db)):
    """Get all business settings"""
    settings = db.query(BusinessSettings).all()
    return settings

@router.get("/{key}", response_model=SettingResponse)
def get_setting(key: str, db: Session = Depends(get_db)):
    """Get a specific setting by key"""
    setting = db.query(BusinessSettings).filter(BusinessSettings.key == key).first()
    if not setting:
        raise HTTPException(status_code=404, detail="Setting not found")
    return setting

@router.post("/", response_model=SettingResponse)
def create_or_update_setting(
    setting: SettingUpdate,
    db: Session = Depends(get_db)
):
    """Create or update a business setting"""
    existing = db.query(BusinessSettings).filter(BusinessSettings.key == setting.key).first()
    
    if existing:
        existing.value = setting.value
        db.commit()
        db.refresh(existing)
        return existing
    else:
        new_setting = BusinessSettings(key=setting.key, value=setting.value)
        db.add(new_setting)
        db.commit()
        db.refresh(new_setting)
        return new_setting

@router.delete("/{key}")
def delete_setting(key: str, db: Session = Depends(get_db)):
    """Delete a business setting"""
    setting = db.query(BusinessSettings).filter(BusinessSettings.key == key).first()
    if not setting:
        raise HTTPException(status_code=404, detail="Setting not found")
    
    db.delete(setting)
    db.commit()
    return {"message": "Setting deleted successfully"}

@router.post("/bulk")
def bulk_update_settings(
    settings: List[SettingUpdate],
    db: Session = Depends(get_db)
):
    """Update multiple settings at once"""
    updated = []
    
    for setting in settings:
        existing = db.query(BusinessSettings).filter(BusinessSettings.key == setting.key).first()
        
        if existing:
            existing.value = setting.value
        else:
            existing = BusinessSettings(key=setting.key, value=setting.value)
            db.add(existing)
        
        updated.append(existing)
    
    db.commit()
    return {"message": f"Updated {len(updated)} settings", "settings": updated}