"""
Import Controller
Handles file upload and import operations
"""
import os
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.import_service import (
    parse_csv_file,
    import_customers,
    import_products,
    import_subscriptions
)
from app.services.job_queue_service import enqueue_csv_import_task
from app.services.log_service import create_log
from app.utils.request_utils import get_client_ip
from app.controllers.auth_controller import oauth2_scheme
from app.services.auth_service import verify_token, get_user_by_email
import logging

logger = logging.getLogger(__name__)

# Create uploads directory if it doesn't exist
UPLOADS_DIR = Path("uploads")
UPLOADS_DIR.mkdir(exist_ok=True)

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
    """Import customers from CSV file - Queued in background"""
    ip_address = get_client_ip(request) if request else "unknown"
    user = get_current_user_from_request(request, db) if request else None
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Quick validation - check if file is empty
        if len(file_content) == 0:
            raise HTTPException(status_code=400, detail="CSV file is empty")
        
        # Save file temporarily for background processing
        file_id = str(uuid.uuid4())
        file_path = UPLOADS_DIR / f"import_{file_id}_{file.filename}"
        
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        # Queue import job in background
        try:
            job_id = enqueue_csv_import_task(
                file_path=str(file_path),
                import_type='customers',
                user_id=user.id
            )
            
            # Log import queued
            create_log(
                db=db,
                level="INFO",
                category="User Activity",
                action="Customers Import Queued",
                message=f"CSV import queued: {file.filename}",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Queued",
                details={
                    'filename': file.filename,
                    'job_id': job_id,
                    'file_path': str(file_path)
                }
            )
            
            return {
                "message": "Import queued successfully. Processing in background...",
                "job_id": job_id,
                "status": "queued",
                "filename": file.filename
            }
        except Exception as e:
            # Clean up file if queueing fails
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
            raise HTTPException(status_code=500, detail=f"Failed to queue import: {str(e)}")
            
    except HTTPException:
        raise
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
    """Import products from CSV file - Queued in background"""
    ip_address = get_client_ip(request) if request else "unknown"
    user = get_current_user_from_request(request, db) if request else None
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Quick validation
        if len(file_content) == 0:
            raise HTTPException(status_code=400, detail="CSV file is empty")
        
        # Save file temporarily
        file_id = str(uuid.uuid4())
        file_path = UPLOADS_DIR / f"import_{file_id}_{file.filename}"
        
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        # Queue import job
        try:
            job_id = enqueue_csv_import_task(
                file_path=str(file_path),
                import_type='products',
                user_id=user.id
            )
            
            create_log(
                db=db,
                level="INFO",
                category="User Activity",
                action="Products Import Queued",
                message=f"CSV import queued: {file.filename}",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Queued",
                details={
                    'filename': file.filename,
                    'job_id': job_id,
                    'file_path': str(file_path)
                }
            )
            
            return {
                "message": "Import queued successfully. Processing in background...",
                "job_id": job_id,
                "status": "queued",
                "filename": file.filename
            }
        except Exception as e:
            # Clean up file if queueing fails
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
            raise HTTPException(status_code=500, detail=f"Failed to queue import: {str(e)}")
            
    except HTTPException:
        raise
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
    """Import subscriptions from CSV file - Queued in background"""
    ip_address = get_client_ip(request) if request else "unknown"
    user = get_current_user_from_request(request, db) if request else None
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Quick validation
        if len(file_content) == 0:
            raise HTTPException(status_code=400, detail="CSV file is empty")
        
        # Save file temporarily
        file_id = str(uuid.uuid4())
        file_path = UPLOADS_DIR / f"import_{file_id}_{file.filename}"
        
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        # Queue import job
        try:
            job_id = enqueue_csv_import_task(
                file_path=str(file_path),
                import_type='subscriptions',
                user_id=user.id
            )
            
            create_log(
                db=db,
                level="INFO",
                category="User Activity",
                action="Subscriptions Import Queued",
                message=f"CSV import queued: {file.filename}",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Queued",
                details={
                    'filename': file.filename,
                    'job_id': job_id,
                    'file_path': str(file_path)
                }
            )
            
            return {
                "message": "Import queued successfully. Processing in background...",
                "job_id": job_id,
                "status": "queued",
                "filename": file.filename
            }
        except Exception as e:
            # Clean up file if queueing fails
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
            raise HTTPException(status_code=500, detail=f"Failed to queue import: {str(e)}")
            
    except HTTPException:
        raise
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

