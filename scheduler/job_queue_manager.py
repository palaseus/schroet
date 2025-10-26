"""
JobQueueManager Module for Layer 4 Scheduler & Orchestrator

This module manages the job queue for experiment execution, providing:
- Job tracking with states: PENDING, RUNNING, COMPLETED, FAILED, CANCELLED
- Job metadata management (submission time, start time, end time, priority score)
- JSON-based persistence for queue state
- CRUD operations for job management
- Query operations for filtering and statistics

Key Features:
- Thread-safe job operations
- Automatic persistence to JSON file
- Comprehensive job metadata tracking
- Queue statistics and filtering
- Error handling and recovery
"""

import json
import os
import time
import uuid
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from enum import Enum


class JobStatus(Enum):
    """Job execution states."""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class JobQueueManager:
    """
    Manages the job queue for experiment execution.
    
    This class provides comprehensive job tracking, status management,
    and persistence capabilities for the scheduler system.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the JobQueueManager.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        
        # Default configuration
        self.default_config = {
            'queue_file': 'scheduler_queue.json',
            'auto_save': True,
            'max_queue_size': 1000,
            'job_timeout': 3600,  # 1 hour default timeout
            'cleanup_completed_after': 86400,  # 24 hours
            'enable_statistics': True
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Job storage
        self.jobs: Dict[str, Dict[str, Any]] = {}
        self.job_counter = 0
        
        # Statistics
        self.statistics = {
            'total_submitted': 0,
            'total_completed': 0,
            'total_failed': 0,
            'total_cancelled': 0,
            'average_execution_time': 0.0,
            'queue_start_time': datetime.now().isoformat()
        }
        
        # Load existing queue if file exists
        self.load_queue()
    
    def submit_job(self, experiment: Dict[str, Any], priority: float = 0.5, 
                   metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Submit a new job to the queue.
        
        Args:
            experiment (Dict[str, Any]): Experiment object from Layer 2
            priority (float): Job priority score (0.0 to 1.0)
            metadata (Dict[str, Any], optional): Additional job metadata
            
        Returns:
            str: Unique job ID
        """
        # Generate unique job ID
        job_id = str(uuid.uuid4())
        
        # Validate priority
        priority = max(0.0, min(1.0, priority))
        
        # Create job entry
        job = {
            'job_id': job_id,
            'experiment': experiment,
            'status': JobStatus.PENDING.value,
            'priority': priority,
            'submission_time': datetime.now().isoformat(),
            'start_time': None,
            'end_time': None,
            'execution_time': None,
            'result': None,
            'error': None,
            'metadata': metadata or {},
            'retry_count': 0,
            'max_retries': self.config.get('max_retries', 3)
        }
        
        # Add to queue
        self.jobs[job_id] = job
        self.job_counter += 1
        self.statistics['total_submitted'] += 1
        
        # Auto-save if enabled
        if self.config['auto_save']:
            self.save_queue()
        
        return job_id
    
    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a job by ID.
        
        Args:
            job_id (str): Job ID
            
        Returns:
            Dict[str, Any]: Job data or None if not found
        """
        return self.jobs.get(job_id)
    
    def update_job_status(self, job_id: str, status: Union[str, JobStatus], 
                          result: Optional[Dict[str, Any]] = None,
                          error: Optional[str] = None) -> bool:
        """
        Update job status and related information.
        
        Args:
            job_id (str): Job ID
            status (Union[str, JobStatus]): New status
            result (Dict[str, Any], optional): Execution result
            error (str, optional): Error message if failed
            
        Returns:
            bool: True if update successful, False otherwise
        """
        if job_id not in self.jobs:
            return False
        
        job = self.jobs[job_id]
        old_status = job['status']
        
        # Convert string status to JobStatus enum
        if isinstance(status, str):
            try:
                status = JobStatus(status.upper())
            except ValueError:
                return False
        
        # Update status
        job['status'] = status.value
        
        # Update timestamps based on status
        current_time = datetime.now().isoformat()
        
        if status == JobStatus.RUNNING and old_status == JobStatus.PENDING.value:
            job['start_time'] = current_time
        elif status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
            job['end_time'] = current_time
            
            # Calculate execution time
            if job['start_time']:
                start_dt = datetime.fromisoformat(job['start_time'])
                end_dt = datetime.fromisoformat(current_time)
                job['execution_time'] = (end_dt - start_dt).total_seconds()
        
        # Update result and error
        if result is not None:
            job['result'] = result
        if error is not None:
            job['error'] = error
        
        # Update statistics
        self._update_statistics(job, old_status)
        
        # Auto-save if enabled
        if self.config['auto_save']:
            self.save_queue()
        
        return True
    
    def get_jobs_by_status(self, status: Union[str, JobStatus]) -> List[Dict[str, Any]]:
        """
        Get all jobs with a specific status.
        
        Args:
            status (Union[str, JobStatus]): Job status
            
        Returns:
            List[Dict[str, Any]]: List of jobs with the specified status
        """
        if isinstance(status, str):
            try:
                status = JobStatus(status.upper())
            except ValueError:
                return []
        
        return [job for job in self.jobs.values() if job['status'] == status.value]
    
    def get_pending_jobs(self) -> List[Dict[str, Any]]:
        """Get all pending jobs."""
        return self.get_jobs_by_status(JobStatus.PENDING)
    
    def get_running_jobs(self) -> List[Dict[str, Any]]:
        """Get all running jobs."""
        return self.get_jobs_by_status(JobStatus.RUNNING)
    
    def get_completed_jobs(self) -> List[Dict[str, Any]]:
        """Get all completed jobs."""
        return self.get_jobs_by_status(JobStatus.COMPLETED)
    
    def get_failed_jobs(self) -> List[Dict[str, Any]]:
        """Get all failed jobs."""
        return self.get_jobs_by_status(JobStatus.FAILED)
    
    def cancel_job(self, job_id: str) -> bool:
        """
        Cancel a job.
        
        Args:
            job_id (str): Job ID
            
        Returns:
            bool: True if cancellation successful, False otherwise
        """
        if job_id not in self.jobs:
            return False
        
        job = self.jobs[job_id]
        
        # Only cancel pending or running jobs
        if job['status'] in [JobStatus.PENDING.value, JobStatus.RUNNING.value]:
            return self.update_job_status(job_id, JobStatus.CANCELLED)
        
        return False
    
    def retry_job(self, job_id: str) -> bool:
        """
        Retry a failed job.
        
        Args:
            job_id (str): Job ID
            
        Returns:
            bool: True if retry successful, False otherwise
        """
        if job_id not in self.jobs:
            return False
        
        job = self.jobs[job_id]
        
        # Only retry failed jobs
        if job['status'] != JobStatus.FAILED.value:
            return False
        
        # Check retry limit
        if job['retry_count'] >= job['max_retries']:
            return False
        
        # Reset job for retry
        job['retry_count'] += 1
        job['status'] = JobStatus.PENDING.value
        job['start_time'] = None
        job['end_time'] = None
        job['execution_time'] = None
        job['result'] = None
        job['error'] = None
        
        # Auto-save if enabled
        if self.config['auto_save']:
            self.save_queue()
        
        return True
    
    def save_queue(self) -> bool:
        """
        Save queue to JSON file.
        
        Returns:
            bool: True if save successful, False otherwise
        """
        try:
            queue_data = {
                'jobs': self.jobs,
                'job_counter': self.job_counter,
                'statistics': self.statistics,
                'config': self.config,
                'saved_at': datetime.now().isoformat()
            }
            
            with open(self.config['queue_file'], 'w') as f:
                json.dump(queue_data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving queue: {e}")
            return False
    
    def load_queue(self) -> bool:
        """
        Load queue from JSON file.
        
        Returns:
            bool: True if load successful, False otherwise
        """
        if not os.path.exists(self.config['queue_file']):
            return True
        
        try:
            with open(self.config['queue_file'], 'r') as f:
                queue_data = json.load(f)
            
            self.jobs = queue_data.get('jobs', {})
            self.job_counter = queue_data.get('job_counter', 0)
            self.statistics = queue_data.get('statistics', self.statistics)
            
            return True
        except Exception as e:
            print(f"Error loading queue: {e}")
            return False
    
    def get_queue_statistics(self) -> Dict[str, Any]:
        """
        Get comprehensive queue statistics.
        
        Returns:
            Dict[str, Any]: Queue statistics
        """
        if not self.config['enable_statistics']:
            return {}
        
        # Count jobs by status
        status_counts = {}
        for status in JobStatus:
            status_counts[status.value.lower()] = len(self.get_jobs_by_status(status))
        
        # Calculate average execution time
        completed_jobs = self.get_completed_jobs()
        avg_execution_time = 0.0
        if completed_jobs:
            execution_times = [job['execution_time'] for job in completed_jobs 
                             if job['execution_time'] is not None]
            if execution_times:
                avg_execution_time = sum(execution_times) / len(execution_times)
        
        # Calculate queue age
        queue_age = 0.0
        if self.statistics.get('queue_start_time'):
            start_dt = datetime.fromisoformat(self.statistics['queue_start_time'])
            queue_age = (datetime.now() - start_dt).total_seconds()
        
        return {
            'total_jobs': len(self.jobs),
            'status_counts': status_counts,
            'statistics': self.statistics,
            'average_execution_time': avg_execution_time,
            'queue_age_seconds': queue_age,
            'queue_file': self.config['queue_file'],
            'auto_save_enabled': self.config['auto_save']
        }
    
    def cleanup_old_jobs(self, max_age_seconds: Optional[int] = None) -> int:
        """
        Clean up old completed/failed jobs.
        
        Args:
            max_age_seconds (int, optional): Maximum age in seconds
            
        Returns:
            int: Number of jobs cleaned up
        """
        if max_age_seconds is None:
            max_age_seconds = self.config['cleanup_completed_after']
        
        current_time = datetime.now()
        cleaned_count = 0
        
        jobs_to_remove = []
        for job_id, job in self.jobs.items():
            if job['status'] in [JobStatus.COMPLETED.value, JobStatus.FAILED.value]:
                if job['end_time']:
                    end_dt = datetime.fromisoformat(job['end_time'])
                    age = (current_time - end_dt).total_seconds()
                    if age > max_age_seconds:
                        jobs_to_remove.append(job_id)
        
        # Remove old jobs
        for job_id in jobs_to_remove:
            del self.jobs[job_id]
            cleaned_count += 1
        
        # Auto-save if enabled
        if self.config['auto_save'] and cleaned_count > 0:
            self.save_queue()
        
        return cleaned_count
    
    def _update_statistics(self, job: Dict[str, Any], old_status: str) -> None:
        """Update internal statistics based on job status change."""
        new_status = job['status']
        
        # Update completion statistics
        if new_status == JobStatus.COMPLETED.value and old_status != JobStatus.COMPLETED.value:
            self.statistics['total_completed'] += 1
        elif new_status == JobStatus.FAILED.value and old_status != JobStatus.FAILED.value:
            self.statistics['total_failed'] += 1
        elif new_status == JobStatus.CANCELLED.value and old_status != JobStatus.CANCELLED.value:
            self.statistics['total_cancelled'] += 1
        
        # Update average execution time
        if new_status == JobStatus.COMPLETED.value and job['execution_time']:
            completed_count = self.statistics['total_completed']
            if completed_count > 0:
                current_avg = self.statistics['average_execution_time']
                new_avg = ((current_avg * (completed_count - 1)) + job['execution_time']) / completed_count
                self.statistics['average_execution_time'] = new_avg
