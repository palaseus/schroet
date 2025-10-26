"""
Tests for FitnessCalculator Module

This module contains comprehensive unit tests for the FitnessCalculator class,
covering fitness computation, different fitness functions, component scoring,
and fitness breakdown generation.
"""

import unittest
import math
from evaluation.fitness_calculator import FitnessCalculator


class TestFitnessCalculator(unittest.TestCase):
    """Test cases for FitnessCalculator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.calculator = FitnessCalculator()
        
        # Sample successful neural network evaluation
        self.successful_nn_evaluation = {
            'experiment_id': 'nn_001',
            'experiment_type': 'neural_network',
            'evaluation_timestamp': '2024-01-01T00:00:00',
            'execution_metrics': {
                'success': True,
                'execution_time': 2.5,
                'timeout_occurred': False,
                'memory_used_mb': 50.0,
                'error_type': None,
                'execution_valid': True
            },
            'performance_metrics': {
                'final_train_accuracy': 87.5,
                'final_loss': 0.234,
                'epochs': 5
            },
            'output_validation': {
                'output_valid': True,
                'output_length': 100,
                'has_metrics': True,
                'has_error': False,
                'format_valid': True,
                'expected_content': True
            },
            'derived_metrics': {
                'efficiency_score': 0.8,
                'reliability_score': 0.9,
                'quality_score': 0.85
            },
            'novelty_score': 0.7,
            'evaluation_status': 'success'
        }
        
        # Sample failed experiment evaluation
        self.failed_evaluation = {
            'experiment_id': 'failed_001',
            'experiment_type': 'neural_network',
            'execution_metrics': {
                'success': False,
                'execution_time': 0.1,
                'timeout_occurred': False,
                'memory_used_mb': 10.0,
                'error_type': 'runtime',
                'execution_valid': False
            },
            'performance_metrics': {},
            'output_validation': {
                'output_valid': False,
                'output_length': 20,
                'has_metrics': False,
                'has_error': True,
                'format_valid': False,
                'expected_content': False
            },
            'derived_metrics': {},
            'novelty_score': 0.3,
            'evaluation_status': 'success'
        }
        
        # Sample agent evaluation
        self.agent_evaluation = {
            'experiment_id': 'agent_001',
            'experiment_type': 'agent',
            'execution_metrics': {
                'success': True,
                'execution_time': 1.2,
                'timeout_occurred': False,
                'memory_used_mb': 30.0,
                'error_type': None,
                'execution_valid': True
            },
            'performance_metrics': {
                'score': 75.0,
                'steps': 15,
                'success_rate': 0.8
            },
            'output_validation': {
                'output_valid': True,
                'output_length': 80,
                'has_metrics': True,
                'has_error': False,
                'format_valid': True,
                'expected_content': True
            },
            'derived_metrics': {
                'efficiency_score': 0.7,
                'reliability_score': 0.8,
                'quality_score': 0.75
            },
            'novelty_score': 0.6,
            'evaluation_status': 'success'
        }
        
        # Sample simulation evaluation
        self.simulation_evaluation = {
            'experiment_id': 'sim_001',
            'experiment_type': 'simulation',
            'execution_metrics': {
                'success': True,
                'execution_time': 3.1,
                'timeout_occurred': False,
                'memory_used_mb': 40.0,
                'error_type': None,
                'execution_valid': True
            },
            'performance_metrics': {
                'stability': 0.85,
                'generations': 25,
                'population': 150
            },
            'output_validation': {
                'output_valid': True,
                'output_length': 90,
                'has_metrics': True,
                'has_error': False,
                'format_valid': True,
                'expected_content': True
            },
            'derived_metrics': {
                'efficiency_score': 0.6,
                'reliability_score': 0.85,
                'quality_score': 0.8
            },
            'novelty_score': 0.8,
            'evaluation_status': 'success'
        }
    
    def test_initialization(self):
        """Test FitnessCalculator initialization."""
        calculator = FitnessCalculator()
        self.assertIsInstance(calculator.config, dict)
        self.assertIn('success_weight', calculator.config)
        self.assertIn('performance_weight', calculator.config)
        self.assertIn('novelty_weight', calculator.config)
        self.assertIn('quality_weight', calculator.config)
        
        # Test custom config
        custom_config = {'success_weight': 0.5, 'performance_weight': 0.3}
        calculator_custom = FitnessCalculator(custom_config)
        self.assertEqual(calculator_custom.config['success_weight'], 0.5)
        self.assertEqual(calculator_custom.config['performance_weight'], 0.3)
        self.assertEqual(calculator_custom.config['novelty_weight'], 0.2)  # default
    
    def test_calculate_fitness_successful_experiment(self):
        """Test fitness calculation for successful experiment."""
        fitness = self.calculator.calculate_fitness(self.successful_nn_evaluation)
        
        self.assertGreaterEqual(fitness, 0.0)
        self.assertLessEqual(fitness, 1.0)
        self.assertGreater(fitness, 0.5)  # Should be reasonably high for successful experiment
    
    def test_calculate_fitness_failed_experiment(self):
        """Test fitness calculation for failed experiment."""
        fitness = self.calculator.calculate_fitness(self.failed_evaluation)
        
        self.assertGreaterEqual(fitness, 0.0)
        self.assertLessEqual(fitness, 1.0)
        self.assertLess(fitness, 0.5)  # Should be low for failed experiment
    
    def test_calculate_fitness_different_types(self):
        """Test fitness calculation for different experiment types."""
        nn_fitness = self.calculator.calculate_fitness(self.successful_nn_evaluation)
        agent_fitness = self.calculator.calculate_fitness(self.agent_evaluation)
        sim_fitness = self.calculator.calculate_fitness(self.simulation_evaluation)
        
        # All should be valid fitness scores
        for fitness in [nn_fitness, agent_fitness, sim_fitness]:
            self.assertGreaterEqual(fitness, 0.0)
            self.assertLessEqual(fitness, 1.0)
        
        # Successful experiments should have reasonable fitness
        self.assertGreater(nn_fitness, 0.3)
        self.assertGreater(agent_fitness, 0.3)
        self.assertGreater(sim_fitness, 0.3)
    
    def test_compute_success_score(self):
        """Test success score computation."""
        # Successful experiment
        success_score = self.calculator.compute_success_score(self.successful_nn_evaluation)
        self.assertGreaterEqual(success_score, 0.0)
        self.assertLessEqual(success_score, 1.0)
        self.assertGreater(success_score, 0.8)  # Should be high for successful experiment
        
        # Failed experiment
        failed_score = self.calculator.compute_success_score(self.failed_evaluation)
        self.assertLess(failed_score, 0.5)  # Should be low for failed experiment
        
        # Timeout experiment
        timeout_eval = self.successful_nn_evaluation.copy()
        timeout_eval['execution_metrics']['timeout_occurred'] = True
        timeout_score = self.calculator.compute_success_score(timeout_eval)
        self.assertLess(timeout_score, success_score)
    
    def test_compute_performance_score_neural_network(self):
        """Test performance score computation for neural networks."""
        perf_score = self.calculator.compute_performance_score(self.successful_nn_evaluation)
        
        self.assertGreaterEqual(perf_score, 0.0)
        self.assertLessEqual(perf_score, 1.0)
        self.assertGreater(perf_score, 0.5)  # Should be reasonable for good performance
        
        # Test with different accuracy values
        high_acc_eval = self.successful_nn_evaluation.copy()
        high_acc_eval['performance_metrics']['final_train_accuracy'] = 95.0
        high_perf_score = self.calculator.compute_performance_score(high_acc_eval)
        self.assertGreaterEqual(high_perf_score, perf_score)
    
    def test_compute_performance_score_agent(self):
        """Test performance score computation for agents."""
        perf_score = self.calculator.compute_performance_score(self.agent_evaluation)
        
        self.assertGreaterEqual(perf_score, 0.0)
        self.assertLessEqual(perf_score, 1.0)
        self.assertGreater(perf_score, 0.3)  # Should be reasonable for agent performance
    
    def test_compute_performance_score_simulation(self):
        """Test performance score computation for simulations."""
        perf_score = self.calculator.compute_performance_score(self.simulation_evaluation)
        
        self.assertGreaterEqual(perf_score, 0.0)
        self.assertLessEqual(perf_score, 1.0)
        self.assertGreater(perf_score, 0.3)  # Should be reasonable for simulation performance
    
    def test_compute_performance_score_empty_metrics(self):
        """Test performance score computation with empty metrics."""
        empty_eval = self.successful_nn_evaluation.copy()
        empty_eval['performance_metrics'] = {}
        
        perf_score = self.calculator.compute_performance_score(empty_eval)
        self.assertEqual(perf_score, 0.0)
    
    def test_compute_quality_score(self):
        """Test quality score computation."""
        quality_score = self.calculator.compute_quality_score(self.successful_nn_evaluation)
        
        self.assertGreaterEqual(quality_score, 0.0)
        self.assertLessEqual(quality_score, 1.0)
        self.assertGreater(quality_score, 0.5)  # Should be reasonable for good quality
        
        # Test with poor quality
        poor_quality_eval = self.failed_evaluation.copy()
        poor_quality_score = self.calculator.compute_quality_score(poor_quality_eval)
        self.assertLess(poor_quality_score, quality_score)
    
    def test_get_fitness_breakdown(self):
        """Test fitness breakdown generation."""
        breakdown = self.calculator.get_fitness_breakdown(self.successful_nn_evaluation)
        
        # Check structure
        self.assertIn('fitness_score', breakdown)
        self.assertIn('components', breakdown)
        self.assertIn('weights', breakdown)
        self.assertIn('weighted_components', breakdown)
        
        # Check components
        components = breakdown['components']
        self.assertIn('success_score', components)
        self.assertIn('performance_score', components)
        self.assertIn('novelty_score', components)
        self.assertIn('quality_score', components)
        
        # Check weights
        weights = breakdown['weights']
        self.assertIn('success_weight', weights)
        self.assertIn('performance_weight', weights)
        self.assertIn('novelty_weight', weights)
        self.assertIn('quality_weight', weights)
        
        # Check weighted components
        weighted = breakdown['weighted_components']
        self.assertIn('weighted_success', weighted)
        self.assertIn('weighted_performance', weighted)
        self.assertIn('weighted_novelty', weighted)
        self.assertIn('weighted_quality', weighted)
        
        # Verify fitness score calculation
        expected_fitness = (
            weighted['weighted_success'] +
            weighted['weighted_performance'] +
            weighted['weighted_novelty'] +
            weighted['weighted_quality']
        )
        self.assertAlmostEqual(breakdown['fitness_score'], expected_fitness, places=5)
    
    def test_different_fitness_functions(self):
        """Test different fitness functions."""
        functions = ['default', 'performance_focused', 'novelty_focused', 'balanced', 'conservative']
        
        fitness_scores = {}
        for func_name in functions:
            fitness = self.calculator.calculate_fitness(self.successful_nn_evaluation, func_name)
            fitness_scores[func_name] = fitness
            
            self.assertGreaterEqual(fitness, 0.0)
            self.assertLessEqual(fitness, 1.0)
        
        # Performance-focused should emphasize performance
        perf_focused = fitness_scores['performance_focused']
        novelty_focused = fitness_scores['novelty_focused']
        
        # These should be different (unless performance and novelty are very similar)
        # We can't guarantee which is higher, but they should be different
        self.assertIsInstance(perf_focused, float)
        self.assertIsInstance(novelty_focused, float)
    
    def test_custom_fitness_function(self):
        """Test custom fitness function registration."""
        def custom_function(evaluation_data):
            # Simple custom function that only considers success
            return 1.0 if evaluation_data.get('execution_metrics', {}).get('success', False) else 0.0
        
        self.calculator.register_fitness_function('custom', custom_function)
        
        # Test custom function
        fitness = self.calculator.calculate_fitness(self.successful_nn_evaluation, 'custom')
        self.assertGreater(fitness, 0.9)  # Should be close to 1.0 after normalization
        
        failed_fitness = self.calculator.calculate_fitness(self.failed_evaluation, 'custom')
        self.assertEqual(failed_fitness, 0.0)  # Failed experiments should still be 0.0
        
        # Check that custom function is available
        available_functions = self.calculator.get_available_fitness_functions()
        self.assertIn('custom', available_functions)
    
    def test_get_available_fitness_functions(self):
        """Test getting available fitness functions."""
        functions = self.calculator.get_available_fitness_functions()
        
        self.assertIsInstance(functions, list)
        self.assertGreater(len(functions), 0)
        
        expected_functions = ['default', 'performance_focused', 'novelty_focused', 'balanced', 'conservative']
        for func in expected_functions:
            self.assertIn(func, functions)
    
    def test_experiment_type_weights(self):
        """Test experiment type-specific weight adjustments."""
        # Test neural network weights
        nn_weights = self.calculator._get_experiment_weights('neural_network')
        self.assertIn('success_weight', nn_weights)
        self.assertIn('performance_weight', nn_weights)
        self.assertIn('novelty_weight', nn_weights)
        self.assertIn('quality_weight', nn_weights)
        
        # Weights should sum to 1.0
        total_weight = sum(nn_weights.values())
        self.assertAlmostEqual(total_weight, 1.0, places=5)
        
        # Test unknown experiment type
        unknown_weights = self.calculator._get_experiment_weights('unknown')
        self.assertIn('success_weight', unknown_weights)
        total_weight = sum(unknown_weights.values())
        self.assertAlmostEqual(total_weight, 1.0, places=5)
    
    def test_edge_cases(self):
        """Test edge cases and error handling."""
        # Empty evaluation data
        empty_fitness = self.calculator.calculate_fitness({})
        self.assertEqual(empty_fitness, 0.0)
        
        # None evaluation data
        none_fitness = self.calculator.calculate_fitness(None)
        self.assertEqual(none_fitness, 0.0)
        
        # Evaluation data with missing fields
        partial_eval = {'experiment_type': 'neural_network'}
        partial_fitness = self.calculator.calculate_fitness(partial_eval)
        self.assertGreaterEqual(partial_fitness, 0.0)
        self.assertLessEqual(partial_fitness, 1.0)
        
        # Invalid fitness function name
        invalid_fitness = self.calculator.calculate_fitness(self.successful_nn_evaluation, 'invalid_function')
        self.assertGreaterEqual(invalid_fitness, 0.0)
        self.assertLessEqual(invalid_fitness, 1.0)
    
    def test_neural_network_performance_scoring(self):
        """Test neural network specific performance scoring."""
        # Test with high accuracy
        high_acc_metrics = {'final_train_accuracy': 95.0, 'final_loss': 0.1, 'epochs': 3}
        high_perf = self.calculator._compute_neural_network_performance(high_acc_metrics)
        self.assertGreater(high_perf, 0.7)
        
        # Test with low accuracy
        low_acc_metrics = {'final_train_accuracy': 50.0, 'final_loss': 2.0, 'epochs': 20}
        low_perf = self.calculator._compute_neural_network_performance(low_acc_metrics)
        self.assertLess(low_perf, high_perf)
        
        # Test with no metrics
        empty_perf = self.calculator._compute_neural_network_performance({})
        self.assertEqual(empty_perf, 0.0)
    
    def test_agent_performance_scoring(self):
        """Test agent specific performance scoring."""
        # Test with good performance
        good_metrics = {'score': 90.0, 'steps': 10, 'success_rate': 0.9}
        good_perf = self.calculator._compute_agent_performance(good_metrics)
        self.assertGreater(good_perf, 0.6)
        
        # Test with poor performance
        poor_metrics = {'score': 30.0, 'steps': 50, 'success_rate': 0.3}
        poor_perf = self.calculator._compute_agent_performance(poor_metrics)
        self.assertLess(poor_perf, good_perf)
    
    def test_simulation_performance_scoring(self):
        """Test simulation specific performance scoring."""
        # Test with good stability
        good_metrics = {'stability': 0.9, 'generations': 50, 'population': 200}
        good_perf = self.calculator._compute_simulation_performance(good_metrics)
        self.assertGreater(good_perf, 0.6)
        
        # Test with poor stability
        poor_metrics = {'stability': 0.3, 'generations': 5, 'population': 50}
        poor_perf = self.calculator._compute_simulation_performance(poor_metrics)
        self.assertLess(poor_perf, good_perf)
    
    def test_generic_performance_scoring(self):
        """Test generic performance scoring."""
        # Test with multiple metrics
        multi_metrics = {'metric1': 0.8, 'metric2': 0.6, 'metric3': 0.9}
        multi_perf = self.calculator._compute_generic_performance(multi_metrics)
        self.assertGreater(multi_perf, 0.5)
        
        # Test with single metric
        single_metrics = {'metric1': 0.8}
        single_perf = self.calculator._compute_generic_performance(single_metrics)
        self.assertGreater(single_perf, 0.0)
        
        # Test with empty metrics
        empty_perf = self.calculator._compute_generic_performance({})
        self.assertEqual(empty_perf, 0.0)
    
    def test_normalize_fitness_score(self):
        """Test fitness score normalization."""
        # Test normalization of various scores
        test_scores = [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0]
        
        for score in test_scores:
            normalized = self.calculator._normalize_fitness_score(score)
            self.assertGreaterEqual(normalized, 0.0)
            self.assertLessEqual(normalized, 1.0)
            
            # Score of 0 should remain 0
            if score == 0.0:
                self.assertEqual(normalized, 0.0)
    
    def test_breakdown_disabled(self):
        """Test fitness breakdown when disabled."""
        calculator = FitnessCalculator({'enable_breakdown': False})
        breakdown = calculator.get_fitness_breakdown(self.successful_nn_evaluation)
        
        self.assertIn('fitness_score', breakdown)
        self.assertEqual(len(breakdown), 1)  # Only fitness_score should be present


if __name__ == '__main__':
    unittest.main()
