# 📧 Email Functionality Documentation

## Overview
याची documentation customer ला automatic emails पाठवण्यासाठी required files, flow, आणि implementation details साठी आहे.

---

## 🎯 Email Flow & Use Cases

### 1. **Subscription Created Email**
- **When**: नवीन subscription create झाल्यावर
- **Recipient**: Customer
- **Content**: 
  - Welcome message
  - Product details
  - Subscription start date
  - Billing amount
  - Next billing date

### 2. **Subscription Renewal Reminder**
- **When**: Next billing date च्या 3 days आधी
- **Recipient**: Customer
- **Content**:
  - Renewal reminder
  - Amount to be charged
  - Renewal date

### 3. **Payment Confirmation**
- **When**: Subscription successfully renewed
- **Recipient**: Customer
- **Content**:
  - Payment confirmation
  - Transaction details
  - New billing cycle dates

### 4. **Subscription Cancelled**
- **When**: Subscription cancel झाल्यावर
- **Recipient**: Customer
- **Content**:
  - Cancellation confirmation
  - End date
  - Access until date

### 5. **Subscription Expired**
- **When**: Subscription expire झाल्यावर
- **Recipient**: Customer
- **Content**:
  - Expiration notice
  - Renewal options

---

## 📁 Required Files Structure

```
SubscriptionSaas/
├── app/
│   ├── services/
│   │   ├── email_service.py          # NEW - Email sending logic
│   │   └── scheduler_service.py      # NEW - Background tasks for reminders
│   ├── templates/
│   │   └── emails/                   # NEW - Email HTML templates
│   │       ├── subscription_created.html
│   │       ├── renewal_reminder.html
│   │       ├── payment_confirmation.html
│   │       ├── subscription_cancelled.html
│   │       └── subscription_expired.html
│   ├── config/
│   │   └── email_config.py           # NEW - Email configuration
│   └── controllers/
│       └── subscription_controller.py  # MODIFY - Add email triggers
├── .env                               # MODIFY - Add email credentials
└── requirements.txt                  # MODIFY - Add email dependencies
```

---

## 🔧 Required Dependencies

### Python Packages to Install:
```python
# Email sending
fastapi-mail==1.4.1          # FastAPI email integration
aiosmtplib==3.0.1            # Async SMTP client

# Background tasks (for scheduled emails)
celery==5.3.4                # Task queue (optional, for advanced)
APScheduler==3.10.4           # Simple scheduler (recommended)

# Email templates
jinja2==3.1.2                 # Already installed, for email templates
```

---

## 📋 Implementation Flow

### Flow 1: Subscription Created Email
```
User creates subscription
    ↓
subscription_controller.create_subscription_endpoint()
    ↓
Subscription saved to database
    ↓
email_service.send_subscription_created_email()
    ↓
Load email template (subscription_created.html)
    ↓
Render template with customer & subscription data
    ↓
Send email via SMTP
    ↓
Log email status
```

### Flow 2: Scheduled Reminder Emails
```
Application starts
    ↓
scheduler_service.start_scheduler()
    ↓
Daily job runs (check subscriptions)
    ↓
Find subscriptions with next_billing_date in 3 days
    ↓
email_service.send_renewal_reminder()
    ↓
Send reminder emails
```

### Flow 3: Subscription Status Change Emails
```
User updates subscription status
    ↓
subscription_controller.update_subscription()
    ↓
Check status change
    ↓
If status = 'cancelled' → send_cancellation_email()
If status = 'expired' → send_expiration_email()
    ↓
Send appropriate email
```

---

## 📝 File Details

### 1. `app/config/email_config.py`
**Purpose**: Email server configuration
**Content**:
- SMTP server settings
- Email credentials
- Sender email address
- Email templates path

### 2. `app/services/email_service.py`
**Purpose**: Core email sending functionality
**Functions**:
- `send_email()` - Generic email sender
- `send_subscription_created_email()` - New subscription email
- `send_renewal_reminder()` - Renewal reminder
- `send_payment_confirmation()` - Payment confirmation
- `send_cancellation_email()` - Cancellation email
- `send_expiration_email()` - Expiration email
- `render_email_template()` - Template rendering

### 3. `app/services/scheduler_service.py`
**Purpose**: Background tasks for scheduled emails
**Functions**:
- `start_scheduler()` - Initialize scheduler
- `check_renewal_reminders()` - Daily job to check reminders
- `send_due_reminders()` - Send reminders for due subscriptions

### 4. `app/templates/emails/` (HTML Templates)
**Purpose**: Email HTML templates
**Templates**:
- `subscription_created.html` - Welcome email template
- `renewal_reminder.html` - Reminder template
- `payment_confirmation.html` - Payment confirmation template
- `subscription_cancelled.html` - Cancellation template
- `subscription_expired.html` - Expiration template

### 5. `.env` (Configuration)
**New Variables**:
```
# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=noreply@yourdomain.com
SMTP_FROM_NAME=Subscription SaaS
SMTP_USE_TLS=True
```

### 6. `app/controllers/subscription_controller.py` (Modifications)
**Changes**:
- Import email_service
- After creating subscription → call email service
- After updating subscription → check status and send appropriate email

---

## 🔄 Detailed Implementation Steps

### Step 1: Setup Dependencies
```bash
pip install fastapi-mail aiosmtplib APScheduler
```

### Step 2: Create Email Configuration
- Create `app/config/email_config.py`
- Load settings from `.env`
- Setup SMTP connection parameters

