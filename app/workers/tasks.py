"""
Background Task Functions
All functions here will be executed by the worker process
These functions must be synchronous (not async)
"""
import logging
import asyncio
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.customer import Customer
from app.models.subscription import Subscription
from app.models.product import Product
from app.models.user import User
from app.services.email_service import (
    send_subscription_created_email,
    send_cancellation_email,
    send_expiration_email,
    send_renewal_reminder,
    send_welcome_email
)
from app.services.reports_service import (
    get_monthwise_expiry_report,
    calculate_mrr, calculate_arr, calculate_nrr,
    calculate_churn_rate, calculate_retention_rate, calculate_clv,
    get_renewal_report, get_dunning_report, calculate_tax_compliance,
    get_product_performance
)
from app.services.import_service import process_csv_import_file

logger = logging.getLogger(__name__)

def send_email_task(customer_id: int, email_type: str, **kwargs):
    """
    Send email in background
    
    Args:
        customer_id: Customer ID
        email_type: Type of email
        **kwargs: Additional parameters (subscription_id, etc.)
    """
    db = SessionLocal()
    try:
        logger.info(f"Sending {email_type} email to customer {customer_id}")
        
        # Get customer
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise ValueError(f"Customer {customer_id} not found")
        
        # Get subscription if provided
        subscription = None
        product = None
        if kwargs.get('subscription_id'):
            subscription = db.query(Subscription).filter(
                Subscription.id == kwargs['subscription_id']
            ).first()
            if subscription:
                product = db.query(Product).filter(
                    Product.id == subscription.product_id
                ).first()
        
        # Run async email function
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            if email_type == 'welcome' or email_type == 'subscription_created':
                if subscription and product:
                    result = loop.run_until_complete(
                        send_subscription_created_email(customer, subscription, product)
                    )
                else:
                    logger.warning(f"Subscription/Product not found for email {email_type}")
                    result = False
            elif email_type == 'cancellation':
                if subscription and product:
                    result = loop.run_until_complete(
                        send_cancellation_email(customer, subscription, product)
                    )
                else:
                    logger.warning(f"Subscription/Product not found for email {email_type}")
                    result = False
            elif email_type == 'expiry' or email_type == 'expired':
                if subscription and product:
                    result = loop.run_until_complete(
                        send_expiration_email(customer, subscription, product)
                    )
                else:
                    logger.warning(f"Subscription/Product not found for email {email_type}")
                    result = False
            elif email_type == 'renewal_reminder':
                if subscription and product:
                    result = loop.run_until_complete(
                        send_renewal_reminder(customer, subscription, product)
                    )
                else:
                    logger.warning(f"Subscription/Product not found for email {email_type}")
                    result = False
            elif email_type == 'welcome':
                # Welcome email doesn't need subscription/product
                user_email = kwargs.get('user_email')
                user_name = kwargs.get('user_name')
                role = kwargs.get('role')
                result = loop.run_until_complete(
                    send_welcome_email(customer, user_email=user_email, user_name=user_name, role=role)
                )
            else:
                logger.warning(f"Unknown email type: {email_type}")
                result = False
        finally:
            loop.close()
        
        if result:
            return f"Email {email_type} sent successfully to customer {customer_id}"
        else:
            return f"Failed to send email {email_type} to customer {customer_id}"
            
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        raise
    finally:
        db.close()

