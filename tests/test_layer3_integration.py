"""
Layer 3 Integration Tests

This module contains integration tests for Layer 3 with Layer 2, testing the
full pipeline from experiment generation to evaluation and feedback.
"""

import unittest
import tempfile
import os
import time
from datetime import datetime
from core.engine import CoreEngine
from experiment_generator.generator import ExperimentGenerator
from evaluation import EvaluationEngine


class TestLayer3Integration(unittest.TestCase):
    """Integration tests for Layer 3 with Layer 2."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Initialize Layer 1
        self.core_engine = CoreEngine({
            'timeout': 30,
            'memory_limit_mb': 100,
            'log_file': 'logs/layer3_integration.log'
        })
        
        # Initialize Layer 2
        self.experiment_generator = ExperimentGenerator(self.core_engine, {
            'max_experiments_per_batch': 5,
            'default_timeout': 30,
            'enable_execution': True,
            'enable_validation': True
        })
        
        # Initialize Layer 3
        self.evaluation_engine = EvaluationEngine({
            'enable_novelty_tracking': True,
            'enable_fitness_calculation': True,
            'enable_recommendations': True,
            'batch_size': 3
        })
    
    def test_full_pipeline_neural_network(self):
        """Test full pipeline with neural network experiment."""
        # Generate experiment
        experiment = self.experiment_generator.generate_experiment(
            'neural_network',
            constraints={'framework': 'pytorch', 'max_layers': 3}
        )
        
        # Verify experiment structure
        self.assertIn('experiment_id', experiment)
        self.assertIn('experiment_type', experiment)
        self.assertIn('code', experiment)
        self.assertIn('parameters', experiment)
        self.assertIn('execution_result', experiment)
        
        # Evaluate experiment
        evaluation = self.evaluation_engine.evaluate(experiment)
        
        # Verify evaluation structure
        self.assertIn('experiment_id', evaluation)
        self.assertIn('evaluation_status', evaluation)
        self.assertIn('metrics_evaluation', evaluation)
        self.assertIn('novelty_score', evaluation)
        self.assertIn('fitness_score', evaluation)
        self.assertIn('recommendations', evaluation)
        
        # Check that experiment ID matches
        self.assertEqual(evaluation['experiment_id'], experiment['experiment_id'])
        
        # Check evaluation status
        self.assertEqual(evaluation['evaluation_status'], 'success')
        
        # Check scores are valid
        self.assertGreaterEqual(evaluation['novelty_score'], 0.0)
        self.assertLessEqual(evaluation['novelty_score'], 1.0)
        self.assertGreaterEqual(evaluation['fitness_score'], 0.0)
        self.assertLessEqual(evaluation['fitness_score'], 1.0)
    
    def test_full_pipeline_agent(self):
        """Test full pipeline with agent experiment."""
        # Generate experiment
        experiment = self.experiment_generator.generate_experiment(
            'agent',
            constraints={'agent_type': 'if_then'}
        )
        
        # Evaluate experiment
        evaluation = self.evaluation_engine.evaluate(experiment)
        
        # Verify evaluation
        self.assertEqual(evaluation['experiment_id'], experiment['experiment_id'])
        self.assertEqual(evaluation['evaluation_status'], 'success')
        self.assertGreaterEqual(evaluation['novelty_score'], 0.0)
        self.assertGreaterEqual(evaluation['fitness_score'], 0.0)
    
    def test_full_pipeline_simulation(self):
        """Test full pipeline with simulation experiment."""
        # Generate experiment
        experiment = self.experiment_generator.generate_experiment(
            'simulation',
            constraints={'simulation_type': 'cellular_automata'}
        )
        
        # Evaluate experiment
        evaluation = self.evaluation_engine.evaluate(experiment)
        
        # Verify evaluation
        self.assertEqual(evaluation['experiment_id'], experiment['experiment_id'])
        self.assertEqual(evaluation['evaluation_status'], 'success')
        self.assertGreaterEqual(evaluation['novelty_score'], 0.0)
        self.assertGreaterEqual(evaluation['fitness_score'], 0.0)
    
    def test_batch_pipeline(self):
        """Test batch processing pipeline."""
        # Generate multiple experiments
        experiments = []
        for exp_type in ['neural_network', 'agent', 'simulation']:
            experiment = self.experiment_generator.generate_experiment(exp_type)
            experiments.append(experiment)
        
        # Batch evaluate
        evaluations = self.evaluation_engine.batch_evaluate(experiments)
        
        # Verify results
        self.assertEqual(len(evaluations), 3)
        
        for i, evaluation in enumerate(evaluations):
            self.assertEqual(evaluation['experiment_id'], experiments[i]['experiment_id'])
            self.assertEqual(evaluation['evaluation_status'], 'success')
            self.assertGreaterEqual(evaluation['novelty_score'], 0.0)
            self.assertGreaterEqual(evaluation['fitness_score'], 0.0)
    
    def test_novelty_tracking_across_experiments(self):
        """Test novelty tracking across multiple experiments."""
        # Generate first experiment
        experiment1 = self.experiment_generator.generate_experiment('neural_network')
        evaluation1 = self.evaluation_engine.evaluate(experiment1)
        
        # First experiment should have high novelty
        self.assertGreater(evaluation1['novelty_score'], 0.8)
        
        # Generate similar experiment
        experiment2 = self.experiment_generator.generate_experiment('neural_network')
        evaluation2 = self.evaluation_engine.evaluate(experiment2)
        
        # Second experiment should have lower novelty
        self.assertLess(evaluation2['novelty_score'], evaluation1['novelty_score'])
        
        # Generate duplicate experiment
        experiment3 = experiment1.copy()
        experiment3['experiment_id'] = 'duplicate_001'
        evaluation3 = self.evaluation_engine.evaluate(experiment3)
        
        # Duplicate should have very low novelty
        self.assertLess(evaluation3['novelty_score'], 0.5)
    
    def test_fitness_calculation_consistency(self):
        """Test fitness calculation consistency."""
        # Generate experiment
        experiment = self.experiment_generator.generate_experiment('neural_network')
        
        # Evaluate with different fitness functions
        evaluation_default = self.evaluation_engine.evaluate(experiment, 'default')
        evaluation_performance = self.evaluation_engine.evaluate(experiment, 'performance_focused')
        evaluation_novelty = self.evaluation_engine.evaluate(experiment, 'novelty_focused')
        
        # All should have valid fitness scores
        for evaluation in [evaluation_default, evaluation_performance, evaluation_novelty]:
            self.assertGreaterEqual(evaluation['fitness_score'], 0.0)
            self.assertLessEqual(evaluation['fitness_score'], 1.0)
        
        # Performance-focused should emphasize performance
        if experiment['execution_result']['success']:
            self.assertGreaterEqual(evaluation_performance['fitness_score'], 0.0)
    
    def test_evaluation_report_generation(self):
        """Test evaluation report generation."""
        # Generate and evaluate experiment
        experiment = self.experiment_generator.generate_experiment('neural_network')
        evaluation = self.evaluation_engine.evaluate(experiment)
        
        # Generate report
        report = self.evaluation_engine.generate_report(evaluation)
        
        # Verify report structure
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
        self.assertEqual(exp_summary['experiment_id'], experiment['experiment_id'])
        self.assertEqual(exp_summary['experiment_type'], 'neural_network')
        
        # Check overall assessment
        assessment = report['overall_assessment']
        self.assertIn('overall_quality', assessment)
        self.assertIn('development_priority', assessment)
        self.assertIn('fitness_level', assessment)
        self.assertIn('novelty_level', assessment)
        self.assertIn('execution_status', assessment)
    
    def test_recommendation_generation(self):
        """Test recommendation generation."""
        # Generate successful experiment
        experiment = self.experiment_generator.generate_experiment('neural_network')
        evaluation = self.evaluation_engine.evaluate(experiment)
        
        # Get recommendations
        recommendations = self.evaluation_engine.get_recommendations(evaluation['metrics_evaluation'])
        
        # Verify recommendation structure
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
    
    def test_export_import_integration(self):
        """Test export/import integration."""
        # Generate and evaluate experiment
        experiment = self.experiment_generator.generate_experiment('neural_network')
        evaluation = self.evaluation_engine.evaluate(experiment)
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_file = f.name
        
        try:
            # Export evaluation
            export_success = self.evaluation_engine.export_evaluation(evaluation, temp_file)
            self.assertTrue(export_success)
            
            # Import evaluation
            imported_evaluation = self.evaluation_engine.import_evaluation(temp_file)
            self.assertIsNotNone(imported_evaluation)
            
            # Verify imported data
            self.assertEqual(imported_evaluation['experiment_id'], evaluation['experiment_id'])
            self.assertEqual(imported_evaluation['evaluation_status'], evaluation['evaluation_status'])
            self.assertEqual(imported_evaluation['fitness_score'], evaluation['fitness_score'])
            self.assertEqual(imported_evaluation['novelty_score'], evaluation['novelty_score'])
            
        finally:
            # Clean up
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_statistics_tracking(self):
        """Test statistics tracking across multiple evaluations."""
        # Generate and evaluate multiple experiments
        experiments = []
        for i in range(3):
            experiment = self.experiment_generator.generate_experiment('neural_network')
            experiments.append(experiment)
            self.evaluation_engine.evaluate(experiment)
        
        # Get statistics
        stats = self.evaluation_engine.get_evaluation_statistics()
        
        # Verify statistics
        self.assertEqual(stats['total_evaluated'], 3)
        self.assertGreaterEqual(stats['successful_evaluations'], 0)
        self.assertGreaterEqual(stats['failed_evaluations'], 0)
        self.assertEqual(stats['total_evaluated'], 
                        stats['successful_evaluations'] + stats['failed_evaluations'])
        
        # Check averages
        self.assertGreaterEqual(stats['average_fitness'], 0.0)
        self.assertLessEqual(stats['average_fitness'], 1.0)
        self.assertGreaterEqual(stats['average_novelty'], 0.0)
        self.assertLessEqual(stats['average_novelty'], 1.0)
        
        # Check novelty statistics
        self.assertIn('novelty_statistics', stats)
        novelty_stats = stats['novelty_statistics']
        self.assertIn('total_experiments', novelty_stats)
        self.assertIn('average_novelty', novelty_stats)
        self.assertIn('novelty_distribution', novelty_stats)
    
    def test_error_handling_integration(self):
        """Test error handling in integration."""
        # Create a failing experiment directly
        failing_experiment = {
            'experiment_id': 'test-failing-experiment',
            'experiment_type': 'neural_network',
            'code': 'raise Exception("Test error")',
            'parameters': {'test': True},
            'metadata': {'test': True},
            'execution_result': {
                'success': False,
                'output': '',
                'metrics': {},
                'execution_time': 0.1,
                'error': 'Test error'
            }
        }
        
        # Evaluate failed experiment
        evaluation = self.evaluation_engine.evaluate(failing_experiment)
        
        # Evaluation should succeed even if experiment fails
        self.assertEqual(evaluation['evaluation_status'], 'success')
        
        # But fitness should be low (failed experiments get low fitness)
        self.assertLess(evaluation['fitness_score'], 0.3)
        
        # Check metrics evaluation shows failure
        metrics_eval = evaluation['metrics_evaluation']
        execution_metrics = metrics_eval['execution_metrics']
        self.assertFalse(execution_metrics['success'])
    
    def test_mutation_and_evaluation_integration(self):
        """Test mutation and evaluation integration."""
        # Generate original experiment
        original_experiment = self.experiment_generator.generate_experiment('neural_network')
        original_evaluation = self.evaluation_engine.evaluate(original_experiment)
        
        # Mutate experiment
        mutated_experiment = self.experiment_generator.mutate_experiment(
            original_experiment
        )
        
        if mutated_experiment:  # Mutation might fail
            # Evaluate mutated experiment
            mutated_evaluation = self.evaluation_engine.evaluate(mutated_experiment)
            
            # Verify evaluation
            self.assertEqual(mutated_evaluation['evaluation_status'], 'success')
            self.assertGreaterEqual(mutated_evaluation['novelty_score'], 0.0)
            self.assertGreaterEqual(mutated_evaluation['fitness_score'], 0.0)
            
            # Mutated experiment should have different novelty
            self.assertNotEqual(mutated_evaluation['novelty_score'], 
                              original_evaluation['novelty_score'])
    
    def test_performance_under_load(self):
        """Test performance under load."""
        import time
        
        # Generate multiple experiments
        experiments = []
        for i in range(5):
            experiment = self.experiment_generator.generate_experiment('neural_network')
            experiments.append(experiment)
        
        # Time batch evaluation
        start_time = time.time()
        evaluations = self.evaluation_engine.batch_evaluate(experiments)
        end_time = time.time()
        
        # Verify all evaluations completed
        self.assertEqual(len(evaluations), 5)
        
        # Check reasonable performance (should complete within reasonable time)
        evaluation_time = end_time - start_time
        self.assertLess(evaluation_time, 60.0)  # Should complete within 60 seconds
        
        # All evaluations should be successful
        for evaluation in evaluations:
            self.assertEqual(evaluation['evaluation_status'], 'success')
    
    def test_cache_performance(self):
        """Test cache performance."""
        # Generate experiment
        experiment = self.experiment_generator.generate_experiment('neural_network')
        
        # First evaluation (not cached)
        start_time = time.time()
        evaluation1 = self.evaluation_engine.evaluate(experiment)
        first_time = time.time() - start_time
        
        # Second evaluation (should be cached)
        start_time = time.time()
        evaluation2 = self.evaluation_engine.evaluate(experiment)
        second_time = time.time() - start_time
        
        # Verify caching worked
        self.assertTrue(evaluation2['cached'])
        self.assertFalse(evaluation1['cached'])
        
        # Cached evaluation should be faster
        self.assertLess(second_time, first_time)
        
        # Results should be identical
        self.assertEqual(evaluation1['fitness_score'], evaluation2['fitness_score'])
        self.assertEqual(evaluation1['novelty_score'], evaluation2['novelty_score'])


if __name__ == '__main__':
    unittest.main()
