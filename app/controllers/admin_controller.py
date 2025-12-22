from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.email_settings import EmailSettings
from app.schemas.email_settings import EmailSettingsCreate, EmailSettingsUpdate, EmailSettingsResponse
from app.services.encryption_service import encrypt_password, decrypt_password
from app.services.log_service import create_log
from app.utils.request_utils import get_client_ip, get_user_agent
from app.services.audit_service import log_create, log_update
from app.controllers.auth_controller import oauth2_scheme
from app.services.auth_service import verify_token, get_user_by_email
from app.services.job_queue_service import get_all_jobs, clear_all_jobs
from app.utils.permissions import require_admin

router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.get("/email-settings", response_model=Optional[EmailSettingsResponse])
def get_email_settings(db: Session = Depends(get_db)):
    """Get current email settings - Returns null if not found instead of 404"""
    settings = db.query(EmailSettings).filter(EmailSettings.is_active == True).first()
    if not settings:
        return None  # Return null instead of 404 to avoid console errors
    
    # Decrypt password
    settings_dict = {
        "id": settings.id,
        "provider": settings.provider,
        "smtp_host": settings.smtp_host,
        "smtp_port": settings.smtp_port,
        "smtp_username": settings.smtp_username,
        "smtp_password": decrypt_password(settings.smtp_password),
        "smtp_from_email": settings.smtp_from_email,
        "smtp_from_name": settings.smtp_from_name,
        "smtp_use_tls": settings.smtp_use_tls,
        "is_active": settings.is_active,
        "created_at": settings.created_at,
        "updated_at": settings.updated_at
    }
    return settings_dict

@router.post("/email-settings", response_model=EmailSettingsResponse)
def create_email_settings(settings: EmailSettingsCreate, request: Request, db: Session = Depends(get_db)):
    """Create or update email settings"""
    ip_address = get_client_ip(request)
    user_id = None
    user_email = None
    
    # Try to get current user
    try:
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if token:
            payload = verify_token(token)
            if payload:
                email = payload.get("sub")
                user = get_user_by_email(db, email)
                if user:
                    user_id = user.id
                    user_email = user.email
    except:
        pass
    
    # Check if settings exist
    existing_settings = db.query(EmailSettings).filter(EmailSettings.is_active == True).first()
    is_update = existing_settings is not None
    
    # Store old values if updating
    old_values = None
    if existing_settings:
        old_values = {
            "provider": existing_settings.provider,
            "smtp_host": existing_settings.smtp_host,
            "smtp_port": existing_settings.smtp_port,
            "smtp_username": existing_settings.smtp_username,
            "smtp_from_email": existing_settings.smtp_from_email,
            "smtp_from_name": existing_settings.smtp_from_name,
            "smtp_use_tls": existing_settings.smtp_use_tls
        }
    
    # Deactivate all existing settings
    db.query(EmailSettings).update({"is_active": False})
    
    # Encrypt password
    encrypted_password = encrypt_password(settings.smtp_password)
    
    # Create new settings
    db_settings = EmailSettings(
        provider=settings.provider,
        smtp_host=settings.smtp_host,
        smtp_port=settings.smtp_port,
        smtp_username=settings.smtp_username,
        smtp_password=encrypted_password,
        smtp_from_email=settings.smtp_from_email,
        smtp_from_name=settings.smtp_from_name,
        smtp_use_tls=settings.smtp_use_tls,
        is_active=True
    )
    
    db.add(db_settings)
    db.commit()
    db.refresh(db_settings)
    
    user_agent = get_user_agent(request)
    
    # Log email settings update
    create_log(
        db=db,
        level="INFO",
        category="Admin",
        action="Email Settings Updated",
        message=f"Email settings updated: Provider: {settings.provider}, SMTP: {settings.smtp_host}:{settings.smtp_port}",
        user_id=user_id,
        user_email=user_email,
        ip_address=ip_address,
        status="Success",
        details={"provider": settings.provider, "smtp_host": settings.smtp_host}
    )
    
    # Audit trail logging
    if user_id:
        new_values = {
            "provider": settings.provider,
            "smtp_host": settings.smtp_host,
            "smtp_port": settings.smtp_port,
            "smtp_username": settings.smtp_username,
            "smtp_from_email": settings.smtp_from_email,
            "smtp_from_name": settings.smtp_from_name,
            "smtp_use_tls": settings.smtp_use_tls
        }
        
        if is_update and old_values:
            log_update(
                db=db,
                user_id=user_id,
                user_email=user_email,
                resource_type="EmailSettings",
                resource_id=db_settings.id,
                old_values=old_values,
                new_values=new_values,
                ip_address=ip_address,
                user_agent=user_agent,
                message=f"Email settings updated: {settings.provider}"
            )
        else:
            log_create(
                db=db,
                user_id=user_id,
                user_email=user_email,
                resource_type="EmailSettings",
                resource_id=db_settings.id,
                new_values=new_values,
                ip_address=ip_address,
                user_agent=user_agent,
                message=f"Email settings created: {settings.provider}"
            )
    
    # Reinitialize email service with new settings
    initialize_email_service()
    
    # Return with decrypted password
    settings_dict = {
        "id": db_settings.id,
        "provider": db_settings.provider,
        "smtp_host": db_settings.smtp_host,
        "smtp_port": db_settings.smtp_port,
        "smtp_username": db_settings.smtp_username,
        "smtp_password": settings.smtp_password,  # Return original, not encrypted
        "smtp_from_email": db_settings.smtp_from_email,
        "smtp_from_name": db_settings.smtp_from_name,
        "smtp_use_tls": db_settings.smtp_use_tls,
        "is_active": db_settings.is_active,
        "created_at": db_settings.created_at,
        "updated_at": db_settings.updated_at
    }
    return settings_dict

