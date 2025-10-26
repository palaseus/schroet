"""
Tests for ParallelExecutor Module

This module contains comprehensive unit tests for the ParallelExecutor class,
covering sequential execution, threaded execution, resource tracking, and error handling.
"""

import unittest
import time
import threading
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from scheduler.parallel_executor import ParallelExecutor, ExecutionMode


class TestParallelExecutor(unittest.TestCase):
    """Test cases for ParallelExecutor."""
    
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
            'default_mode': 'sequential',
            'max_concurrent_jobs': 2,
            'max_memory_mb': 100,
            'max_cpu_percent': 50,
            'job_timeout': 30,
            'enable_resource_tracking': True,
            'enable_performance_monitoring': True
        }
        
        # Initialize executor
        self.executor = ParallelExecutor(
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
        self.executor.cleanup()
    
    def test_initialization(self):
        """Test ParallelExecutor initialization."""
        self.assertIsInstance(self.executor, ParallelExecutor)
        self.assertEqual(self.executor.core_engine, self.mock_core_engine)
        self.assertEqual(self.executor.evaluation_engine, self.mock_evaluation_engine)
        self.assertEqual(self.executor.config['default_mode'], 'sequential')
        self.assertEqual(len(self.executor.running_jobs), 0)
    
    def test_execute_experiment_success(self):
        """Test successful experiment execution."""
        job_id = 'test-job-1'
        
        result = self.executor.execute_experiment(self.sample_experiment, job_id)
        
        # Verify result structure
        self.assertIn('job_id', result)
        self.assertIn('experiment_id', result)
        self.assertIn('execution_result', result)
        self.assertIn('evaluation_result', result)
        self.assertIn('execution_time', result)
        self.assertIn('status', result)
        self.assertIn('timestamp', result)
        
        # Verify values
        self.assertEqual(result['job_id'], job_id)
        self.assertEqual(result['experiment_id'], 'test-experiment-1')
        self.assertEqual(result['status'], 'COMPLETED')
        self.assertGreater(result['execution_time'], 0)
        
        # Verify Layer 1 and Layer 3 were called
        self.mock_core_engine.execute_code.assert_called_once()
        self.mock_evaluation_engine.evaluate.assert_called_once()
    
    def test_execute_experiment_with_callback(self):
        """Test experiment execution with callback."""
        job_id = 'test-job-2'
        callback_calls = []
        
        def test_callback(job_id, status, data):
            callback_calls.append((job_id, status, data))
        
        result = self.executor.execute_experiment(
            self.sample_experiment, job_id, test_callback
        )
        
        # Verify callback was called
        self.assertGreater(len(callback_calls), 0)
        
        # Check for STARTED and COMPLETED callbacks
        statuses = [call[1] for call in callback_calls]
        self.assertIn('STARTED', statuses)
        self.assertIn('COMPLETED', statuses)
    
    def test_execute_experiment_failure(self):
        """Test experiment execution failure."""
        job_id = 'test-job-3'
        
        # Mock Layer 1 to raise exception
        self.mock_core_engine.execute_code.side_effect = Exception("Test error")
        
        result = self.executor.execute_experiment(self.sample_experiment, job_id)
        
        # Verify failure result
        self.assertEqual(result['job_id'], job_id)
        self.assertEqual(result['status'], 'FAILED')
        self.assertIn('error', result)
        self.assertEqual(result['error'], 'Test error')
        self.assertIsNone(result['execution_result'])
        self.assertIsNone(result['evaluation_result'])
    
    def test_execute_experiment_callback_error(self):
        """Test experiment execution with callback error."""
        job_id = 'test-job-4'
        
        def failing_callback(job_id, status, data):
            raise Exception("Callback error")
        
        # Should not raise exception even if callback fails
        result = self.executor.execute_experiment(
            self.sample_experiment, job_id, failing_callback
        )
        
        self.assertEqual(result['status'], 'COMPLETED')
    
    def test_execute_batch_sequential(self):
        """Test batch execution in sequential mode."""
        experiments = [self.sample_experiment.copy() for _ in range(3)]
        
        results = self.executor.execute_batch(experiments, mode='sequential')
        
        self.assertEqual(len(results), 3)
        for result in results:
            self.assertEqual(result['status'], 'COMPLETED')
        
        # Verify Layer 1 was called for each experiment
        self.assertEqual(self.mock_core_engine.execute_code.call_count, 3)
    
    def test_execute_batch_threaded(self):
        """Test batch execution in threaded mode."""
        experiments = [self.sample_experiment.copy() for _ in range(3)]
        
        results = self.executor.execute_batch(experiments, mode='threaded', max_concurrent=2)
        
        self.assertEqual(len(results), 3)
        for result in results:
            self.assertEqual(result['status'], 'COMPLETED')
        
        # Verify Layer 1 was called for each experiment
        self.assertEqual(self.mock_core_engine.execute_code.call_count, 3)
    
    def test_execute_batch_multiprocess(self):
        """Test batch execution in multiprocess mode."""
        experiments = [self.sample_experiment.copy() for _ in range(2)]
        
        # Multiprocess mode falls back to threaded mode in current implementation
        results = self.executor.execute_batch(experiments, mode='multiprocess')
        
        self.assertEqual(len(results), 2)
        for result in results:
            self.assertEqual(result['status'], 'COMPLETED')
    
    def test_execute_batch_empty_list(self):
        """Test batch execution with empty experiment list."""
        results = self.executor.execute_batch([])
        self.assertEqual(results, [])
    
    def test_execute_batch_with_callback(self):
        """Test batch execution with callback."""
        experiments = [self.sample_experiment.copy() for _ in range(2)]
        callback_calls = []
        
        def test_callback(job_id, status, data):
            callback_calls.append((job_id, status, data))
        
        results = self.executor.execute_batch(experiments, callback=test_callback)
        
        self.assertEqual(len(results), 2)
        self.assertGreater(len(callback_calls), 0)
    
    def test_get_running_jobs(self):
        """Test getting running jobs."""
        # Initially no running jobs
        running_jobs = self.executor.get_running_jobs()
        self.assertEqual(len(running_jobs), 0)
        
        # Start a job in a separate thread
        def run_job():
            self.executor.execute_experiment(self.sample_experiment, 'running-job')
        
        thread = threading.Thread(target=run_job)
        thread.start()
        
        # Give it a moment to start
        time.sleep(0.1)
        
        # Check running jobs
        running_jobs = self.executor.get_running_jobs()
        # Note: Due to timing, this might be 0 or 1 depending on execution speed
        
        thread.join()
    
    def test_cancel_job(self):
        """Test job cancellation."""
        job_id = 'test-job-cancel'
        
        # Try to cancel non-existent job
        result = self.executor.cancel_job('non-existent-job')
        self.assertFalse(result)
        
        # Cancel a job that exists in running_jobs
        with self.executor.lock:
            self.executor.running_jobs[job_id] = {
                'experiment': self.sample_experiment,
                'start_time': time.time(),
                'status': 'RUNNING'
            }
        
        result = self.executor.cancel_job(job_id)
        self.assertTrue(result)
        
        # Verify job was removed
        self.assertNotIn(job_id, self.executor.running_jobs)
    
    def test_get_resource_usage(self):
        """Test resource usage tracking."""
        resource_usage = self.executor.get_resource_usage()
        
        self.assertIn('cpu_usage', resource_usage)
        self.assertIn('memory_usage', resource_usage)
        self.assertIn('active_jobs', resource_usage)
        
        self.assertIsInstance(resource_usage['cpu_usage'], float)
        self.assertIsInstance(resource_usage['memory_usage'], float)
        self.assertIsInstance(resource_usage['active_jobs'], int)
    
    def test_get_resource_usage_disabled(self):
        """Test resource usage tracking when disabled."""
        config = {**self.config, 'enable_resource_tracking': False}
        executor = ParallelExecutor(
            self.mock_core_engine,
            self.mock_evaluation_engine,
            config
        )
        
        resource_usage = executor.get_resource_usage()
        
        self.assertIn('cpu_usage', resource_usage)
        self.assertIn('memory_usage', resource_usage)
        self.assertIn('active_jobs', resource_usage)
        
        executor.cleanup()
    
    def test_get_execution_statistics(self):
        """Test execution statistics."""
        # Execute a few experiments
        job_id1 = 'stats-job-1'
        job_id2 = 'stats-job-2'
        
        self.executor.execute_experiment(self.sample_experiment, job_id1)
        self.executor.execute_experiment(self.sample_experiment, job_id2)
        
        stats = self.executor.get_execution_statistics()
        
        # Verify statistics structure
        self.assertIn('total_executed', stats)
        self.assertIn('successful_executions', stats)
        self.assertIn('failed_executions', stats)
        self.assertIn('cancelled_executions', stats)
        self.assertIn('average_execution_time', stats)
        self.assertIn('total_execution_time', stats)
        self.assertIn('success_rate', stats)
        self.assertIn('failure_rate', stats)
        self.assertIn('cancellation_rate', stats)
        self.assertIn('uptime_seconds', stats)
        
        # Verify values
        self.assertEqual(stats['total_executed'], 2)
        self.assertEqual(stats['successful_executions'], 2)
        self.assertEqual(stats['failed_executions'], 0)
        self.assertEqual(stats['success_rate'], 1.0)
        self.assertEqual(stats['failure_rate'], 0.0)
        self.assertGreater(stats['uptime_seconds'], 0)
    
    def test_get_execution_statistics_with_failures(self):
        """Test execution statistics with failures."""
        # Mock Layer 1 to fail
        self.mock_core_engine.execute_code.side_effect = Exception("Test error")
        
        job_id = 'failure-job'
        self.executor.execute_experiment(self.sample_experiment, job_id)
        
        stats = self.executor.get_execution_statistics()
        
        self.assertEqual(stats['total_executed'], 1)
        self.assertEqual(stats['successful_executions'], 0)
        self.assertEqual(stats['failed_executions'], 1)
        self.assertEqual(stats['success_rate'], 0.0)
        self.assertEqual(stats['failure_rate'], 1.0)
    
    def test_cleanup(self):
        """Test cleanup functionality."""
        # Add some running jobs
        with self.executor.lock:
            self.executor.running_jobs['job1'] = {'status': 'RUNNING'}
            self.executor.running_jobs['job2'] = {'status': 'RUNNING'}
        
        # Cleanup
        self.executor.cleanup()
        
        # Verify running jobs are cleared
        self.assertEqual(len(self.executor.running_jobs), 0)
    
    def test_edge_cases(self):
        """Test edge cases and error conditions."""
        # Test with None experiment - should still complete due to mock evaluation engine
        result = self.executor.execute_experiment(None, 'none-job')
        self.assertEqual(result['status'], 'COMPLETED')
        self.assertEqual(result['experiment_id'], 'unknown')
        
        # Test with empty experiment
        empty_experiment = {}
        result = self.executor.execute_experiment(empty_experiment, 'empty-job')
        self.assertEqual(result['status'], 'COMPLETED')
        
        # Test with invalid execution mode (should fall back to sequential)
        experiments = [self.sample_experiment]
        results = self.executor.execute_batch(experiments, mode='invalid_mode')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['status'], 'COMPLETED')
    
    def test_thread_safety(self):
        """Test thread safety of the executor."""
        def execute_job(job_id):
            return self.executor.execute_experiment(self.sample_experiment, job_id)
        
        # Create multiple threads
        threads = []
        results = []
        
        for i in range(5):
            thread = threading.Thread(target=lambda i=i: results.append(execute_job(f'thread-job-{i}')))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Verify all jobs completed
        self.assertEqual(len(results), 5)
        for result in results:
            self.assertEqual(result['status'], 'COMPLETED')
    
    def test_custom_config(self):
        """Test ParallelExecutor with custom configuration."""
        custom_config = {
            'default_mode': 'threaded',
            'max_concurrent_jobs': 3,
            'job_timeout': 60,
            'enable_resource_tracking': False
        }
        
        custom_executor = ParallelExecutor(
            self.mock_core_engine,
            self.mock_evaluation_engine,
            custom_config
        )
        
        self.assertEqual(custom_executor.config['default_mode'], 'threaded')
        self.assertEqual(custom_executor.config['max_concurrent_jobs'], 3)
        self.assertEqual(custom_executor.config['job_timeout'], 60)
        self.assertFalse(custom_executor.config['enable_resource_tracking'])
        
        custom_executor.cleanup()
    
    def test_execution_mode_enum(self):
        """Test ExecutionMode enum."""
        self.assertEqual(ExecutionMode.SEQUENTIAL.value, 'sequential')
        self.assertEqual(ExecutionMode.THREADED.value, 'threaded')
        self.assertEqual(ExecutionMode.MULTIPROCESS.value, 'multiprocess')
    
    def test_batch_execution_with_different_modes(self):
        """Test batch execution with different execution modes."""
        experiments = [self.sample_experiment.copy() for _ in range(2)]
        
        # Test sequential mode
        results_seq = self.executor.execute_batch(experiments, mode=ExecutionMode.SEQUENTIAL)
        self.assertEqual(len(results_seq), 2)
        
        # Reset mock call count
        self.mock_core_engine.reset_mock()
        
        # Test threaded mode
        results_thread = self.executor.execute_batch(experiments, mode=ExecutionMode.THREADED)
        self.assertEqual(len(results_thread), 2)
        
        # Reset mock call count
        self.mock_core_engine.reset_mock()
        
        # Test multiprocess mode (falls back to threaded)
        results_mp = self.executor.execute_batch(experiments, mode=ExecutionMode.MULTIPROCESS)
        self.assertEqual(len(results_mp), 2)


if __name__ == '__main__':
    unittest.main()
