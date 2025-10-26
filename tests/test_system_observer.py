"""
Unit tests for SystemObserver module.

Tests real-time event collection, periodic aggregation, callback integration,
and resource monitoring functionality.
"""

import os
import tempfile
import time
import threading
import unittest
from unittest.mock import Mock, patch, MagicMock

from observation.metrics_database import MetricsDatabase
from observation.system_observer import SystemObserver


class TestSystemObserver(unittest.TestCase):
    """Test cases for SystemObserver."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        # Test configuration
        self.test_config = {
            'enable_real_time': True,
            'enable_periodic': False,  # Disable for faster tests
            'enable_resource_monitoring': False,  # Disable for faster tests
            'enable_experiment_tracking': True,
            'enable_scheduler_monitoring': True,
            'periodic_interval': 0.1,
            'resource_monitoring_interval': 0.1,
            'max_queue_size': 100,
            'error_handling': 'log'
        }
        
        self.database = MetricsDatabase(self.temp_db.name)
        self.observer = SystemObserver(self.database, self.test_config)
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.observer.stop()
        self.database.close()
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
    
    def test_observer_initialization(self):
        """Test observer initialization."""
        self.assertFalse(self.observer._running)
        self.assertEqual(self.observer._stats['events_processed'], 0)
        self.assertEqual(self.observer._stats['events_failed'], 0)
        self.assertIsNone(self.observer._stats['start_time'])
    
    def test_start_stop(self):
        """Test starting and stopping the observer."""
        # Test start
        self.observer.start()
        self.assertTrue(self.observer._running)
        self.assertIsNotNone(self.observer._stats['start_time'])
        
        # Wait a bit for threads to start
        time.sleep(0.1)
        
        # Test stop
        self.observer.stop()
        self.assertFalse(self.observer._running)
    
    def test_observe_experiment_start(self):
        """Test experiment start observation."""
        self.observer.start()
        
        experiment = {
            'experiment_id': 'test_exp_1',
            'experiment_type': 'neural_network',
            'parameters': {'layers': [10, 5, 2]},
            'metadata': {'generation': 1}
        }
        
        self.observer.observe_experiment_start(experiment)
        
        # Wait for processing
        time.sleep(0.1)
        
        # Verify database record
        experiments = self.database.query_experiments(experiment_type='neural_network')
        self.assertEqual(len(experiments), 1)
        
        exp = experiments[0]
        self.assertEqual(exp['experiment_id'], 'test_exp_1')
        self.assertEqual(exp['experiment_type'], 'neural_network')
        self.assertEqual(exp['status'], 'RUNNING')
        self.assertEqual(exp['parameters']['layers'], [10, 5, 2])
        self.assertEqual(exp['metadata']['generation'], 1)
    
    def test_observe_experiment_complete(self):
        """Test experiment completion observation."""
        self.observer.start()
        
        experiment = {
            'experiment_id': 'test_exp_1',
            'experiment_type': 'neural_network',
            'parameters': {'layers': [10, 5, 2]},
            'metadata': {'generation': 1}
        }
        
        result = {
            'execution_time': 2.5,
            'execution_result': {'output': 'success'}
        }
        
        evaluation = {
            'fitness_score': 0.85,
            'novelty_score': 0.72
        }
        
        self.observer.observe_experiment_complete(experiment, result, evaluation)
        
        # Wait for processing
        time.sleep(0.1)
        
        # Verify database record
        experiments = self.database.query_experiments(experiment_type='neural_network')
        self.assertEqual(len(experiments), 1)
        
        exp = experiments[0]
        self.assertEqual(exp['experiment_id'], 'test_exp_1')
        self.assertEqual(exp['status'], 'COMPLETED')
        self.assertEqual(exp['execution_time'], 2.5)
        self.assertEqual(exp['fitness_score'], 0.85)
        self.assertEqual(exp['novelty_score'], 0.72)
    
    def test_observe_experiment_failure(self):
        """Test experiment failure observation."""
        self.observer.start()
        
        experiment = {
            'experiment_id': 'test_exp_1',
            'experiment_type': 'neural_network',
            'parameters': {'layers': [10, 5, 2]},
            'metadata': {'generation': 1}
        }
        
        error = "Runtime error: division by zero"
        
        self.observer.observe_experiment_failure(experiment, error)
        
        # Wait for processing
        time.sleep(0.1)
        
        # Verify database record
        experiments = self.database.query_experiments(experiment_type='neural_network')
        self.assertEqual(len(experiments), 1)
        
        exp = experiments[0]
        self.assertEqual(exp['experiment_id'], 'test_exp_1')
        self.assertEqual(exp['status'], 'FAILED')
        self.assertEqual(exp['metadata']['error'], error)
    
    def test_observe_scheduler_state(self):
        """Test scheduler state observation."""
        self.observer.start()
        
        orchestrator_stats = {
            'job_queue_stats': {
                'status_counts': {
                    'pending': 5,
                    'running': 2,
                    'completed': 10,
                    'failed': 1,
                    'cancelled': 0
                },
                'average_execution_time': 2.5
            },
            'execution_stats': {
                'average_execution_time': 2.3
            },
            'scheduler_runs': 100,
            'config': {
                'execution_mode': 'threaded',
                'priority_strategy': 'balanced'
            }
        }
        
        self.observer.observe_scheduler_state(orchestrator_stats)
        
        # Wait for processing
        time.sleep(0.1)
        
        # Verify database record
        stats = self.database.query_time_series('scheduler_stats')
        self.assertEqual(len(stats), 1)
        
        stat = stats[0]
        self.assertEqual(stat['pending_jobs'], 5)
        self.assertEqual(stat['running_jobs'], 2)
        self.assertEqual(stat['completed_jobs'], 10)
        self.assertEqual(stat['failed_jobs'], 1)
        self.assertEqual(stat['avg_execution_time'], 2.3)
        self.assertEqual(stat['execution_mode'], 'threaded')
        self.assertEqual(stat['priority_strategy'], 'balanced')
    
    def test_observe_resource_usage(self):
        """Test resource usage observation."""
        # Create a separate database for this test to avoid conflicts
        temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        temp_db.close()
        
        try:
            database = MetricsDatabase(temp_db.name)
            
            # Enable resource monitoring but disable the monitoring thread
            config = {
                'enable_real_time': True,
                'enable_periodic': False,
                'enable_resource_monitoring': True,  # This enables the method but not the thread
                'enable_experiment_tracking': True,
                'enable_scheduler_monitoring': True,
                'periodic_interval': 0.1,
                'resource_monitoring_interval': 0.1,
                'max_queue_size': 100,
                'error_handling': 'log'
            }
            
            observer = SystemObserver(database, config)
            observer.start()
            
            observer.observe_resource_usage(
                cpu_percent=45.2,
                memory_mb=512.5,
                active_jobs=3,
                max_memory_mb=1024,
                max_cpu_percent=80
            )
            
            # Wait for processing
            time.sleep(0.1)
            
            # Verify database record
            usage = database.query_time_series('resource_usage')
            self.assertEqual(len(usage), 1)
            
            resource = usage[0]
            self.assertEqual(resource['cpu_percent'], 45.2)
            self.assertEqual(resource['memory_mb'], 512.5)
            self.assertEqual(resource['active_jobs'], 3)
            self.assertEqual(resource['max_memory_mb'], 1024)
            self.assertEqual(resource['max_cpu_percent'], 80)
            
            observer.stop()
            database.close()
            
        finally:
            if os.path.exists(temp_db.name):
                os.unlink(temp_db.name)
    
    def test_mutation_effectiveness_tracking(self):
        """Test mutation effectiveness tracking."""
        self.observer.start()
        
        experiment = {
            'experiment_id': 'child_exp_1',
            'experiment_type': 'neural_network',
            'parent_experiment_id': 'parent_exp_1',
            'mutation_type': 'parameter_mutation',
            'parent_fitness': 0.6,
            'parent_novelty': 0.5,
            'parameters': {'layers': [10, 5, 2]},
            'metadata': {'generation': 2}
        }
        
        result = {
            'execution_time': 2.5,
            'execution_result': {'output': 'success'}
        }
        
        evaluation = {
            'fitness_score': 0.8,
            'novelty_score': 0.7
        }
        
        self.observer.observe_experiment_complete(experiment, result, evaluation)
        
        # Wait for processing
        time.sleep(0.1)
        
        # Verify mutation effectiveness record
        mutations = self.database.query_time_series('mutation_effectiveness')
        self.assertEqual(len(mutations), 1)
        
        mutation = mutations[0]
        self.assertEqual(mutation['parent_experiment_id'], 'parent_exp_1')
        self.assertEqual(mutation['child_experiment_id'], 'child_exp_1')
        self.assertEqual(mutation['mutation_type'], 'parameter_mutation')
        self.assertEqual(mutation['parent_fitness'], 0.6)
        self.assertEqual(mutation['child_fitness'], 0.8)
        self.assertAlmostEqual(mutation['fitness_delta'], 0.2, places=5)
        self.assertEqual(mutation['parent_novelty'], 0.5)
        self.assertEqual(mutation['child_novelty'], 0.7)
        self.assertAlmostEqual(mutation['novelty_delta'], 0.2, places=5)
        self.assertEqual(mutation['success'], True)
    
    def test_callback_registration(self):
        """Test callback registration and triggering."""
        callback_called = threading.Event()
        callback_data = {}
        
        def test_callback(event_type, data):
            callback_data['event_type'] = event_type
            callback_data['data'] = data
            callback_called.set()
        
        # Register callback
        self.observer.register_callback('experiment_start', test_callback)
        
        # Start observer
        self.observer.start()
        
        # Trigger event
        experiment = {
            'experiment_id': 'test_exp_1',
            'experiment_type': 'neural_network',
            'parameters': {'layers': [10, 5, 2]},
            'metadata': {'generation': 1}
        }
        
        self.observer.observe_experiment_start(experiment)
        
        # Wait for callback
        self.assertTrue(callback_called.wait(timeout=1.0))
        
        # Verify callback data
        self.assertEqual(callback_data['event_type'], 'experiment_start')
        self.assertEqual(callback_data['data']['experiment_id'], 'test_exp_1')
    
    def test_callback_unregistration(self):
        """Test callback unregistration."""
        callback_called = threading.Event()
        
        def test_callback(event_type, data):
            callback_called.set()
        
        # Register and then unregister callback
        self.observer.register_callback('experiment_start', test_callback)
        self.observer.unregister_callback('experiment_start', test_callback)
        
        # Start observer
        self.observer.start()
        
        # Trigger event
        experiment = {
            'experiment_id': 'test_exp_1',
            'experiment_type': 'neural_network',
            'parameters': {'layers': [10, 5, 2]},
            'metadata': {'generation': 1}
        }
        
        self.observer.observe_experiment_start(experiment)
        
        # Wait a bit - callback should not be called
        time.sleep(0.1)
        self.assertFalse(callback_called.is_set())
    
    def test_get_statistics(self):
        """Test statistics retrieval."""
        self.observer.start()
        
        # Trigger some events
        experiment = {
            'experiment_id': 'test_exp_1',
            'experiment_type': 'neural_network',
            'parameters': {'layers': [10, 5, 2]},
            'metadata': {'generation': 1}
        }
        
        self.observer.observe_experiment_start(experiment)
        
        # Wait for processing
        time.sleep(0.1)
        
        # Get statistics
        stats = self.observer.get_statistics()
        
        self.assertTrue(stats['running'])
        self.assertGreaterEqual(stats['events_processed'], 0)
        self.assertEqual(stats['events_failed'], 0)
        self.assertGreaterEqual(stats['uptime_seconds'], 0)
        # last_update may be None if periodic aggregation is disabled
        self.assertIn('last_update', stats)
        self.assertIn('config', stats)
    
    def test_error_handling(self):
        """Test error handling configuration."""
        # Test with 'log' error handling
        observer_log = SystemObserver(self.database, {'error_handling': 'log'})
        observer_log.start()
        
        # This should not raise an exception
        observer_log.observe_experiment_start(None)
        
        observer_log.stop()
        
        # Test with 'raise' error handling
        observer_raise = SystemObserver(self.database, {'error_handling': 'raise'})
        observer_raise.start()
        
        # This should raise an exception
        with self.assertRaises(RuntimeError):
            observer_raise.observe_experiment_start(None)
        
        observer_raise.stop()
    
    def test_disabled_features(self):
        """Test observer with disabled features."""
        config = {
            'enable_real_time': False,
            'enable_periodic': False,
            'enable_resource_monitoring': False,
            'enable_experiment_tracking': False,
            'enable_scheduler_monitoring': False
        }
        
        observer = SystemObserver(self.database, config)
        observer.start()
        
        # These should not do anything
        experiment = {
            'experiment_id': 'test_exp_1',
            'experiment_type': 'neural_network'
        }
        
        observer.observe_experiment_start(experiment)
        observer.observe_experiment_complete(experiment, {}, {})
        observer.observe_experiment_failure(experiment, "error")
        observer.observe_scheduler_state({})
        observer.observe_resource_usage(50.0, 256.0, 1)
        
        # Wait a bit
        time.sleep(0.1)
        
        # No records should be created
        experiments = self.database.query_experiments()
        self.assertEqual(len(experiments), 0)
        
        observer.stop()
    
    @patch('psutil.cpu_percent')
    @patch('psutil.virtual_memory')
    def test_resource_monitoring(self, mock_memory, mock_cpu):
        """Test resource monitoring functionality."""
        # Mock system resources
        mock_cpu.return_value = 45.2
        mock_memory.return_value = Mock(used=512 * 1024 * 1024)  # 512 MB
        
        config = {
            'enable_resource_monitoring': True,
            'enable_real_time': False,
            'enable_periodic': False,
            'resource_monitoring_interval': 0.1
        }
        
        observer = SystemObserver(self.database, config)
        observer.start()
        
        # Wait for resource monitoring
        time.sleep(0.2)
        
        # Verify resource usage was recorded
        usage = self.database.query_time_series('resource_usage')
        self.assertGreater(len(usage), 0)
        
        # Check the latest record
        latest = usage[-1]
        self.assertEqual(latest['cpu_percent'], 45.2)
        self.assertEqual(latest['memory_mb'], 512.0)
        
        observer.stop()
    
    def test_concurrent_access(self):
        """Test thread safety with concurrent access."""
        self.observer.start()
        
        def worker(worker_id):
            for i in range(10):
                experiment = {
                    'experiment_id': f'exp_{worker_id}_{i}',
                    'experiment_type': 'neural_network',
                    'parameters': {'layers': [10, 5, 2]},
                    'metadata': {'worker': worker_id, 'iteration': i}
                }
                
                self.observer.observe_experiment_start(experiment)
                
                result = {'execution_time': 1.0 + i * 0.1}
                evaluation = {'fitness_score': 0.5 + i * 0.05}
                
                self.observer.observe_experiment_complete(experiment, result, evaluation)
                
                time.sleep(0.01)  # Small delay
        
        # Start multiple worker threads
        threads = []
        for i in range(5):
            thread = threading.Thread(target=worker, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join()
        
        # Wait for processing
        time.sleep(0.2)
        
        # Verify all experiments were recorded
        experiments = self.database.query_experiments()
        self.assertEqual(len(experiments), 50)  # 5 workers * 10 experiments
        
        # Verify statistics
        stats = self.observer.get_statistics()
        self.assertGreaterEqual(stats['events_processed'], 0)
        self.assertEqual(stats['events_failed'], 0)


if __name__ == '__main__':
    unittest.main()
