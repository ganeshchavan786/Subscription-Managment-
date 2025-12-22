"""
Report management controller
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User
from app.schemas.report import (
    ReportCreate, ReportUpdate, ReportResponse,
    ReportAssignmentResponse, ReportWithAssignments,
    BulkReportAssignmentUpdate
)
from app.utils.permissions import require_admin
from app.services.report_service import (
    get_all_reports, get_report, create_report, update_report, delete_report,
    get_role_reports, assign_report_to_role, bulk_assign_reports,
    get_all_assignments, initialize_default_reports
)
from app.services.log_service import create_log
from app.utils.request_utils import get_client_ip
from fastapi import Request

router = APIRouter(prefix="/api/reports-management", tags=["reports-management"])

@router.get("/", response_model=List[ReportWithAssignments])
def get_all_reports_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all reports with their assignments (Admin only)"""
    reports = get_all_reports(db)
    assignments = get_all_assignments(db)
    
    result = []
    for report in reports:
        report_dict = ReportResponse.model_validate(report).model_dump()
        report_assignments = assignments.get(report.id, [])
        report_dict["assignments"] = [
            ReportAssignmentResponse.model_validate(a).model_dump()
            for a in report_assignments
        ]
        result.append(ReportWithAssignments(**report_dict))
    
    return result

@router.get("/role/{role}", response_model=List[ReportResponse])
def get_role_reports_endpoint(
    role: str,
    db: Session = Depends(get_db)
):
    """Get all reports assigned to a specific role"""
    if role not in ["admin", "staff", "customer"]:
        raise HTTPException(status_code=400, detail="Invalid role")
    
    reports = get_role_reports(db, role)
    return [ReportResponse.model_validate(r) for r in reports]

@router.post("/", response_model=ReportResponse)
def create_report_endpoint(
    report_data: ReportCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create new report (Admin only)"""
    from app.services.report_service import get_report_by_name
    
    # Check if report with same name exists
    existing = get_report_by_name(db, report_data.name)
    if existing:
        raise HTTPException(status_code=400, detail="Report with this name already exists")
    
    report = create_report(db, report_data.model_dump())
    
    # Log
    ip_address = get_client_ip(request)
    create_log(
        db=db,
        level="INFO",
        category="Reports",
        action="Report Created",
        message=f"Admin {current_user.email} created report: {report.display_name}",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"report_name": report.name, "report_id": report.id}
    )
    
    return ReportResponse.model_validate(report)

@router.put("/{report_id}", response_model=ReportResponse)
def update_report_endpoint(
    report_id: int,
    report_data: ReportUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update report (Admin only)"""
    report = update_report(db, report_id, report_data.model_dump(exclude_unset=True))
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Log
    ip_address = get_client_ip(request)
    create_log(
        db=db,
        level="INFO",
        category="Reports",
        action="Report Updated",
        message=f"Admin {current_user.email} updated report: {report.display_name}",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"report_id": report_id}
    )
    
    return ReportResponse.model_validate(report)

@router.delete("/{report_id}")
def delete_report_endpoint(
    report_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete report (Admin only)"""
    report = get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    report_name = report.display_name
    success = delete_report(db, report_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete report")
    
    # Log
    ip_address = get_client_ip(request)
    create_log(
        db=db,
        level="INFO",
        category="Reports",
        action="Report Deleted",
        message=f"Admin {current_user.email} deleted report: {report_name}",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"report_id": report_id}
    )
    
    return {"message": "Report deleted successfully"}

@router.post("/assign", response_model=List[ReportAssignmentResponse])
def bulk_assign_reports_endpoint(
    assignments: BulkReportAssignmentUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Bulk assign reports to roles (Admin only)"""
    assignment_data = [a.model_dump() for a in assignments.assignments]
    results = bulk_assign_reports(db, assignment_data)
    
    # Log
    ip_address = get_client_ip(request)
    create_log(
        db=db,
        level="INFO",
        category="Reports",
        action="Reports Assigned",
        message=f"Admin {current_user.email} updated report assignments",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success",
        details={"assignments_count": len(assignment_data)}
    )
    
    return [ReportAssignmentResponse.model_validate(r) for r in results]

@router.post("/initialize")
def initialize_reports_endpoint(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Initialize default reports (Admin only)"""
    initialize_default_reports(db)
    
    # Log
    ip_address = get_client_ip(request)
    create_log(
        db=db,
        level="INFO",
        category="Reports",
        action="Reports Initialized",
        message=f"Admin {current_user.email} initialized default reports",
        user_id=current_user.id,
        user_email=current_user.email,
        ip_address=ip_address,
        status="Success"
    )
    
    return {"message": "Default reports initialized successfully"}

