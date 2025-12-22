import logging
from typing import Optional, Dict, Any
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from jinja2 import Environment, FileSystemLoader
from app.config.email_config import get_email_config, is_email_configured
from app.models.subscription import Subscription
from app.models.customer import Customer
from app.models.product import Product

logger = logging.getLogger(__name__)

# Setup Jinja2 environment for email templates
from app.config.email_config import email_config
env = Environment(
    loader=FileSystemLoader(email_config.email_templates_path),
    autoescape=True
)

# FastMail configuration - only create if email is configured
fast_mail = None

def initialize_email_service():
    """Initialize email service with current settings"""
    global fast_mail
    if is_email_configured():
        try:
            config = get_email_config()
            mail_config = ConnectionConfig(
                MAIL_USERNAME=config.get("smtp_username", ""),
                MAIL_PASSWORD=config.get("smtp_password", ""),
                MAIL_FROM=config.get("smtp_from_email", ""),
                MAIL_FROM_NAME=config.get("smtp_from_name", "Subscription SaaS"),
                MAIL_PORT=config.get("smtp_port", 587),
                MAIL_SERVER=config.get("smtp_host", ""),
                MAIL_STARTTLS=config.get("smtp_use_tls", True),
                MAIL_SSL_TLS=False,
                USE_CREDENTIALS=True,
                TEMPLATE_FOLDER=email_config.email_templates_path,
            )
            fast_mail = FastMail(mail_config)
            logger.info("Email service initialized successfully")
        except Exception as e:
            logger.warning(f"Failed to initialize email service: {str(e)}")
            fast_mail = None
    else:
        logger.warning("Email not configured. Email service disabled.")
        fast_mail = None

# Initialize on import
initialize_email_service()

async def send_email(
    to_email: str,
    subject: str,
    template_name: str,
    template_data: Dict[str, Any]
) -> bool:
    """
    Generic function to send email using template
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        template_name: Name of the template file
        template_data: Data to render in template
        
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    if not is_email_configured() or fast_mail is None:
        logger.warning("Email not configured. Skipping email send.")
        return False
    
    try:
        # Render template
        template = env.get_template(template_name)
        html_body = template.render(**template_data)
        
        # Create message
        message = MessageSchema(
            subject=subject,
            recipients=[to_email],
            body=html_body,
            subtype="html"
        )
        
        # Send email
        await fast_mail.send_message(message)
        logger.info(f"Email sent successfully to {to_email}: {subject}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        return False

async def send_subscription_created_email(
    customer: Customer,
    subscription: Subscription,
    product: Product
) -> bool:
    """Send email when subscription is created"""
    template_data = {
        'customer_name': customer.name,
        'customer_email': customer.email,
        'product_name': product.name,
        'product_description': product.description or '',
        'subscription_id': subscription.id,
        'start_date': subscription.start_date.strftime('%B %d, %Y'),
        'next_billing_date': subscription.next_billing_date.strftime('%B %d, %Y') if subscription.next_billing_date else 'N/A',
        'amount': subscription.amount,
        'billing_cycle': product.billing_cycle,
        'status': subscription.status
    }
    
    subject = f"Welcome! Your {product.name} Subscription is Active"
    
    return await send_email(
        to_email=customer.email,
        subject=subject,
        template_name="subscription_created.html",
        template_data=template_data
    )

async def send_renewal_reminder(
    customer: Customer,
    subscription: Subscription,
    product: Product
) -> bool:
    """Send renewal reminder email"""
    template_data = {
        'customer_name': customer.name,
        'product_name': product.name,
        'subscription_id': subscription.id,
        'next_billing_date': subscription.next_billing_date.strftime('%B %d, %Y') if subscription.next_billing_date else 'N/A',
        'amount': subscription.amount,
        'billing_cycle': product.billing_cycle
    }
    
    subject = f"Renewal Reminder: {product.name} Subscription"
    
    return await send_email(
        to_email=customer.email,
        subject=subject,
        template_name="renewal_reminder.html",
        template_data=template_data
    )

async def send_payment_confirmation(
    customer: Customer,
    subscription: Subscription,
    product: Product
) -> bool:
    """Send payment confirmation email"""
    template_data = {
        'customer_name': customer.name,
        'product_name': product.name,
        'subscription_id': subscription.id,
        'amount': subscription.amount,
        'next_billing_date': subscription.next_billing_date.strftime('%B %d, %Y') if subscription.next_billing_date else 'N/A',
        'billing_cycle': product.billing_cycle
    }
    
    subject = f"Payment Confirmed: {product.name} Subscription"
    
    return await send_email(
        to_email=customer.email,
        subject=subject,
        template_name="payment_confirmation.html",
        template_data=template_data
    )

async def send_cancellation_email(
    customer: Customer,
    subscription: Subscription,
    product: Product
) -> bool:
    """Send cancellation email"""
    template_data = {
        'customer_name': customer.name,
        'product_name': product.name,
        'subscription_id': subscription.id,
        'end_date': subscription.end_date.strftime('%B %d, %Y') if subscription.end_date else 'N/A',
        'cancellation_date': subscription.updated_at.strftime('%B %d, %Y') if subscription.updated_at else 'N/A'
    }
    
    subject = f"Subscription Cancelled: {product.name}"
    
    return await send_email(
        to_email=customer.email,
        subject=subject,
        template_name="subscription_cancelled.html",
        template_data=template_data
    )

async def send_expiration_email(
    customer: Customer,
    subscription: Subscription,
    product: Product
) -> bool:
    """Send expiration email"""
    template_data = {
        'customer_name': customer.name,
        'product_name': product.name,
        'subscription_id': subscription.id,
        'end_date': subscription.end_date.strftime('%B %d, %Y') if subscription.end_date else 'N/A',
        'amount': subscription.amount,
        'billing_cycle': product.billing_cycle
    }
    
    subject = f"Subscription Expired: {product.name}"
    
    return await send_email(
        to_email=customer.email,
        subject=subject,
        template_name="subscription_expired.html",
        template_data=template_data
    )

async def send_welcome_email(
    customer: Customer,
    user_email: str = None,
    user_name: str = None,
    role: str = None
) -> bool:
    """Send welcome email to new user/customer"""
    template_data = {
        'customer_name': customer.name if customer else user_name,
        'customer_email': customer.email if customer else user_email,
        'user_name': user_name or (customer.name if customer else 'User'),
        'role': role or 'customer'
    }
    
    subject = "Welcome to Subscription SaaS!"
    
    # Use customer email if available, otherwise user email
    to_email = customer.email if customer else user_email
    
    if not to_email:
        logger.warning("No email address provided for welcome email")
        return False
    
    return await send_email(
        to_email=to_email,
        subject=subject,
        template_name="welcome.html",
        template_data=template_data
    )

