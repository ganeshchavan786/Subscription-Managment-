from fastapi import FastAPI, Request, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.templating import Jinja2Templates
import logging
from typing import Optional
from app.database import init_db, SessionLocal
from app.controllers import customer_controller, product_controller, subscription_controller, admin_controller, auth_controller, user_controller, advanced_reports_controller, log_controller, import_controller, permission_controller, audit_controller
from app.services.scheduler_service import start_scheduler, stop_scheduler
from app.config.email_config import is_email_configured
from app.services.auth_service import get_current_user_from_token
from app.models.user import User
from app.services.log_service import create_log
from app.utils.request_utils import get_client_ip

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Subscription SaaS", version="1.0.0")

# Initialize database
init_db()

# Include routers
app.include_router(customer_controller.router)
app.include_router(product_controller.router)
app.include_router(subscription_controller.router)
app.include_router(admin_controller.router)
app.include_router(auth_controller.router)
app.include_router(user_controller.router)
app.include_router(advanced_reports_controller.router)
app.include_router(log_controller.router)
app.include_router(import_controller.router)
app.include_router(permission_controller.router)
app.include_router(audit_controller.router)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

def get_current_user_optional(request: Request) -> Optional[User]:
    """Get current user from token (optional, returns None if not logged in)"""
    token = request.cookies.get("access_token")
    if not token:
        # Try to get from localStorage via JavaScript (will be handled client-side)
        # For server-side, we only check cookies
        return None
    
    db = SessionLocal()
    try:
        return get_current_user_from_token(token, db)
    except Exception:
        return None
    finally:
        db.close()

def get_user_or_redirect(request: Request) -> Optional[User]:
    """Get current user or return None (caller should redirect)"""
    return get_current_user_optional(request)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page - Public"""
    user = get_current_user_optional(request)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "user": user,
        "is_logged_in": user is not None,
        "user_role": user.role if user else None
    })

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    """Dashboard page - Requires login"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "is_logged_in": True,
        "user_role": user.role
    })

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Login page - Public"""
    # Redirect if already logged in
    user = get_current_user_optional(request)
    if user:
        return RedirectResponse(url="/dashboard", status_code=302)
    
    return templates.TemplateResponse("login.html", {
        "request": request,
        "user": None,
        "is_logged_in": False
    })

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """Register page - Public"""
    # Redirect if already logged in
    user = get_current_user_optional(request)
    if user:
        return RedirectResponse(url="/dashboard", status_code=302)
    
    return templates.TemplateResponse("register.html", {
        "request": request,
        "user": None,
        "is_logged_in": False
    })

@app.get("/customers", response_class=HTMLResponse)
async def customers_page(request: Request):
    """Customers page - Requires admin or staff role"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check role permission
    if user.role not in ["admin", "staff"]:
        db = SessionLocal()
        try:
            ip_address = get_client_ip(request)
            create_log(
                db=db,
                level="WARNING",
                category="Security",
                action="Unauthorized Page Access",
                message=f"User {user.email} (Role: {user.role}) attempted to access /customers page",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Failed",
                details={"page": "/customers", "user_role": user.role, "required_roles": ["admin", "staff"]}
            )
        finally:
            db.close()
        return RedirectResponse(url="/dashboard", status_code=302)
    
    # Log successful access
    db = SessionLocal()
    try:
        ip_address = get_client_ip(request)
        create_log(
            db=db,
            level="INFO",
            category="Security",
            action="Page Access",
            message=f"User {user.email} (Role: {user.role}) accessed /customers page",
            user_id=user.id,
            user_email=user.email,
            ip_address=ip_address,
            status="Success",
            details={"page": "/customers", "user_role": user.role}
        )
    finally:
        db.close()
    
    return templates.TemplateResponse("customers.html", {
        "request": request,
        "user": user,
        "is_logged_in": True,
        "user_role": user.role
    })

@app.get("/products", response_class=HTMLResponse)
async def products_page(request: Request):
    """Products page - Requires admin or staff role"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check role permission
    if user.role not in ["admin", "staff"]:
        db = SessionLocal()
        try:
            ip_address = get_client_ip(request)
            create_log(
                db=db,
                level="WARNING",
                category="Security",
                action="Unauthorized Page Access",
                message=f"User {user.email} (Role: {user.role}) attempted to access /products page",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Failed",
                details={"page": "/products", "user_role": user.role, "required_roles": ["admin", "staff"]}
            )
        finally:
            db.close()
        return RedirectResponse(url="/dashboard", status_code=302)
    
    return templates.TemplateResponse("products.html", {
        "request": request,
        "user": user,
        "is_logged_in": True,
        "user_role": user.role
    })

@app.get("/subscriptions", response_class=HTMLResponse)
async def subscriptions_page(request: Request):
    """Subscriptions page - Requires login"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    return templates.TemplateResponse("subscriptions.html", {
        "request": request,
        "user": user,
        "is_logged_in": True,
        "user_role": user.role
    })

