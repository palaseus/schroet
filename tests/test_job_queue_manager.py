"""
Tests for JobQueueManager Module

This module contains comprehensive unit tests for the JobQueueManager class,
covering job submission, status management, persistence, and statistics.
"""

import unittest
import tempfile
import os
import json
import time
from datetime import datetime
from scheduler.job_queue_manager import JobQueueManager, JobStatus


class TestJobQueueManager(unittest.TestCase):
    """Test cases for JobQueueManager."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary file for testing
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        
        # Test configuration
        self.config = {
            'queue_file': self.temp_file.name,
            'auto_save': False,  # Disable auto-save for testing
            'enable_statistics': True
        }
        
        # Sample experiment
        self.sample_experiment = {
            'experiment_id': 'test-experiment-1',
            'experiment_type': 'neural_network',
            'code': 'print("Hello World")',
            'parameters': {'learning_rate': 0.01},
            'metadata': {'test': True}
        }
        
        # Initialize manager
        self.manager = JobQueueManager(self.config)
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Remove temporary file
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_initialization(self):
        """Test JobQueueManager initialization."""
        self.assertIsInstance(self.manager, JobQueueManager)
        self.assertEqual(self.manager.config['queue_file'], self.temp_file.name)
        self.assertFalse(self.manager.config['auto_save'])
        self.assertEqual(len(self.manager.jobs), 0)
        self.assertEqual(self.manager.job_counter, 0)
    
    def test_submit_job(self):
        """Test job submission."""
        job_id = self.manager.submit_job(self.sample_experiment, priority=0.8)
        
        # Check job ID format
        self.assertIsInstance(job_id, str)
        self.assertEqual(len(job_id), 36)  # UUID length
        
        # Check job exists
        job = self.manager.get_job(job_id)
        self.assertIsNotNone(job)
        self.assertEqual(job['job_id'], job_id)
        self.assertEqual(job['status'], JobStatus.PENDING.value)
        self.assertEqual(job['priority'], 0.8)
        self.assertEqual(job['experiment'], self.sample_experiment)
        self.assertIsNotNone(job['submission_time'])
        self.assertIsNone(job['start_time'])
        self.assertIsNone(job['end_time'])
        self.assertEqual(job['retry_count'], 0)
    
    def test_submit_job_with_metadata(self):
        """Test job submission with custom metadata."""
        metadata = {'custom': 'value', 'priority_level': 'high'}
        job_id = self.manager.submit_job(self.sample_experiment, priority=0.9, metadata=metadata)
        
        job = self.manager.get_job(job_id)
        self.assertEqual(job['metadata'], metadata)
    
    def test_priority_validation(self):
        """Test priority score validation."""
        # Test valid priorities
        job_id1 = self.manager.submit_job(self.sample_experiment, priority=0.0)
        job_id2 = self.manager.submit_job(self.sample_experiment, priority=1.0)
        job_id3 = self.manager.submit_job(self.sample_experiment, priority=0.5)
        
        self.assertEqual(self.manager.get_job(job_id1)['priority'], 0.0)
        self.assertEqual(self.manager.get_job(job_id2)['priority'], 1.0)
        self.assertEqual(self.manager.get_job(job_id3)['priority'], 0.5)
        
        # Test invalid priorities (should be clamped)
        job_id4 = self.manager.submit_job(self.sample_experiment, priority=-0.5)
        job_id5 = self.manager.submit_job(self.sample_experiment, priority=1.5)
        
        self.assertEqual(self.manager.get_job(job_id4)['priority'], 0.0)
        self.assertEqual(self.manager.get_job(job_id5)['priority'], 1.0)
    
    def test_get_job(self):
        """Test job retrieval."""
        job_id = self.manager.submit_job(self.sample_experiment)
        
        # Test existing job
        job = self.manager.get_job(job_id)
        self.assertIsNotNone(job)
        self.assertEqual(job['job_id'], job_id)
        
        # Test non-existing job
        non_existing_job = self.manager.get_job('non-existing-id')
        self.assertIsNone(non_existing_job)
    
    def test_update_job_status(self):
        """Test job status updates."""
        job_id = self.manager.submit_job(self.sample_experiment)
        
        # Test status update to RUNNING
        result = self.manager.update_job_status(job_id, JobStatus.RUNNING)
        self.assertTrue(result)
        
        job = self.manager.get_job(job_id)
        self.assertEqual(job['status'], JobStatus.RUNNING.value)
        self.assertIsNotNone(job['start_time'])
        
        # Test status update to COMPLETED
        execution_result = {'fitness_score': 0.8, 'novelty_score': 0.6}
        result = self.manager.update_job_status(job_id, JobStatus.COMPLETED, result=execution_result)
        self.assertTrue(result)
        
        job = self.manager.get_job(job_id)
        self.assertEqual(job['status'], JobStatus.COMPLETED.value)
        self.assertIsNotNone(job['end_time'])
        self.assertIsNotNone(job['execution_time'])
        self.assertEqual(job['result'], execution_result)
    
    def test_update_job_status_with_error(self):
        """Test job status update with error."""
        job_id = self.manager.submit_job(self.sample_experiment)
        
        error_message = "Execution failed due to timeout"
        result = self.manager.update_job_status(job_id, JobStatus.FAILED, error=error_message)
        self.assertTrue(result)
        
        job = self.manager.get_job(job_id)
        self.assertEqual(job['status'], JobStatus.FAILED.value)
        self.assertEqual(job['error'], error_message)
    
    def test_update_job_status_invalid(self):
        """Test invalid job status updates."""
        job_id = self.manager.submit_job(self.sample_experiment)
        
        # Test invalid status string
        result = self.manager.update_job_status(job_id, "INVALID_STATUS")
        self.assertFalse(result)
        
        # Test non-existing job
        result = self.manager.update_job_status('non-existing-id', JobStatus.RUNNING)
        self.assertFalse(result)
    
    def test_get_jobs_by_status(self):
        """Test getting jobs by status."""
        # Submit multiple jobs
        job_id1 = self.manager.submit_job(self.sample_experiment, priority=0.1)
        job_id2 = self.manager.submit_job(self.sample_experiment, priority=0.2)
        job_id3 = self.manager.submit_job(self.sample_experiment, priority=0.3)
        
        # Update some jobs to different statuses
        self.manager.update_job_status(job_id1, JobStatus.RUNNING)
        self.manager.update_job_status(job_id2, JobStatus.COMPLETED)
        
        # Test getting jobs by status
        pending_jobs = self.manager.get_jobs_by_status(JobStatus.PENDING)
        running_jobs = self.manager.get_jobs_by_status(JobStatus.RUNNING)
        completed_jobs = self.manager.get_jobs_by_status(JobStatus.COMPLETED)
        
        self.assertEqual(len(pending_jobs), 1)
        self.assertEqual(len(running_jobs), 1)
        self.assertEqual(len(completed_jobs), 1)
        
        self.assertEqual(pending_jobs[0]['job_id'], job_id3)
        self.assertEqual(running_jobs[0]['job_id'], job_id1)
        self.assertEqual(completed_jobs[0]['job_id'], job_id2)
    
    def test_get_jobs_by_status_string(self):
        """Test getting jobs by status using string."""
        job_id = self.manager.submit_job(self.sample_experiment)
        
        pending_jobs = self.manager.get_jobs_by_status("PENDING")
        self.assertEqual(len(pending_jobs), 1)
        self.assertEqual(pending_jobs[0]['job_id'], job_id)
        
        # Test invalid status string
        invalid_jobs = self.manager.get_jobs_by_status("INVALID")
        self.assertEqual(len(invalid_jobs), 0)
    
    def test_convenience_methods(self):
        """Test convenience methods for getting jobs by status."""
        job_id1 = self.manager.submit_job(self.sample_experiment)
        job_id2 = self.manager.submit_job(self.sample_experiment)
        
        self.manager.update_job_status(job_id1, JobStatus.RUNNING)
        self.manager.update_job_status(job_id2, JobStatus.COMPLETED)
        
        pending_jobs = self.manager.get_pending_jobs()
        running_jobs = self.manager.get_running_jobs()
        completed_jobs = self.manager.get_completed_jobs()
        failed_jobs = self.manager.get_failed_jobs()
        
        self.assertEqual(len(pending_jobs), 0)
        self.assertEqual(len(running_jobs), 1)
        self.assertEqual(len(completed_jobs), 1)
        self.assertEqual(len(failed_jobs), 0)
    
    def test_cancel_job(self):
        """Test job cancellation."""
        job_id = self.manager.submit_job(self.sample_experiment)
        
        # Cancel pending job
        result = self.manager.cancel_job(job_id)
        self.assertTrue(result)
        
        job = self.manager.get_job(job_id)
        self.assertEqual(job['status'], JobStatus.CANCELLED.value)
        
        # Test cancel non-existing job
        result = self.manager.cancel_job('non-existing-id')
        self.assertFalse(result)
    
    def test_cancel_job_invalid_status(self):
        """Test cancel job with invalid status."""
        job_id = self.manager.submit_job(self.sample_experiment)
        self.manager.update_job_status(job_id, JobStatus.COMPLETED)
        
        # Try to cancel completed job
        result = self.manager.cancel_job(job_id)
        self.assertFalse(result)
        
        job = self.manager.get_job(job_id)
        self.assertEqual(job['status'], JobStatus.COMPLETED.value)  # Should remain unchanged
    
    def test_retry_job(self):
        """Test job retry functionality."""
        job_id = self.manager.submit_job(self.sample_experiment)
        self.manager.update_job_status(job_id, JobStatus.FAILED)
        
        # Retry failed job
        result = self.manager.retry_job(job_id)
        self.assertTrue(result)
        
        job = self.manager.get_job(job_id)
        self.assertEqual(job['status'], JobStatus.PENDING.value)
        self.assertEqual(job['retry_count'], 1)
        self.assertIsNone(job['start_time'])
        self.assertIsNone(job['end_time'])
        self.assertIsNone(job['result'])
        self.assertIsNone(job['error'])
    
    def test_retry_job_invalid_status(self):
        """Test retry job with invalid status."""
        job_id = self.manager.submit_job(self.sample_experiment)
        
        # Try to retry pending job
        result = self.manager.retry_job(job_id)
        self.assertFalse(result)
        
        job = self.manager.get_job(job_id)
        self.assertEqual(job['status'], JobStatus.PENDING.value)  # Should remain unchanged
    
    def test_retry_job_max_retries(self):
        """Test retry job with max retries exceeded."""
        job_id = self.manager.submit_job(self.sample_experiment)
        
        # Set max retries to 1
        job = self.manager.get_job(job_id)
        job['max_retries'] = 1
        
        # Fail and retry once
        self.manager.update_job_status(job_id, JobStatus.FAILED)
        result = self.manager.retry_job(job_id)
        self.assertTrue(result)
        
        # Fail again and try to retry (should fail due to max retries)
        self.manager.update_job_status(job_id, JobStatus.FAILED)
        result = self.manager.retry_job(job_id)
        self.assertFalse(result)
    
    def test_save_and_load_queue(self):
        """Test queue persistence."""
        # Submit some jobs
        job_id1 = self.manager.submit_job(self.sample_experiment, priority=0.1)
        job_id2 = self.manager.submit_job(self.sample_experiment, priority=0.2)
        
        # Update one job status
        self.manager.update_job_status(job_id1, JobStatus.RUNNING)
        
        # Save queue
        result = self.manager.save_queue()
        self.assertTrue(result)
        
        # Create new manager and load queue
        new_manager = JobQueueManager(self.config)
        
        # Verify loaded data
        self.assertEqual(len(new_manager.jobs), 2)
        self.assertEqual(new_manager.job_counter, 2)
        
        # Check specific jobs
        job1 = new_manager.get_job(job_id1)
        job2 = new_manager.get_job(job_id2)
        
        self.assertIsNotNone(job1)
        self.assertIsNotNone(job2)
        self.assertEqual(job1['status'], JobStatus.RUNNING.value)
        self.assertEqual(job2['status'], JobStatus.PENDING.value)
    
    def test_load_queue_nonexistent_file(self):
        """Test loading queue from non-existent file."""
        # Create manager with non-existent file
        config = {'queue_file': 'non_existent_file.json'}
        manager = JobQueueManager(config)
        
        # Should not raise error and should have empty queue
        self.assertEqual(len(manager.jobs), 0)
        self.assertEqual(manager.job_counter, 0)
    
    def test_get_queue_statistics(self):
        """Test queue statistics generation."""
        # Submit jobs with different statuses
        job_id1 = self.manager.submit_job(self.sample_experiment, priority=0.1)
        job_id2 = self.manager.submit_job(self.sample_experiment, priority=0.2)
        job_id3 = self.manager.submit_job(self.sample_experiment, priority=0.3)
        
        # Update job statuses
        self.manager.update_job_status(job_id1, JobStatus.RUNNING)
        self.manager.update_job_status(job_id2, JobStatus.COMPLETED)
        self.manager.update_job_status(job_id3, JobStatus.FAILED)
        
        # Get statistics
        stats = self.manager.get_queue_statistics()
        
        # Verify statistics
        self.assertEqual(stats['total_jobs'], 3)
        self.assertEqual(stats['status_counts']['pending'], 0)
        self.assertEqual(stats['status_counts']['running'], 1)
        self.assertEqual(stats['status_counts']['completed'], 1)
        self.assertEqual(stats['status_counts']['failed'], 1)
        self.assertEqual(stats['status_counts']['cancelled'], 0)
        
        # Check internal statistics
        self.assertEqual(stats['statistics']['total_submitted'], 3)
        self.assertEqual(stats['statistics']['total_completed'], 1)
        self.assertEqual(stats['statistics']['total_failed'], 1)
    
    def test_get_queue_statistics_disabled(self):
        """Test queue statistics when disabled."""
        config = {**self.config, 'enable_statistics': False}
        manager = JobQueueManager(config)
        
        manager.submit_job(self.sample_experiment)
        stats = manager.get_queue_statistics()
        
        self.assertEqual(stats, {})
    
    def test_cleanup_old_jobs(self):
        """Test cleanup of old jobs."""
        # Submit and complete a job
        job_id = self.manager.submit_job(self.sample_experiment)
        self.manager.update_job_status(job_id, JobStatus.COMPLETED)
        
        # Manually set end_time to be old
        job = self.manager.get_job(job_id)
        old_time = datetime.now().timestamp() - 100000  # Very old
        job['end_time'] = datetime.fromtimestamp(old_time).isoformat()
        
        # Cleanup old jobs
        cleaned_count = self.manager.cleanup_old_jobs(max_age_seconds=1000)
        
        self.assertEqual(cleaned_count, 1)
        self.assertEqual(len(self.manager.jobs), 0)
    
    def test_cleanup_old_jobs_no_cleanup_needed(self):
        """Test cleanup when no jobs need cleaning."""
        job_id = self.manager.submit_job(self.sample_experiment)
        self.manager.update_job_status(job_id, JobStatus.COMPLETED)
        
        # Cleanup with very large age threshold
        cleaned_count = self.manager.cleanup_old_jobs(max_age_seconds=1)
        
        self.assertEqual(cleaned_count, 0)
        self.assertEqual(len(self.manager.jobs), 1)
    
    def test_execution_time_calculation(self):
        """Test execution time calculation."""
        job_id = self.manager.submit_job(self.sample_experiment)
        
        # Start job
        self.manager.update_job_status(job_id, JobStatus.RUNNING)
        
        # Wait a bit
        time.sleep(0.1)
        
        # Complete job
        self.manager.update_job_status(job_id, JobStatus.COMPLETED)
        
        job = self.manager.get_job(job_id)
        self.assertIsNotNone(job['execution_time'])
        self.assertGreater(job['execution_time'], 0.05)  # Should be at least 0.05 seconds
    
    def test_statistics_update(self):
        """Test internal statistics updates."""
        # Submit jobs
        job_id1 = self.manager.submit_job(self.sample_experiment)
        job_id2 = self.manager.submit_job(self.sample_experiment)
        
        # Complete one job
        self.manager.update_job_status(job_id1, JobStatus.COMPLETED)
        
        # Fail another job
        self.manager.update_job_status(job_id2, JobStatus.FAILED)
        
        # Check statistics
        stats = self.manager.statistics
        self.assertEqual(stats['total_submitted'], 2)
        self.assertEqual(stats['total_completed'], 1)
        self.assertEqual(stats['total_failed'], 1)
        self.assertEqual(stats['total_cancelled'], 0)
    
    def test_edge_cases(self):
        """Test edge cases and error conditions."""
        # Test empty experiment
        job_id = self.manager.submit_job({})
        self.assertIsNotNone(job_id)
        
        # Test None experiment
        job_id = self.manager.submit_job(None)
        self.assertIsNotNone(job_id)
        
        # Test very large priority
        job_id = self.manager.submit_job(self.sample_experiment, priority=999)
        job = self.manager.get_job(job_id)
        self.assertEqual(job['priority'], 1.0)  # Should be clamped
        
        # Test very small priority
        job_id = self.manager.submit_job(self.sample_experiment, priority=-999)
        job = self.manager.get_job(job_id)
        self.assertEqual(job['priority'], 0.0)  # Should be clamped


if __name__ == '__main__':
    unittest.main()
