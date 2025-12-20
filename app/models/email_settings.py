from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime
from app.database import Base

class EmailSettings(Base):
    __tablename__ = "email_settings"

    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String(50), default="custom")  # gmail, yahoo, outlook, custom
    smtp_host = Column(String(100), nullable=False)
    smtp_port = Column(Integer, nullable=False)
    smtp_username = Column(String(100), nullable=False)
    smtp_password = Column(String(500), nullable=False)  # Encrypted
    smtp_from_email = Column(String(100), nullable=False)
    smtp_from_name = Column(String(100), default="Subscription SaaS")
    smtp_use_tls = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<EmailSettings(id={self.id}, provider='{self.provider}', smtp_host='{self.smtp_host}')>"