@app.get("/reports", response_class=HTMLResponse)
async def reports_page(request: Request):
    """Reports page - Requires admin or staff role"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check role permission
    if user.role not in ["admin", "staff"]:
        db = SessionLocal()
        try:
            ip_address = get_client_ip(request)
            create_log(
                db=db,
                level="WARNING",
                category="Security",
                action="Unauthorized Page Access",
                message=f"User {user.email} (Role: {user.role}) attempted to access /reports page",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Failed",
                details={"page": "/reports", "user_role": user.role, "required_roles": ["admin", "staff"]}
            )
        finally:
            db.close()
        return RedirectResponse(url="/dashboard", status_code=302)
    
    return templates.TemplateResponse("reports.html", {
        "request": request,
        "user": user,
        "is_logged_in": True,
        "user_role": user.role
    })

@app.get("/advanced-reports", response_class=HTMLResponse)
async def advanced_reports_page(request: Request):
    """Advanced Reports page - Requires admin or staff role"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check role permission
    if user.role not in ["admin", "staff"]:
        db = SessionLocal()
        try:
            ip_address = get_client_ip(request)
            create_log(
                db=db,
                level="WARNING",
                category="Security",
                action="Unauthorized Page Access",
                message=f"User {user.email} (Role: {user.role}) attempted to access /advanced-reports page",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Failed",
                details={"page": "/advanced-reports", "user_role": user.role, "required_roles": ["admin", "staff"]}
            )
        finally:
            db.close()
        return RedirectResponse(url="/dashboard", status_code=302)
    
    return templates.TemplateResponse("advanced_reports.html", {
        "request": request,
        "user": user,
        "is_logged_in": True,
        "user_role": user.role
    })

@app.get("/expiry-report", response_class=HTMLResponse)
async def expiry_report_page(request: Request):
    """Subscription Expiry Report page - Requires admin or staff role"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check role permission
    if user.role not in ["admin", "staff"]:
        db = SessionLocal()
        try:
            ip_address = get_client_ip(request)
            create_log(
                db=db,
                level="WARNING",
                category="Security",
                action="Unauthorized Page Access",
                message=f"User {user.email} (Role: {user.role}) attempted to access /expiry-report page",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Failed",
                details={"page": "/expiry-report", "user_role": user.role, "required_roles": ["admin", "staff"]}
            )
        finally:
            db.close()
        return RedirectResponse(url="/dashboard", status_code=302)
    
    return templates.TemplateResponse("expiry_report.html", {
        "request": request,
        "user": user,
        "is_logged_in": True,
        "user_role": user.role
    })

@app.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request):
    """User profile page - Requires login"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    return templates.TemplateResponse("profile.html", {
        "request": request,
        "user": user,
        "is_logged_in": True,
        "user_role": user.role
    })

@app.get("/permissions", response_class=HTMLResponse)
async def permissions_page(request: Request):
    """Permissions management page - Requires admin role"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check role permission
    if user.role != "admin":
        db = SessionLocal()
        try:
            ip_address = get_client_ip(request)
            create_log(
                db=db,
                level="WARNING",
                category="Security",
                action="Unauthorized Page Access",
                message=f"User {user.email} (Role: {user.role}) attempted to access /permissions page",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Failed",
                details={"page": "/permissions", "user_role": user.role, "required_role": "admin"}
            )
        finally:
            db.close()
        return RedirectResponse(url="/dashboard", status_code=302)
    
    return templates.TemplateResponse("permissions.html", {
        "request": request,
        "user": user,
        "is_logged_in": True,
        "user_role": user.role
    })

@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    """Admin page - Requires admin role"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check role permission
    if user.role != "admin":
        db = SessionLocal()
        try:
            ip_address = get_client_ip(request)
            create_log(
                db=db,
                level="WARNING",
                category="Security",
                action="Unauthorized Page Access",
                message=f"User {user.email} (Role: {user.role}) attempted to access /admin page",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Failed",
                details={"page": "/admin", "user_role": user.role, "required_role": "admin"}
            )
        finally:
            db.close()
        return RedirectResponse(url="/dashboard", status_code=302)
    
    # Log successful access
    db = SessionLocal()
    try:
        ip_address = get_client_ip(request)
        create_log(
            db=db,
            level="INFO",
            category="Security",
            action="Page Access",
            message=f"User {user.email} (Role: {user.role}) accessed /admin page",
            user_id=user.id,
            user_email=user.email,
            ip_address=ip_address,
            status="Success",
            details={"page": "/admin", "user_role": user.role}
        )
    finally:
        db.close()
    
    # Render page
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "user": user,
        "is_logged_in": user is not None,
        "user_role": user.role if user else None
    })

