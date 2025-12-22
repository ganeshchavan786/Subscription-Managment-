"""
Simple Job Queue System - Compatible with Redis 3.x
Uses basic Redis operations (LPUSH, RPOP, etc.)
Copied and adapted from RedisQ-JobManager
"""
import json
import uuid
import time
from datetime import datetime
from redis import Redis

class SimpleJobQueue:
    """Simple job queue using Redis lists and hashes"""
    
    def __init__(self, redis_conn):
        self.redis = redis_conn
        self.queue_key = "subscription_saas:jobs"
        self.job_prefix = "subscription_saas:job:"
        
    def enqueue(self, func_name, args=None, kwargs=None):
        """Add a job to the queue"""
        job_id = str(uuid.uuid4())
        
        job_data = {
            "id": job_id,
            "func_name": func_name,
            "args": args or [],
            "kwargs": kwargs or {},
            "status": "queued",
            "created_at": datetime.now().isoformat(),
            "result": None,
            "error": None
        }
        
        # Store job data
        self.redis.set(
            f"{self.job_prefix}{job_id}",
            json.dumps(job_data),
            ex=3600  # Expire in 1 hour
        )
        
        # Add to queue
        self.redis.lpush(self.queue_key, job_id)
        
        return job_id
    
    def dequeue(self):
        """Get next job from queue"""
        job_id = self.redis.rpop(self.queue_key)
        if job_id:
            job_data_str = self.redis.get(f"{self.job_prefix}{job_id.decode()}")
            if job_data_str:
                return json.loads(job_data_str)
        return None
    
    def update_job(self, job_id, status=None, result=None, error=None):
        """Update job status"""
        job_key = f"{self.job_prefix}{job_id}"
        job_data_str = self.redis.get(job_key)
        
        if job_data_str:
            job_data = json.loads(job_data_str)
            
            if status:
                job_data["status"] = status
            if result is not None:
                job_data["result"] = str(result)
            if error:
                job_data["error"] = str(error)
            
            job_data["updated_at"] = datetime.now().isoformat()
            
            self.redis.set(job_key, json.dumps(job_data), ex=3600)
            
    def get_job(self, job_id):
        """Get job by ID"""
        job_data_str = self.redis.get(f"{self.job_prefix}{job_id}")
        if job_data_str:
            return json.loads(job_data_str)
        return None
    
    def get_all_jobs(self):
        """Get all jobs"""
        jobs = []
        pattern = f"{self.job_prefix}*"
        
        for key in self.redis.scan_iter(match=pattern, count=100):
            job_data_str = self.redis.get(key)
            if job_data_str:
                try:
                    jobs.append(json.loads(job_data_str))
                except:
                    pass
                    
        return sorted(jobs, key=lambda x: x.get("created_at", ""), reverse=True)
    
    def clear_all(self):
        """Clear all jobs"""
        # Clear queue
        self.redis.delete(self.queue_key)
        
        # Clear all job data
        pattern = f"{self.job_prefix}*"
        for key in self.redis.scan_iter(match=pattern, count=100):
            self.redis.delete(key)
    
    def queue_length(self):
        """Get queue length"""
        return self.redis.llen(self.queue_key)

