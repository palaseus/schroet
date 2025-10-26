"""
Tests for MetricsEvaluator Module

This module contains comprehensive unit tests for the MetricsEvaluator class,
covering execution validation, performance metrics extraction, output validation,
and derived metrics computation.
"""

import unittest
import json
from datetime import datetime
from evaluation.metrics_evaluator import MetricsEvaluator


class TestMetricsEvaluator(unittest.TestCase):
    """Test cases for MetricsEvaluator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.evaluator = MetricsEvaluator()
        
        # Sample successful neural network experiment
        self.successful_nn_experiment = {
            'experiment_id': 'test_nn_001',
            'experiment_type': 'neural_network',
            'code': 'print("Neural network training")',
            'parameters': {
                'framework': 'pytorch',
                'layers': [10, 5, 2],
                'learning_rate': 0.01
            },
            'metadata': {
                'framework': 'pytorch',
                'template_version': '1.0',
                'generation_timestamp': datetime.now().isoformat()
            },
            'execution_result': {
                'success': True,
                'output': '''Neural network training
Epoch 1/5: Loss: 0.693, Accuracy: 50.0%
Epoch 2/5: Loss: 0.512, Accuracy: 65.0%
Epoch 3/5: Loss: 0.398, Accuracy: 75.0%
Epoch 4/5: Loss: 0.301, Accuracy: 82.0%
Epoch 5/5: Loss: 0.234, Accuracy: 87.5%
Final Training Accuracy: 87.5%
Metrics: {"final_train_accuracy": 87.5, "final_loss": 0.234, "epochs": 5}''',
                'metrics': {
                    'final_train_accuracy': 87.5,
                    'final_loss': 0.234,
                    'epochs': 5
                },
                'execution_time': 2.5,
                'error': ''
            }
        }
        
        # Sample failed experiment
        self.failed_experiment = {
            'experiment_id': 'test_failed_001',
            'experiment_type': 'neural_network',
            'code': 'print("This will fail")\nraise Exception("Test error")',
            'parameters': {'framework': 'pytorch'},
            'metadata': {'framework': 'pytorch'},
            'execution_result': {
                'success': False,
                'output': 'This will fail\nException: Test error',
                'metrics': {},
                'execution_time': 0.1,
                'error': 'Exception: Test error'
            }
        }
        
        # Sample agent experiment
        self.agent_experiment = {
            'experiment_id': 'test_agent_001',
            'experiment_type': 'agent',
            'code': 'print("Agent simulation")',
            'parameters': {'agent_type': 'if_then'},
            'metadata': {'agent_type': 'if_then'},
            'execution_result': {
                'success': True,
                'output': '''Agent simulation
Step 1: Score: 10
Step 2: Score: 15
Step 3: Score: 20
Final Score: 20
Success Rate: 0.8
Metrics: {"score": 20, "steps": 3, "success_rate": 0.8}''',
                'metrics': {
                    'score': 20,
                    'steps': 3,
                    'success_rate': 0.8
                },
                'execution_time': 1.2,
                'error': ''
            }
        }
        
        # Sample simulation experiment
        self.simulation_experiment = {
            'experiment_id': 'test_sim_001',
            'experiment_type': 'simulation',
            'code': 'print("Cellular automata simulation")',
            'parameters': {'simulation_type': 'cellular_automata'},
            'metadata': {'simulation_type': 'cellular_automata'},
            'execution_result': {
                'success': True,
                'output': '''Cellular automata simulation
Generation 1: Population: 100
Generation 2: Population: 95
Generation 3: Population: 90
Final Stability: 0.85
Metrics: {"stability": 0.85, "generations": 3, "population": 90}''',
                'metrics': {
                    'stability': 0.85,
                    'generations': 3,
                    'population': 90
                },
                'execution_time': 3.1,
                'error': ''
            }
        }
    
    def test_initialization(self):
        """Test MetricsEvaluator initialization."""
        evaluator = MetricsEvaluator()
        self.assertIsInstance(evaluator.config, dict)
        self.assertIn('timeout_threshold', evaluator.config)
        self.assertIn('memory_threshold_mb', evaluator.config)
        
        # Test custom config
        custom_config = {'timeout_threshold': 60.0}
        evaluator_custom = MetricsEvaluator(custom_config)
        self.assertEqual(evaluator_custom.config['timeout_threshold'], 60.0)
        self.assertEqual(evaluator_custom.config['memory_threshold_mb'], 100.0)  # default
    
    def test_evaluate_successful_neural_network(self):
        """Test evaluation of successful neural network experiment."""
        evaluation = self.evaluator.evaluate_experiment(self.successful_nn_experiment)
        
        # Check basic structure
        self.assertIn('experiment_id', evaluation)
        self.assertIn('experiment_type', evaluation)
        self.assertIn('execution_metrics', evaluation)
        self.assertIn('performance_metrics', evaluation)
        self.assertIn('output_validation', evaluation)
        self.assertIn('derived_metrics', evaluation)
        
        # Check execution metrics
        exec_metrics = evaluation['execution_metrics']
        self.assertTrue(exec_metrics['success'])
        self.assertEqual(exec_metrics['execution_time'], 2.5)
        self.assertFalse(exec_metrics['timeout_occurred'])
        self.assertTrue(exec_metrics['execution_valid'])
        
        # Check performance metrics
        perf_metrics = evaluation['performance_metrics']
        self.assertIn('final_train_accuracy', perf_metrics)
        self.assertEqual(perf_metrics['final_train_accuracy'], 87.5)
        self.assertIn('final_loss', perf_metrics)
        self.assertEqual(perf_metrics['final_loss'], 0.234)
        
        # Check output validation
        output_val = evaluation['output_validation']
        self.assertTrue(output_val['output_valid'])
        self.assertTrue(output_val['has_metrics'])
        self.assertFalse(output_val['has_error'])
        
        # Check derived metrics
        derived = evaluation['derived_metrics']
        self.assertIn('efficiency_score', derived)
        self.assertIn('reliability_score', derived)
        self.assertIn('quality_score', derived)
        self.assertGreater(derived['efficiency_score'], 0.0)
        self.assertGreater(derived['reliability_score'], 0.0)
    
    def test_evaluate_failed_experiment(self):
        """Test evaluation of failed experiment."""
        evaluation = self.evaluator.evaluate_experiment(self.failed_experiment)
        
        # Check execution metrics
        exec_metrics = evaluation['execution_metrics']
        self.assertFalse(exec_metrics['success'])
        self.assertEqual(exec_metrics['execution_time'], 0.1)
        self.assertEqual(exec_metrics['error_type'], 'runtime')
        self.assertFalse(exec_metrics['execution_valid'])
        
        # Check output validation
        output_val = evaluation['output_validation']
        self.assertTrue(output_val['has_error'])
        self.assertFalse(output_val['output_valid'])
        
        # Check derived metrics (should be low)
        derived = evaluation['derived_metrics']
        self.assertLess(derived['reliability_score'], 0.5)
    
    def test_evaluate_agent_experiment(self):
        """Test evaluation of agent experiment."""
        evaluation = self.evaluator.evaluate_experiment(self.agent_experiment)
        
        # Check performance metrics
        perf_metrics = evaluation['performance_metrics']
        self.assertIn('score', perf_metrics)
        self.assertEqual(perf_metrics['score'], 20)
        self.assertIn('steps', perf_metrics)
        self.assertEqual(perf_metrics['steps'], 3)
        self.assertIn('success_rate', perf_metrics)
        self.assertEqual(perf_metrics['success_rate'], 0.8)
        
        # Check execution metrics
        exec_metrics = evaluation['execution_metrics']
        self.assertTrue(exec_metrics['success'])
        self.assertEqual(exec_metrics['execution_time'], 1.2)
    
    def test_evaluate_simulation_experiment(self):
        """Test evaluation of simulation experiment."""
        evaluation = self.evaluator.evaluate_experiment(self.simulation_experiment)
        
        # Check performance metrics
        perf_metrics = evaluation['performance_metrics']
        self.assertIn('stability', perf_metrics)
        self.assertEqual(perf_metrics['stability'], 0.85)
        self.assertIn('generations', perf_metrics)
        self.assertEqual(perf_metrics['generations'], 3)
        self.assertIn('population', perf_metrics)
        self.assertEqual(perf_metrics['population'], 90)
        
        # Check execution metrics
        exec_metrics = evaluation['execution_metrics']
        self.assertTrue(exec_metrics['success'])
        self.assertEqual(exec_metrics['execution_time'], 3.1)
    
    def test_validate_execution(self):
        """Test execution validation."""
        # Valid execution
        valid_execution = {
            'success': True,
            'execution_time': 2.5,
            'error': ''
        }
        self.assertTrue(self.evaluator.validate_execution(valid_execution))
        
        # Invalid execution - missing fields
        invalid_execution = {'success': True}
        self.assertFalse(self.evaluator.validate_execution(invalid_execution))
        
        # Invalid execution - timeout
        timeout_execution = {
            'success': True,
            'execution_time': 35.0,  # Above threshold
            'error': ''
        }
        self.assertFalse(self.evaluator.validate_execution(timeout_execution))
        
        # Invalid execution - too fast
        too_fast_execution = {
            'success': True,
            'execution_time': 0.05,  # Below minimum
            'error': ''
        }
        self.assertFalse(self.evaluator.validate_execution(too_fast_execution))
    
    def test_extract_performance_metrics(self):
        """Test performance metrics extraction."""
        # Test with metrics in execution result
        metrics = self.evaluator.extract_performance_metrics(self.successful_nn_experiment)
        self.assertIn('final_train_accuracy', metrics)
        self.assertEqual(metrics['final_train_accuracy'], 87.5)
        
        # Test with empty experiment
        empty_experiment = {
            'experiment_type': 'neural_network',
            'execution_result': {'output': '', 'metrics': {}}
        }
        metrics = self.evaluator.extract_performance_metrics(empty_experiment)
        self.assertEqual(len(metrics), 0)
    
    def test_validate_output(self):
        """Test output validation."""
        # Valid output
        valid_output = '''Neural network training
Final Training Accuracy: 87.5%
Metrics: {"accuracy": 87.5}'''
        validation = self.evaluator.validate_output(valid_output)
        self.assertTrue(validation['output_valid'])
        self.assertTrue(validation['has_metrics'])
        self.assertFalse(validation['has_error'])
        self.assertTrue(validation['expected_content'])
        
        # Output with error
        error_output = '''Error: Something went wrong
Exception: Test error'''
        validation = self.evaluator.validate_output(error_output)
        self.assertFalse(validation['output_valid'])
        self.assertTrue(validation['has_error'])
        
        # Empty output
        validation = self.evaluator.validate_output('')
        self.assertFalse(validation['output_valid'])
        self.assertEqual(validation['output_length'], 0)
        
        # None output
        validation = self.evaluator.validate_output(None)
        self.assertFalse(validation['output_valid'])
    
    def test_compute_efficiency_score(self):
        """Test efficiency score computation."""
        # High efficiency (fast execution, good performance)
        exec_result = {'execution_time': 1.0}
        perf_metrics = {'final_train_accuracy': 90.0}
        score = self.evaluator.compute_efficiency_score(exec_result, perf_metrics, 'neural_network')
        self.assertGreater(score, 0.8)
        
        # Low efficiency (slow execution)
        exec_result = {'execution_time': 25.0}
        perf_metrics = {'final_train_accuracy': 90.0}
        score = self.evaluator.compute_efficiency_score(exec_result, perf_metrics, 'neural_network')
        self.assertLess(score, 0.5)
        
        # Zero execution time
        exec_result = {'execution_time': 0.0}
        perf_metrics = {}
        score = self.evaluator.compute_efficiency_score(exec_result, perf_metrics, 'neural_network')
        self.assertEqual(score, 0.0)
    
    def test_compute_reliability_score(self):
        """Test reliability score computation."""
        # High reliability
        exec_result = {'success': True, 'execution_time': 2.0, 'error': ''}
        perf_metrics = {'accuracy': 85.0}
        score = self.evaluator.compute_reliability_score(exec_result, perf_metrics)
        self.assertGreater(score, 0.8)
        
        # Low reliability
        exec_result = {'success': False, 'execution_time': 35.0, 'error': 'Timeout'}
        perf_metrics = {}
        score = self.evaluator.compute_reliability_score(exec_result, perf_metrics)
        self.assertLess(score, 0.5)
    
    def test_compute_quality_score(self):
        """Test quality score computation."""
        # High quality metrics
        perf_metrics = {
            'accuracy': 85.0,
            'loss': 0.2,
            'epochs': 10
        }
        score = self.evaluator.compute_quality_score(perf_metrics)
        self.assertEqual(score, 1.0)
        
        # Mixed quality metrics
        perf_metrics = {
            'accuracy': 85.0,
            'loss': float('nan'),  # Invalid
            'epochs': 10
        }
        score = self.evaluator.compute_quality_score(perf_metrics)
        self.assertLess(score, 1.0)
        
        # Empty metrics
        score = self.evaluator.compute_quality_score({})
        self.assertEqual(score, 0.0)
    
    def test_edge_cases(self):
        """Test edge cases and error handling."""
        # Empty experiment
        empty_experiment = {}
        evaluation = self.evaluator.evaluate_experiment(empty_experiment)
        self.assertEqual(evaluation['evaluation_status'], 'error')
        
        # Malformed execution result
        malformed_experiment = {
            'experiment_id': 'test_malformed',
            'experiment_type': 'neural_network',
            'execution_result': None
        }
        evaluation = self.evaluator.evaluate_experiment(malformed_experiment)
        self.assertFalse(evaluation['execution_metrics']['execution_valid'])
        
        # Experiment with NaN metrics
        nan_experiment = {
            'experiment_id': 'test_nan',
            'experiment_type': 'neural_network',
            'execution_result': {
                'success': True,
                'output': 'Test output',
                'metrics': {'accuracy': float('nan'), 'loss': float('inf')},
                'execution_time': 2.0,
                'error': ''
            }
        }
        evaluation = self.evaluator.evaluate_experiment(nan_experiment)
        # NaN metrics should be filtered out
        self.assertEqual(len(evaluation['performance_metrics']), 0)
    
    def test_metrics_extraction_patterns(self):
        """Test metrics extraction from various output patterns."""
        # Test different accuracy patterns
        output_patterns = [
            'accuracy: 85.5',
            'Accuracy: 90.0%',
            'Final Training Accuracy: 87.5%',
            'loss: 0.234',
            'Loss: 0.123',
            'epochs: 10',
            'Epochs: 5',
            'score: 75',
            'Score: 80',
            'steps: 15',
            'Steps: 20',
            'generations: 8',
            'Generations: 12',
            'stability: 0.85',
            'Stability: 0.92',
            'success rate: 0.8',
            'Success Rate: 0.9'
        ]
        
        for pattern in output_patterns:
            experiment = {
                'experiment_type': 'neural_network',
                'execution_result': {
                    'output': pattern,
                    'metrics': {}
                }
            }
            metrics = self.evaluator.extract_performance_metrics(experiment)
            self.assertGreater(len(metrics), 0, f"Failed to extract metrics from: {pattern}")
    
    def test_error_classification(self):
        """Test error type classification."""
        error_tests = [
            ('Timeout occurred', 'timeout'),
            ('Memory limit exceeded', 'memory'),
            ('SyntaxError: invalid syntax', 'syntax'),
            ('ImportError: No module named', 'import'),
            ('AttributeError: object has no attribute', 'attribute'),
            ('TypeError: unsupported operand', 'type'),
            ('Some other error', 'runtime'),
            ('', None)
        ]
        
        for error_msg, expected_type in error_tests:
            result = self.evaluator._classify_error(error_msg)
            self.assertEqual(result, expected_type, f"Failed for error: {error_msg}")


if __name__ == '__main__':
    unittest.main()