@app.get("/users", response_class=HTMLResponse)
async def users_page(request: Request):
    """Users management page - Requires admin role"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check role permission
    if user.role != "admin":
        db = SessionLocal()
        try:
            ip_address = get_client_ip(request)
            create_log(
                db=db,
                level="WARNING",
                category="Security",
                action="Unauthorized Page Access",
                message=f"User {user.email} (Role: {user.role}) attempted to access /users page",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Failed",
                details={"page": "/users", "user_role": user.role, "required_role": "admin"}
            )
        finally:
            db.close()
        return RedirectResponse(url="/dashboard", status_code=302)
    
    # Log successful access
    db = SessionLocal()
    try:
        ip_address = get_client_ip(request)
        create_log(
            db=db,
            level="INFO",
            category="Security",
            action="Page Access",
            message=f"User {user.email} (Role: {user.role}) accessed /users page",
            user_id=user.id,
            user_email=user.email,
            ip_address=ip_address,
            status="Success",
            details={"page": "/users", "user_role": user.role}
        )
    finally:
        db.close()
    
    return templates.TemplateResponse("users.html", {
        "request": request,
        "user": user,
        "is_logged_in": True,
        "user_role": user.role
    })

@app.on_event("startup")
async def startup_event():
    """Initialize database and start scheduler on startup"""
    from app.services.log_service import create_log
    from app.database import SessionLocal
    
    init_db()
    
    # Log application start
    db = SessionLocal()
    try:
        create_log(
            db=db,
            level="INFO",
            category="System",
            action="Application Start",
            message="Application started successfully",
            ip_address="system",
            status="Success"
        )
    except Exception as e:
        logger.error(f"Error logging application start: {str(e)}")
    finally:
        db.close()
    
    # Start email scheduler if email is configured
    if is_email_configured():
        try:
            start_scheduler()
            logger.info("Email scheduler started successfully")
            # Log scheduler start
            db = SessionLocal()
            try:
                create_log(
                    db=db,
                    level="INFO",
                    category="System",
                    action="Scheduler Started",
                    message="Email scheduler started successfully",
                    ip_address="system",
                    status="Success"
                )
            except:
                pass
            finally:
                db.close()
        except Exception as e:
            logger.error(f"Failed to start email scheduler: {str(e)}")
            # Log scheduler failure
            db = SessionLocal()
            try:
                create_log(
                    db=db,
                    level="ERROR",
                    category="System",
                    action="Scheduler Failed",
                    message=f"Failed to start email scheduler: {str(e)}",
                    ip_address="system",
                    status="Failed",
                    details={"error": str(e)}
                )
            except:
                pass
            finally:
                db.close()
    else:
        logger.warning("Email not configured. Scheduler not started.")

@app.on_event("shutdown")
async def shutdown_event():
    """Stop scheduler on shutdown"""
    from app.services.log_service import create_log
    from app.database import SessionLocal
    
    try:
        stop_scheduler()
        logger.info("Application shutdown complete")
        
        # Log application shutdown
        db = SessionLocal()
        try:
            create_log(
                db=db,
                level="INFO",
                category="System",
                action="Application Shutdown",
                message="Application shutdown complete",
                ip_address="system",
                status="Success"
            )
        except:
            pass
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Error during shutdown: {str(e)}")
        # Log shutdown error
        db = SessionLocal()
        try:
            create_log(
                db=db,
                level="ERROR",
                category="System",
                action="Shutdown Error",
                message=f"Error during shutdown: {str(e)}",
                ip_address="system",
                status="Failed",
                details={"error": str(e)}
            )
        except:
            pass
        finally:
            db.close()

