"""
Unit tests for MetricsDatabase module.

Tests database operations, data persistence, queries, and retention policies.
"""

import os
import tempfile
import time
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from observation.metrics_database import MetricsDatabase


class TestMetricsDatabase(unittest.TestCase):
    """Test cases for MetricsDatabase."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        # Test configuration
        self.test_config = {
            'retention_days': 1,
            'retention_count': 100,
            'cleanup_interval_hours': 0.001,  # Very short for testing
            'enable_cleanup': True,
            'vacuum_on_cleanup': False  # Disable for faster tests
        }
        
        self.db = MetricsDatabase(self.temp_db.name, self.test_config)
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.db.close()
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
    
    def test_database_initialization(self):
        """Test database initialization and table creation."""
        # Check that database file exists
        self.assertTrue(os.path.exists(self.temp_db.name))
        
        # Check that tables exist
        with self.db._lock:
            cursor = self.db._connection.cursor()
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name IN 
                ('experiments', 'system_metrics', 'scheduler_stats', 'resource_usage', 'anomalies', 'mutation_effectiveness')
            """)
            tables = [row[0] for row in cursor.fetchall()]
            
            expected_tables = ['experiments', 'system_metrics', 'scheduler_stats', 'resource_usage', 'anomalies', 'mutation_effectiveness']
            for table in expected_tables:
                self.assertIn(table, tables)
    
    def test_insert_experiment(self):
        """Test experiment data insertion."""
        timestamp = time.time()
        
        self.db.insert_experiment(
            experiment_id='test_exp_1',
            experiment_type='neural_network',
            timestamp=timestamp,
            status='COMPLETED',
            execution_time=1.5,
            fitness_score=0.85,
            novelty_score=0.72,
            parameters={'layers': [10, 5, 2], 'activation': 'relu'},
            metadata={'generation': 1, 'parent_id': None}
        )
        
        # Verify insertion
        experiments = self.db.query_experiments(experiment_type='neural_network')
        self.assertEqual(len(experiments), 1)
        
        exp = experiments[0]
        self.assertEqual(exp['experiment_id'], 'test_exp_1')
        self.assertEqual(exp['experiment_type'], 'neural_network')
        self.assertEqual(exp['status'], 'COMPLETED')
        self.assertEqual(exp['execution_time'], 1.5)
        self.assertEqual(exp['fitness_score'], 0.85)
        self.assertEqual(exp['novelty_score'], 0.72)
        self.assertEqual(exp['parameters']['layers'], [10, 5, 2])
        self.assertEqual(exp['metadata']['generation'], 1)
    
    def test_insert_system_metric(self):
        """Test system metric insertion."""
        timestamp = time.time()
        
        self.db.insert_system_metric(
            timestamp=timestamp,
            metric_name='cpu_usage',
            metric_value=75.5,
            metric_type='gauge',
            context={'host': 'test_host', 'process': 'scheduler'}
        )
        
        # Verify insertion
        metrics = self.db.query_time_series('system_metrics', metric_name='cpu_usage')
        self.assertEqual(len(metrics), 1)
        
        metric = metrics[0]
        self.assertEqual(metric['metric_name'], 'cpu_usage')
        self.assertEqual(metric['metric_value'], 75.5)
    
    def test_insert_scheduler_stats(self):
        """Test scheduler statistics insertion."""
        timestamp = time.time()
        
        self.db.insert_scheduler_stats(
            timestamp=timestamp,
            pending_jobs=5,
            running_jobs=2,
            completed_jobs=10,
            failed_jobs=1,
            cancelled_jobs=0,
            avg_execution_time=2.5,
            execution_mode='threaded',
            priority_strategy='balanced'
        )
        
        # Verify insertion
        stats = self.db.query_time_series('scheduler_stats')
        self.assertEqual(len(stats), 1)
        
        stat = stats[0]
        self.assertEqual(stat['pending_jobs'], 5)
        self.assertEqual(stat['running_jobs'], 2)
        self.assertEqual(stat['completed_jobs'], 10)
        self.assertEqual(stat['failed_jobs'], 1)
        self.assertEqual(stat['avg_execution_time'], 2.5)
    
    def test_insert_resource_usage(self):
        """Test resource usage insertion."""
        timestamp = time.time()
        
        self.db.insert_resource_usage(
            timestamp=timestamp,
            cpu_percent=45.2,
            memory_mb=512.5,
            active_jobs=3,
            max_memory_mb=1024,
            max_cpu_percent=80
        )
        
        # Verify insertion
        usage = self.db.query_time_series('resource_usage')
        self.assertEqual(len(usage), 1)
        
        resource = usage[0]
        self.assertEqual(resource['cpu_percent'], 45.2)
        self.assertEqual(resource['memory_mb'], 512.5)
        self.assertEqual(resource['active_jobs'], 3)
        self.assertEqual(resource['max_memory_mb'], 1024)
    
    def test_insert_anomaly(self):
        """Test anomaly insertion."""
        timestamp = time.time()
        
        self.db.insert_anomaly(
            timestamp=timestamp,
            anomaly_type='high_failure_rate',
            severity='HIGH',
            description='Failure rate exceeded 50%',
            metric_name='failure_rate',
            metric_value=0.75,
            threshold_value=0.5,
            context={'window_size': 100, 'experiment_types': ['neural_network']}
        )
        
        # Verify insertion
        anomalies = self.db.query_time_series('anomalies')
        self.assertEqual(len(anomalies), 1)
        
        anomaly = anomalies[0]
        self.assertEqual(anomaly['anomaly_type'], 'high_failure_rate')
        self.assertEqual(anomaly['severity'], 'HIGH')
        self.assertEqual(anomaly['description'], 'Failure rate exceeded 50%')
        self.assertEqual(anomaly['metric_value'], 0.75)
        self.assertEqual(anomaly['threshold_value'], 0.5)
    
    def test_insert_mutation_effectiveness(self):
        """Test mutation effectiveness insertion."""
        timestamp = time.time()
        
        self.db.insert_mutation_effectiveness(
            timestamp=timestamp,
            parent_experiment_id='parent_1',
            child_experiment_id='child_1',
            mutation_type='parameter_mutation',
            parent_fitness=0.6,
            child_fitness=0.8,
            parent_novelty=0.5,
            child_novelty=0.7,
            success=True
        )
        
        # Verify insertion
        mutations = self.db.query_time_series('mutation_effectiveness')
        self.assertEqual(len(mutations), 1)
        
        mutation = mutations[0]
        self.assertEqual(mutation['parent_experiment_id'], 'parent_1')
        self.assertEqual(mutation['child_experiment_id'], 'child_1')
        self.assertEqual(mutation['mutation_type'], 'parameter_mutation')
        self.assertEqual(mutation['parent_fitness'], 0.6)
        self.assertEqual(mutation['child_fitness'], 0.8)
        self.assertAlmostEqual(mutation['fitness_delta'], 0.2, places=5)  # 0.8 - 0.6
        self.assertEqual(mutation['parent_novelty'], 0.5)
        self.assertEqual(mutation['child_novelty'], 0.7)
        self.assertAlmostEqual(mutation['novelty_delta'], 0.2, places=5)  # 0.7 - 0.5
        self.assertEqual(mutation['success'], True)
    
    def test_query_experiments_with_filters(self):
        """Test experiment queries with various filters."""
        base_time = time.time()
        
        # Insert test experiments
        experiments_data = [
            ('exp_1', 'neural_network', base_time, 'COMPLETED', 0.8, 0.6),
            ('exp_2', 'agent', base_time + 1, 'FAILED', None, None),
            ('exp_3', 'neural_network', base_time + 2, 'COMPLETED', 0.9, 0.7),
            ('exp_4', 'simulation', base_time + 3, 'RUNNING', None, None),
        ]
        
        for exp_id, exp_type, timestamp, status, fitness, novelty in experiments_data:
            self.db.insert_experiment(
                experiment_id=exp_id,
                experiment_type=exp_type,
                timestamp=timestamp,
                status=status,
                fitness_score=fitness,
                novelty_score=novelty
            )
        
        # Test type filter
        nn_experiments = self.db.query_experiments(experiment_type='neural_network')
        self.assertEqual(len(nn_experiments), 2)
        
        # Test status filter
        completed_experiments = self.db.query_experiments(status='COMPLETED')
        self.assertEqual(len(completed_experiments), 2)
        
        # Test time range filter
        start_time = base_time + 1
        end_time = base_time + 2
        time_filtered = self.db.query_experiments(start_time=start_time, end_time=end_time)
        self.assertEqual(len(time_filtered), 2)
        
        # Test limit
        limited = self.db.query_experiments(limit=2)
        self.assertEqual(len(limited), 2)
    
    def test_query_time_series_aggregation(self):
        """Test time-series queries with aggregation."""
        # Use a time that aligns with window boundaries
        base_time = int(time.time() / 5) * 5  # Align to 5-second boundary
        
        # Insert test metrics
        for i in range(10):
            self.db.insert_system_metric(
                timestamp=base_time + i,
                metric_name='cpu_usage',
                metric_value=50 + i,
                metric_type='gauge'
            )
        
        # Test aggregation
        aggregated = self.db.query_time_series(
            'system_metrics',
            metric_name='cpu_usage',
            aggregation='avg',
            window_size=5
        )
        
        self.assertEqual(len(aggregated), 2)  # Two 5-second windows
        
        # Check aggregated values
        window1_avg = (50 + 51 + 52 + 53 + 54) / 5
        window2_avg = (55 + 56 + 57 + 58 + 59) / 5
        
        self.assertAlmostEqual(aggregated[0]['aggregated_value'], window1_avg, places=1)
        self.assertAlmostEqual(aggregated[1]['aggregated_value'], window2_avg, places=1)
    
    def test_get_statistics(self):
        """Test database statistics retrieval."""
        # Insert some test data
        timestamp = time.time()
        
        self.db.insert_experiment('exp_1', 'neural_network', timestamp, 'COMPLETED')
        self.db.insert_system_metric(timestamp, 'cpu_usage', 75.0)
        self.db.insert_scheduler_stats(timestamp, 1, 1, 1, 1, 1)
        self.db.insert_resource_usage(timestamp, 50.0, 256.0, 1)
        self.db.insert_anomaly(timestamp, 'test_anomaly', 'LOW', 'Test anomaly')
        self.db.insert_mutation_effectiveness(timestamp, 'parent', 'child', 'test', 0.5, 0.7, 0.4, 0.6, True)
        
        stats = self.db.get_statistics()
        
        # Check table counts
        self.assertEqual(stats['experiments_count'], 1)
        self.assertEqual(stats['system_metrics_count'], 1)
        self.assertEqual(stats['scheduler_stats_count'], 1)
        self.assertEqual(stats['resource_usage_count'], 1)
        self.assertEqual(stats['anomalies_count'], 1)
        self.assertEqual(stats['mutation_effectiveness_count'], 1)
        
        # Check database size
        self.assertGreater(stats['database_size_bytes'], 0)
        
        # Check time range
        self.assertIn('time_range', stats)
        self.assertIsNotNone(stats['time_range']['start'])
        self.assertIsNotNone(stats['time_range']['end'])
    
    def test_retention_policy_cleanup(self):
        """Test data retention policy and cleanup."""
        current_time = time.time()
        old_time = current_time - (2 * 86400)  # 2 days ago
        
        # Insert old data
        self.db.insert_experiment('old_exp', 'neural_network', old_time, 'COMPLETED')
        self.db.insert_system_metric(old_time, 'old_metric', 50.0)
        
        # Insert recent data
        self.db.insert_experiment('recent_exp', 'neural_network', current_time, 'COMPLETED')
        self.db.insert_system_metric(current_time, 'recent_metric', 75.0)
        
        # Verify both records exist before cleanup
        experiments_before = self.db.query_experiments()
        self.assertEqual(len(experiments_before), 2)
        
        metrics_before = self.db.query_time_series('system_metrics')
        self.assertEqual(len(metrics_before), 2)
        
        # Force cleanup by resetting last cleanup time
        self.db._last_cleanup = 0
        self.db._cleanup_old_data()
        
        # Check that old data is removed but recent data remains
        experiments = self.db.query_experiments()
        self.assertEqual(len(experiments), 1)
        self.assertEqual(experiments[0]['experiment_id'], 'recent_exp')
        
        metrics = self.db.query_time_series('system_metrics')
        self.assertEqual(len(metrics), 1)
        self.assertEqual(metrics[0]['metric_name'], 'recent_metric')
    
    def test_concurrent_access(self):
        """Test thread safety with concurrent access."""
        import threading
        import queue
        
        results = queue.Queue()
        errors = queue.Queue()
        
        def insert_data(thread_id):
            try:
                timestamp = time.time() + thread_id
                self.db.insert_experiment(f'exp_{thread_id}', 'neural_network', timestamp, 'COMPLETED')
                results.put(thread_id)
            except Exception as e:
                errors.put(e)
        
        # Start multiple threads
        threads = []
        for i in range(10):
            thread = threading.Thread(target=insert_data, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join()
        
        # Check for errors
        self.assertTrue(errors.empty(), f"Errors occurred: {list(errors.queue)}")
        
        # Check that all data was inserted
        experiments = self.db.query_experiments()
        self.assertEqual(len(experiments), 10)
    
    def test_context_manager(self):
        """Test database context manager."""
        db_path = tempfile.NamedTemporaryFile(delete=False, suffix='.db').name
        
        try:
            with MetricsDatabase(db_path) as db:
                db.insert_experiment('test_exp', 'neural_network', time.time(), 'COMPLETED')
                experiments = db.query_experiments()
                self.assertEqual(len(experiments), 1)
            
            # Database should be closed after context exit
            # This would raise an exception if we tried to use it
            with self.assertRaises(Exception):
                db.query_experiments()
        
        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)


if __name__ == '__main__':
    unittest.main()
