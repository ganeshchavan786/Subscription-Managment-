"""
Advanced Reports Controller
API endpoints for all advanced reports
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.utils.permissions import get_current_user
from app.services.reports_service import (
    calculate_mrr,
    calculate_arr,
    calculate_nrr,
    calculate_churn_rate,
    calculate_retention_rate,
    calculate_clv,
    get_renewal_report,
    calculate_tax_compliance,
    get_product_performance,
    get_dunning_report,
    get_expiry_report,
    get_financial_years_list,
    get_monthwise_expiry_report
)
from app.services.job_queue_service import enqueue_report_task

router = APIRouter(prefix="/api/reports/advanced", tags=["advanced-reports"])


# ==================== Financial Reports ====================

@router.get("/financial/mrr")
def get_mrr_report(
    date: Optional[str] = Query(None, description="Date in ISO format (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """Get Monthly Recurring Revenue (MRR) Report"""
    try:
        report_date = datetime.fromisoformat(date) if date else None
        result = calculate_mrr(db, report_date)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating MRR: {str(e)}")


@router.get("/financial/arr")
def get_arr_report(
    date: Optional[str] = Query(None, description="Date in ISO format (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """Get Annual Recurring Revenue (ARR) Report"""
    try:
        report_date = datetime.fromisoformat(date) if date else None
        result = calculate_arr(db, report_date)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating ARR: {str(e)}")


@router.get("/financial/nrr")
def get_nrr_report(
    start_date: str = Query(..., description="Start date in ISO format (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date in ISO format (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """Get Net Revenue Retention (NRR) Report"""
    try:
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        result = calculate_nrr(db, start, end)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating NRR: {str(e)}")


# ==================== Customer Retention Reports ====================

@router.get("/retention/churn-rate")
def get_churn_rate_report(
    start_date: str = Query(..., description="Start date in ISO format (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date in ISO format (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """Get Churn Rate Report"""
    try:
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        result = calculate_churn_rate(db, start, end)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating churn rate: {str(e)}")


@router.get("/retention/retention-rate")
def get_retention_rate_report(
    start_date: str = Query(..., description="Start date in ISO format (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date in ISO format (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """Get Retention Rate Report"""
    try:
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        result = calculate_retention_rate(db, start, end)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating retention rate: {str(e)}")


@router.get("/retention/clv")
def get_clv_report(db: Session = Depends(get_db)):
    """Get Customer Lifetime Value (CLV) Report"""
    try:
        result = calculate_clv(db)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating CLV: {str(e)}")


# ==================== Billing & Payment Reports ====================

@router.get("/billing/renewals")
def get_renewal_report_endpoint(
    days: int = Query(30, description="Number of days to look ahead"),
    db: Session = Depends(get_db)
):
    """Get Renewal Report - Subscriptions renewing in next N days"""
    try:
        result = get_renewal_report(db, days)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting renewal report: {str(e)}")


@router.get("/billing/dunning")
def get_dunning_report_endpoint(db: Session = Depends(get_db)):
    """Get Dunning Report (Failed Payments / Overdue Subscriptions)"""
    try:
        result = get_dunning_report(db)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting dunning report: {str(e)}")


@router.get("/billing/tax-compliance")
def get_tax_compliance_report(
    gst_rate: float = Query(18.0, description="GST rate percentage"),
    start_date: Optional[str] = Query(None, description="Start date in ISO format (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date in ISO format (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """Get Tax Compliance Report (GST)"""
    try:
        start = datetime.fromisoformat(start_date) if start_date else None
        end = datetime.fromisoformat(end_date) if end_date else None
        result = calculate_tax_compliance(db, gst_rate, start, end)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating tax compliance: {str(e)}")


@router.get("/billing/expiry")
def get_expiry_report_endpoint(
    financial_year: Optional[str] = Query(None, description="Financial year (e.g., 2024-25)"),
    start_date: Optional[str] = Query(None, description="Start date in ISO format (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date in ISO format (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """Get Expiry Report - Expired subscriptions with financial year filter"""
    try:
        start = datetime.fromisoformat(start_date) if start_date else None
        end = datetime.fromisoformat(end_date) if end_date else None
        result = get_expiry_report(db, financial_year, start, end)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting expiry report: {str(e)}")


@router.get("/billing/financial-years")
def get_financial_years(db: Session = Depends(get_db)):
    """Get list of available financial years"""
    try:
        financial_years = get_financial_years_list(db)
        return {"financial_years": financial_years}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting financial years: {str(e)}")


@router.get("/billing/monthwise-expiry")
def get_monthwise_expiry_report_endpoint(
    financial_year: Optional[str] = Query(None, description="Financial year (e.g., 2024-25)"),
    start_date: Optional[str] = Query(None, description="Start date in ISO format (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date in ISO format (YYYY-MM-DD)"),
    queue: bool = Query(False, description="Queue report generation in background"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """Get Month-wise Expiry Report - Customer count per month - Can be queued for background generation"""
    try:
        # If queue is True, queue the report generation
        if queue:
            user_id = current_user.id if current_user else None
            job_id = enqueue_report_task(
                report_type='expiry',
                params={
                    'financial_year': financial_year,
                    'start_date': start_date,
                    'end_date': end_date
                },
                user_id=user_id
            )
            return {
                "job_id": job_id,
                "status": "queued",
                "message": "Report generation queued. Use /api/reports/advanced/status/{job_id} to check status."
            }
        
        # Otherwise, generate synchronously (existing behavior)
        start = datetime.fromisoformat(start_date) if start_date else None
        end = datetime.fromisoformat(end_date) if end_date else None
        result = get_monthwise_expiry_report(db, financial_year, start, end)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting monthwise expiry report: {str(e)}")


# ==================== Growth & Acquisition Reports ====================

@router.get("/growth/product-performance")
def get_product_performance_report(db: Session = Depends(get_db)):
    """Get Product/Plan Performance Report"""
    try:
        result = get_product_performance(db)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting product performance: {str(e)}")


# ==================== Summary/All Reports ====================

@router.get("/summary")
def get_all_reports_summary(
    start_date: Optional[str] = Query(None, description="Start date in ISO format (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date in ISO format (YYYY-MM-DD)"),
    queue: bool = Query(False, description="Queue report generation in background"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """Get summary of all key metrics - Can be queued for background generation"""
    try:
        # If queue is True, queue the report generation
        if queue:
            user_id = current_user.id if current_user else None
            job_id = enqueue_report_task(
                report_type='summary',
                params={
                    'start_date': start_date,
                    'end_date': end_date
                },
                user_id=user_id
            )
            return {
                "job_id": job_id,
                "status": "queued",
                "message": "Report generation queued. Use /api/reports/advanced/status/{job_id} to check status."
            }
        
        # Otherwise, generate synchronously (existing behavior)
        # Default to last 30 days if not provided
        if not end_date:
            end_date_obj = datetime.utcnow()
        else:
            end_date_obj = datetime.fromisoformat(end_date)
        
        if not start_date:
            start_date_obj = end_date_obj - timedelta(days=30)
        else:
            start_date_obj = datetime.fromisoformat(start_date)
        
        summary = {
            'financial': {
                'mrr': calculate_mrr(db),
                'arr': calculate_arr(db),
                'nrr': calculate_nrr(db, start_date_obj, end_date_obj)
            },
            'retention': {
                'churn_rate': calculate_churn_rate(db, start_date_obj, end_date_obj),
                'retention_rate': calculate_retention_rate(db, start_date_obj, end_date_obj),
                'clv': calculate_clv(db)
            },
            'billing': {
                'renewals_30_days': get_renewal_report(db, 30),
                'renewals_60_days': get_renewal_report(db, 60),
                'dunning': get_dunning_report(db),
                'tax_compliance': calculate_tax_compliance(db)
            },
            'growth': {
                'product_performance': get_product_performance(db)
            }
        }
        
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting summary: {str(e)}")

@router.get("/status/{job_id}")
def get_report_status(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """Get report generation status and result"""
    try:
        from app.services.job_queue_service import get_job_status
        import json
        from redis import Redis
        
        # Get job status
        job = get_job_status(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        response = {
            "job_id": job_id,
            "status": job.get("status", "unknown"),
            "created_at": job.get("created_at"),
            "result": job.get("result"),
            "error": job.get("error")
        }
        
        # If job is finished, try to get the actual report result from Redis
        if job.get("status") == "finished":
            user_id = current_user.id if current_user else "anonymous"
            redis_conn = Redis(host='localhost', port=6379, db=0, decode_responses=False)
            
            # Try to find the result key (could be summary or expiry)
            for report_type in ['summary', 'expiry']:
                result_key = f"report_result:{report_type}:{user_id}"
                result_data = redis_conn.get(result_key)
                if result_data:
                    try:
                        report_result = json.loads(result_data)
                        response["report_data"] = report_result
                        break
                    except:
                        pass
        
        return response
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting report status: {str(e)}")

