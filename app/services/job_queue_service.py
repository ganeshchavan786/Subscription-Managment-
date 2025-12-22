"""
Job Queue Service - Wrapper around SimpleJobQueue
Provides easy-to-use functions for queuing background jobs
"""
import logging
import os
from redis import Redis
from app.services.job_queue import SimpleJobQueue

logger = logging.getLogger(__name__)

# Redis connection - using environment variables
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))

# Redis connection
redis_conn = Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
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
        **kwargs: Additional parameters (subscription_id, etc.)
    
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

def clear_all_jobs():
    """
    Clear all jobs from queue
    
    Returns:
        bool: True if successful
    """
    try:
        job_queue.clear_all()
        logger.info("All jobs cleared from queue")
        return True
    except Exception as e:
        logger.error(f"Error clearing all jobs: {e}")
        return False

