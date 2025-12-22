# RedisQ Job Manager - Step-by-Step Integration Guide

## 📋 Overview

हा guide तुम्हाला RedisQ Job Manager ला SubscriptionSaas मध्ये integrate करण्यासाठी step-by-step instructions देईल.

---

## Step 1: Install Redis Server

### Windows:
```bash
# Option 1: Download from https://redis.io/download
# Option 2: Using Chocolatey
choco install redis-64

# Start Redis
redis-server
```

### Verify Redis is Running:
```bash
redis-cli ping
# Should return: PONG
```

### Linux/Mac:
```bash
# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis

# Mac
brew install redis
brew services start redis
```

---

## Step 2: Install Python Dependencies

### Update requirements.txt:
```bash
# Add these lines to requirements.txt:
redis==4.5.4
rq==2.6.1
```

### Install:
```bash
pip install redis==4.5.4 rq==2.6.1
```

---

## Step 3: Copy Files from RedisQ-JobManager

### 3.1 Copy simple_queue.py
**Source:** `D:\Project\Katara Dental\TDL\Pramit\RedisQ-JobManager\src\simple_queue.py`  
**Destination:** `app/services/job_queue.py`

```bash
# Copy the file
copy "D:\Project\Katara Dental\TDL\Pramit\RedisQ-JobManager\src\simple_queue.py" "app\services\job_queue.py"
```

### 3.2 Create workers directory
```bash
mkdir app\workers
```

### 3.3 Copy and modify worker
**Source:** `D:\Project\Katara Dental\TDL\Pramit\RedisQ-JobManager\src\worker_simple.py`  
**Destination:** `app/workers/job_worker.py`

---

## Step 4: Create Job Queue Service

### File: `app/services/job_queue_service.py`

```python
"""
Job Queue Service - Wrapper around SimpleJobQueue
Provides easy-to-use functions for queuing background jobs
"""
import logging
from redis import Redis
from app.services.job_queue import SimpleJobQueue
from app.config.settings import settings

logger = logging.getLogger(__name__)

# Redis connection
redis_conn = Redis(
    host=getattr(settings, 'REDIS_HOST', 'localhost'),
    port=getattr(settings, 'REDIS_PORT', 6379),
    db=getattr(settings, 'REDIS_DB', 0),
    decode_responses=False
)

# Job queue instance
job_queue = SimpleJobQueue(redis_conn)

def enqueue_email_task(customer_id: int, email_type: str, **kwargs):
    """
    Queue email sending task
    
    Args:
        customer_id: Customer ID
        email_type: Type of email (welcome, renewal, expiry, etc.)
        **kwargs: Additional parameters
    
    Returns:
        job_id: Unique job identifier
    """
    try:
        job_id = job_queue.enqueue(
            'app.workers.tasks.send_email_task',
            args=[customer_id, email_type],
            kwargs=kwargs
        )
        logger.info(f"Email task queued: {job_id} for customer {customer_id}")
        return job_id
    except Exception as e:
        logger.error(f"Error queuing email task: {e}")
        raise

def enqueue_report_task(report_type: str, params: dict, user_id: int = None):
    """
    Queue report generation task
    
    Args:
        report_type: Type of report (expiry, financial, etc.)
        params: Report parameters
        user_id: User who requested the report
    
    Returns:
        job_id: Unique job identifier
    """
    try:
        job_id = job_queue.enqueue(
            'app.workers.tasks.generate_report_task',
            args=[report_type, params, user_id]
        )
        logger.info(f"Report task queued: {job_id} for report {report_type}")
        return job_id
    except Exception as e:
        logger.error(f"Error queuing report task: {e}")
        raise

def enqueue_csv_import_task(file_path: str, import_type: str, user_id: int):
    """
    Queue CSV import task
    
    Args:
        file_path: Path to CSV file
        import_type: Type of import (customers, products, subscriptions)
        user_id: User performing the import
    
    Returns:
        job_id: Unique job identifier
    """
    try:
        job_id = job_queue.enqueue(
            'app.workers.tasks.process_csv_import',
            args=[file_path, import_type, user_id]
        )
        logger.info(f"CSV import task queued: {job_id} for {import_type}")
        return job_id
    except Exception as e:
        logger.error(f"Error queuing CSV import task: {e}")
        raise

def enqueue_delayed_task(func_name: str, delay_seconds: int, *args, **kwargs):
    """
    Queue delayed task (runs after X seconds)
    
    Args:
        func_name: Function to execute
        delay_seconds: Delay in seconds
        *args: Function arguments
        **kwargs: Function keyword arguments
    
    Returns:
        job_id: Unique job identifier
    """
    try:
        # For delayed tasks, we'll use a scheduled approach
        # This is a simplified version - you can enhance it
        job_id = job_queue.enqueue(
            func_name,
            args=args,
            kwargs=kwargs
        )
        logger.info(f"Delayed task queued: {job_id} (delay: {delay_seconds}s)")
        return job_id
    except Exception as e:
        logger.error(f"Error queuing delayed task: {e}")
        raise

def get_job_status(job_id: str):
    """
    Get job status
    
    Args:
        job_id: Job identifier
    
    Returns:
        dict: Job information
    """
    try:
        job = job_queue.get_job(job_id)
        return job
    except Exception as e:
        logger.error(f"Error getting job status: {e}")
        return None

def get_all_jobs():
    """
    Get all jobs
    
    Returns:
        list: All jobs
    """
    try:
        return job_queue.get_all_jobs()
    except Exception as e:
        logger.error(f"Error getting all jobs: {e}")
        return []
```

