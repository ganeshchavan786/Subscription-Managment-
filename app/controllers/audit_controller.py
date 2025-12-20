"""
Audit Trail Controller
API endpoints for audit trail management
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models.user import User
from app.schemas.audit_trail import AuditTrailResponse, AuditTrailFilter
from app.services.audit_service import get_audit_trails, get_resource_history, get_user_activity
from app.utils.permissions import require_admin

router = APIRouter(prefix="/api/audit", tags=["audit"])


@router.get("/", response_model=List[AuditTrailResponse])
def get_audit_trail_list(
    start_date: Optional[str] = Query(None, description="Start date filter (ISO format)"),
    end_date: Optional[str] = Query(None, description="End date filter (ISO format)"),
    user_id: Optional[int] = Query(None, description="Filter by user ID"),
    user_email: Optional[str] = Query(None, description="Filter by user email"),
    action: Optional[str] = Query(None, description="Filter by action (CREATE, UPDATE, DELETE, etc.)"),
    resource_type: Optional[str] = Query(None, description="Filter by resource type (Customer, Product, etc.)"),
    resource_id: Optional[int] = Query(None, description="Filter by resource ID"),
    status: Optional[str] = Query(None, description="Filter by status (SUCCESS, FAILED, PARTIAL)"),
    search: Optional[str] = Query(None, description="Search in message, email, resource type"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    offset: int = Query(0, ge=0, description="Number of records to skip"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Get audit trail entries with filtering and pagination
    Requires admin role
    """
    # Parse date strings to datetime if provided
    start_dt = None
    end_dt = None
    if start_date:
        try:
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        except:
            try:
                start_dt = datetime.strptime(start_date, '%Y-%m-%dT%H:%M:%S')
            except:
                pass
    
    if end_date:
        try:
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        except:
            try:
                end_dt = datetime.strptime(end_date, '%Y-%m-%dT%H:%M:%S')
            except:
                pass
    
    filters = AuditTrailFilter(
        start_date=start_dt,
        end_date=end_dt,
        user_id=user_id,
        user_email=user_email,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        status=status,
        search=search,
        limit=limit,
        offset=offset
    )
    
    audit_trails, total_count = get_audit_trails(db, filters)
    
    return audit_trails


@router.get("/count", response_model=dict)
def get_audit_trail_count(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    user_id: Optional[int] = Query(None),
    action: Optional[str] = Query(None),
    resource_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Get total count of audit trail entries matching filters
    Requires admin role
    """
    filters = AuditTrailFilter(
        start_date=start_date,
        end_date=end_date,
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        status=status,
        limit=1,
        offset=0
    )
    
    _, total_count = get_audit_trails(db, filters)
    
    return {"total": total_count}


@router.get("/resource/{resource_type}/{resource_id}", response_model=List[AuditTrailResponse])
def get_resource_audit_history(
    resource_type: str,
    resource_id: int,
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Get audit history for a specific resource
    Requires admin role
    """
    history = get_resource_history(db, resource_type, resource_id, limit)
    return history


@router.get("/user/{user_id}", response_model=List[AuditTrailResponse])
def get_user_audit_history(
    user_id: int,
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Get all audit activities for a specific user
    Requires admin role
    """
    activities = get_user_activity(db, user_id, limit)
    return activities

