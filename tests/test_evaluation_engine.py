"""
Tests for EvaluationEngine Module

This module contains comprehensive unit tests for the EvaluationEngine class,
covering single experiment evaluation, batch evaluation, report generation,
recommendations, export/import, and integration with all evaluation components.
"""

import unittest
import json
import tempfile
import os
from datetime import datetime
from evaluation.evaluation_engine import EvaluationEngine


class TestEvaluationEngine(unittest.TestCase):
    """Test cases for EvaluationEngine class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.engine = EvaluationEngine()
        
        # Sample successful neural network experiment
        self.successful_nn_experiment = {
            'experiment_id': 'nn_001',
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
            'experiment_id': 'failed_001',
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
            'experiment_id': 'agent_001',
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
            'experiment_id': 'sim_001',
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
        """Test EvaluationEngine initialization."""
        engine = EvaluationEngine()
        self.assertIsInstance(engine.config, dict)
        self.assertIn('enable_novelty_tracking', engine.config)
        self.assertIn('enable_fitness_calculation', engine.config)
        self.assertIn('enable_recommendations', engine.config)
        
        # Check components are initialized
        self.assertIsNotNone(engine.metrics_evaluator)
        self.assertIsNotNone(engine.novelty_tracker)
        self.assertIsNotNone(engine.fitness_calculator)
        
        # Test custom config
        custom_config = {'enable_novelty_tracking': False, 'batch_size': 5}
        engine_custom = EvaluationEngine(custom_config)
        self.assertFalse(engine_custom.config['enable_novelty_tracking'])
        self.assertEqual(engine_custom.config['batch_size'], 5)
        self.assertIsNone(engine_custom.novelty_tracker)
    
    def test_evaluate_successful_experiment(self):
        """Test evaluation of successful experiment."""
        evaluation = self.engine.evaluate(self.successful_nn_experiment)
        
        # Check basic structure
        self.assertIn('experiment_id', evaluation)
        self.assertIn('experiment_type', evaluation)
        self.assertIn('evaluation_timestamp', evaluation)
        self.assertIn('evaluation_time', evaluation)
        self.assertIn('evaluation_status', evaluation)
        self.assertIn('metrics_evaluation', evaluation)
        self.assertIn('novelty_score', evaluation)
        self.assertIn('fitness_score', evaluation)
        self.assertIn('recommendations', evaluation)
        
        # Check evaluation status
        self.assertEqual(evaluation['evaluation_status'], 'success')
        self.assertEqual(evaluation['experiment_id'], 'nn_001')
        self.assertEqual(evaluation['experiment_type'], 'neural_network')
        
        # Check scores are valid
        self.assertGreaterEqual(evaluation['novelty_score'], 0.0)
        self.assertLessEqual(evaluation['novelty_score'], 1.0)
        self.assertGreaterEqual(evaluation['fitness_score'], 0.0)
        self.assertLessEqual(evaluation['fitness_score'], 1.0)
        
        # Check metrics evaluation
        metrics_eval = evaluation['metrics_evaluation']
        self.assertIn('execution_metrics', metrics_eval)
        self.assertIn('performance_metrics', metrics_eval)
        self.assertIn('output_validation', metrics_eval)
    
    def test_evaluate_failed_experiment(self):
        """Test evaluation of failed experiment."""
        evaluation = self.engine.evaluate(self.failed_experiment)
        
        # Check evaluation status
        self.assertEqual(evaluation['evaluation_status'], 'success')  # Evaluation itself succeeded
        self.assertEqual(evaluation['experiment_id'], 'failed_001')
        
        # Check scores (should be low for failed experiment)
        self.assertGreaterEqual(evaluation['novelty_score'], 0.0)
        self.assertLessEqual(evaluation['novelty_score'], 1.0)
        self.assertGreaterEqual(evaluation['fitness_score'], 0.0)
        self.assertLessEqual(evaluation['fitness_score'], 1.0)
        
        # Check metrics evaluation shows failure
        metrics_eval = evaluation['metrics_evaluation']
        execution_metrics = metrics_eval['execution_metrics']
        self.assertFalse(execution_metrics['success'])
    
    def test_evaluate_different_experiment_types(self):
        """Test evaluation of different experiment types."""
        nn_evaluation = self.engine.evaluate(self.successful_nn_experiment)
        agent_evaluation = self.engine.evaluate(self.agent_experiment)
        sim_evaluation = self.engine.evaluate(self.simulation_experiment)
        
        # All should have valid evaluations
        for evaluation in [nn_evaluation, agent_evaluation, sim_evaluation]:
            self.assertEqual(evaluation['evaluation_status'], 'success')
            self.assertGreaterEqual(evaluation['novelty_score'], 0.0)
            self.assertLessEqual(evaluation['novelty_score'], 1.0)
            self.assertGreaterEqual(evaluation['fitness_score'], 0.0)
            self.assertLessEqual(evaluation['fitness_score'], 1.0)
        
        # Check experiment types
        self.assertEqual(nn_evaluation['experiment_type'], 'neural_network')
        self.assertEqual(agent_evaluation['experiment_type'], 'agent')
        self.assertEqual(sim_evaluation['experiment_type'], 'simulation')
    
    def test_batch_evaluate(self):
        """Test batch evaluation of multiple experiments."""
        experiments = [
            self.successful_nn_experiment,
            self.agent_experiment,
            self.simulation_experiment
        ]
        
        results = self.engine.batch_evaluate(experiments)
        
        # Check results
        self.assertEqual(len(results), 3)
        
        for i, result in enumerate(results):
            self.assertIn('experiment_id', result)
            self.assertIn('evaluation_status', result)
            self.assertIn('novelty_score', result)
            self.assertIn('fitness_score', result)
            self.assertEqual(result['experiment_id'], experiments[i]['experiment_id'])
    
    def test_batch_evaluate_empty_list(self):
        """Test batch evaluation with empty list."""
        results = self.engine.batch_evaluate([])
        self.assertEqual(len(results), 0)
    
    def test_generate_report(self):
        """Test evaluation report generation."""
        evaluation = self.engine.evaluate(self.successful_nn_experiment)
        report = self.engine.generate_report(evaluation)
        
        # Check report structure
        self.assertIn('experiment_summary', report)
        self.assertIn('execution_summary', report)
        self.assertIn('performance_summary', report)
        self.assertIn('quality_summary', report)
        self.assertIn('novelty_summary', report)
        self.assertIn('fitness_summary', report)
        self.assertIn('recommendations', report)
        self.assertIn('overall_assessment', report)
        
        # Check experiment summary
        exp_summary = report['experiment_summary']
        self.assertEqual(exp_summary['experiment_id'], 'nn_001')
        self.assertEqual(exp_summary['experiment_type'], 'neural_network')
        
        # Check execution summary
        exec_summary = report['execution_summary']
        self.assertTrue(exec_summary['success'])
        self.assertGreater(exec_summary['execution_time'], 0.0)
        
        # Check performance summary
        perf_summary = report['performance_summary']
        self.assertGreater(perf_summary['metrics_count'], 0)
        self.assertIn('key_metrics', perf_summary)
        
        # Check overall assessment
        assessment = report['overall_assessment']
        self.assertIn('overall_quality', assessment)
        self.assertIn('development_priority', assessment)
        self.assertIn('fitness_level', assessment)
        self.assertIn('novelty_level', assessment)
        self.assertIn('execution_status', assessment)
    
    def test_generate_report_empty_evaluation(self):
        """Test report generation with empty evaluation."""
        report = self.engine.generate_report({})
        self.assertIn('error', report)
    
    def test_get_recommendations(self):
        """Test recommendation generation."""
        evaluation = self.engine.evaluate(self.successful_nn_experiment)
        recommendations = self.engine.get_recommendations(evaluation['metrics_evaluation'])
        
        # Check recommendation structure
        self.assertIn('priority', recommendations)
        self.assertIn('action_items', recommendations)
        self.assertIn('suggestions', recommendations)
        self.assertIn('warnings', recommendations)
        
        # Check types
        self.assertIsInstance(recommendations['action_items'], list)
        self.assertIsInstance(recommendations['suggestions'], list)
        self.assertIsInstance(recommendations['warnings'], list)
        
        # Priority should be valid
        valid_priorities = ['low', 'medium', 'high']
        self.assertIn(recommendations['priority'], valid_priorities)
    
    def test_get_recommendations_failed_experiment(self):
        """Test recommendation generation for failed experiment."""
        evaluation = self.engine.evaluate(self.failed_experiment)
        recommendations = self.engine.get_recommendations(evaluation['metrics_evaluation'])
        
        # Failed experiments should have high priority
        self.assertEqual(recommendations['priority'], 'high')
        self.assertGreater(len(recommendations['action_items']), 0)
        self.assertGreater(len(recommendations['warnings']), 0)
    
    def test_export_import_evaluation(self):
        """Test export and import of evaluation results."""
        evaluation = self.engine.evaluate(self.successful_nn_experiment)
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_file = f.name
        
        try:
            # Test export
            export_success = self.engine.export_evaluation(evaluation, temp_file)
            self.assertTrue(export_success)
            
            # Verify file exists and has content
            self.assertTrue(os.path.exists(temp_file))
            with open(temp_file, 'r') as f:
                exported_data = json.load(f)
            
            # Check exported data structure
            self.assertIn('experiment_id', exported_data)
            self.assertIn('evaluation_status', exported_data)
            self.assertEqual(exported_data['experiment_id'], 'nn_001')
            
            # Test import
            imported_evaluation = self.engine.import_evaluation(temp_file)
            self.assertIsNotNone(imported_evaluation)
            self.assertEqual(imported_evaluation['experiment_id'], 'nn_001')
            
        finally:
            # Clean up
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_export_evaluation_disabled(self):
        """Test export when disabled."""
        engine = EvaluationEngine({'enable_export': False})
        evaluation = engine.evaluate(self.successful_nn_experiment)
        
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            temp_file = f.name
        
        try:
            export_success = engine.export_evaluation(evaluation, temp_file)
            self.assertFalse(export_success)
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_import_evaluation_nonexistent_file(self):
        """Test import of nonexistent file."""
        imported = self.engine.import_evaluation('nonexistent_file.json')
        self.assertIsNone(imported)
    
    def test_get_evaluation_statistics(self):
        """Test evaluation statistics."""
        # Evaluate some experiments
        self.engine.evaluate(self.successful_nn_experiment)
        self.engine.evaluate(self.agent_experiment)
        self.engine.evaluate(self.failed_experiment)
        
        stats = self.engine.get_evaluation_statistics()
        
        # Check statistics structure
        self.assertIn('total_evaluated', stats)
        self.assertIn('successful_evaluations', stats)
        self.assertIn('failed_evaluations', stats)
        self.assertIn('average_fitness', stats)
        self.assertIn('average_novelty', stats)
        self.assertIn('novelty_statistics', stats)
        self.assertIn('cache_statistics', stats)
        
        # Check values
        self.assertEqual(stats['total_evaluated'], 3)
        self.assertEqual(stats['successful_evaluations'], 2)
        self.assertEqual(stats['failed_evaluations'], 1)
        self.assertGreaterEqual(stats['average_fitness'], 0.0)
        self.assertLessEqual(stats['average_fitness'], 1.0)
        self.assertGreaterEqual(stats['average_novelty'], 0.0)
        self.assertLessEqual(stats['average_novelty'], 1.0)
    
    def test_clear_cache(self):
        """Test cache clearing."""
        # Evaluate an experiment to populate cache
        self.engine.evaluate(self.successful_nn_experiment)
        
        # Check cache has content
        self.assertGreater(len(self.engine.evaluation_cache), 0)
        
        # Clear cache
        self.engine.clear_cache()
        
        # Check cache is empty
        self.assertEqual(len(self.engine.evaluation_cache), 0)
    
    def test_caching_behavior(self):
        """Test evaluation caching."""
        # First evaluation
        evaluation1 = self.engine.evaluate(self.successful_nn_experiment)
        self.assertFalse(evaluation1['cached'])
        
        # Second evaluation (should be cached)
        evaluation2 = self.engine.evaluate(self.successful_nn_experiment)
        self.assertTrue(evaluation2['cached'])
        
        # Results should be identical
        self.assertEqual(evaluation1['experiment_id'], evaluation2['experiment_id'])
        self.assertEqual(evaluation1['fitness_score'], evaluation2['fitness_score'])
    
    def test_different_fitness_functions(self):
        """Test evaluation with different fitness functions."""
        fitness_functions = ['default', 'performance_focused', 'novelty_focused', 'balanced']
        
        fitness_scores = {}
        for func_name in fitness_functions:
            evaluation = self.engine.evaluate(self.successful_nn_experiment, func_name)
            fitness_scores[func_name] = evaluation['fitness_score']
            
            self.assertGreaterEqual(evaluation['fitness_score'], 0.0)
            self.assertLessEqual(evaluation['fitness_score'], 1.0)
        
        # All should be valid fitness scores
        self.assertIsInstance(fitness_scores['default'], float)
        self.assertIsInstance(fitness_scores['performance_focused'], float)
        self.assertIsInstance(fitness_scores['novelty_focused'], float)
        self.assertIsInstance(fitness_scores['balanced'], float)
    
    def test_edge_cases(self):
        """Test edge cases and error handling."""
        # Empty experiment
        empty_evaluation = self.engine.evaluate({})
        self.assertIn('evaluation_status', empty_evaluation)
        
        # None experiment
        none_evaluation = self.engine.evaluate(None)
        self.assertIn('evaluation_status', none_evaluation)
        
        # Experiment with missing fields
        partial_experiment = {'experiment_id': 'partial_001'}
        partial_evaluation = self.engine.evaluate(partial_experiment)
        self.assertIn('evaluation_status', partial_evaluation)
    
    def test_novelty_tracking_disabled(self):
        """Test evaluation with novelty tracking disabled."""
        engine = EvaluationEngine({'enable_novelty_tracking': False})
        evaluation = engine.evaluate(self.successful_nn_experiment)
        
        # Novelty score should be 0.0 when disabled
        self.assertEqual(evaluation['novelty_score'], 0.0)
    
    def test_fitness_calculation_disabled(self):
        """Test evaluation with fitness calculation disabled."""
        engine = EvaluationEngine({'enable_fitness_calculation': False})
        evaluation = engine.evaluate(self.successful_nn_experiment)
        
        # Fitness score should be 0.0 when disabled
        self.assertEqual(evaluation['fitness_score'], 0.0)
    
    def test_recommendations_disabled(self):
        """Test evaluation with recommendations disabled."""
        engine = EvaluationEngine({'enable_recommendations': False})
        evaluation = engine.evaluate(self.successful_nn_experiment)
        
        # Recommendations should be empty when disabled
        self.assertEqual(evaluation['recommendations'], {})
    
    def test_extract_key_metrics(self):
        """Test key metrics extraction."""
        # Test neural network metrics
        nn_metrics = {'final_train_accuracy': 87.5, 'final_loss': 0.234, 'epochs': 5}
        nn_key_metrics = self.engine._extract_key_metrics(nn_metrics, 'neural_network')
        self.assertIn('accuracy', nn_key_metrics)
        self.assertIn('loss', nn_key_metrics)
        self.assertIn('epochs', nn_key_metrics)
        
        # Test agent metrics
        agent_metrics = {'score': 20, 'steps': 3, 'success_rate': 0.8}
        agent_key_metrics = self.engine._extract_key_metrics(agent_metrics, 'agent')
        self.assertIn('score', agent_key_metrics)
        self.assertIn('steps', agent_key_metrics)
        self.assertIn('success_rate', agent_key_metrics)
        
        # Test simulation metrics
        sim_metrics = {'stability': 0.85, 'generations': 3, 'population': 90}
        sim_key_metrics = self.engine._extract_key_metrics(sim_metrics, 'simulation')
        self.assertIn('stability', sim_key_metrics)
        self.assertIn('generations', sim_key_metrics)
        self.assertIn('population', sim_key_metrics)
    
    def test_classify_fitness_level(self):
        """Test fitness level classification."""
        test_cases = [
            (0.9, 'excellent'),
            (0.7, 'good'),
            (0.5, 'fair'),
            (0.3, 'poor'),
            (0.1, 'very_poor')
        ]
        
        for score, expected_level in test_cases:
            level = self.engine._classify_fitness_level(score)
            self.assertEqual(level, expected_level)
    
    def test_generate_overall_assessment(self):
        """Test overall assessment generation."""
        # High-quality experiment
        high_quality_eval = {
            'fitness_score': 0.8,
            'novelty_score': 0.7,
            'metrics_evaluation': {
                'execution_metrics': {'success': True}
            }
        }
        assessment = self.engine._generate_overall_assessment(high_quality_eval)
        self.assertEqual(assessment['overall_quality'], 'high')
        self.assertEqual(assessment['development_priority'], 'continue')
        
        # Failed experiment
        failed_eval = {
            'fitness_score': 0.1,
            'novelty_score': 0.2,
            'metrics_evaluation': {
                'execution_metrics': {'success': False}
            }
        }
        assessment = self.engine._generate_overall_assessment(failed_eval)
        self.assertEqual(assessment['overall_quality'], 'failed')
        self.assertEqual(assessment['development_priority'], 'abandon')


if __name__ == '__main__':
    unittest.main()
