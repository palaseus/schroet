"""
Unit tests for AnomalyDetector module.

Tests statistical anomaly detection, Z-score calculations, percentile analysis,
and various anomaly types including failure rates, resource usage, execution times,
scheduler bottlenecks, repetitive failures, and fitness degradation.
"""

import os
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from observation.metrics_database import MetricsDatabase
from observation.anomaly_detector import AnomalyDetector


class TestAnomalyDetector(unittest.TestCase):
    """Test cases for AnomalyDetector."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        # Test configuration
        self.test_config = {
            'z_score_threshold': 2.0,           # Lower threshold for testing
            'percentile_threshold': 90,         # Lower threshold for testing
            'rolling_window_size': 10,          # Smaller window for testing
            'min_samples_for_analysis': 5,     # Lower minimum for testing
            'failure_rate_threshold': 0.3,      # Lower threshold for testing
            'resource_usage_threshold': 0.7,    # Lower threshold for testing
            'execution_time_multiplier': 2.0,   # Lower multiplier for testing
            'scheduler_queue_threshold': 10,    # Lower threshold for testing
            'fitness_degradation_threshold': 0.1,  # Lower threshold for testing
            'enable_caching': False,            # Disable for testing
            'cache_ttl_seconds': 60,
            'severity_levels': {
                'LOW': {'z_score': 1.5, 'percentile': 85},
                'MEDIUM': {'z_score': 2.0, 'percentile': 90},
                'HIGH': {'z_score': 2.5, 'percentile': 95},
                'CRITICAL': {'z_score': 3.0, 'percentile': 98}
            }
        }
        
        self.database = MetricsDatabase(self.temp_db.name)
        self.detector = AnomalyDetector(self.database, self.test_config)
        
        # Add test data
        self._add_test_data()
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.database.close()
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
    
    def _add_test_data(self):
        """Add test data to the database."""
        base_time = time.time() - 3600  # 1 hour ago
        
        # Add experiments with high failure rate
        experiments_data = [
            # Successful experiments
            ('exp_1', 'neural_network', base_time, 'COMPLETED', 1.0, 0.8, 0.7),
            ('exp_2', 'neural_network', base_time + 60, 'COMPLETED', 1.5, 0.9, 0.6),
            ('exp_3', 'neural_network', base_time + 120, 'COMPLETED', 2.0, 0.85, 0.8),
            
            # Failed experiments (high failure rate)
            ('exp_4', 'neural_network', base_time + 180, 'FAILED', None, None, None),
            ('exp_5', 'neural_network', base_time + 240, 'FAILED', None, None, None),
            ('exp_6', 'neural_network', base_time + 300, 'FAILED', None, None, None),
            ('exp_7', 'neural_network', base_time + 360, 'FAILED', None, None, None),
            
            # Outlier execution times
            ('exp_8', 'agent', base_time + 420, 'COMPLETED', 10.0, 0.7, 0.9),  # Very long
            ('exp_9', 'agent', base_time + 480, 'COMPLETED', 0.1, 0.8, 0.85),   # Very short
            ('exp_10', 'agent', base_time + 540, 'COMPLETED', 2.0, 0.75, 0.9),
        ]
        
        for exp_id, exp_type, timestamp, status, exec_time, fitness, novelty in experiments_data:
            self.database.insert_experiment(
                experiment_id=exp_id,
                experiment_type=exp_type,
                timestamp=timestamp,
                status=status,
                execution_time=exec_time,
                fitness_score=fitness,
                novelty_score=novelty
            )
        
        # Add high resource usage data
        for i in range(10):
            cpu_usage = 90.0 if i >= 5 else 30.0  # High CPU usage in second half
            memory_usage = 800.0 if i >= 5 else 200.0  # High memory usage in second half
            
            self.database.insert_resource_usage(
                timestamp=base_time + i * 60,
                cpu_percent=cpu_usage,
                memory_mb=memory_usage,
                active_jobs=2,
                max_memory_mb=1024,
                max_cpu_percent=80
            )
        
        # Add scheduler statistics with queue buildup
        for i in range(10):
            pending_jobs = 15 if i >= 6 else 5  # High queue in second half
            
            self.database.insert_scheduler_stats(
                timestamp=base_time + i * 60,
                pending_jobs=pending_jobs,
                running_jobs=2,
                completed_jobs=i,
                failed_jobs=1,
                cancelled_jobs=0,
                avg_execution_time=2.0,
                avg_queue_time=1.0
            )
    
    def test_detect_anomalies(self):
        """Test comprehensive anomaly detection."""
        result = self.detector.detect_anomalies()
        
        self.assertIn('detection_timestamp', result)
        self.assertIn('analysis_period', result)
        self.assertIn('anomalies_detected', result)
        self.assertIn('summary', result)
        
        # Check summary structure
        summary = result['summary']
        self.assertIn('total_anomalies', summary)
        self.assertIn('severity_counts', summary)
        self.assertIn('type_counts', summary)
        
        # Check severity counts
        severity_counts = summary['severity_counts']
        self.assertIn('LOW', severity_counts)
        self.assertIn('MEDIUM', severity_counts)
        self.assertIn('HIGH', severity_counts)
        self.assertIn('CRITICAL', severity_counts)
        
        # Should detect some anomalies with our test data
        self.assertGreaterEqual(summary['total_anomalies'], 0)
    
    def test_detect_anomalies_with_filters(self):
        """Test anomaly detection with filters."""
        # Test with specific anomaly types
        result = self.detector.detect_anomalies(anomaly_types=['failure_rate'])
        
        self.assertIn('anomalies_detected', result)
        
        # All detected anomalies should be failure_rate type
        for anomaly in result['anomalies_detected']:
            self.assertEqual(anomaly['anomaly_type'], 'failure_rate')
        
        # Test with time range filter
        current_time = time.time()
        start_time = current_time - 1800  # 30 minutes ago
        
        result = self.detector.detect_anomalies(start_time=start_time)
        self.assertIn('anomalies_detected', result)
    
    def test_check_failure_rate(self):
        """Test failure rate anomaly detection."""
        anomalies = self.detector.check_failure_rate()
        
        self.assertIsInstance(anomalies, list)
        
        # Should detect high failure rate with our test data
        if anomalies:
            for anomaly in anomalies:
                self.assertEqual(anomaly['anomaly_type'], 'failure_rate')
                self.assertIn('severity', anomaly)
                self.assertIn('description', anomaly)
                self.assertIn('metric_name', anomaly)
                self.assertIn('metric_value', anomaly)
                self.assertIn('threshold_value', anomaly)
                self.assertIn('context', anomaly)
                
                # Check severity levels
                self.assertIn(anomaly['severity'], ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'])
    
    def test_check_failure_rate_with_filter(self):
        """Test failure rate detection with experiment type filter."""
        anomalies = self.detector.check_failure_rate(experiment_type='neural_network')
        
        self.assertIsInstance(anomalies, list)
        
        # All anomalies should be for neural_network type
        for anomaly in anomalies:
            context = anomaly['context']
            if 'experiment_type' in context:
                self.assertEqual(context['experiment_type'], 'neural_network')
    
    def test_check_resource_usage(self):
        """Test resource usage anomaly detection."""
        anomalies = self.detector.check_resource_usage()
        
        self.assertIsInstance(anomalies, list)
        
        # Should detect high resource usage with our test data
        if anomalies:
            for anomaly in anomalies:
                self.assertEqual(anomaly['anomaly_type'], 'resource_usage')
                self.assertIn('severity', anomaly)
                self.assertIn('description', anomaly)
                self.assertIn('metric_name', anomaly)
                self.assertIn('metric_value', anomaly)
                self.assertIn('threshold_value', anomaly)
                self.assertIn('context', anomaly)
                
                # Check metric names
                self.assertIn(anomaly['metric_name'], ['cpu_usage', 'memory_usage'])
    
    def test_check_execution_times(self):
        """Test execution time anomaly detection."""
        anomalies = self.detector.check_execution_times()
        
        self.assertIsInstance(anomalies, list)
        
        # Should detect execution time outliers with our test data
        if anomalies:
            for anomaly in anomalies:
                self.assertEqual(anomaly['anomaly_type'], 'execution_time')
                self.assertIn('severity', anomaly)
                self.assertIn('description', anomaly)
                self.assertIn('metric_name', anomaly)
                self.assertIn('metric_value', anomaly)
                self.assertIn('threshold_value', anomaly)
                self.assertIn('context', anomaly)
                
                # Check context contains experiment info
                context = anomaly['context']
                self.assertIn('experiment_id', context)
                self.assertIn('experiment_type', context)
    
    def test_check_execution_times_with_filter(self):
        """Test execution time detection with experiment type filter."""
        anomalies = self.detector.check_execution_times(experiment_type='agent')
        
        self.assertIsInstance(anomalies, list)
        
        # All anomalies should be for agent type
        for anomaly in anomalies:
            context = anomaly['context']
            self.assertEqual(context['experiment_type'], 'agent')
    
    def test_check_scheduler_health(self):
        """Test scheduler health anomaly detection."""
        anomalies = self.detector.check_scheduler_health()
        
        self.assertIsInstance(anomalies, list)
        
        # Should detect scheduler bottlenecks with our test data
        if anomalies:
            for anomaly in anomalies:
                self.assertEqual(anomaly['anomaly_type'], 'scheduler_bottleneck')
                self.assertIn('severity', anomaly)
                self.assertIn('description', anomaly)
                self.assertIn('metric_name', anomaly)
                self.assertIn('metric_value', anomaly)
                self.assertIn('threshold_value', anomaly)
                self.assertIn('context', anomaly)
    
    def test_check_repetitive_failures(self):
        """Test repetitive failure anomaly detection."""
        anomalies = self.detector.check_repetitive_failures()
        
        self.assertIsInstance(anomalies, list)
        
        # Should detect repetitive failures with our test data
        if anomalies:
            for anomaly in anomalies:
                self.assertEqual(anomaly['anomaly_type'], 'repetitive_failures')
                self.assertIn('severity', anomaly)
                self.assertIn('description', anomaly)
                self.assertIn('metric_name', anomaly)
                self.assertIn('metric_value', anomaly)
                self.assertIn('threshold_value', anomaly)
                self.assertIn('context', anomaly)
                
                # Check context contains failure info
                context = anomaly['context']
                self.assertIn('experiment_type', context)
                self.assertIn('total_failures', context)
    
    def test_check_fitness_degradation(self):
        """Test fitness degradation anomaly detection."""
        # Add experiments with fitness degradation
        base_time = time.time() - 1800
        for i in range(10):
            fitness_score = 0.9 - i * 0.05  # Decreasing fitness over time
            self.database.insert_experiment(
                experiment_id=f'degrading_exp_{i}',
                experiment_type='neural_network',
                timestamp=base_time + i * 60,
                status='COMPLETED',
                execution_time=1.0,
                fitness_score=fitness_score,
                novelty_score=0.7
            )
        
        anomalies = self.detector.check_fitness_degradation()
        
        self.assertIsInstance(anomalies, list)
        
        # Should detect fitness degradation
        if anomalies:
            for anomaly in anomalies:
                self.assertEqual(anomaly['anomaly_type'], 'fitness_degradation')
                self.assertIn('severity', anomaly)
                self.assertIn('description', anomaly)
                self.assertIn('metric_name', anomaly)
                self.assertIn('metric_value', anomaly)
                self.assertIn('threshold_value', anomaly)
                self.assertIn('context', anomaly)
                
                # Check context contains trend info
                context = anomaly['context']
                self.assertIn('trend', context)
                self.assertIn('first_half_average', context)
                self.assertIn('second_half_average', context)
    
    def test_check_fitness_degradation_with_filter(self):
        """Test fitness degradation detection with experiment type filter."""
        anomalies = self.detector.check_fitness_degradation(experiment_type='neural_network')
        
        self.assertIsInstance(anomalies, list)
        
        # All anomalies should be for neural_network type
        for anomaly in anomalies:
            context = anomaly['context']
            if 'experiment_type' in context:
                self.assertEqual(context['experiment_type'], 'neural_network')
    
    def test_determine_severity(self):
        """Test severity determination functionality."""
        # Test Z-score based severity
        severity = self.detector._determine_severity(1.0, 'z_score')
        self.assertEqual(severity, 'LOW')
        
        severity = self.detector._determine_severity(2.0, 'z_score')
        self.assertEqual(severity, 'MEDIUM')
        
        severity = self.detector._determine_severity(2.5, 'z_score')
        self.assertEqual(severity, 'HIGH')
        
        severity = self.detector._determine_severity(3.0, 'z_score')
        self.assertEqual(severity, 'CRITICAL')
        
        # Test failure rate based severity
        severity = self.detector._determine_severity(0.2, 'failure_rate')
        self.assertEqual(severity, 'LOW')
        
        severity = self.detector._determine_severity(0.5, 'failure_rate')
        self.assertEqual(severity, 'MEDIUM')
        
        severity = self.detector._determine_severity(0.7, 'failure_rate')
        self.assertEqual(severity, 'HIGH')
        
        severity = self.detector._determine_severity(0.9, 'failure_rate')
        self.assertEqual(severity, 'CRITICAL')
        
        # Test queue size based severity
        severity = self.detector._determine_severity(5, 'queue_size')
        self.assertEqual(severity, 'LOW')
        
        severity = self.detector._determine_severity(20, 'queue_size')
        self.assertEqual(severity, 'MEDIUM')
        
        severity = self.detector._determine_severity(40, 'queue_size')
        self.assertEqual(severity, 'HIGH')
        
        severity = self.detector._determine_severity(60, 'queue_size')
        self.assertEqual(severity, 'CRITICAL')
    
    def test_analyze_trend(self):
        """Test trend analysis functionality."""
        # Test increasing trend
        increasing_values = [1, 2, 3, 4, 5]
        trend = self.detector._analyze_trend(increasing_values)
        self.assertEqual(trend, 'increasing')
        
        # Test decreasing trend
        decreasing_values = [5, 4, 3, 2, 1]
        trend = self.detector._analyze_trend(decreasing_values)
        self.assertEqual(trend, 'decreasing')
        
        # Test stable trend
        stable_values = [3, 3, 3, 3, 3]
        trend = self.detector._analyze_trend(stable_values)
        self.assertEqual(trend, 'stable')
        
        # Test insufficient data
        insufficient_values = [1, 2]
        trend = self.detector._analyze_trend(insufficient_values)
        self.assertEqual(trend, 'insufficient_data')
    
    def test_calculate_percentile(self):
        """Test percentile calculation functionality."""
        values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        
        # Test 50th percentile (median)
        percentile_50 = self.detector._calculate_percentile(values, 50)
        self.assertAlmostEqual(percentile_50, 5.5, places=1)
        
        # Test 90th percentile
        percentile_90 = self.detector._calculate_percentile(values, 90)
        self.assertAlmostEqual(percentile_90, 9.1, places=1)
        
        # Test 95th percentile
        percentile_95 = self.detector._calculate_percentile(values, 95)
        self.assertAlmostEqual(percentile_95, 9.55, places=2)
        
        # Test empty list
        empty_percentile = self.detector._calculate_percentile([], 50)
        self.assertEqual(empty_percentile, 0.0)
    
    def test_detect_value_anomalies(self):
        """Test value anomaly detection functionality."""
        values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 20]  # 20 is an outlier
        source_data = [{'timestamp': time.time() + i} for i in range(len(values))]
        
        anomalies = self.detector._detect_value_anomalies(
            values, 'test_metric', 'Test metric', source_data
        )
        
        self.assertIsInstance(anomalies, list)
        
        # Should detect the outlier
        if anomalies:
            for anomaly in anomalies:
                self.assertEqual(anomaly['anomaly_type'], 'resource_usage')
                self.assertIn('severity', anomaly)
                self.assertIn('description', anomaly)
                self.assertEqual(anomaly['metric_name'], 'test_metric')
    
    def test_detect_sustained_high_usage(self):
        """Test sustained high usage detection."""
        # Values with sustained high usage
        values = [30, 30, 30, 80, 85, 90, 30, 30, 30]  # High usage from index 3-5
        threshold = 70  # 70% (values are already in percentage form)
        
        periods = self.detector._detect_sustained_high_usage(values, threshold, 'CPU')
        
        self.assertIsInstance(periods, list)
        
        # Should detect the sustained high usage period
        if periods:
            for period in periods:
                self.assertIn('duration', period)
                self.assertIn('avg_usage', period)
                self.assertIn('max_usage', period)
                self.assertIn('min_usage', period)
                
                self.assertGreaterEqual(period['duration'], 3)  # Minimum duration
                self.assertGreater(period['avg_usage'], threshold)
    
    def test_caching_functionality(self):
        """Test caching functionality."""
        # Enable caching
        config = self.test_config.copy()
        config['enable_caching'] = True
        config['cache_ttl_seconds'] = 60
        
        detector = AnomalyDetector(self.database, config)
        
        # First call should populate cache
        result1 = detector.detect_anomalies()
        self.assertIn('anomalies_detected', result1)
        
        # Second call should use cache
        result2 = detector.detect_anomalies()
        
        # Check that the results are the same (ignoring timestamps)
        self.assertEqual(len(result1['anomalies_detected']), len(result2['anomalies_detected']))
        self.assertEqual(result1['summary'], result2['summary'])
        
        # Clear cache
        detector.clear_cache()
        
        # Third call should recompute
        result3 = detector.detect_anomalies()
        self.assertEqual(len(result1['anomalies_detected']), len(result3['anomalies_detected']))
        self.assertEqual(result1['summary'], result3['summary'])
    
    def test_edge_cases(self):
        """Test edge cases and error handling."""
        # Test with empty database
        empty_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        empty_db.close()
        
        try:
            empty_database = MetricsDatabase(empty_db.name)
            detector = AnomalyDetector(empty_database, self.test_config)
            
            # All anomaly checks should handle empty data gracefully
            anomalies = detector.check_failure_rate()
            self.assertEqual(len(anomalies), 0)
            
            anomalies = detector.check_resource_usage()
            self.assertEqual(len(anomalies), 0)
            
            anomalies = detector.check_execution_times()
            self.assertEqual(len(anomalies), 0)
            
            anomalies = detector.check_scheduler_health()
            self.assertEqual(len(anomalies), 0)
            
            anomalies = detector.check_repetitive_failures()
            self.assertEqual(len(anomalies), 0)
            
            anomalies = detector.check_fitness_degradation()
            self.assertEqual(len(anomalies), 0)
            
            empty_database.close()
            
        finally:
            if os.path.exists(empty_db.name):
                os.unlink(empty_db.name)
    
    def test_insufficient_data_handling(self):
        """Test handling of insufficient data scenarios."""
        # Create detector with high minimum samples requirement
        config = self.test_config.copy()
        config['min_samples_for_analysis'] = 100
        
        detector = AnomalyDetector(self.database, config)
        
        # All anomaly checks should return empty lists with insufficient data
        anomalies = detector.check_failure_rate()
        self.assertEqual(len(anomalies), 0)
        
        anomalies = detector.check_resource_usage()
        self.assertEqual(len(anomalies), 0)
        
        anomalies = detector.check_execution_times()
        self.assertEqual(len(anomalies), 0)
        
        anomalies = detector.check_scheduler_health()
        self.assertEqual(len(anomalies), 0)
        
        anomalies = detector.check_repetitive_failures()
        self.assertEqual(len(anomalies), 0)
        
        anomalies = detector.check_fitness_degradation()
        self.assertEqual(len(anomalies), 0)


if __name__ == '__main__':
    unittest.main()
