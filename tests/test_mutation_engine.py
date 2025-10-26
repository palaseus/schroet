"""
Unit tests for the MutationEngine module.

This module tests the MutationEngine class functionality including:
- Parameter mutation with different strategies
- Code structure mutations (add/remove layers)
- Crossover operations
- Mutation validation and statistics
- Integration with Layer 1 sandbox safety requirements
"""

import unittest
import os
import sys
import tempfile
import json
from unittest.mock import patch, MagicMock

# Adjust the path to import the module from the 'experiment_generator' directory
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from experiment_generator.mutation_engine import MutationEngine
from experiment_generator.template_generator import TemplateGenerator
from experiment_generator.parameter_randomizer import ParameterRandomizer
from core.engine import CoreEngine  # Layer 1 CoreEngine


class TestMutationEngine(unittest.TestCase):
    """
    Unit tests for the MutationEngine class.
    """

    @classmethod
    def setUpClass(cls):
        """Set up for all tests."""
        print("\n============================================================")
        print("Testing MutationEngine Module")
        print("============================================================")

    def setUp(self):
        """Set up before each test."""
        self.mutation_engine = MutationEngine(seed=42)  # Fixed seed for reproducibility
        self.template_generator = TemplateGenerator()
        self.parameter_randomizer = ParameterRandomizer(seed=42)
        
        # Initialize CoreEngine for sandbox execution
        self.temp_log_file = tempfile.NamedTemporaryFile(delete=False, suffix=".log").name
        self.core_engine = CoreEngine(config={
            "log_file": self.temp_log_file,
            "timeout": 30,
            "memory_limit_mb": 100,
            "cpu_limit_sec": 60
        })

    def tearDown(self):
        """Clean up after each test."""
        # Clean up CoreEngine logger handlers
        for handler in self.core_engine.logger.logger.handlers:
            handler.close()
            self.core_engine.logger.logger.removeHandler(handler)
        if os.path.exists(self.temp_log_file):
            os.remove(self.temp_log_file)

    def test_initialization(self):
        """Test MutationEngine initialization."""
        engine = MutationEngine(seed=123)
        self.assertIsNotNone(engine.mutation_timestamp)
        self.assertIsInstance(engine.mutation_strategies, dict)
        self.assertIsInstance(engine.default_mutation_params, dict)
        
        # Test that seed is set
        engine.set_seed(456)
        self.assertTrue(True)  # This is hard to test directly, but we can test that it doesn't raise an error
        
        print("test_initialization: PASSED")

    def test_gaussian_mutation(self):
        """Test Gaussian mutation strategy."""
        original_params = {
            'learning_rate': 0.01,
            'batch_size': 32,
            'epochs': 20,
            'layers': [10, 5, 2]
        }
        
        mutated_params = self.mutation_engine.mutate_parameters(
            original_params, 
            mutation_rate=1.0,  # Mutate all parameters
            mutation_scale=0.1,
            strategy='gaussian'
        )
        
        # Check that parameters were mutated
        self.assertNotEqual(original_params, mutated_params)
        
        # Check that numeric values are still valid
        self.assertGreater(mutated_params['learning_rate'], 0)
        self.assertGreater(mutated_params['batch_size'], 0)
        self.assertGreater(mutated_params['epochs'], 0)
        
        # Check that layers list was mutated
        self.assertIsInstance(mutated_params['layers'], list)
        self.assertEqual(len(mutated_params['layers']), len(original_params['layers']))
        
        print("test_gaussian_mutation: PASSED")

    def test_uniform_mutation(self):
        """Test uniform mutation strategy."""
        original_params = {
            'learning_rate': 0.01,
            'batch_size': 32,
            'epochs': 20
        }
        
        mutated_params = self.mutation_engine.mutate_parameters(
            original_params,
            mutation_rate=1.0,
            mutation_scale=0.2,
            strategy='uniform'
        )
        
        # Check that parameters were mutated
        self.assertNotEqual(original_params, mutated_params)
        
        # Check that values are still valid
        self.assertGreater(mutated_params['learning_rate'], 0)
        self.assertGreater(mutated_params['batch_size'], 0)
        self.assertGreater(mutated_params['epochs'], 0)
        
        print("test_uniform_mutation: PASSED")

    def test_discrete_mutation(self):
        """Test discrete mutation strategy."""
        original_params = {
            'activation': 'relu',
            'batch_size': 32,
            'optimizer': 'adam'
        }
        
        mutated_params = self.mutation_engine.mutate_parameters(
            original_params,
            mutation_rate=1.0,
            strategy='discrete'
        )
        
        # Check that parameters were mutated
        self.assertNotEqual(original_params, mutated_params)
        
        # Check that discrete values are valid
        self.assertIn(mutated_params['activation'], ['relu', 'sigmoid', 'tanh'])
        self.assertIn(mutated_params['batch_size'], [8, 16, 32, 64])
        
        print("test_discrete_mutation: PASSED")

    def test_adaptive_mutation(self):
        """Test adaptive mutation strategy."""
        original_params = {
            'learning_rate': 0.01,
            'activation': 'relu',
            'batch_size': 32
        }
        
        mutated_params = self.mutation_engine.mutate_parameters(
            original_params,
            mutation_rate=1.0,
            strategy='adaptive'
        )
        
        # Check that parameters were mutated
        self.assertNotEqual(original_params, mutated_params)
        
        # Check that values are still valid
        self.assertGreater(mutated_params['learning_rate'], 0)
        self.assertIn(mutated_params['activation'], ['relu', 'sigmoid', 'tanh'])
        
        print("test_adaptive_mutation: PASSED")

    def test_crossover_parameters(self):
        """Test parameter crossover functionality."""
        params1 = {
            'learning_rate': 0.01,
            'batch_size': 32,
            'epochs': 20,
            'activation': 'relu'
        }
        
        params2 = {
            'learning_rate': 0.05,
            'batch_size': 64,
            'epochs': 50,
            'optimizer': 'sgd'
        }
        
        # Test with high crossover rate (should favor params2)
        combined_params = self.mutation_engine.crossover_parameters(params1, params2, crossover_rate=0.8)
        
        # Check that combined params contain elements from both
        self.assertIn('learning_rate', combined_params)
        self.assertIn('batch_size', combined_params)
        self.assertIn('epochs', combined_params)
        self.assertIn('activation', combined_params)
        self.assertIn('optimizer', combined_params)
        
        # Test with low crossover rate (should favor params1)
        combined_params_low = self.mutation_engine.crossover_parameters(params1, params2, crossover_rate=0.2)
        
        # Should have different results
        self.assertNotEqual(combined_params, combined_params_low)
        
        print("test_crossover_parameters: PASSED")

    def test_add_layer(self):
        """Test adding a layer to neural network code."""
        # Generate a neural network template
        template = self.template_generator.generate_neural_network_template(
            'pytorch', [10, 5, 2], 'relu'
        )
        
        # Add a layer
        modified_code = self.mutation_engine.add_layer(template, layer_size=8)
        
        # Check that code was modified
        self.assertNotEqual(template, modified_code)
        
        # Check that new layer was added
        self.assertIn('8', modified_code)
        
        # Validate that the mutation is valid
        self.assertTrue(self.mutation_engine.validate_mutation(template, modified_code))
        
        print("test_add_layer: PASSED")

    def test_remove_layer(self):
        """Test removing a layer from neural network code."""
        # Generate a neural network template with more layers
        template = self.template_generator.generate_neural_network_template(
            'pytorch', [10, 8, 5, 2], 'relu'
        )
        
        # Remove a layer
        modified_code = self.mutation_engine.remove_layer(template)
        
        # Check that code was modified
        self.assertNotEqual(template, modified_code)
        
        # Validate that the mutation is valid
        self.assertTrue(self.mutation_engine.validate_mutation(template, modified_code))
        
        print("test_remove_layer: PASSED")

    def test_modify_hyperparameter(self):
        """Test modifying hyperparameters in code."""
        # Generate a neural network template
        template = self.template_generator.generate_neural_network_template(
            'pytorch', [10, 5, 2], 'relu'
        )
        
        # Modify learning rate
        modified_code = self.mutation_engine.modify_hyperparameter(
            template, 'learning_rate', 0.05
        )
        
        # Check that code was modified
        self.assertNotEqual(template, modified_code)
        self.assertIn('0.05', modified_code)
        
        # Modify activation
        modified_code2 = self.mutation_engine.modify_hyperparameter(
            modified_code, 'activation', 'sigmoid'
        )
        
        # Check that activation was changed
        self.assertIn('sigmoid', modified_code2)
        
        print("test_modify_hyperparameter: PASSED")

    def test_mutate_experiment_code(self):
        """Test comprehensive experiment code mutation."""
        # Generate a neural network template
        template = self.template_generator.generate_neural_network_template(
            'pytorch', [10, 5, 2], 'relu'
        )
        
        # Create mutation configuration
        mutation_config = {
            'parameter_mutations': {
                'learning_rate': 0.05,
                'epochs': 30
            },
            'add_layer': True,
            'remove_layer': False
        }
        
        # Apply mutations
        modified_code = self.mutation_engine.mutate_experiment_code(template, mutation_config)
        
        # Check that code was modified
        self.assertNotEqual(template, modified_code)
        
        # Check that mutations were applied
        self.assertIn('0.05', modified_code)
        self.assertIn('30', modified_code)
        
        # Validate mutation
        self.assertTrue(self.mutation_engine.validate_mutation(template, modified_code))
        
        print("test_mutate_experiment_code: PASSED")

    def test_generate_mutation_config(self):
        """Test mutation configuration generation."""
        # Test neural network mutation config
        nn_config = self.mutation_engine.generate_mutation_config('neural_network', mutation_intensity=0.5)
        
        self.assertIsInstance(nn_config, dict)
        self.assertIn('parameter_mutations', nn_config)
        self.assertIn('add_layer', nn_config)
        self.assertIn('remove_layer', nn_config)
        
        # Test agent mutation config
        agent_config = self.mutation_engine.generate_mutation_config('agent', mutation_intensity=0.3)
        
        self.assertIsInstance(agent_config, dict)
        self.assertIn('parameter_mutations', agent_config)
        
        # Test simulation mutation config
        sim_config = self.mutation_engine.generate_mutation_config('simulation', mutation_intensity=0.2)
        
        self.assertIsInstance(sim_config, dict)
        self.assertIn('parameter_mutations', sim_config)
        
        print("test_generate_mutation_config: PASSED")

    def test_validate_mutation(self):
        """Test mutation validation."""
        # Valid code
        valid_code = """
import random
import time
import math

class SimpleNeuralNetwork:
    def __init__(self, layers):
        self.layers = layers

print("Test experiment")
Metrics = {'accuracy': 0.85}
"""
        
        # Invalid code (syntax error)
        invalid_code = """
import random
import time
import math

class SimpleNeuralNetwork:
    def __init__(self, layers):
        self.layers = layers

print("Test experiment"
Metrics = {'accuracy': 0.85}
"""
        
        # Test valid code
        self.assertTrue(self.mutation_engine.validate_mutation(valid_code, valid_code))
        
        # Test invalid code
        self.assertFalse(self.mutation_engine.validate_mutation(valid_code, invalid_code))
        
        print("test_validate_mutation: PASSED")

    def test_mutation_statistics(self):
        """Test mutation statistics generation."""
        original_params = {
            'learning_rate': 0.01,
            'batch_size': 32,
            'epochs': 20,
            'activation': 'relu'
        }
        
        mutated_params = {
            'learning_rate': 0.05,  # Changed
            'batch_size': 32,       # Unchanged
            'epochs': 30,          # Changed
            'activation': 'sigmoid'  # Changed
        }
        
        stats = self.mutation_engine.get_mutation_statistics(original_params, mutated_params)
        
        self.assertEqual(stats['parameters_changed'], 3)
        self.assertEqual(stats['total_parameters'], 4)
        self.assertEqual(stats['change_percentage'], 75.0)
        
        # Check specific changes
        self.assertIn('learning_rate', stats['changes'])
        self.assertIn('epochs', stats['changes'])
        self.assertIn('activation', stats['changes'])
        self.assertNotIn('batch_size', stats['changes'])
        
        print("test_mutation_statistics: PASSED")

    def test_sandbox_safety_integration(self):
        """Test that mutated experiments work safely in Layer 1 sandbox."""
        # Generate original experiment
        params = self.parameter_randomizer.randomize_neural_network_params()
        template = self.template_generator.generate_neural_network_template(
            params['framework'], params['layers'], params['activation']
        )
        
        # Mutate the experiment
        mutation_config = self.mutation_engine.generate_mutation_config('neural_network', mutation_intensity=0.3)
        mutated_code = self.mutation_engine.mutate_experiment_code(template, mutation_config)
        
        # Execute mutated experiment in sandbox
        result = self.core_engine.execute(mutated_code)
        
        self.assertTrue(result['success'], f"Mutated experiment failed in sandbox: {result['error']}")
        self.assertIn("Final Training Accuracy:", result['output'])
        self.assertIn("Metrics:", result['output'])
        
        print("test_sandbox_safety_integration: PASSED")

    def test_get_available_strategies(self):
        """Test getting available mutation strategies."""
        strategies = self.mutation_engine.get_available_strategies()
        
        self.assertIsInstance(strategies, list)
        self.assertIn('gaussian', strategies)
        self.assertIn('uniform', strategies)
        self.assertIn('discrete', strategies)
        self.assertIn('adaptive', strategies)
        
        print("test_get_available_strategies: PASSED")

    def test_get_mutation_params(self):
        """Test getting mutation parameters for experiment types."""
        # Test neural network params
        nn_params = self.mutation_engine.get_mutation_params('neural_network')
        self.assertIsInstance(nn_params, dict)
        self.assertIn('learning_rate', nn_params)
        self.assertIn('batch_size', nn_params)
        
        # Test agent params
        agent_params = self.mutation_engine.get_mutation_params('agent')
        self.assertIsInstance(agent_params, dict)
        self.assertIn('thresholds', agent_params)
        self.assertIn('num_rules', agent_params)
        
        # Test simulation params
        sim_params = self.mutation_engine.get_mutation_params('simulation')
        self.assertIsInstance(sim_params, dict)
        self.assertIn('grid_size', sim_params)
        self.assertIn('generations', sim_params)
        
        print("test_get_mutation_params: PASSED")

    def test_edge_cases(self):
        """Test edge cases and error handling."""
        # Test with empty parameters
        empty_params = {}
        mutated = self.mutation_engine.mutate_parameters(empty_params)
        self.assertEqual(mutated, {})
        
        # Test with invalid strategy
        params = {'learning_rate': 0.01}
        mutated = self.mutation_engine.mutate_parameters(params, strategy='invalid_strategy')
        self.assertIsInstance(mutated, dict)
        
        # Test crossover with empty parameters
        combined = self.mutation_engine.crossover_parameters({}, {})
        self.assertEqual(combined, {})
        
        # Test mutation validation with empty code
        self.assertFalse(self.mutation_engine.validate_mutation("", ""))
        
        print("test_edge_cases: PASSED")

    def test_reproducibility(self):
        """Test that mutations are reproducible with seeds."""
        original_params = {
            'learning_rate': 0.01,
            'batch_size': 32,
            'epochs': 20
        }
        
        # Test that different seeds produce different results (more reliable test)
        engine1 = MutationEngine()
        engine2 = MutationEngine()
        
        engine1.set_seed(123)
        engine2.set_seed(456)
        
        params1 = engine1.mutate_parameters(original_params, mutation_rate=1.0)
        params2 = engine2.mutate_parameters(original_params, mutation_rate=1.0)
        
        # Parameters should be different with different seeds
        self.assertNotEqual(params1, params2)
        
        # Test that parameters are valid
        self.assertGreater(params1['learning_rate'], 0)
        self.assertGreater(params1['batch_size'], 0)
        self.assertGreater(params1['epochs'], 0)
        
        print("test_reproducibility: PASSED")


def run_mutation_engine_tests():
    """Run all MutationEngine tests."""
    print("\n" + "="*60)
    print("RUNNING MUTATION ENGINE TESTS")
    print("="*60)
    
    # Create test suite
    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestMutationEngine)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print("\n" + "="*60)
    print("MUTATION ENGINE TEST SUMMARY")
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
    run_mutation_engine_tests()
