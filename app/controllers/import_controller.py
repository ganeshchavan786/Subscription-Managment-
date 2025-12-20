"""
Import Controller
Handles file upload and import operations
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.import_service import (
    parse_csv_file,
    import_customers,
    import_products,
    import_subscriptions
)
from app.services.log_service import create_log
from app.utils.request_utils import get_client_ip
from app.controllers.auth_controller import oauth2_scheme
from app.services.auth_service import verify_token, get_user_by_email

router = APIRouter(prefix="/api/import", tags=["import"])


def get_current_user_from_request(request: Request, db: Session):
    """Get current user from request token"""
    try:
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if token:
            payload = verify_token(token)
            if payload:
                email = payload.get("sub")
                user = get_user_by_email(db, email)
                return user
    except:
        pass
    return None


@router.post("/customers")
async def import_customers_endpoint(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Import customers from CSV file"""
    ip_address = get_client_ip(request) if request else "unknown"
    user = get_current_user_from_request(request, db) if request else None
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Parse CSV
        rows = parse_csv_file(file_content)
        
        if not rows:
            raise HTTPException(status_code=400, detail="CSV file is empty or invalid")
        
        # Import customers
        result = import_customers(
            db=db,
            rows=rows,
            user_id=user.id if user else None,
            user_email=user.email if user else None
        )
        
        # Log import operation
        create_log(
            db=db,
            level="INFO" if result['error_count'] == 0 else "WARNING",
            category="User Activity",
            action="Customers Import",
            message=f"Imported {result['success_count']} customers, {result['error_count']} errors",
            user_id=user.id if user else None,
            user_email=user.email if user else None,
            ip_address=ip_address,
            status="Success" if result['error_count'] == 0 else "Partial",
            details={
                'filename': file.filename,
                'total_rows': len(rows),
                'success_count': result['success_count'],
                'error_count': result['error_count'],
                'errors': result['errors'][:10]  # Limit to first 10 errors for log
            }
        )
        
        return {
            "message": f"Import completed: {result['success_count']} successful, {result['error_count']} errors",
            "success_count": result['success_count'],
            "error_count": result['error_count'],
            "total_rows": len(rows),
            "errors": result['errors']
        }
    except ValueError as e:
        create_log(
            db=db,
            level="ERROR",
            category="User Activity",
            action="Customers Import Failed",
            message=f"Import failed: {str(e)}",
            user_id=user.id if user else None,
            user_email=user.email if user else None,
            ip_address=ip_address,
            status="Failed",
            details={'filename': file.filename, 'error': str(e)}
        )
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        create_log(
            db=db,
            level="ERROR",
            category="User Activity",
            action="Customers Import Error",
            message=f"Import error: {str(e)}",
            user_id=user.id if user else None,
            user_email=user.email if user else None,
            ip_address=ip_address,
            status="Failed",
            details={'filename': file.filename, 'error': str(e)}
        )
        raise HTTPException(status_code=500, detail=f"Error importing customers: {str(e)}")


@router.post("/products")
async def import_products_endpoint(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Import products from CSV file"""
    ip_address = get_client_ip(request) if request else "unknown"
    user = get_current_user_from_request(request, db) if request else None
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Parse CSV
        rows = parse_csv_file(file_content)
        
        if not rows:
            raise HTTPException(status_code=400, detail="CSV file is empty or invalid")
        
        # Import products
        result = import_products(
            db=db,
            rows=rows,
            user_id=user.id if user else None,
            user_email=user.email if user else None
        )
        
        # Log import operation
        create_log(
            db=db,
            level="INFO" if result['error_count'] == 0 else "WARNING",
            category="User Activity",
            action="Products Import",
            message=f"Imported {result['success_count']} products, {result['error_count']} errors",
            user_id=user.id if user else None,
            user_email=user.email if user else None,
            ip_address=ip_address,
            status="Success" if result['error_count'] == 0 else "Partial",
            details={
                'filename': file.filename,
                'total_rows': len(rows),
                'success_count': result['success_count'],
                'error_count': result['error_count'],
                'errors': result['errors'][:10]
            }
        )
        
        return {
            "message": f"Import completed: {result['success_count']} successful, {result['error_count']} errors",
            "success_count": result['success_count'],
            "error_count": result['error_count'],
            "total_rows": len(rows),
            "errors": result['errors']
        }
    except ValueError as e:
        create_log(
            db=db,
            level="ERROR",
            category="User Activity",
            action="Products Import Failed",
            message=f"Import failed: {str(e)}",
            user_id=user.id if user else None,
            user_email=user.email if user else None,
            ip_address=ip_address,
            status="Failed",
            details={'filename': file.filename, 'error': str(e)}
        )
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        create_log(
            db=db,
            level="ERROR",
            category="User Activity",
            action="Products Import Error",
            message=f"Import error: {str(e)}",
            user_id=user.id if user else None,
            user_email=user.email if user else None,
            ip_address=ip_address,
            status="Failed",
            details={'filename': file.filename, 'error': str(e)}
        )
        raise HTTPException(status_code=500, detail=f"Error importing products: {str(e)}")


@router.post("/subscriptions")
async def import_subscriptions_endpoint(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Import subscriptions from CSV file"""
    ip_address = get_client_ip(request) if request else "unknown"
    user = get_current_user_from_request(request, db) if request else None
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Parse CSV
        rows = parse_csv_file(file_content)
        
        if not rows:
            raise HTTPException(status_code=400, detail="CSV file is empty or invalid")
        
        # Import subscriptions
        result = import_subscriptions(
            db=db,
            rows=rows,
            user_id=user.id if user else None,
            user_email=user.email if user else None
        )
        
        # Log import operation
        create_log(
            db=db,
            level="INFO" if result['error_count'] == 0 else "WARNING",
            category="User Activity",
            action="Subscriptions Import",
            message=f"Imported {result['success_count']} subscriptions, {result['error_count']} errors",
            user_id=user.id if user else None,
            user_email=user.email if user else None,
            ip_address=ip_address,
            status="Success" if result['error_count'] == 0 else "Partial",
            details={
                'filename': file.filename,
                'total_rows': len(rows),
                'success_count': result['success_count'],
                'error_count': result['error_count'],
                'errors': result['errors'][:10]
            }
        )
        
        return {
            "message": f"Import completed: {result['success_count']} successful, {result['error_count']} errors",
            "success_count": result['success_count'],
            "error_count": result['error_count'],
            "total_rows": len(rows),
            "errors": result['errors']
        }
    except ValueError as e:
        create_log(
            db=db,
            level="ERROR",
            category="User Activity",
            action="Subscriptions Import Failed",
            message=f"Import failed: {str(e)}",
            user_id=user.id if user else None,
            user_email=user.email if user else None,
            ip_address=ip_address,
            status="Failed",
            details={'filename': file.filename, 'error': str(e)}
        )
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        create_log(
            db=db,
            level="ERROR",
            category="User Activity",
            action="Subscriptions Import Error",
            message=f"Import error: {str(e)}",
            user_id=user.id if user else None,
            user_email=user.email if user else None,
            ip_address=ip_address,
            status="Failed",
            details={'filename': file.filename, 'error': str(e)}
        )
        raise HTTPException(status_code=500, detail=f"Error importing subscriptions: {str(e)}")

