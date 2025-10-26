"""
Unit tests for ObservationEngine module.

Tests the main Layer 5 API, integration of all components, system health monitoring,
report generation, recommendations, and active feedback capabilities.
"""

import os
import tempfile
import time
import unittest
from unittest.mock import Mock, patch, MagicMock

from observation.observation_engine import ObservationEngine


class TestObservationEngine(unittest.TestCase):
    """Test cases for ObservationEngine."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Test configuration
        self.test_config = {
            'database_path': ':memory:',  # Use in-memory database for testing
            'enable_real_time_observation': True,
            'enable_periodic_analysis': False,  # Disable for faster tests
            'enable_anomaly_detection': True,
            'enable_active_feedback': False,  # Disable for testing
            'feedback_mode': 'passive',
            'analysis_interval': 60.0,
            'anomaly_check_interval': 300.0,
            'report_generation_interval': 3600.0,
            'enable_export': True,
            'export_format': 'json',
            'enable_recommendations': True,
            'min_data_for_analysis': 5,
            'error_handling': 'log',
            'enable_caching': False,  # Disable for testing
            'cache_ttl_seconds': 300
        }
        
        self.engine = ObservationEngine(self.test_config)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if self.engine._running:
            self.engine.stop_observation()
    
    def test_engine_initialization(self):
        """Test engine initialization."""
        self.assertFalse(self.engine._running)
        self.assertIsNone(self.engine._start_time)
        self.assertIsNotNone(self.engine.database)
        self.assertIsNotNone(self.engine.system_observer)
        self.assertIsNotNone(self.engine.meta_analyzer)
        self.assertIsNotNone(self.engine.anomaly_detector)
        
        # Check statistics initialization
        stats = self.engine._stats
        self.assertEqual(stats['experiments_observed'], 0)
        self.assertEqual(stats['anomalies_detected'], 0)
        self.assertEqual(stats['reports_generated'], 0)
        self.assertEqual(stats['recommendations_generated'], 0)
        self.assertEqual(stats['errors_encountered'], 0)
    
    def test_start_stop_observation(self):
        """Test starting and stopping observation."""
        # Test start
        self.engine.start_observation()
        self.assertTrue(self.engine._running)
        self.assertIsNotNone(self.engine._start_time)
        
        # Test stop
        self.engine.stop_observation()
        self.assertFalse(self.engine._running)
    
    def test_context_manager(self):
        """Test context manager functionality."""
        with self.engine as engine:
            self.assertTrue(engine._running)
            self.assertIsNotNone(engine._start_time)
        
        # Should be stopped after context exit
        self.assertFalse(self.engine._running)
    
    def test_get_system_health(self):
        """Test system health retrieval."""
        self.engine.start_observation()
        
        health = self.engine.get_system_health()
        
        self.assertIn('timestamp', health)
        self.assertIn('running', health)
        self.assertIn('uptime_seconds', health)
        self.assertIn('components_status', health)
        self.assertIn('statistics', health)
        
        # Check components status
        components = health['components_status']
        self.assertTrue(components['database'])
        self.assertTrue(components['system_observer'])
        self.assertTrue(components['meta_analyzer'])
        self.assertTrue(components['anomaly_detector'])
        
        # Check statistics
        stats = health['statistics']
        self.assertIn('experiments_observed', stats)
        self.assertIn('anomalies_detected', stats)
        self.assertIn('reports_generated', stats)
        self.assertIn('recommendations_generated', stats)
        self.assertIn('errors_encountered', stats)
    
    def test_get_meta_metrics(self):
        """Test meta-metrics retrieval."""
        # Add some test data
        self._add_test_data()
        
        # Get meta-metrics
        metrics = self.engine.get_meta_metrics()
        
        self.assertIn('report_timestamp', metrics)
        self.assertIn('analysis_period', metrics)
        self.assertIn('success_rates', metrics)
        self.assertIn('mutation_effectiveness', metrics)
        self.assertIn('resource_efficiency', metrics)
        self.assertIn('scheduler_performance', metrics)
        self.assertIn('novelty_fitness_tradeoffs', metrics)
        self.assertIn('experiment_type_distribution', metrics)
        self.assertIn('summary_insights', metrics)
    
    def test_get_meta_metrics_with_time_range(self):
        """Test meta-metrics retrieval with time range filter."""
        # Add some test data
        self._add_test_data()
        
        # Define time range
        current_time = time.time()
        time_range = {
            'start': current_time - 1800,  # 30 minutes ago
            'end': current_time
        }
        
        # Get meta-metrics with time range
        metrics = self.engine.get_meta_metrics(time_range)
        
        self.assertIn('analysis_period', metrics)
        self.assertEqual(metrics['analysis_period']['start'], time_range['start'])
        self.assertEqual(metrics['analysis_period']['end'], time_range['end'])
    
    def test_get_anomalies(self):
        """Test anomaly retrieval."""
        # Add some test data with anomalies
        self._add_test_data_with_anomalies()
        
        # Get anomalies
        anomalies = self.engine.get_anomalies()
        
        self.assertIn('detection_timestamp', anomalies)
        self.assertIn('analysis_period', anomalies)
        self.assertIn('anomalies_detected', anomalies)
        self.assertIn('summary', anomalies)
        
        # Check summary structure
        summary = anomalies['summary']
        self.assertIn('total_anomalies', summary)
        self.assertIn('severity_counts', summary)
        self.assertIn('type_counts', summary)
    
    def test_get_anomalies_with_filters(self):
        """Test anomaly retrieval with filters."""
        # Add some test data with anomalies
        self._add_test_data_with_anomalies()
        
        # Test severity filter
        anomalies = self.engine.get_anomalies(severity_filter=['HIGH', 'CRITICAL'])
        
        # All detected anomalies should be HIGH or CRITICAL
        for anomaly in anomalies['anomalies_detected']:
            self.assertIn(anomaly['severity'], ['HIGH', 'CRITICAL'])
        
        # Test time range filter
        current_time = time.time()
        time_range = {
            'start': current_time - 1800,  # 30 minutes ago
            'end': current_time
        }
        
        anomalies = self.engine.get_anomalies(time_range=time_range)
        self.assertIn('analysis_period', anomalies)
    
    def test_generate_report(self):
        """Test report generation."""
        # Add some test data
        self._add_test_data()
        
        # Generate JSON report
        report = self.engine.generate_report(format='json')
        
        self.assertIn('report_timestamp', report)
        self.assertIn('report_type', report)
        self.assertIn('system_health', report)
        self.assertIn('meta_metrics', report)
        self.assertIn('anomalies', report)
        self.assertIn('recommendations', report)
        self.assertIn('configuration', report)
        
        # Check report type
        self.assertEqual(report['report_type'], 'comprehensive_system_report')
        
        # Generate summary report
        summary_report = self.engine.generate_report(format='summary')
        
        self.assertIn('timestamp', summary_report)
        self.assertEqual(summary_report['report_type'], 'summary')
        self.assertIn('system_status', summary_report)
        self.assertIn('key_metrics', summary_report)
        self.assertIn('top_recommendations', summary_report)
    
    def test_export_metrics(self):
        """Test metrics export functionality."""
        # Add some test data
        self._add_test_data()
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as temp_file:
            temp_path = temp_file.name
        
        try:
            # Test JSON export
            success = self.engine.export_metrics(temp_path, format='json')
            self.assertTrue(success)
            
            # Check file was created and has content
            self.assertTrue(os.path.exists(temp_path))
            with open(temp_path, 'r') as f:
                content = f.read()
                self.assertGreater(len(content), 0)
                # Should be valid JSON
                import json
                data = json.loads(content)
                self.assertIn('export_timestamp', data)
                self.assertIn('meta_metrics', data)
                self.assertIn('anomalies', data)
        
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    
    def test_export_metrics_with_time_range(self):
        """Test metrics export with time range."""
        # Add some test data
        self._add_test_data()
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as temp_file:
            temp_path = temp_file.name
        
        try:
            # Define time range
            current_time = time.time()
            time_range = {
                'start': current_time - 1800,  # 30 minutes ago
                'end': current_time
            }
            
            # Test export with time range
            success = self.engine.export_metrics(temp_path, format='json', time_range=time_range)
            self.assertTrue(success)
            
            # Check exported data includes time range
            with open(temp_path, 'r') as f:
                import json
                data = json.loads(f.read())
                self.assertEqual(data['time_range'], time_range)
        
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    
    def test_get_recommendations(self):
        """Test recommendations generation."""
        # Add test data that should generate recommendations
        self._add_test_data_with_anomalies()
        
        # Get recommendations
        recommendations = self.engine.get_recommendations()
        
        self.assertIsInstance(recommendations, list)
        
        # Check recommendation structure
        for rec in recommendations:
            self.assertIn('type', rec)
            self.assertIn('priority', rec)
            self.assertIn('title', rec)
            self.assertIn('description', rec)
            self.assertIn('action', rec)
            self.assertIn('timestamp', rec)
            
            # Check priority levels
            self.assertIn(rec['priority'], ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'])
    
    def test_get_recommendations_disabled(self):
        """Test recommendations when disabled."""
        # Disable recommendations
        config = self.test_config.copy()
        config['enable_recommendations'] = False
        
        engine = ObservationEngine(config)
        
        recommendations = engine.get_recommendations()
        self.assertEqual(recommendations, [])
    
    def test_apply_active_feedback(self):
        """Test active feedback application."""
        # Enable active feedback
        config = self.test_config.copy()
        config['enable_active_feedback'] = True
        
        engine = ObservationEngine(config)
        
        # Create test recommendations
        recommendations = [
            {
                'type': 'success_rate',
                'priority': 'HIGH',
                'title': 'Low Success Rate',
                'description': 'Success rate is below threshold',
                'action': 'Adjust parameters'
            },
            {
                'type': 'anomaly',
                'priority': 'CRITICAL',
                'title': 'Critical Anomaly',
                'description': 'Critical anomaly detected',
                'action': 'Investigate immediately'
            }
        ]
        
        # Apply active feedback
        results = engine.apply_active_feedback(recommendations)
        
        self.assertIn('timestamp', results)
        self.assertIn('recommendations_processed', results)
        self.assertIn('actions_taken', results)
        self.assertIn('errors', results)
        
        self.assertEqual(results['recommendations_processed'], 2)
        self.assertEqual(len(results['actions_taken']), 2)
        
        # Check action results
        for action in results['actions_taken']:
            self.assertIn('recommendation', action)
            self.assertIn('type', action)
            self.assertIn('timestamp', action)
            self.assertIn('status', action)
            self.assertIn('details', action)
    
    def test_apply_active_feedback_disabled(self):
        """Test active feedback when disabled."""
        recommendations = [
            {
                'type': 'success_rate',
                'priority': 'HIGH',
                'title': 'Test Recommendation',
                'description': 'Test description',
                'action': 'Test action'
            }
        ]
        
        # Apply active feedback (should fail)
        results = self.engine.apply_active_feedback(recommendations)
        
        self.assertIn('error', results)
        self.assertEqual(results['error'], 'Active feedback is disabled')
    
    def test_error_handling(self):
        """Test error handling configuration."""
        # Test with 'log' error handling
        config = self.test_config.copy()
        config['error_handling'] = 'log'
        
        engine = ObservationEngine(config)
        
        # This should not raise an exception
        health = engine.get_system_health()
        self.assertIn('timestamp', health)
        
        # Test with 'raise' error handling
        config['error_handling'] = 'raise'
        
        # Create a new engine with raise error handling
        engine_raise = ObservationEngine(config)
        
        # Test that errors are handled according to configuration
        # The get_meta_metrics method should handle errors gracefully
        # even with 'raise' configuration, as it catches exceptions internally
        metrics = engine_raise.get_meta_metrics()
        self.assertIn('report_timestamp', metrics)
    
    def test_statistics_tracking(self):
        """Test statistics tracking."""
        # Start observation
        self.engine.start_observation()
        
        # Generate a report (should increment counter)
        initial_reports = self.engine._stats['reports_generated']
        self.engine.generate_report()
        self.assertEqual(self.engine._stats['reports_generated'], initial_reports + 1)
        
        # Generate recommendations (should increment counter)
        initial_recs = self.engine._stats['recommendations_generated']
        recommendations = self.engine.get_recommendations()
        self.assertEqual(self.engine._stats['recommendations_generated'], initial_recs + len(recommendations))
    
    def test_periodic_operations(self):
        """Test periodic operations."""
        # Enable periodic analysis
        config = self.test_config.copy()
        config['enable_periodic_analysis'] = True
        
        engine = ObservationEngine(config)
        engine.start_observation()
        
        # Check that analysis was performed
        self.assertIsNotNone(engine._last_analysis)
        
        # Check that anomaly check was performed
        self.assertIsNotNone(engine._last_anomaly_check)
        
        engine.stop_observation()
    
    def test_component_integration(self):
        """Test integration of all components."""
        # Start observation
        self.engine.start_observation()
        
        # Add test data
        self._add_test_data()
        
        # Test that all components work together
        health = self.engine.get_system_health()
        self.assertTrue(health['components_status']['database'])
        self.assertTrue(health['components_status']['system_observer'])
        self.assertTrue(health['components_status']['meta_analyzer'])
        self.assertTrue(health['components_status']['anomaly_detector'])
        
        # Test that components can access each other's data
        metrics = self.engine.get_meta_metrics()
        self.assertIn('success_rates', metrics)
        
        anomalies = self.engine.get_anomalies()
        self.assertIn('anomalies_detected', anomalies)
        
        recommendations = self.engine.get_recommendations()
        self.assertIsInstance(recommendations, list)
    
    def _add_test_data(self):
        """Add test data to the database."""
        base_time = time.time() - 3600  # 1 hour ago
        
        # Add experiments
        for i in range(10):
            self.engine.database.insert_experiment(
                experiment_id=f'test_exp_{i}',
                experiment_type='neural_network',
                timestamp=base_time + i * 60,
                status='COMPLETED' if i % 3 != 0 else 'FAILED',
                execution_time=1.0 + i * 0.1,
                fitness_score=0.5 + i * 0.05,
                novelty_score=0.6 + i * 0.03
            )
        
        # Add resource usage
        for i in range(10):
            self.engine.database.insert_resource_usage(
                timestamp=base_time + i * 60,
                cpu_percent=50.0 + i * 2,
                memory_mb=256.0 + i * 10,
                active_jobs=2
            )
        
        # Add scheduler stats
        for i in range(10):
            self.engine.database.insert_scheduler_stats(
                timestamp=base_time + i * 60,
                pending_jobs=5,
                running_jobs=2,
                completed_jobs=i,
                failed_jobs=1,
                cancelled_jobs=0
            )
    
    def _add_test_data_with_anomalies(self):
        """Add test data that should generate anomalies."""
        base_time = time.time() - 1800  # 30 minutes ago
        
        # Add experiments with high failure rate
        for i in range(10):
            self.engine.database.insert_experiment(
                experiment_id=f'anomaly_exp_{i}',
                experiment_type='neural_network',
                timestamp=base_time + i * 60,
                status='FAILED' if i < 7 else 'COMPLETED',  # High failure rate
                execution_time=10.0 if i == 5 else 1.0,  # One outlier
                fitness_score=0.3 if i < 5 else 0.8,  # Fitness degradation
                novelty_score=0.7
            )
        
        # Add high resource usage
        for i in range(10):
            self.engine.database.insert_resource_usage(
                timestamp=base_time + i * 60,
                cpu_percent=90.0 if i >= 5 else 30.0,  # High CPU usage
                memory_mb=800.0 if i >= 5 else 200.0,  # High memory usage
                active_jobs=2
            )
        
        # Add scheduler with queue buildup
        for i in range(10):
            self.engine.database.insert_scheduler_stats(
                timestamp=base_time + i * 60,
                pending_jobs=15 if i >= 6 else 5,  # Queue buildup
                running_jobs=2,
                completed_jobs=i,
                failed_jobs=1,
                cancelled_jobs=0
            )


if __name__ == '__main__':
    unittest.main()
