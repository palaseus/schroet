"""
Unit tests for the ExperimentGenerator API module.

This module tests the ExperimentGenerator class functionality including:
- Experiment generation for all types
- Experiment mutation and validation
- Batch generation and execution
- Integration with Layer 1 CoreEngine
- Metadata extraction and statistics
- Export/import functionality
"""

import unittest
import os
import sys
import tempfile
import json
from unittest.mock import patch, MagicMock

# Adjust the path to import the module from the 'experiment_generator' directory
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from experiment_generator.generator import ExperimentGenerator
from core.engine import CoreEngine  # Layer 1 CoreEngine


class TestExperimentGenerator(unittest.TestCase):
    """
    Unit tests for the ExperimentGenerator class.
    """

    @classmethod
    def setUpClass(cls):
        """Set up for all tests."""
        print("\n============================================================")
        print("Testing ExperimentGenerator API Module")
        print("============================================================")

    def setUp(self):
        """Set up before each test."""
        # Initialize CoreEngine for Layer 1 integration
        self.temp_log_file = tempfile.NamedTemporaryFile(delete=False, suffix=".log").name
        self.core_engine = CoreEngine(config={
            "log_file": self.temp_log_file,
            "timeout": 30,
            "memory_limit_mb": 100,
            "cpu_limit_sec": 60
        })
        
        # Initialize ExperimentGenerator
        self.generator = ExperimentGenerator(
            core_engine=self.core_engine,
            config={
                'enable_execution': True,
                'enable_validation': True,
                'log_generation': True
            }
        )

    def tearDown(self):
        """Clean up after each test."""
        # Clean up CoreEngine logger handlers
        for handler in self.core_engine.logger.logger.handlers:
            handler.close()
            self.core_engine.logger.logger.removeHandler(handler)
        if os.path.exists(self.temp_log_file):
            os.remove(self.temp_log_file)

    def test_initialization(self):
        """Test ExperimentGenerator initialization."""
        # Test with default config
        generator = ExperimentGenerator(self.core_engine)
        self.assertIsNotNone(generator.template_generator)
        self.assertIsNotNone(generator.parameter_randomizer)
        self.assertIsNotNone(generator.mutation_engine)
        self.assertEqual(generator.core_engine, self.core_engine)
        
        # Test with custom config
        custom_config = {'max_experiments_per_batch': 5}
        generator_custom = ExperimentGenerator(self.core_engine, custom_config)
        self.assertEqual(generator_custom.config['max_experiments_per_batch'], 5)
        
        print("test_initialization: PASSED")

    def test_generate_neural_network_experiment(self):
        """Test neural network experiment generation."""
        experiment = self.generator.generate_experiment('neural_network')
        
        # Check experiment structure
        self.assertIn('experiment_id', experiment)
        self.assertIn('experiment_type', experiment)
        self.assertIn('code', experiment)
        self.assertIn('parameters', experiment)
        self.assertIn('metadata', experiment)
        self.assertIn('execution_result', experiment)
        
        # Check experiment type
        self.assertEqual(experiment['experiment_type'], 'neural_network')
        
        # Check parameters
        self.assertIn('layers', experiment['parameters'])
        self.assertIn('learning_rate', experiment['parameters'])
        self.assertIn('activation', experiment['parameters'])
        
        # Check code contains expected elements
        self.assertIn('SimpleNeuralNetwork', experiment['code'])
        self.assertIn('class SimpleNeuralNetwork:', experiment['code'])
        self.assertIn('Metrics:', experiment['code'])
        
        # Check execution result
        self.assertIsNotNone(experiment['execution_result'])
        self.assertIn('success', experiment['execution_result'])
        
        print("test_generate_neural_network_experiment: PASSED")

    def test_generate_agent_experiment(self):
        """Test agent experiment generation."""
        experiment = self.generator.generate_experiment('agent')
        
        # Check experiment structure
        self.assertEqual(experiment['experiment_type'], 'agent')
        self.assertIn('decision_strategy', experiment['parameters'])
        self.assertIn('num_rules', experiment['parameters'])
        
        # Check code contains expected elements
        self.assertIn('class', experiment['code'])
        self.assertIn('def', experiment['code'])
        self.assertIn('Metrics:', experiment['code'])
        
        print("test_generate_agent_experiment: PASSED")

    def test_generate_simulation_experiment(self):
        """Test simulation experiment generation."""
        experiment = self.generator.generate_experiment('simulation')
        
        # Check experiment structure
        self.assertEqual(experiment['experiment_type'], 'simulation')
        self.assertIn('simulation_type', experiment['parameters'])
        self.assertIn('grid_size', experiment['parameters'])
        
        # Check code contains expected elements
        self.assertIn('class', experiment['code'])
        self.assertIn('def', experiment['code'])
        self.assertIn('Metrics:', experiment['code'])
        
        print("test_generate_simulation_experiment: PASSED")

    def test_generate_experiment_with_constraints(self):
        """Test experiment generation with custom constraints."""
        constraints = {
            'layer_sizes': {'min': 5, 'max': 15},
            'learning_rate': {'min': 0.01, 'max': 0.05},
            'epochs': {'min': 10, 'max': 30}
        }
        
        experiment = self.generator.generate_experiment('neural_network', constraints)
        
        # Check that constraints were applied
        layers = experiment['parameters']['layers']
        for layer_size in layers:
            self.assertGreaterEqual(layer_size, 5)
            self.assertLessEqual(layer_size, 15)
        
        learning_rate = experiment['parameters']['learning_rate']
        self.assertGreaterEqual(learning_rate, 0.01)
        self.assertLessEqual(learning_rate, 0.05)
        
        print("test_generate_experiment_with_constraints: PASSED")

    def test_generate_experiment_with_custom_id(self):
        """Test experiment generation with custom ID."""
        custom_id = "test_experiment_123"
        experiment = self.generator.generate_experiment('neural_network', experiment_id=custom_id)
        
        self.assertEqual(experiment['experiment_id'], custom_id)
        
        # Check that experiment is registered
        registered_experiment = self.generator.get_experiment(custom_id)
        self.assertIsNotNone(registered_experiment)
        self.assertEqual(registered_experiment['experiment_id'], custom_id)
        
        print("test_generate_experiment_with_custom_id: PASSED")

    def test_mutate_experiment(self):
        """Test experiment mutation."""
        # Generate original experiment
        original_experiment = self.generator.generate_experiment('neural_network')
        
        # Mutate experiment
        mutated_experiment = self.generator.mutate_experiment(original_experiment)
        
        # Check mutation structure
        self.assertIn('experiment_id', mutated_experiment)
        self.assertEqual(mutated_experiment['experiment_type'], 'neural_network')
        self.assertIn('parent_experiment_id', mutated_experiment['metadata'])
        self.assertEqual(mutated_experiment['metadata']['parent_experiment_id'], original_experiment['experiment_id'])
        
        # Check that experiments are different
        self.assertNotEqual(original_experiment['experiment_id'], mutated_experiment['experiment_id'])
        
        # Check that mutated experiment is registered
        registered_mutated = self.generator.get_experiment(mutated_experiment['experiment_id'])
        self.assertIsNotNone(registered_mutated)
        
        print("test_mutate_experiment: PASSED")

    def test_mutate_experiment_with_config(self):
        """Test experiment mutation with custom configuration."""
        # Generate original experiment
        original_experiment = self.generator.generate_experiment('neural_network')
        
        # Custom mutation configuration
        mutation_config = {
            'parameter_mutations': {
                'learning_rate': 0.05,
                'epochs': 25
            },
            'add_layer': True
        }
        
        # Mutate experiment
        mutated_experiment = self.generator.mutate_experiment(original_experiment, mutation_config)
        
        # Check that mutation config was applied
        self.assertIn('mutation_config', mutated_experiment['metadata'])
        self.assertEqual(mutated_experiment['metadata']['mutation_config'], mutation_config)
        
        print("test_mutate_experiment_with_config: PASSED")

    def test_validate_experiment(self):
        """Test experiment validation."""
        # Generate experiment
        experiment = self.generator.generate_experiment('neural_network')
        
        # Validate experiment
        is_valid = self.generator.validate_experiment(experiment)
        
        # Should be valid since it was generated successfully
        self.assertTrue(is_valid)
        
        # Test invalid experiment
        invalid_experiment = {
            'experiment_id': 'invalid',
            'code': 'invalid python code',
            'parameters': {},
            'metadata': {}
        }
        
        is_invalid = self.generator.validate_experiment(invalid_experiment)
        self.assertFalse(is_invalid)
        
        print("test_validate_experiment: PASSED")

    def test_batch_generate(self):
        """Test batch experiment generation."""
        experiment_configs = [
            {'experiment_type': 'neural_network', 'constraints': {'epochs': {'min': 10, 'max': 20}}},
            {'experiment_type': 'agent', 'constraints': {'num_rules': {'min': 2, 'max': 4}}},
            {'experiment_type': 'simulation', 'constraints': {'grid_size': {'min': 8, 'max': 12}}}
        ]
        
        experiments = self.generator.batch_generate(experiment_configs)
        
        # Check that all experiments were generated
        self.assertEqual(len(experiments), 3)
        
        # Check experiment types
        types = [exp['experiment_type'] for exp in experiments]
        self.assertIn('neural_network', types)
        self.assertIn('agent', types)
        self.assertIn('simulation', types)
        
        # Check that all experiments are registered
        for experiment in experiments:
            registered = self.generator.get_experiment(experiment['experiment_id'])
            self.assertIsNotNone(registered)
        
        print("test_batch_generate: PASSED")

    def test_get_experiment_metadata(self):
        """Test metadata extraction."""
        # Generate experiment
        experiment = self.generator.generate_experiment('neural_network')
        
        # Get metadata
        metadata = self.generator.get_experiment_metadata(experiment)
        
        # Check metadata structure
        self.assertIn('experiment_id', metadata)
        self.assertIn('experiment_type', metadata)
        self.assertIn('framework', metadata)
        self.assertIn('generation_timestamp', metadata)
        self.assertIn('parameters', metadata)
        self.assertIn('execution_success', metadata)
        self.assertIn('metrics', metadata)
        
        # Check values
        self.assertEqual(metadata['experiment_id'], experiment['experiment_id'])
        self.assertEqual(metadata['experiment_type'], 'neural_network')
        self.assertIsInstance(metadata['execution_success'], bool)
        
        print("test_get_experiment_metadata: PASSED")

    def test_get_generation_statistics(self):
        """Test generation statistics."""
        # Generate some experiments
        self.generator.generate_experiment('neural_network')
        self.generator.generate_experiment('agent')
        self.generator.generate_experiment('simulation')
        
        # Get statistics
        stats = self.generator.get_generation_statistics()
        
        # Check statistics structure
        self.assertIn('total_generated', stats)
        self.assertIn('successful_executions', stats)
        self.assertIn('failed_executions', stats)
        self.assertIn('mutations_performed', stats)
        self.assertIn('uptime_seconds', stats)
        self.assertIn('success_rate', stats)
        self.assertIn('experiments_in_registry', stats)
        
        # Check values
        self.assertGreaterEqual(stats['total_generated'], 3)
        self.assertGreaterEqual(stats['experiments_in_registry'], 3)
        self.assertGreaterEqual(stats['uptime_seconds'], 0)
        
        print("test_get_generation_statistics: PASSED")

    def test_get_experiment(self):
        """Test getting experiment by ID."""
        # Generate experiment
        experiment = self.generator.generate_experiment('neural_network')
        experiment_id = experiment['experiment_id']
        
        # Get experiment
        retrieved_experiment = self.generator.get_experiment(experiment_id)
        
        # Check that experiment was retrieved
        self.assertIsNotNone(retrieved_experiment)
        self.assertEqual(retrieved_experiment['experiment_id'], experiment_id)
        
        # Test non-existent experiment
        non_existent = self.generator.get_experiment('non_existent_id')
        self.assertIsNone(non_existent)
        
        print("test_get_experiment: PASSED")

    def test_list_experiments(self):
        """Test listing experiments."""
        # Generate experiments of different types
        self.generator.generate_experiment('neural_network')
        self.generator.generate_experiment('agent')
        self.generator.generate_experiment('simulation')
        
        # List all experiments
        all_experiments = self.generator.list_experiments()
        self.assertGreaterEqual(len(all_experiments), 3)
        
        # List experiments by type
        nn_experiments = self.generator.list_experiments('neural_network')
        self.assertGreaterEqual(len(nn_experiments), 1)
        
        agent_experiments = self.generator.list_experiments('agent')
        self.assertGreaterEqual(len(agent_experiments), 1)
        
        simulation_experiments = self.generator.list_experiments('simulation')
        self.assertGreaterEqual(len(simulation_experiments), 1)
        
        print("test_list_experiments: PASSED")

    def test_clear_registry(self):
        """Test clearing experiment registry."""
        # Generate some experiments
        self.generator.generate_experiment('neural_network')
        self.generator.generate_experiment('agent')
        
        # Check that experiments are registered
        stats_before = self.generator.get_generation_statistics()
        self.assertGreaterEqual(stats_before['experiments_in_registry'], 2)
        
        # Clear registry
        self.generator.clear_registry()
        
        # Check that registry is empty
        stats_after = self.generator.get_generation_statistics()
        self.assertEqual(stats_after['experiments_in_registry'], 0)
        
        print("test_clear_registry: PASSED")

    def test_export_import_experiment(self):
        """Test experiment export and import."""
        # Generate experiment
        experiment = self.generator.generate_experiment('neural_network')
        experiment_id = experiment['experiment_id']
        
        # Export experiment
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            export_path = f.name
        
        try:
            success = self.generator.export_experiment(experiment_id, export_path)
            self.assertTrue(success)
            
            # Clear registry
            self.generator.clear_registry()
            
            # Import experiment
            imported_id = self.generator.import_experiment(export_path)
            self.assertEqual(imported_id, experiment_id)
            
            # Check that experiment was imported
            imported_experiment = self.generator.get_experiment(experiment_id)
            self.assertIsNotNone(imported_experiment)
            self.assertEqual(imported_experiment['experiment_id'], experiment_id)
            
        finally:
            # Clean up
            if os.path.exists(export_path):
                os.remove(export_path)
        
        print("test_export_import_experiment: PASSED")

    def test_metrics_extraction(self):
        """Test metrics extraction from experiment output."""
        # Generate experiment
        experiment = self.generator.generate_experiment('neural_network')
        
        # Check that metrics were extracted
        if experiment['execution_result']['success']:
            metrics = experiment['execution_result']['metrics']
            self.assertIsInstance(metrics, dict)
            
            # Check for common metrics
            if 'final_train_accuracy' in metrics:
                self.assertIsInstance(metrics['final_train_accuracy'], (int, float))
            
            if 'test_accuracy' in metrics:
                self.assertIsInstance(metrics['test_accuracy'], (int, float))
            
            if 'training_time' in metrics:
                self.assertIsInstance(metrics['training_time'], (int, float))
        
        print("test_metrics_extraction: PASSED")

    def test_error_handling(self):
        """Test error handling in experiment generation."""
        # Test with invalid experiment type
        experiment = self.generator.generate_experiment('invalid_type')
        
        # Should return error structure
        self.assertIn('experiment_id', experiment)
        self.assertIn('execution_result', experiment)
        self.assertFalse(experiment['execution_result']['success'])
        self.assertIn('error', experiment['execution_result'])
        
        print("test_error_handling: PASSED")

    def test_integration_with_layer1(self):
        """Test integration with Layer 1 CoreEngine."""
        # Generate experiment
        experiment = self.generator.generate_experiment('neural_network')
        
        # Check that experiment executed in Layer 1
        execution_result = experiment['execution_result']
        self.assertIsNotNone(execution_result)
        self.assertIn('success', execution_result)
        self.assertIn('output', execution_result)
        self.assertIn('execution_time', execution_result)
        
        # If successful, check for expected output
        if execution_result['success']:
            self.assertIn('Final Training Accuracy:', execution_result['output'])
            self.assertIn('Metrics:', execution_result['output'])
        
        print("test_integration_with_layer1: PASSED")


def run_experiment_generator_tests():
    """Run all ExperimentGenerator tests."""
    print("\n" + "="*60)
    print("RUNNING EXPERIMENT GENERATOR API TESTS")
    print("="*60)
    
    # Create test suite
    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestExperimentGenerator)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print("\n" + "="*60)
    print("EXPERIMENT GENERATOR API TEST SUMMARY")
    print("="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print("\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")
    
    success = len(result.failures) == 0 and len(result.errors) == 0
    print(f"\nOverall result: {'PASSED' if success else 'FAILED'}")
    
    return success


if __name__ == '__main__':
    run_experiment_generator_tests()
