"""
Report model - Stores available reports and their assignments to roles
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime

class Report(Base):
    """Report model - Available reports in the system"""
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)  # e.g., "financial_reports"
    display_name = Column(String(200), nullable=False)  # e.g., "Financial Reports"
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=True)  # e.g., "financial", "retention", "billing"
    url = Column(String(200), nullable=False)  # e.g., "/advanced-reports" or "/reports"
    icon = Column(String(50), nullable=True)  # e.g., "💰", "📊"
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)  # For ordering in menu
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship to report assignments
    assignments = relationship("ReportAssignment", back_populates="report", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Report(id={self.id}, name='{self.name}', display_name='{self.display_name}')>"

class ReportAssignment(Base):
    """Report Assignment - Which roles can access which reports"""
    __tablename__ = "report_assignments"
    
    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("reports.id"), nullable=False, index=True)
    role = Column(String(20), nullable=False, index=True)  # admin, staff, customer
    is_assigned = Column(Boolean, default=True)  # Admin can enable/disable
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    report = relationship("Report", back_populates="assignments")
    
    def __repr__(self):
        return f"<ReportAssignment(report_id={self.report_id}, role='{self.role}', assigned={self.is_assigned})>"

