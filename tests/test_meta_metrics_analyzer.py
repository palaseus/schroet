"""
Unit tests for MetaMetricsAnalyzer module.

Tests higher-order metrics computation, trend analysis, correlation calculations,
and comprehensive meta-report generation.
"""

import os
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from observation.metrics_database import MetricsDatabase
from observation.meta_metrics_analyzer import MetaMetricsAnalyzer


class TestMetaMetricsAnalyzer(unittest.TestCase):
    """Test cases for MetaMetricsAnalyzer."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        # Test configuration
        self.test_config = {
            'rolling_window_size': 10,
            'time_window_hours': 1,
            'min_samples_for_analysis': 5,
            'trend_analysis_periods': 3,
            'enable_caching': False,  # Disable for testing
            'cache_ttl_seconds': 60,
            'enable_detailed_analysis': True
        }
        
        self.database = MetricsDatabase(self.temp_db.name)
        self.analyzer = MetaMetricsAnalyzer(self.database, self.test_config)
        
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
        
        # Add experiments with varying success rates
        experiments_data = [
            # Neural network experiments
            ('nn_1', 'neural_network', base_time, 'COMPLETED', 1.0, 0.8, 0.7),
            ('nn_2', 'neural_network', base_time + 60, 'COMPLETED', 1.5, 0.9, 0.6),
            ('nn_3', 'neural_network', base_time + 120, 'FAILED', None, None, None),
            ('nn_4', 'neural_network', base_time + 180, 'COMPLETED', 2.0, 0.85, 0.8),
            ('nn_5', 'neural_network', base_time + 240, 'COMPLETED', 1.8, 0.9, 0.75),
            
            # Agent experiments
            ('agent_1', 'agent', base_time + 300, 'COMPLETED', 2.5, 0.7, 0.9),
            ('agent_2', 'agent', base_time + 360, 'COMPLETED', 3.0, 0.8, 0.85),
            ('agent_3', 'agent', base_time + 420, 'FAILED', None, None, None),
            ('agent_4', 'agent', base_time + 480, 'COMPLETED', 2.8, 0.75, 0.9),
            
            # Simulation experiments
            ('sim_1', 'simulation', base_time + 540, 'COMPLETED', 4.0, 0.6, 0.95),
            ('sim_2', 'simulation', base_time + 600, 'COMPLETED', 3.5, 0.65, 0.9),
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
        
        # Add mutation effectiveness data
        mutations_data = [
            ('parent_1', 'nn_1', 'parameter_mutation', 0.6, 0.8, 0.5, 0.7, True),
            ('parent_2', 'nn_2', 'parameter_mutation', 0.7, 0.9, 0.6, 0.6, True),
            ('parent_3', 'nn_3', 'parameter_mutation', 0.8, 0.5, 0.7, 0.4, False),
            ('parent_4', 'agent_1', 'structure_mutation', 0.5, 0.7, 0.8, 0.9, True),
            ('parent_5', 'agent_2', 'structure_mutation', 0.6, 0.8, 0.7, 0.85, True),
        ]
        
        for parent_id, child_id, mut_type, parent_fit, child_fit, parent_nov, child_nov, success in mutations_data:
            self.database.insert_mutation_effectiveness(
                timestamp=base_time + 100,
                parent_experiment_id=parent_id,
                child_experiment_id=child_id,
                mutation_type=mut_type,
                parent_fitness=parent_fit,
                child_fitness=child_fit,
                parent_novelty=parent_nov,
                child_novelty=child_nov,
                success=success
            )
        
        # Add scheduler statistics
        for i in range(10):
            self.database.insert_scheduler_stats(
                timestamp=base_time + i * 60,
                pending_jobs=5 - i,
                running_jobs=2,
                completed_jobs=i,
                failed_jobs=1,
                cancelled_jobs=0,
                avg_execution_time=2.0 + i * 0.1,
                avg_queue_time=1.0 + i * 0.05
            )
        
        # Add resource usage data
        for i in range(10):
            self.database.insert_resource_usage(
                timestamp=base_time + i * 60,
                cpu_percent=50.0 + i * 2,
                memory_mb=256.0 + i * 10,
                active_jobs=2,
                max_memory_mb=1024,
                max_cpu_percent=80
            )
    
    def test_compute_success_rates(self):
        """Test success rate computation."""
        result = self.analyzer.compute_success_rates()
        
        self.assertIn('overall_success_rate', result)
        self.assertIn('rolling_success_rates', result)
        self.assertIn('trend', result)
        self.assertIn('sample_count', result)
        
        # Check that we have enough samples
        self.assertGreaterEqual(result['sample_count'], 5)
        
        # Check overall success rate calculation
        self.assertGreaterEqual(result['overall_success_rate'], 0.0)
        self.assertLessEqual(result['overall_success_rate'], 1.0)
        
        # Check rolling success rates
        self.assertIsInstance(result['rolling_success_rates'], list)
        if result['rolling_success_rates']:
            rolling_rate = result['rolling_success_rates'][0]
            self.assertIn('timestamp', rolling_rate)
            self.assertIn('success_rate', rolling_rate)
            self.assertIn('window_size', rolling_rate)
    
    def test_compute_success_rates_with_filters(self):
        """Test success rate computation with filters."""
        # Test with experiment type filter
        result = self.analyzer.compute_success_rates(experiment_type='neural_network')
        
        self.assertIn('overall_success_rate', result)
        self.assertGreaterEqual(result['sample_count'], 0)
        
        # Test with time range filter
        current_time = time.time()
        start_time = current_time - 1800  # 30 minutes ago
        
        result = self.analyzer.compute_success_rates(start_time=start_time)
        self.assertIn('overall_success_rate', result)
    
    def test_compute_success_rates_insufficient_data(self):
        """Test success rate computation with insufficient data."""
        # Create analyzer with high minimum samples requirement
        config = self.test_config.copy()
        config['min_samples_for_analysis'] = 100
        
        analyzer = MetaMetricsAnalyzer(self.database, config)
        result = analyzer.compute_success_rates()
        
        self.assertEqual(result['overall_success_rate'], 0.0)
        self.assertEqual(result['trend'], 'insufficient_data')
        # Check that we have the expected number of test experiments
        self.assertGreater(result['sample_count'], 0)
    
    def test_analyze_mutation_effectiveness(self):
        """Test mutation effectiveness analysis."""
        result = self.analyzer.analyze_mutation_effectiveness()
        
        self.assertIn('overall_success_rate', result)
        self.assertIn('average_fitness_improvement', result)
        self.assertIn('average_novelty_change', result)
        self.assertIn('mutation_type_breakdown', result)
        self.assertIn('trend', result)
        self.assertIn('sample_count', result)
        
        # Check overall success rate
        self.assertGreaterEqual(result['overall_success_rate'], 0.0)
        self.assertLessEqual(result['overall_success_rate'], 1.0)
        
        # Check mutation type breakdown
        self.assertIsInstance(result['mutation_type_breakdown'], dict)
        for mut_type, breakdown in result['mutation_type_breakdown'].items():
            self.assertIn('count', breakdown)
            self.assertIn('success_rate', breakdown)
            self.assertIn('avg_fitness_delta', breakdown)
            self.assertIn('avg_novelty_delta', breakdown)
    
    def test_analyze_mutation_effectiveness_with_filter(self):
        """Test mutation effectiveness analysis with mutation type filter."""
        result = self.analyzer.analyze_mutation_effectiveness(mutation_type='parameter_mutation')
        
        self.assertIn('overall_success_rate', result)
        self.assertIn('sample_count', result)
        
        # All mutations should be parameter_mutation type
        mutations = self.database.query_time_series('mutation_effectiveness')
        filtered_mutations = [m for m in mutations if m['mutation_type'] == 'parameter_mutation']
        self.assertEqual(result['sample_count'], len(filtered_mutations))
    
    def test_compute_resource_efficiency(self):
        """Test resource efficiency computation."""
        result = self.analyzer.compute_resource_efficiency()
        
        self.assertIn('average_execution_time', result)
        self.assertIn('execution_time_vs_fitness_correlation', result)
        self.assertIn('resource_utilization_trends', result)
        self.assertIn('efficiency_score', result)
        self.assertIn('sample_count', result)
        
        # Check execution time
        self.assertGreaterEqual(result['average_execution_time'], 0.0)
        
        # Check correlation
        self.assertGreaterEqual(result['execution_time_vs_fitness_correlation'], -1.0)
        self.assertLessEqual(result['execution_time_vs_fitness_correlation'], 1.0)
        
        # Check resource trends
        trends = result['resource_utilization_trends']
        if trends:
            self.assertIn('average_cpu_usage', trends)
            self.assertIn('average_memory_usage', trends)
            self.assertIn('cpu_usage_trend', trends)
            self.assertIn('memory_usage_trend', trends)
    
    def test_analyze_scheduler_performance(self):
        """Test scheduler performance analysis."""
        result = self.analyzer.analyze_scheduler_performance()
        
        self.assertIn('average_throughput', result)
        self.assertIn('average_queue_time', result)
        self.assertIn('queue_buildup_trend', result)
        self.assertIn('utilization_efficiency', result)
        self.assertIn('sample_count', result)
        
        # Check throughput
        self.assertGreaterEqual(result['average_throughput'], 0.0)
        
        # Check utilization efficiency
        self.assertGreaterEqual(result['utilization_efficiency'], 0.0)
        self.assertLessEqual(result['utilization_efficiency'], 1.0)
        
        # Check trend values
        self.assertIn(result['queue_buildup_trend'], ['increasing', 'decreasing', 'stable', 'insufficient_data'])
    
    def test_analyze_novelty_fitness_tradeoffs(self):
        """Test novelty vs fitness trade-off analysis."""
        result = self.analyzer.analyze_novelty_fitness_tradeoffs()
        
        self.assertIn('fitness_novelty_correlation', result)
        self.assertIn('average_fitness', result)
        self.assertIn('average_novelty', result)
        self.assertIn('tradeoff_trend', result)
        self.assertIn('sample_count', result)
        
        # Check correlation
        self.assertGreaterEqual(result['fitness_novelty_correlation'], -1.0)
        self.assertLessEqual(result['fitness_novelty_correlation'], 1.0)
        
        # Check averages
        self.assertGreaterEqual(result['average_fitness'], 0.0)
        self.assertLessEqual(result['average_fitness'], 1.0)
        self.assertGreaterEqual(result['average_novelty'], 0.0)
        self.assertLessEqual(result['average_novelty'], 1.0)
        
        # Check trend values
        valid_trends = ['fitness_focused', 'novelty_focused', 'balanced_improvement', 
                       'declining_performance', 'stable', 'insufficient_data']
        self.assertIn(result['tradeoff_trend'], valid_trends)
    
    def test_analyze_experiment_type_distribution(self):
        """Test experiment type distribution analysis."""
        result = self.analyzer.analyze_experiment_type_distribution()
        
        self.assertIn('type_distribution', result)
        self.assertIn('success_rates_by_type', result)
        self.assertIn('trends_by_type', result)
        self.assertIn('total_experiments', result)
        self.assertIn('unique_types', result)
        self.assertIn('sample_count', result)
        
        # Check type distribution
        self.assertIsInstance(result['type_distribution'], dict)
        self.assertGreater(result['unique_types'], 0)
        
        # Check success rates by type
        self.assertIsInstance(result['success_rates_by_type'], dict)
        for exp_type, success_rate in result['success_rates_by_type'].items():
            self.assertGreaterEqual(success_rate, 0.0)
            self.assertLessEqual(success_rate, 1.0)
        
        # Check trends by type
        self.assertIsInstance(result['trends_by_type'], dict)
        for exp_type, trend in result['trends_by_type'].items():
            self.assertIn(trend, ['increasing', 'decreasing', 'stable', 'insufficient_data'])
    
    def test_generate_meta_report(self):
        """Test comprehensive meta-report generation."""
        result = self.analyzer.generate_meta_report()
        
        # Check main sections
        self.assertIn('report_timestamp', result)
        self.assertIn('analysis_period', result)
        self.assertIn('success_rates', result)
        self.assertIn('mutation_effectiveness', result)
        self.assertIn('resource_efficiency', result)
        self.assertIn('scheduler_performance', result)
        self.assertIn('novelty_fitness_tradeoffs', result)
        self.assertIn('experiment_type_distribution', result)
        self.assertIn('summary_insights', result)
        
        # Check timestamp
        self.assertIsInstance(result['report_timestamp'], float)
        self.assertGreater(result['report_timestamp'], 0)
        
        # Check summary insights
        self.assertIsInstance(result['summary_insights'], list)
    
    def test_trend_analysis(self):
        """Test trend analysis functionality."""
        # Test increasing trend
        increasing_values = [1, 2, 3, 4, 5]
        trend = self.analyzer._analyze_trend(increasing_values)
        self.assertEqual(trend, 'increasing')
        
        # Test decreasing trend
        decreasing_values = [5, 4, 3, 2, 1]
        trend = self.analyzer._analyze_trend(decreasing_values)
        self.assertEqual(trend, 'decreasing')
        
        # Test stable trend
        stable_values = [3, 3, 3, 3, 3]
        trend = self.analyzer._analyze_trend(stable_values)
        self.assertEqual(trend, 'stable')
        
        # Test insufficient data
        insufficient_values = [1, 2]
        trend = self.analyzer._analyze_trend(insufficient_values)
        self.assertEqual(trend, 'insufficient_data')
    
    def test_correlation_calculation(self):
        """Test correlation calculation functionality."""
        # Test positive correlation
        x_values = [1, 2, 3, 4, 5]
        y_values = [2, 4, 6, 8, 10]
        correlation = self.analyzer._calculate_correlation(x_values, y_values)
        self.assertAlmostEqual(correlation, 1.0, places=5)
        
        # Test negative correlation
        x_values = [1, 2, 3, 4, 5]
        y_values = [10, 8, 6, 4, 2]
        correlation = self.analyzer._calculate_correlation(x_values, y_values)
        self.assertAlmostEqual(correlation, -1.0, places=5)
        
        # Test no correlation
        x_values = [1, 2, 3, 4, 5]
        y_values = [1, 1, 1, 1, 1]
        correlation = self.analyzer._calculate_correlation(x_values, y_values)
        self.assertAlmostEqual(correlation, 0.0, places=5)
        
        # Test insufficient data
        x_values = [1]
        y_values = [2]
        correlation = self.analyzer._calculate_correlation(x_values, y_values)
        self.assertEqual(correlation, 0.0)
    
    def test_caching_functionality(self):
        """Test caching functionality."""
        # Enable caching
        config = self.test_config.copy()
        config['enable_caching'] = True
        config['cache_ttl_seconds'] = 60
        
        analyzer = MetaMetricsAnalyzer(self.database, config)
        
        # First call should populate cache
        result1 = analyzer.compute_success_rates()
        self.assertIn('overall_success_rate', result1)
        
        # Second call should use cache
        result2 = analyzer.compute_success_rates()
        self.assertEqual(result1, result2)
        
        # Clear cache
        analyzer.clear_cache()
        
        # Third call should recompute
        result3 = analyzer.compute_success_rates()
        self.assertEqual(result1, result3)  # Same result but recomputed
    
    def test_summary_insights_generation(self):
        """Test summary insights generation."""
        # Generate a report
        report = self.analyzer.generate_meta_report()
        
        # Check that insights are generated
        insights = report['summary_insights']
        self.assertIsInstance(insights, list)
        
        # Check that insights contain meaningful information
        if insights:
            for insight in insights:
                self.assertIsInstance(insight, str)
                self.assertGreater(len(insight), 0)
    
    def test_edge_cases(self):
        """Test edge cases and error handling."""
        # Test with empty database
        empty_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        empty_db.close()
        
        try:
            empty_database = MetricsDatabase(empty_db.name)
            analyzer = MetaMetricsAnalyzer(empty_database, self.test_config)
            
            # All analyses should handle empty data gracefully
            result = analyzer.compute_success_rates()
            self.assertEqual(result['overall_success_rate'], 0.0)
            self.assertEqual(result['trend'], 'insufficient_data')
            
            result = analyzer.analyze_mutation_effectiveness()
            self.assertEqual(result['overall_success_rate'], 0.0)
            self.assertEqual(result['trend'], 'insufficient_data')
            
            result = analyzer.compute_resource_efficiency()
            self.assertEqual(result['average_execution_time'], 0.0)
            self.assertEqual(result['efficiency_score'], 0.0)
            
            empty_database.close()
            
        finally:
            if os.path.exists(empty_db.name):
                os.unlink(empty_db.name)


if __name__ == '__main__':
    unittest.main()
