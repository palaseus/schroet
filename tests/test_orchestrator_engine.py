"""
Tests for OrchestratorEngine Module

This module contains comprehensive unit tests for the OrchestratorEngine class,
covering experiment submission, scheduling, status monitoring, and statistics.
"""

import unittest
import time
import threading
import tempfile
import os
from unittest.mock import Mock, patch
from datetime import datetime
from scheduler.orchestrator_engine import OrchestratorEngine


class TestOrchestratorEngine(unittest.TestCase):
    """Test cases for OrchestratorEngine."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock Layer 1 CoreEngine
        self.mock_core_engine = Mock()
        self.mock_core_engine.execute_code.return_value = {
            'success': True,
            'output': 'Test output',
            'execution_time': 0.1,
            'metrics': {}
        }
        
        # Mock Layer 3 EvaluationEngine
        self.mock_evaluation_engine = Mock()
        self.mock_evaluation_engine.evaluate.return_value = {
            'fitness_score': 0.8,
            'novelty_score': 0.6,
            'evaluation_status': 'success'
        }
        
        # Test configuration
        self.config = {
            'execution_mode': 'sequential',
            'max_concurrent_jobs': 1,
            'max_memory_mb': 100,
            'max_cpu_percent': 50,
            'priority_strategy': 'balanced',
            'scheduler_poll_interval': 0.1,  # Fast polling for tests
            'enable_auto_scheduling': True,
            'enable_statistics': True,
            'enable_resource_tracking': True,
            'job_timeout': 30
        }
        
        # Create temporary file for queue persistence
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.config['queue_persistence_file'] = self.temp_file.name
        
        # Initialize orchestrator
        self.orchestrator = OrchestratorEngine(
            self.mock_core_engine,
            self.mock_evaluation_engine,
            self.config
        )
        
        # Sample experiment
        self.sample_experiment = {
            'experiment_id': 'test-experiment-1',
            'experiment_type': 'neural_network',
            'code': 'print("Hello World")',
            'parameters': {'learning_rate': 0.01},
            'metadata': {'test': True}
        }
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.orchestrator.cleanup()
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_initialization(self):
        """Test OrchestratorEngine initialization."""
        self.assertIsInstance(self.orchestrator, OrchestratorEngine)
        self.assertEqual(self.orchestrator.core_engine, self.mock_core_engine)
        self.assertEqual(self.orchestrator.evaluation_engine, self.mock_evaluation_engine)
        self.assertFalse(self.orchestrator.is_running)
        self.assertIsNotNone(self.orchestrator.job_queue)
        self.assertIsNotNone(self.orchestrator.priority_scheduler)
        self.assertIsNotNone(self.orchestrator.parallel_executor)
    
    def test_submit_experiment(self):
        """Test experiment submission."""
        job_id = self.orchestrator.submit_experiment(self.sample_experiment)
        
        # Verify job ID format
        self.assertIsInstance(job_id, str)
        self.assertEqual(len(job_id), 36)  # UUID length
        
        # Verify job exists in queue
        job = self.orchestrator.job_queue.get_job(job_id)
        self.assertIsNotNone(job)
        self.assertEqual(job['experiment'], self.sample_experiment)
        
        # Verify statistics updated
        stats = self.orchestrator.get_orchestrator_statistics()
        self.assertEqual(stats['total_submitted'], 1)
    
    def test_submit_experiment_with_priority(self):
        """Test experiment submission with custom priority."""
        custom_priority = 0.9
        job_id = self.orchestrator.submit_experiment(
            self.sample_experiment, 
            priority=custom_priority
        )
        
        job = self.orchestrator.job_queue.get_job(job_id)
        self.assertEqual(job['priority'], custom_priority)
    
    def test_submit_experiment_with_metadata(self):
        """Test experiment submission with metadata."""
        metadata = {'custom': 'value', 'priority_level': 'high'}
        job_id = self.orchestrator.submit_experiment(
            self.sample_experiment,
            metadata=metadata
        )
        
        job = self.orchestrator.job_queue.get_job(job_id)
        self.assertEqual(job['metadata'], metadata)
    
    def test_start_scheduler(self):
        """Test scheduler start."""
        result = self.orchestrator.start_scheduler()
        
        self.assertTrue(result)
        self.assertTrue(self.orchestrator.is_running)
        self.assertIsNotNone(self.orchestrator.scheduler_thread)
        self.assertTrue(self.orchestrator.scheduler_thread.is_alive())
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
    
    def test_start_scheduler_already_running(self):
        """Test starting scheduler when already running."""
        self.orchestrator.start_scheduler()
        
        # Try to start again
        result = self.orchestrator.start_scheduler()
        
        self.assertFalse(result)
        
        # Cleanup
        self.orchestrator.stop_scheduler()
    
    def test_stop_scheduler(self):
        """Test scheduler stop."""
        self.orchestrator.start_scheduler()
        
        result = self.orchestrator.stop_scheduler()
        
        self.assertTrue(result)
        self.assertFalse(self.orchestrator.is_running)
    
    def test_stop_scheduler_not_running(self):
        """Test stopping scheduler when not running."""
        result = self.orchestrator.stop_scheduler()
        self.assertFalse(result)
    
    def test_get_job_status(self):
        """Test getting job status."""
        job_id = self.orchestrator.submit_experiment(self.sample_experiment)
        
        status = self.orchestrator.get_job_status(job_id)
        
        self.assertIsNotNone(status)
        self.assertEqual(status['job_id'], job_id)
        self.assertEqual(status['status'], 'PENDING')
        self.assertEqual(status['experiment_id'], 'test-experiment-1')
        self.assertEqual(status['experiment_type'], 'neural_network')
        self.assertIn('priority', status)
        self.assertIn('submission_time', status)
    
    def test_get_job_status_nonexistent(self):
        """Test getting status of non-existent job."""
        status = self.orchestrator.get_job_status('non-existent-job-id')
        self.assertIsNone(status)
    
    def test_get_orchestrator_statistics(self):
        """Test getting orchestrator statistics."""
        # Submit some experiments
        job_id1 = self.orchestrator.submit_experiment(self.sample_experiment)
        job_id2 = self.orchestrator.submit_experiment(self.sample_experiment)
        
        stats = self.orchestrator.get_orchestrator_statistics()
        
        # Verify statistics structure
        self.assertIn('total_submitted', stats)
        self.assertIn('total_scheduled', stats)
        self.assertIn('total_executed', stats)
        self.assertIn('total_completed', stats)
        self.assertIn('total_failed', stats)
        self.assertIn('total_cancelled', stats)
        self.assertIn('average_queue_time', stats)
        self.assertIn('average_execution_time', stats)
        self.assertIn('scheduling_rate', stats)
        self.assertIn('execution_rate', stats)
        self.assertIn('completion_rate', stats)
        self.assertIn('job_queue_stats', stats)
        self.assertIn('execution_stats', stats)
        self.assertIn('resource_usage', stats)
        self.assertIn('is_running', stats)
        self.assertIn('config', stats)
        
        # Verify values
        self.assertEqual(stats['total_submitted'], 2)
        self.assertFalse(stats['is_running'])
    
    def test_export_state(self):
        """Test state export."""
        # Submit an experiment
        self.orchestrator.submit_experiment(self.sample_experiment)
        
        # Export state
        export_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        export_file.close()
        
        result = self.orchestrator.export_state(export_file.name)
        
        self.assertTrue(result)
        self.assertTrue(os.path.exists(export_file.name))
        
        # Verify file content
        import json
        with open(export_file.name, 'r') as f:
            state = json.load(f)
        
        self.assertIn('config', state)
        self.assertIn('orchestrator_stats', state)
        self.assertIn('job_queue_stats', state)
        self.assertIn('execution_stats', state)
        self.assertIn('export_timestamp', state)
        
        # Cleanup
        os.unlink(export_file.name)
    
    def test_import_state(self):
        """Test state import."""
        # Create test state file
        test_state = {
            'orchestrator_stats': {
                'total_submitted': 5,
                'total_completed': 3
            }
        }
        
        import json
        state_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        json.dump(test_state, state_file)
        state_file.close()
        
        # Import state
        result = self.orchestrator.import_state(state_file.name)
        
        self.assertTrue(result)
        
        # Verify statistics were updated
        stats = self.orchestrator.get_orchestrator_statistics()
        self.assertEqual(stats['total_submitted'], 5)
        self.assertEqual(stats['total_completed'], 3)
        
        # Cleanup
        os.unlink(state_file.name)
    
    def test_generate_orchestration_report(self):
        """Test orchestration report generation."""
        # Submit some experiments
        self.orchestrator.submit_experiment(self.sample_experiment)
        
        report = self.orchestrator.generate_orchestration_report()
        
        # Verify report structure
        self.assertIn('report_timestamp', report)
        self.assertIn('summary', report)
        self.assertIn('performance_metrics', report)
        self.assertIn('resource_utilization', report)
        self.assertIn('queue_status', report)
        self.assertIn('execution_status', report)
        self.assertIn('configuration', report)
        self.assertIn('recommendations', report)
        
        # Verify summary
        summary = report['summary']
        self.assertIn('total_experiments_submitted', summary)
        self.assertIn('total_experiments_completed', summary)
        self.assertIn('total_experiments_failed', summary)
        self.assertIn('success_rate', summary)
        self.assertIn('average_execution_time', summary)
        self.assertIn('uptime_hours', summary)
        
        # Verify recommendations
        self.assertIsInstance(report['recommendations'], list)
    
    def test_cancel_job(self):
        """Test job cancellation."""
        job_id = self.orchestrator.submit_experiment(self.sample_experiment)
        
        result = self.orchestrator.cancel_job(job_id)
        
        self.assertTrue(result)
        
        # Verify job was cancelled
        job = self.orchestrator.job_queue.get_job(job_id)
        self.assertEqual(job['status'], 'CANCELLED')
        
        # Verify statistics updated
        stats = self.orchestrator.get_orchestrator_statistics()
        self.assertEqual(stats['total_cancelled'], 1)
    
    def test_cancel_job_nonexistent(self):
        """Test cancelling non-existent job."""
        result = self.orchestrator.cancel_job('non-existent-job-id')
        self.assertFalse(result)
    
    def test_retry_job(self):
        """Test job retry."""
        job_id = self.orchestrator.submit_experiment(self.sample_experiment)
        
        # Mark job as failed
        self.orchestrator.job_queue.update_job_status(job_id, 'FAILED')
        
        # Retry job
        result = self.orchestrator.retry_job(job_id)
        
        self.assertTrue(result)
        
        # Verify job status reset
        job = self.orchestrator.job_queue.get_job(job_id)
        self.assertEqual(job['status'], 'PENDING')
        self.assertEqual(job['retry_count'], 1)
    
    def test_retry_job_not_failed(self):
        """Test retrying job that is not failed."""
        job_id = self.orchestrator.submit_experiment(self.sample_experiment)
        
        # Try to retry pending job
        result = self.orchestrator.retry_job(job_id)
        
        self.assertFalse(result)
    
    def test_scheduler_execution(self):
        """Test automatic scheduler execution."""
        # Submit experiment
        job_id = self.orchestrator.submit_experiment(self.sample_experiment)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(0.5)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify job was executed
        job = self.orchestrator.job_queue.get_job(job_id)
        self.assertIn(job['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
        
        # Verify statistics
        stats = self.orchestrator.get_orchestrator_statistics()
        self.assertGreater(stats['scheduler_runs'], 0)
    
    def test_scheduler_with_multiple_jobs(self):
        """Test scheduler with multiple jobs."""
        # Submit multiple experiments
        job_ids = []
        for i in range(3):
            experiment = {**self.sample_experiment, 'experiment_id': f'test-exp-{i}'}
            job_id = self.orchestrator.submit_experiment(experiment)
            job_ids.append(job_id)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(1.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify all jobs were processed
        for job_id in job_ids:
            job = self.orchestrator.job_queue.get_job(job_id)
            self.assertIn(job['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
    
    def test_scheduler_threaded_mode(self):
        """Test scheduler in threaded mode."""
        # Update config for threaded mode
        self.orchestrator.config['execution_mode'] = 'threaded'
        self.orchestrator.config['max_concurrent_jobs'] = 2
        
        # Submit multiple experiments
        job_ids = []
        for i in range(3):
            experiment = {**self.sample_experiment, 'experiment_id': f'threaded-exp-{i}'}
            job_id = self.orchestrator.submit_experiment(experiment)
            job_ids.append(job_id)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(1.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify jobs were processed
        for job_id in job_ids:
            job = self.orchestrator.job_queue.get_job(job_id)
            self.assertIn(job['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
    
    def test_edge_cases(self):
        """Test edge cases and error conditions."""
        # Test with None experiment
        job_id = self.orchestrator.submit_experiment(None)
        self.assertIsNotNone(job_id)
        
        # Test with empty experiment
        job_id = self.orchestrator.submit_experiment({})
        self.assertIsNotNone(job_id)
        
        # Test invalid priority
        job_id = self.orchestrator.submit_experiment(self.sample_experiment, priority=999)
        job = self.orchestrator.job_queue.get_job(job_id)
        self.assertEqual(job['priority'], 1.0)  # Should be clamped
        
        # Test negative priority
        job_id = self.orchestrator.submit_experiment(self.sample_experiment, priority=-999)
        job = self.orchestrator.job_queue.get_job(job_id)
        self.assertEqual(job['priority'], 0.0)  # Should be clamped
    
    def test_custom_config(self):
        """Test OrchestratorEngine with custom configuration."""
        custom_config = {
            'execution_mode': 'threaded',
            'max_concurrent_jobs': 3,
            'priority_strategy': 'fitness_focused',
            'scheduler_poll_interval': 0.5,
            'enable_auto_scheduling': False
        }
        
        custom_orchestrator = OrchestratorEngine(
            self.mock_core_engine,
            self.mock_evaluation_engine,
            custom_config
        )
        
        self.assertEqual(custom_orchestrator.config['execution_mode'], 'threaded')
        self.assertEqual(custom_orchestrator.config['max_concurrent_jobs'], 3)
        self.assertEqual(custom_orchestrator.config['priority_strategy'], 'fitness_focused')
        self.assertEqual(custom_orchestrator.config['scheduler_poll_interval'], 0.5)
        self.assertFalse(custom_orchestrator.config['enable_auto_scheduling'])
        
        custom_orchestrator.cleanup()
    
    def test_cleanup(self):
        """Test cleanup functionality."""
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Submit some jobs
        self.orchestrator.submit_experiment(self.sample_experiment)
        
        # Cleanup
        self.orchestrator.cleanup()
        
        # Verify scheduler stopped
        self.assertFalse(self.orchestrator.is_running)
        
        # Verify queue was saved
        self.assertTrue(os.path.exists(self.temp_file.name))


if __name__ == '__main__':
    unittest.main()