@router.put("/email-settings/{settings_id}", response_model=EmailSettingsResponse)
def update_email_settings(settings_id: int, settings: EmailSettingsUpdate, db: Session = Depends(get_db)):
    """Update email settings"""
    db_settings = db.query(EmailSettings).filter(EmailSettings.id == settings_id).first()
    if not db_settings:
        raise HTTPException(status_code=404, detail="Email settings not found")
    
    update_data = settings.dict(exclude_unset=True)
    
    # Encrypt password if provided
    if 'smtp_password' in update_data and update_data['smtp_password']:
        update_data['smtp_password'] = encrypt_password(update_data['smtp_password'])
    
    for field, value in update_data.items():
        setattr(db_settings, field, value)
    
    db.commit()
    db.refresh(db_settings)
    
    # Reinitialize email service with new settings
    initialize_email_service()
    
    # Return with decrypted password
    settings_dict = {
        "id": db_settings.id,
        "provider": db_settings.provider,
        "smtp_host": db_settings.smtp_host,
        "smtp_port": db_settings.smtp_port,
        "smtp_username": db_settings.smtp_username,
        "smtp_password": decrypt_password(db_settings.smtp_password),
        "smtp_from_email": db_settings.smtp_from_email,
        "smtp_from_name": db_settings.smtp_from_name,
        "smtp_use_tls": db_settings.smtp_use_tls,
        "is_active": db_settings.is_active,
        "created_at": db_settings.created_at,
        "updated_at": db_settings.updated_at
    }
    return settings_dict

@router.get("/email-providers")
def get_email_providers():
    """Get list of email providers with presets"""
    providers = {
        "gmail": {
            "name": "Gmail",
            "smtp_host": "smtp.gmail.com",
            "smtp_port": 587,
            "smtp_use_tls": True,
            "instructions": "Use App Password (not regular password). Enable 2FA and generate App Password from Google Account settings."
        },
        "yahoo": {
            "name": "Yahoo Mail",
            "smtp_host": "smtp.mail.yahoo.com",
            "smtp_port": 587,
            "smtp_use_tls": True,
            "instructions": "Use App Password. Enable 2FA and generate App Password from Yahoo Account Security settings."
        },
        "outlook": {
            "name": "Outlook / Hotmail",
            "smtp_host": "smtp-mail.outlook.com",
            "smtp_port": 587,
            "smtp_use_tls": True,
            "instructions": "Use your Microsoft account email and password. May require App Password if 2FA is enabled."
        },
        "custom": {
            "name": "Custom SMTP",
            "smtp_host": "",
            "smtp_port": 587,
            "smtp_use_tls": True,
            "instructions": "Enter your custom SMTP server details."
        }
    }
    return providers

@router.get("/jobs")
def get_jobs_endpoint(
    current_user = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get all background jobs (Admin only)"""
    try:
        jobs = get_all_jobs()
        # Format jobs for frontend
        formatted_jobs = []
        for job in jobs:
            formatted_jobs.append({
                "id": job.get("id", ""),
                "func_name": job.get("func_name", ""),
                "status": job.get("status", "unknown"),
                "created_at": job.get("created_at", ""),
                "result": job.get("result"),
                "error": job.get("error")
            })
        return formatted_jobs
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching jobs: {str(e)}")

@router.delete("/jobs")
def clear_jobs_endpoint(
    current_user = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Clear all jobs from queue (Admin only)"""
    try:
        success = clear_all_jobs()
        if success:
            return {"message": "All jobs cleared successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to clear jobs")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing jobs: {str(e)}")

