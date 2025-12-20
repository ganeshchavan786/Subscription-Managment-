import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.email_settings import EmailSettings as EmailSettingsModel
from app.services.encryption_service import decrypt_password

load_dotenv()

class EmailConfig(BaseSettings):
    """Email configuration settings - reads from database first, then .env"""
    
    # Email Templates Path
    email_templates_path: str = "app/templates/emails"
    
    # Scheduler Settings
    reminder_days_before: int = int(os.getenv("REMINDER_DAYS_BEFORE", "3"))
    scheduler_time: str = os.getenv("SCHEDULER_TIME", "09:00")
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Global config instance
email_config = EmailConfig()

def get_email_settings_from_db() -> Optional[EmailSettingsModel]:
    """Get active email settings from database"""
    db: Session = SessionLocal()
    try:
        settings = db.query(EmailSettingsModel).filter(EmailSettingsModel.is_active == True).first()
        return settings
    except Exception:
        return None
    finally:
        db.close()

def get_email_config() -> dict:
    """Get email configuration - from database first, then .env"""
    # Try database first
    db_settings = get_email_settings_from_db()
    if db_settings:
        return {
            "smtp_host": db_settings.smtp_host,
            "smtp_port": db_settings.smtp_port,
            "smtp_username": db_settings.smtp_username,
            "smtp_password": decrypt_password(db_settings.smtp_password),
            "smtp_from_email": db_settings.smtp_from_email,
            "smtp_from_name": db_settings.smtp_from_name,
            "smtp_use_tls": db_settings.smtp_use_tls,
        }
    
    # Fallback to .env
    return {
        "smtp_host": os.getenv("SMTP_HOST", "smtp.gmail.com"),
        "smtp_port": int(os.getenv("SMTP_PORT", "587")),
        "smtp_username": os.getenv("SMTP_USERNAME", ""),
        "smtp_password": os.getenv("SMTP_PASSWORD", ""),
        "smtp_from_email": os.getenv("SMTP_FROM_EMAIL", ""),
        "smtp_from_name": os.getenv("SMTP_FROM_NAME", "Subscription SaaS"),
        "smtp_use_tls": os.getenv("SMTP_USE_TLS", "True").lower() == "true",
    }

def is_email_configured() -> bool:
    """Check if email is properly configured"""
    config = get_email_config()
    return bool(
        config.get("smtp_username") and 
        config.get("smtp_password") and 
        config.get("smtp_from_email")
    )

# For backward compatibility
class EmailSettings:
    """Backward compatibility class"""
    def __init__(self):
        config = get_email_config()
        self.smtp_host = config.get("smtp_host", "")
        self.smtp_port = config.get("smtp_port", 587)
        self.smtp_username = config.get("smtp_username", "")
        self.smtp_password = config.get("smtp_password", "")
        self.smtp_from_email = config.get("smtp_from_email", "")
        self.smtp_from_name = config.get("smtp_from_name", "Subscription SaaS")
        self.smtp_use_tls = config.get("smtp_use_tls", True)
        self.email_templates_path = email_config.email_templates_path
        self.reminder_days_before = email_config.reminder_days_before
        self.scheduler_time = email_config.scheduler_time

# Global email settings instance
email_settings = EmailSettings()