---

## Step 5: Create Background Tasks

### File: `app/workers/__init__.py`
```python
# Workers package
```

### File: `app/workers/tasks.py`

```python
"""
Background Task Functions
All functions here will be executed by the worker process
"""
import logging
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.services.email_service import (
    send_subscription_created_email,
    send_cancellation_email,
    send_expiration_email,
    send_renewal_reminder_email
)
from app.services.reports_service import (
    get_monthwise_expiry_report,
    get_financial_report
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
        
        if email_type == 'welcome' or email_type == 'subscription_created':
            send_subscription_created_email(db, customer_id, kwargs.get('subscription_id'))
        elif email_type == 'cancellation':
            send_cancellation_email(db, customer_id, kwargs.get('subscription_id'))
        elif email_type == 'expiry' or email_type == 'expired':
            send_expiration_email(db, customer_id, kwargs.get('subscription_id'))
        elif email_type == 'renewal_reminder':
            send_renewal_reminder_email(db, customer_id, kwargs.get('subscription_id'))
        else:
            logger.warning(f"Unknown email type: {email_type}")
        
        return f"Email {email_type} sent successfully to customer {customer_id}"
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
        
        if report_type == 'expiry':
            financial_year = params.get('financial_year')
            result = get_monthwise_expiry_report(db, financial_year=financial_year)
        elif report_type == 'financial':
            start_date = params.get('start_date')
            end_date = params.get('end_date')
            result = get_financial_report(db, start_date=start_date, end_date=end_date)
        else:
            raise ValueError(f"Unknown report type: {report_type}")
        
        # Store result (you can save to file or database)
        logger.info(f"Report {report_type} generated successfully")
        return f"Report {report_type} generated: {len(result)} records"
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
    db = SessionLocal()
    try:
        logger.info(f"Processing CSV import: {import_type} from {file_path}")
        
        result = process_csv_import_file(db, file_path, import_type, user_id)
        
        logger.info(f"CSV import completed: {result.get('success_count', 0)} records imported")
        return result
    except Exception as e:
        logger.error(f"Error processing CSV import: {e}")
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
```

---

## Step 6: Create Worker Process

### File: `app/workers/job_worker.py`

```python
"""
Background Job Worker
Processes jobs from Redis queue
"""
import time
import logging
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from redis import Redis
from app.services.job_queue import SimpleJobQueue
from app.config.settings import settings

# Import task functions
from app.workers import tasks

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Redis connection
redis_conn = Redis(
    host=getattr(settings, 'REDIS_HOST', 'localhost'),
    port=getattr(settings, 'REDIS_PORT', 6379),
    db=getattr(settings, 'REDIS_DB', 0),
    decode_responses=False
)

job_queue = SimpleJobQueue(redis_conn)

# Map of available task functions
TASK_FUNCTIONS = {
    'app.workers.tasks.send_email_task': tasks.send_email_task,
    'app.workers.tasks.generate_report_task': tasks.generate_report_task,
    'app.workers.tasks.process_csv_import': tasks.process_csv_import,
    'app.workers.tasks.cleanup_old_audit_trails': tasks.cleanup_old_audit_trails,
}

def process_jobs():
    """Process jobs from the queue"""
    logger.info("🚀 Job Worker Started!")
    logger.info("📡 Connected to Redis")
    logger.info("⏳ Polling for jobs every 2 seconds...\n")
    
    job_count = 0
    
    while True:
        try:
            # Get next job
            job = job_queue.dequeue()
            
            if job:
                job_count += 1
                job_id = job['id']
                func_name = job['func_name']
                args = job.get('args', [])
                kwargs = job.get('kwargs', {})
                
                logger.info(f"\n{'='*60}")
                logger.info(f"📦 Job #{job_count} Found: {job_id[:12]}...")
                logger.info(f"   Function: {func_name}")
                logger.info(f"   Args: {args}")
                logger.info(f"{'='*60}")
                
                # Update status to started
                job_queue.update_job(job_id, status="started")
                
                try:
                    # Get the function
                    func = TASK_FUNCTIONS.get(func_name)
                    
                    if func:
                        logger.info("⚙️  Executing job...")
                        
                        # Execute the function
                        result = func(*args, **kwargs)
                        
                        # Update with result
                        job_queue.update_job(job_id, status="finished", result=result)
                        
                        logger.info(f"✅ Job completed successfully!")
                        logger.info(f"   Result: {result}")
                        logger.info(f"{'='*60}\n")
                    else:
                        error_msg = f"Function {func_name} not found"
                        job_queue.update_job(job_id, status="failed", error=error_msg)
                        logger.error(f"❌ {error_msg}")
                        logger.error(f"{'='*60}\n")
                        
                except Exception as e:
                    logger.error(f"❌ Job failed: {str(e)}")
                    job_queue.update_job(job_id, status="failed", error=str(e))
                    logger.error(f"{'='*60}\n")
            else:
                # No jobs, wait before checking again
                time.sleep(2)
                
        except KeyboardInterrupt:
            logger.info("\n⛔ Worker stopped by user")
            break
        except Exception as e:
            logger.error(f"❌ Worker error: {e}")
            time.sleep(2)

if __name__ == '__main__':
    try:
        process_jobs()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
```