### Step 3: Create Email Service
- Create `app/services/email_service.py`
- Implement generic `send_email()` function
- Implement specific email functions for each use case
- Use Jinja2 for template rendering

### Step 4: Create Email Templates
- Create `app/templates/emails/` directory
- Design HTML email templates
- Use responsive design for mobile
- Include branding and professional styling

### Step 5: Integrate with Subscription Controller
- Modify `create_subscription_endpoint()` to send email
- Modify `update_subscription()` to send status change emails
- Add error handling for email failures

### Step 6: Setup Scheduler (Optional)
- Create `app/services/scheduler_service.py`
- Setup daily job to check renewal reminders
- Integrate with FastAPI startup event

### Step 7: Testing
- Test email sending with test account
- Verify email templates render correctly
- Test scheduled reminders
- Check error handling

---

## 📧 Email Template Structure

### Template Variables Available:
```python
{
    'customer_name': 'John Doe',
    'customer_email': 'john@example.com',
    'product_name': 'Premium Plan',
    'subscription_id': 123,
    'start_date': '2024-01-01',
    'end_date': '2024-02-01',
    'next_billing_date': '2024-02-01',
    'amount': 999.00,
    'billing_cycle': 'monthly',
    'status': 'active'
}
```

### Email Template Example Structure:
```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Subscription Created</title>
    <style>
        /* Responsive email styles */
    </style>
</head>
<body>
    <div class="email-container">
        <header>Subscription SaaS</header>
        <main>
            <h1>Welcome!</h1>
            <p>Dear {{ customer_name }},</p>
            <p>Your subscription has been created successfully.</p>
            <!-- Subscription details -->
        </main>
        <footer>© 2024 Subscription SaaS</footer>
    </div>
</body>
</html>
```

---

## 🔐 Email Provider Setup

### Gmail Setup:
1. Enable 2-Factor Authentication
2. Generate App Password
3. Use App Password in `.env` (not regular password)

### Other Providers:
- **SendGrid**: API key based
- **Mailgun**: API key based
- **AWS SES**: Access keys
- **SMTP**: Standard SMTP credentials

---

## ⚙️ Configuration Options

### Email Settings:
- **SMTP_HOST**: Email server hostname
- **SMTP_PORT**: Port (587 for TLS, 465 for SSL)
- **SMTP_USERNAME**: Email account username
- **SMTP_PASSWORD**: Email account password
- **SMTP_FROM_EMAIL**: Sender email address
- **SMTP_FROM_NAME**: Sender display name
- **SMTP_USE_TLS**: Enable TLS encryption

### Scheduler Settings:
- **REMINDER_DAYS_BEFORE**: Days before billing to send reminder (default: 3)
- **SCHEDULER_TIME**: Time to run daily checks (default: "09:00")

---

## 🚨 Error Handling

### Email Failures:
- Log errors without breaking subscription creation
- Retry mechanism for failed emails
- Email queue for retry (optional)
- Admin notification for repeated failures

### Best Practices:
- Don't block subscription creation if email fails
- Log all email attempts
- Use try-catch for email operations
- Provide fallback error messages

---

## 📊 Email Logging

### Recommended Logging:
- Email sent timestamp
- Recipient email
- Email type (created, reminder, etc.)
- Status (success/failure)
- Error messages (if failed)

### Optional: Email Log Table
```sql
CREATE TABLE email_logs (
    id INTEGER PRIMARY KEY,
    subscription_id INTEGER,
    email_type VARCHAR(50),
    recipient_email VARCHAR(100),
    status VARCHAR(20),
    sent_at DATETIME,
    error_message TEXT
);
```

---

## 🧪 Testing Strategy

### Unit Tests:
- Email service functions
- Template rendering
- Configuration loading

### Integration Tests:
- End-to-end email sending
- Scheduler functionality
- Error handling

### Manual Testing:
- Send test emails
- Verify email content
- Check mobile responsiveness
- Test with different email providers

---

## 📈 Future Enhancements

### Phase 2 Features:
1. Email preferences (opt-in/opt-out)
2. Email templates customization
3. Bulk email sending
4. Email analytics
5. A/B testing for email content
6. Email queue system
7. Retry mechanism
8. Email delivery tracking

---

## 🔄 Integration Points

### Current System Integration:
1. **Subscription Creation** → Send welcome email
2. **Subscription Update** → Send status change email
3. **Daily Scheduler** → Check and send reminders
4. **Payment Processing** → Send confirmation (future)

### Database Integration:
- Link emails to subscriptions
- Track email history
- Store email preferences

---

## 📝 Summary

### Files to Create:
1. ✅ `app/config/email_config.py`
2. ✅ `app/services/email_service.py`
3. ✅ `app/services/scheduler_service.py`
4. ✅ `app/templates/emails/*.html` (5 templates)

### Files to Modify:
1. ✅ `app/controllers/subscription_controller.py`
2. ✅ `app/main.py` (scheduler startup)
3. ✅ `requirements.txt`
4. ✅ `.env`

### Dependencies to Add:
1. ✅ `fastapi-mail`
2. ✅ `aiosmtplib`
3. ✅ `APScheduler`

---

## ✅ Next Steps

1. Review this documentation
2. Setup email provider account (Gmail/SendGrid/etc.)
3. Get email credentials
4. Start implementation following the flow
5. Test with real email addresses
6. Deploy and monitor

---

**Note**: Email functionality implement करण्यापूर्वी email provider account setup करा आणि credentials ready ठेवा.

