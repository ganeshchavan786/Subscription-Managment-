"""
Log Controller
API endpoints for viewing and managing logs
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
from app.database import get_db
from app.services.log_service import (
    get_logs,
    get_logs_count,
    get_log_statistics,
    cleanup_old_logs,
    get_recent_logs
)
from app.schemas.log import LogResponse

router = APIRouter(prefix="/api/logs", tags=["logs"])


@router.get("/", response_model=List[LogResponse])
def get_logs_endpoint(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    level: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    user_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None, description="Start date in ISO format"),
    end_date: Optional[str] = Query(None, description="End date in ISO format"),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get logs with filters"""
    try:
        start = datetime.fromisoformat(start_date) if start_date else None
        end = datetime.fromisoformat(end_date) if end_date else None
        
        logs = get_logs(
            db=db,
            skip=skip,
            limit=limit,
            level=level,
            category=category,
            user_id=user_id,
            start_date=start,
            end_date=end,
            search=search
        )
        return logs
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching logs: {str(e)}")


@router.get("/count")
def get_logs_count_endpoint(
    level: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    user_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get total count of logs matching filters"""
    try:
        start = datetime.fromisoformat(start_date) if start_date else None
        end = datetime.fromisoformat(end_date) if end_date else None
        
        count = get_logs_count(
            db=db,
            level=level,
            category=category,
            user_id=user_id,
            start_date=start,
            end_date=end,
            search=search
        )
        return {"count": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error counting logs: {str(e)}")


@router.get("/statistics")
def get_log_statistics_endpoint(
    days: int = Query(7, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get log statistics for dashboard"""
    try:
        stats = get_log_statistics(db, days)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting statistics: {str(e)}")


@router.get("/recent")
def get_recent_logs_endpoint(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """Get most recent logs"""
    try:
        logs = get_recent_logs(db, limit)
        return logs
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching recent logs: {str(e)}")


@router.delete("/cleanup")
def cleanup_old_logs_endpoint(
    days: int = Query(90, ge=1, le=365, description="Delete logs older than this many days"),
    db: Session = Depends(get_db)
):
    """Cleanup old logs (Admin only)"""
    try:
        deleted_count = cleanup_old_logs(db, days)
        return {
            "message": f"Deleted {deleted_count} log entries older than {days} days",
            "deleted_count": deleted_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error cleaning up logs: {str(e)}")

