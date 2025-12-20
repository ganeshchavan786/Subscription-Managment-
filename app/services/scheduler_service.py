import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.subscription import Subscription
from app.models.customer import Customer
from app.models.product import Product
from app.services.email_service import send_renewal_reminder
from app.config.email_config import email_config

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()

async def check_renewal_reminders():
    """Check and send renewal reminder emails for subscriptions due in X days"""
    db: Session = SessionLocal()
    try:
        # Calculate target date (X days from now)
        target_date = datetime.utcnow() + timedelta(days=email_config.reminder_days_before)
        target_date_start = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
        target_date_end = target_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Find subscriptions with next_billing_date in the target range
        subscriptions = db.query(Subscription).filter(
            Subscription.status == 'active',
            Subscription.next_billing_date >= target_date_start,
            Subscription.next_billing_date <= target_date_end
        ).all()
        
        logger.info(f"Found {len(subscriptions)} subscriptions due for renewal reminder")
        
        for subscription in subscriptions:
            try:
                # Get customer and product
                customer = db.query(Customer).filter(Customer.id == subscription.customer_id).first()
                product = db.query(Product).filter(Product.id == subscription.product_id).first()
                
                if customer and product:
                    await send_renewal_reminder(customer, subscription, product)
                    logger.info(f"Sent renewal reminder to {customer.email} for subscription {subscription.id}")
            except Exception as e:
                logger.error(f"Failed to send reminder for subscription {subscription.id}: {str(e)}")
                
    except Exception as e:
        logger.error(f"Error in renewal reminder check: {str(e)}")
    finally:
        db.close()

def start_scheduler():
    """Start the email scheduler"""
    try:
        # Parse scheduler time (format: "HH:MM")
        hour, minute = map(int, email_config.scheduler_time.split(':'))
        
        # Schedule daily job
        scheduler.add_job(
            check_renewal_reminders,
            trigger=CronTrigger(hour=hour, minute=minute),
            id='renewal_reminders',
            name='Check and send renewal reminders',
            replace_existing=True
        )
        
        scheduler.start()
        logger.info(f"Email scheduler started. Daily check at {email_config.scheduler_time}")
        
    except Exception as e:
        logger.error(f"Failed to start scheduler: {str(e)}")

def stop_scheduler():
    """Stop the email scheduler"""
    try:
        scheduler.shutdown()
        logger.info("Email scheduler stopped")
    except Exception as e:
        logger.error(f"Error stopping scheduler: {str(e)}")

