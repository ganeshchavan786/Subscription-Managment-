"""
Background Job Worker
Processes jobs from Redis queue
Run this in a separate terminal/process
"""
import time
import logging
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import os
from redis import Redis
from app.services.job_queue import SimpleJobQueue

# Import task functions
from app.workers import tasks

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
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
    logger.info(f"📡 Connected to Redis at {REDIS_HOST}:{REDIS_PORT}")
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