---

## Step 7: Update Existing Controllers

### Example: Update Subscription Controller

### File: `app/controllers/subscription_controller.py`

**Before (Blocking):**
```python
@router.post("/", response_model=SubscriptionResponse)
def create_subscription(
    subscription: SubscriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    # Create subscription
    new_subscription = create_subscription(db, subscription)
    
    # Send email (BLOCKING)
    send_subscription_created_email(db, new_subscription.customer_id, new_subscription.id)
    
    return new_subscription
```

**After (Non-Blocking with Job Queue):**
```python
from app.services.job_queue_service import enqueue_email_task

@router.post("/", response_model=SubscriptionResponse)
def create_subscription(
    subscription: SubscriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    # Create subscription
    new_subscription = create_subscription(db, subscription)
    
    # Queue email in background (NON-BLOCKING)
    try:
        job_id = enqueue_email_task(
            customer_id=new_subscription.customer_id,
            email_type='subscription_created',
            subscription_id=new_subscription.id
        )
        logger.info(f"Email queued: {job_id}")
    except Exception as e:
        logger.error(f"Failed to queue email: {e}")
        # Don't fail the subscription creation if email queueing fails
    
    return new_subscription
```

---

## Step 8: Create Start Scripts

### File: `start_worker.bat` (Windows)
```batch
@echo off
echo Starting Job Worker...
cd /d "%~dp0"
python app\workers\job_worker.py
pause
```

### File: `start_worker.sh` (Linux/Mac)
```bash
#!/bin/bash
echo "Starting Job Worker..."
cd "$(dirname "$0")"
python app/workers/job_worker.py
```

---

## Step 9: Update Main Application

### File: `app/main.py`

Add job queue initialization:

```python
# At the top
from app.services.job_queue_service import job_queue

# On startup
@app.on_event("startup")
async def startup_event():
    # ... existing code ...
    
    # Initialize job queue
    try:
        # Test Redis connection
        job_queue.redis.ping()
        logger.info("✅ Job queue initialized successfully")
    except Exception as e:
        logger.warning(f"⚠️ Job queue not available: {e}")
```

---

## Step 10: Usage Examples

### Example 1: Queue Email
```python
from app.services.job_queue_service import enqueue_email_task

# In your controller
job_id = enqueue_email_task(
    customer_id=123,
    email_type='renewal_reminder',
    subscription_id=456
)
```

### Example 2: Queue Report Generation
```python
from app.services.job_queue_service import enqueue_report_task

# In your controller
job_id = enqueue_report_task(
    report_type='expiry',
    params={'financial_year': '2025-26'},
    user_id=current_user.id
)
```

### Example 3: Check Job Status
```python
from app.services.job_queue_service import get_job_status

job = get_job_status(job_id)
print(f"Status: {job['status']}")
print(f"Result: {job.get('result')}")
```

---

## Step 11: Testing

### Test Redis Connection:
```python
from redis import Redis
redis = Redis(host='localhost', port=6379)
print(redis.ping())  # Should print: True
```

### Test Job Queue:
```python
from app.services.job_queue_service import job_queue, enqueue_email_task

# Queue a test job
job_id = enqueue_email_task(customer_id=1, email_type='welcome')
print(f"Job ID: {job_id}")

# Check status
job = job_queue.get_job(job_id)
print(f"Status: {job['status']}")
```

---

## Step 12: Running the System

### Terminal 1: Start Main Application
```bash
python -m uvicorn app.main:app --reload
```

### Terminal 2: Start Worker
```bash
python app/workers/job_worker.py
# OR
start_worker.bat  # Windows
```

### Terminal 3: Start Redis (if not running as service)
```bash
redis-server
```

---

## 🎯 Summary

1. ✅ **Redis Install** - Redis server running
2. ✅ **Dependencies** - `redis` and `rq` installed
3. ✅ **Files Copied** - `job_queue.py`, `job_worker.py`, `tasks.py`
4. ✅ **Service Created** - `job_queue_service.py` with helper functions
5. ✅ **Tasks Created** - Background task functions in `tasks.py`
6. ✅ **Worker Created** - Worker process in `job_worker.py`
7. ✅ **Controllers Updated** - Use `enqueue_*` functions instead of direct calls
8. ✅ **Scripts Created** - Start scripts for easy running

**आता तुम्ही background jobs use करू शकता!** 🎉