def generate_report_task(report_type: str, params: dict, user_id: int = None):
    """
    Generate report in background
    
    Args:
        report_type: Type of report
        params: Report parameters
        user_id: User who requested the report
    """
    db = SessionLocal()
    try:
        logger.info(f"Generating {report_type} report with params: {params}")
        
        from datetime import datetime, timedelta
        import json
        from redis import Redis
        
        if report_type == 'summary':
            # Parse dates
            start_date_str = params.get('start_date')
            end_date_str = params.get('end_date')
            
            if not end_date_str:
                end_date_obj = datetime.utcnow()
            else:
                end_date_obj = datetime.fromisoformat(end_date_str)
            
            if not start_date_str:
                start_date_obj = end_date_obj - timedelta(days=30)
            else:
                start_date_obj = datetime.fromisoformat(start_date_str)
            
            # Generate all reports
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
            
            # Store result in Redis for retrieval
            redis_conn = Redis(host='localhost', port=6379, db=0, decode_responses=False)
            result_key = f"report_result:{report_type}:{user_id if user_id else 'anonymous'}"
            redis_conn.setex(
                result_key,
                3600,  # Expire in 1 hour
                json.dumps(summary, default=str)
            )
            
            return f"Summary report generated successfully"
            
        elif report_type == 'expiry':
            financial_year = params.get('financial_year')
            start_date_str = params.get('start_date')
            end_date_str = params.get('end_date')
            
            start_date = datetime.fromisoformat(start_date_str) if start_date_str else None
            end_date = datetime.fromisoformat(end_date_str) if end_date_str else None
            
            result = get_monthwise_expiry_report(db, financial_year=financial_year, start_date=start_date, end_date=end_date)
            
            # Store result in Redis
            redis_conn = Redis(host='localhost', port=6379, db=0, decode_responses=False)
            result_key = f"report_result:{report_type}:{user_id if user_id else 'anonymous'}"
            redis_conn.setex(
                result_key,
                3600,  # Expire in 1 hour
                json.dumps(result, default=str)
            )
            
            return f"Expiry report generated: {result.get('total_customers', 0)} customers"
            
        elif report_type == 'financial':
            start_date = params.get('start_date')
            end_date = params.get('end_date')
            # For now, just return success message
            return f"Financial report generated for {start_date} to {end_date}"
        else:
            raise ValueError(f"Unknown report type: {report_type}")
        
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        raise
    finally:
        db.close()

def process_csv_import(file_path: str, import_type: str, user_id: int):
    """
    Process CSV import in background
    
    Args:
        file_path: Path to CSV file
        import_type: Type of import (customers, products, subscriptions)
        user_id: User performing the import
    """
    from app.services.import_service import process_csv_import_file
    from app.services.log_service import create_log
    
    db = SessionLocal()
    try:
        logger.info(f"Processing CSV import: {import_type} from {file_path}")
        
        result = process_csv_import_file(db, file_path, import_type, user_id)
        
        success_count = result.get('success_count', 0)
        error_count = result.get('error_count', 0)
        
        # Log import completion
        user = db.query(User).filter(User.id == user_id).first() if user_id else None
        create_log(
            db=db,
            level="INFO" if error_count == 0 else "WARNING",
            category="User Activity",
            action=f"{import_type.capitalize()} Import Completed",
            message=f"Import completed: {success_count} successful, {error_count} errors",
            user_id=user_id,
            user_email=user.email if user else None,
            ip_address="background_worker",
            status="Success" if error_count == 0 else "Partial",
            details={
                'import_type': import_type,
                'success_count': success_count,
                'error_count': error_count,
                'errors': result.get('errors', [])[:10]  # Limit errors
            }
        )
        
        logger.info(f"CSV import completed: {success_count} success, {error_count} errors")
        return f"Import completed: {success_count} records imported, {error_count} errors"
    except Exception as e:
        logger.error(f"Error processing CSV import: {e}")
        # Log error
        try:
            user = db.query(User).filter(User.id == user_id).first() if user_id else None
            create_log(
                db=db,
                level="ERROR",
                category="User Activity",
                action=f"{import_type.capitalize()} Import Failed",
                message=f"Import failed: {str(e)}",
                user_id=user_id,
                user_email=user.email if user else None,
                ip_address="background_worker",
                status="Failed",
                details={'import_type': import_type, 'error': str(e)}
            )
        except:
            pass
        raise
    finally:
        db.close()

def cleanup_old_audit_trails(days: int = 90):
    """
    Cleanup old audit trail records
    
    Args:
        days: Keep records newer than this many days
    """
    from datetime import datetime, timedelta
    from app.models.audit_trail import AuditTrail
    
    db = SessionLocal()
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        deleted = db.query(AuditTrail).filter(
            AuditTrail.created_at < cutoff_date
        ).delete()
        db.commit()
        
        logger.info(f"Cleaned up {deleted} old audit trail records")
        return f"Deleted {deleted} records older than {days} days"
    except Exception as e:
        logger.error(f"Error cleaning up audit trails: {e}")
        db.rollback()
        raise
    finally:
        db.close()

