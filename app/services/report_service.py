"""
Report service - Business logic for report management
"""
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from app.models.report import Report, ReportAssignment

def get_report(db: Session, report_id: int) -> Optional[Report]:
    """Get report by ID"""
    return db.query(Report).filter(Report.id == report_id).first()

def get_report_by_name(db: Session, name: str) -> Optional[Report]:
    """Get report by name"""
    return db.query(Report).filter(Report.name == name).first()

def get_all_reports(db: Session, active_only: bool = False) -> List[Report]:
    """Get all reports"""
    query = db.query(Report)
    if active_only:
        query = query.filter(Report.is_active == True)
    return query.order_by(Report.sort_order, Report.display_name).all()

def create_report(db: Session, report_data: dict) -> Report:
    """Create new report"""
    report = Report(**report_data)
    db.add(report)
    db.commit()
    db.refresh(report)
    return report

def update_report(db: Session, report_id: int, report_data: dict) -> Optional[Report]:
    """Update report"""
    report = get_report(db, report_id)
    if not report:
        return None
    
    for key, value in report_data.items():
        if value is not None:
            setattr(report, key, value)
    
    db.commit()
    db.refresh(report)
    return report

def delete_report(db: Session, report_id: int) -> bool:
    """Delete report"""
    report = get_report(db, report_id)
    if not report:
        return False
    
    db.delete(report)
    db.commit()
    return True

def get_report_assignments(db: Session, report_id: int) -> List[ReportAssignment]:
    """Get all assignments for a report"""
    return db.query(ReportAssignment).filter(ReportAssignment.report_id == report_id).all()

def get_role_reports(db: Session, role: str) -> List[Report]:
    """Get all reports assigned to a role"""
    assignments = db.query(ReportAssignment).filter(
        ReportAssignment.role == role,
        ReportAssignment.is_assigned == True
    ).all()
    
    report_ids = [a.report_id for a in assignments]
    if not report_ids:
        return []
    
    return db.query(Report).filter(
        Report.id.in_(report_ids),
        Report.is_active == True
    ).order_by(Report.sort_order, Report.display_name).all()

def assign_report_to_role(db: Session, report_id: int, role: str, is_assigned: bool = True) -> ReportAssignment:
    """Assign or unassign report to role"""
    assignment = db.query(ReportAssignment).filter(
        ReportAssignment.report_id == report_id,
        ReportAssignment.role == role
    ).first()
    
    if assignment:
        assignment.is_assigned = is_assigned
    else:
        assignment = ReportAssignment(
            report_id=report_id,
            role=role,
            is_assigned=is_assigned
        )
        db.add(assignment)
    
    db.commit()
    db.refresh(assignment)
    return assignment

def bulk_assign_reports(db: Session, assignments: List[dict]) -> List[ReportAssignment]:
    """Bulk assign reports to roles - Updates all roles for each report"""
    results = []
    all_roles = ["admin", "staff", "customer"]
    
    for assignment_data in assignments:
        report_id = assignment_data["report_id"]
        assigned_roles = assignment_data.get("roles", [])
        
        # Update all roles for this report
        for role in all_roles:
            is_assigned = role in assigned_roles
            # Get or create assignment
            assignment = db.query(ReportAssignment).filter(
                ReportAssignment.report_id == report_id,
                ReportAssignment.role == role
            ).first()
            
            if assignment:
                assignment.is_assigned = is_assigned
            else:
                assignment = ReportAssignment(
                    report_id=report_id,
                    role=role,
                    is_assigned=is_assigned
                )
                db.add(assignment)
            results.append(assignment)
    
    db.commit()
    # Refresh all assignments
    for assignment in results:
        db.refresh(assignment)
    return results

def get_all_assignments(db: Session) -> Dict[str, List[ReportAssignment]]:
    """Get all assignments grouped by report"""
    assignments = db.query(ReportAssignment).all()
    result = {}
    for assignment in assignments:
        if assignment.report_id not in result:
            result[assignment.report_id] = []
        result[assignment.report_id].append(assignment)
    return result

def initialize_default_reports(db: Session):
    """Initialize default reports in the system"""
    # Remove reports that are now tabs within Advanced Reports (not separate menu items)
    reports_to_remove = ["financial_reports", "retention_reports", "billing_reports", "growth_reports"]
    for report_name in reports_to_remove:
        existing = get_report_by_name(db, report_name)
        if existing:
            # Delete the report (cascade will delete assignments)
            delete_report(db, existing.id)
    
    default_reports = [
        {
            "name": "reports",
            "display_name": "General Reports",
            "description": "General subscription and customer reports",
            "category": "general",
            "url": "/reports",
            "icon": "📊",
            "sort_order": 1
        },
        {
            "name": "advanced_reports",
            "display_name": "Advanced Reports",
            "description": "Advanced financial, retention, billing, and growth reports (with tabs)",
            "category": "advanced",
            "url": "/advanced-reports",
            "icon": "📈",
            "sort_order": 2
        },
        {
            "name": "expiry_report",
            "display_name": "Expiry Report",
            "description": "Subscription expiry and renewal reports",
            "category": "billing",
            "url": "/expiry-report",
            "icon": "⏰",
            "sort_order": 3
        }
        # Note: Financial, Retention, Billing, and Growth Reports are tabs within Advanced Reports page
        # They are not separate menu items - they are accessed via /advanced-reports page tabs
    ]
    
    for report_data in default_reports:
        existing = get_report_by_name(db, report_data["name"])
        if not existing:
            report = create_report(db, report_data)
            
            # Default assignments
            # Admin: All reports
            assign_report_to_role(db, report.id, "admin", True)
            # Staff: General and advanced reports only
            if report_data["name"] in ["reports", "advanced_reports", "expiry_report"]:
                assign_report_to_role(db, report.id, "staff", True)
            else:
                assign_report_to_role(db, report.id, "staff", False)
            # Customer: No reports by default
            assign_report_to_role(db, report.id, "customer", False)
        else:
            # Update existing report description if needed
            if existing.description != report_data.get("description"):
                existing.description = report_data.get("description")
                db.add(existing)
                db.commit()

