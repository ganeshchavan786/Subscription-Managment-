from fastapi import FastAPI, Request, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.templating import Jinja2Templates
import logging
from typing import Optional
from app.database import init_db, SessionLocal
from app.controllers import customer_controller, product_controller, subscription_controller, admin_controller, auth_controller, user_controller, advanced_reports_controller, log_controller, import_controller, permission_controller, audit_controller, report_controller
from app.services.scheduler_service import start_scheduler, stop_scheduler
from app.config.email_config import is_email_configured
from app.services.auth_service import get_current_user_from_token
from app.models.user import User
from app.services.log_service import create_log
from app.utils.request_utils import get_client_ip
from app.middleware.rate_limit import limiter, create_rate_limit_response
from slowapi.errors import RateLimitExceeded

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Subscription SaaS", version="1.0.0")

# Add rate limiter to app
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, create_rate_limit_response)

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
app.include_router(report_controller.router)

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

def get_user_permissions(user: User) -> dict:
    """Get user permissions as a dictionary for template use"""
    if not user:
        return {}
    
    db = SessionLocal()
    try:
        from app.services.permission_service import get_role_permissions
        permissions = get_role_permissions(db, user.role)
        # Convert to dict: {"resource.action": allowed}
        perm_dict = {}
        for perm in permissions:
            key = f"{perm.resource}.{perm.action}"
            perm_dict[key] = perm.allowed
        return perm_dict
    except Exception:
        return {}
    finally:
        db.close()

def get_user_reports(user: User) -> list:
    """Get all reports assigned to user's role"""
    if not user:
        return []
    
    db = SessionLocal()
    try:
        from app.services.report_service import get_role_reports
        reports = get_role_reports(db, user.role)
        return [
            {
                "id": r.id,
                "name": r.name,
                "display_name": r.display_name,
                "url": r.url,
                "icon": r.icon or "📊",
                "category": r.category
            }
            for r in reports
        ]
    except Exception as e:
        # Log error but don't fail the page load
        logger.warning(f"Error loading user reports for {user.email}: {e}")
        return []
    finally:
        db.close()

def has_permission(user: User, resource: str, action: str) -> bool:
    """Check if user has permission for resource.action"""
    if not user:
        return False
    
    db = SessionLocal()
    try:
        from app.services.permission_service import check_permission
        return check_permission(db, user.role, resource, action)
    except Exception:
        return False
    finally:
        db.close()

class PermissionChecker:
    """Helper class to check permissions in templates"""
    def __init__(self, user: User = None):
        self.user = user
    
    def __call__(self, resource: str, action: str) -> bool:
        """Check if user has permission"""
        return has_permission(self.user, resource, action)

def get_template_context(request: Request, user: User = None) -> dict:
    """Get common template context with permissions and reports"""
    if user:
        user_permissions = get_user_permissions(user)
        user_reports = get_user_reports(user)
        return {
            "request": request,
            "user": user,
            "is_logged_in": True,
            "user_role": user.role,
            "user_permissions": user_permissions,
            "user_reports": user_reports,
            "has_permission": PermissionChecker(user)
        }
    else:
        return {
            "request": request,
            "user": None,
            "is_logged_in": False,
            "user_role": None,
            "user_permissions": {},
            "user_reports": [],
            "has_permission": PermissionChecker(None)
        }

def get_user_or_redirect(request: Request) -> Optional[User]:
    """Get current user or return None (caller should redirect)"""
    return get_current_user_optional(request)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page - Public"""
    user = get_current_user_optional(request)
    # Use get_template_context to ensure all required context including user_reports
    context = get_template_context(request, user)
    return templates.TemplateResponse("index.html", context)

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    """Dashboard page - Requires login"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    # Use get_template_context to ensure all required context including user_reports
    context = get_template_context(request, user)
    return templates.TemplateResponse("dashboard.html", context)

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
    """Customers page - Requires customers.view permission"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check permission instead of role
    db = SessionLocal()
    try:
        from app.services.permission_service import check_permission
        user_has_permission = check_permission(db, user.role, "customers", "view")
        if not user_has_permission:
            ip_address = get_client_ip(request)
            create_log(
                db=db,
                level="WARNING",
                category="Security",
                action="Unauthorized Page Access",
                message=f"User {user.email} (Role: {user.role}) attempted to access /customers page without permission",
                user_id=user.id,
                user_email=user.email,
                ip_address=ip_address,
                status="Failed",
                details={"page": "/customers", "user_role": user.role, "required_permission": "customers.view"}
            )
            return RedirectResponse(url="/dashboard", status_code=302)
    finally:
        db.close()
    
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
    
    # Use get_template_context helper to ensure all required context is included
    context = get_template_context(request, user)
    return templates.TemplateResponse("customers.html", context)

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
    
    context = get_template_context(request, user)
    return templates.TemplateResponse("products.html", context)

@app.get("/subscriptions", response_class=HTMLResponse)
async def subscriptions_page(request: Request):
    """Subscriptions page - Requires login"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    context = get_template_context(request, user)
    return templates.TemplateResponse("subscriptions.html", context)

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
    
    context = get_template_context(request, user)
    return templates.TemplateResponse("reports.html", context)

@app.get("/advanced-reports", response_class=HTMLResponse)
async def advanced_reports_page(request: Request):
    """Advanced Reports page - Redirects to Dashboard with reports tab"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Redirect to dashboard - reports will be shown in dashboard tab
    return RedirectResponse(url="/dashboard#reports", status_code=302)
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
    
    context = get_template_context(request, user)
    return templates.TemplateResponse("advanced_reports.html", context)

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
    
    context = get_template_context(request, user)
    return templates.TemplateResponse("expiry_report.html", context)

@app.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request):
    """User profile page - Requires login"""
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    context = get_template_context(request, user)
    return templates.TemplateResponse("profile.html", context)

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
    
    context = get_template_context(request, user)
    return templates.TemplateResponse("permissions.html", context)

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
    context = get_template_context(request, user)
    return templates.TemplateResponse("admin.html", context)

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
    
    context = get_template_context(request, user)
    return templates.TemplateResponse("users.html", context)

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

