# Logging System Implementation Plan

## Overview
Comprehensive logging system to track all important activities in the Subscription SaaS application.

## Log Categories & Types

### 1. Authentication Logs (Auth)
- **Login Success**: User successfully logged in
- **Login Failed**: Failed login attempts (with reason)
- **Logout**: User logged out
- **Registration**: New user registration
- **Password Reset**: Password reset requests
- **Token Refresh**: JWT token refresh

### 2. User Activity Logs (User Activity)
- **Customer Created**: New customer added
- **Customer Updated**: Customer information modified
- **Customer Deleted**: Customer removed
- **Product Created**: New product added
- **Product Updated**: Product information modified
- **Product Deleted**: Product removed
- **Subscription Created**: New subscription created
- **Subscription Updated**: Subscription modified (status change, renewal, etc.)
- **Subscription Cancelled**: Subscription cancelled
- **Subscription Expired**: Subscription expired

### 3. Email Logs (Email)
- **Email Sent**: Successfully sent email (subscription created, reminder, etc.)
- **Email Failed**: Failed email delivery (with error details)
- **Email Test**: Test email sent from admin panel
- **Email Configuration Changed**: SMTP settings updated

### 4. Admin Action Logs (Admin)
- **Settings Changed**: System settings modified
- **User Role Changed**: User role updated
- **User Created**: New user created by admin
- **User Deleted**: User removed by admin
- **Email Settings Updated**: Email configuration changed
- **Database Backup**: Database backup performed (if implemented)

### 5. System Logs (System)
- **Application Start**: Server started
- **Application Shutdown**: Server stopped
- **Database Error**: Database connection/query errors
- **Scheduler Started**: Email scheduler started
- **Scheduler Stopped**: Email scheduler stopped
- **API Error**: API endpoint errors

### 6. Security Logs (Security)
- **Unauthorized Access**: Attempted access to protected resources
- **Permission Denied**: User tried to access admin-only features
- **Suspicious Activity**: Multiple failed login attempts, etc.

## Log Levels

1. **INFO**: Normal operations (login, create, update, etc.)
2. **WARNING**: Potential issues (failed email, retry attempts)
3. **ERROR**: Errors that need attention (failed operations, exceptions)
4. **DEBUG**: Detailed information for debugging (optional, can be disabled in production)

## Database Schema

### Log Table Structure:
- `id`: Primary key
- `timestamp`: When the log was created
- `level`: Log level (INFO, WARNING, ERROR, DEBUG)
- `category`: Log category (Auth, User Activity, Email, Admin, System, Security)
- `action`: Specific action (e.g., "Login Success", "Customer Created")
- `user_id`: User who performed the action (nullable for system logs)
- `user_email`: User email (for quick reference)
- `ip_address`: IP address of the user
- `details`: JSON field with additional details (request data, error messages, etc.)
- `status`: Success/Failed
- `message`: Human-readable log message

## Features

### 1. Log Viewing (Admin Page)
- View all logs with pagination
- Filter by:
  - Date range
  - Log level
  - Category
  - User
  - Action type
- Search by message, user email, IP address
- Export logs to CSV

### 2. Log Retention
- Keep logs for configurable period (default: 90 days)
- Auto-cleanup old logs
- Option to archive logs before deletion

### 3. Real-time Monitoring
- Dashboard showing:
  - Recent logs (last 24 hours)
  - Error count
  - Failed login attempts
  - Email delivery status
  - System health

## Implementation Files

1. **Database Model**: `app/models/log.py`
2. **Log Service**: `app/services/log_service.py`
3. **Log Controller**: `app/controllers/log_controller.py`
4. **Admin Log View**: `templates/logs.html`
5. **Log JavaScript**: `static/js/logs.js`
6. **Logging Middleware**: `app/middleware/logging_middleware.py` (optional)

## Integration Points

- Authentication controller (login/logout)
- User controller (user management)
- Customer/Product/Subscription controllers (CRUD operations)
- Email service (email sending)
- Admin controller (settings changes)
- Error handlers (exception logging)

## Security Considerations

- Sensitive data (passwords, tokens) should NOT be logged
- IP addresses logged for security tracking
- Log access restricted to admin users only
- Log data encrypted if containing sensitive information

