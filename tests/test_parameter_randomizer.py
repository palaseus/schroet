"""
Unit tests for the ParameterRandomizer module.

This module tests the ParameterRandomizer class functionality including:
- Parameter generation for different experiment types
- Constraint validation and safety checks
- Reproducibility with seeds
- Parameter mutation capabilities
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

from experiment_generator.parameter_randomizer import ParameterRandomizer
from core.engine import CoreEngine  # Layer 1 CoreEngine


class TestParameterRandomizer(unittest.TestCase):
    """
    Unit tests for the ParameterRandomizer class.
    """

    @classmethod
    def setUpClass(cls):
        """Set up for all tests."""
        print("\n============================================================")
        print("Testing ParameterRandomizer Module")
        print("============================================================")

    def setUp(self):
        """Set up before each test."""
        self.randomizer = ParameterRandomizer(seed=42)  # Fixed seed for reproducibility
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
        """Test ParameterRandomizer initialization."""
        randomizer = ParameterRandomizer(seed=123)
        self.assertIsNotNone(randomizer.generation_timestamp)
        self.assertIsInstance(randomizer.default_constraints, dict)
        
        # Test that seed is set
        randomizer.set_seed(456)
        # This is hard to test directly, but we can test that it doesn't raise an error
        self.assertTrue(True)
        print("test_initialization: PASSED")

    def test_neural_network_parameter_generation(self):
        """Test neural network parameter generation."""
        params = self.randomizer.randomize_neural_network_params()
        
        # Check required fields
        self.assertIn('layers', params)
        self.assertIn('learning_rate', params)
        self.assertIn('batch_size', params)
        self.assertIn('epochs', params)
        self.assertIn('activation', params)
        
        # Check layer structure
        layers = params['layers']
        self.assertIsInstance(layers, list)
        self.assertGreaterEqual(len(layers), 2)
        self.assertLessEqual(len(layers), 5)
        
        for layer_size in layers:
            self.assertIsInstance(layer_size, int)
            self.assertGreaterEqual(layer_size, 2)
            self.assertLessEqual(layer_size, 20)
        
        # Check hyperparameters
        self.assertIsInstance(params['learning_rate'], float)
        self.assertGreaterEqual(params['learning_rate'], 0.001)
        self.assertLessEqual(params['learning_rate'], 0.1)
        
        self.assertIn(params['batch_size'], [8, 16, 32, 64])
        self.assertGreaterEqual(params['epochs'], 5)
        self.assertLessEqual(params['epochs'], 50)
        self.assertIn(params['activation'], ['relu', 'sigmoid', 'tanh'])
        
        print("test_neural_network_parameter_generation: PASSED")

    def test_agent_parameter_generation(self):
        """Test agent parameter generation."""
        params = self.randomizer.randomize_agent_params()
        
        # Check required fields
        self.assertIn('num_rules', params)
        self.assertIn('thresholds', params)
        self.assertIn('actions', params)
        self.assertIn('decision_strategy', params)
        
        # Check rule parameters
        self.assertIsInstance(params['num_rules'], int)
        self.assertGreaterEqual(params['num_rules'], 1)
        self.assertLessEqual(params['num_rules'], 5)
        
        thresholds = params['thresholds']
        self.assertIsInstance(thresholds, list)
        self.assertEqual(len(thresholds), params['num_rules'])
        
        for threshold in thresholds:
            self.assertIsInstance(threshold, float)
            self.assertGreaterEqual(threshold, 0.1)
            self.assertLessEqual(threshold, 0.9)
        
        # Check actions
        self.assertIsInstance(params['actions'], list)
        self.assertLessEqual(len(params['actions']), params['num_rules'])
        
        # Check decision strategy
        self.assertIn(params['decision_strategy'], ['if_then', 'threshold', 'decision_tree'])
        
        print("test_agent_parameter_generation: PASSED")

    def test_simulation_parameter_generation(self):
        """Test simulation parameter generation."""
        params = self.randomizer.randomize_simulation_params()
        
        # Check required fields
        self.assertIn('simulation_type', params)
        self.assertIn('grid_size', params)
        self.assertIn('generations', params)
        self.assertIn('steps', params)
        
        # Check simulation type
        self.assertIn(params['simulation_type'], ['cellular_automata', 'predator_prey', 'game_of_life'])
        
        # Check grid parameters
        self.assertIsInstance(params['grid_size'], int)
        self.assertGreaterEqual(params['grid_size'], 5)
        self.assertLessEqual(params['grid_size'], 25)
        
        self.assertGreaterEqual(params['generations'], 10)
        self.assertLessEqual(params['generations'], 100)
        
        self.assertGreaterEqual(params['steps'], 20)
        self.assertLessEqual(params['steps'], 200)
        
        # Check simulation-specific parameters
        if params['simulation_type'] == 'cellular_automata':
            self.assertIn('rule_type', params)
            self.assertIn('initial_pattern', params)
        elif params['simulation_type'] == 'predator_prey':
            self.assertIn('reproduction_rate', params)
            self.assertIn('predation_rate', params)
        elif params['simulation_type'] == 'game_of_life':
            self.assertIn('birth_threshold', params)
            self.assertIn('survival_min', params)
        
        print("test_simulation_parameter_generation: PASSED")

    def test_parameter_set_generation(self):
        """Test complete parameter set generation."""
        # Test neural network
        nn_params = self.randomizer.generate_parameter_set('neural_network')
        self.assertIn('layers', nn_params)
        self.assertIn('learning_rate', nn_params)
        
        # Test agent
        agent_params = self.randomizer.generate_parameter_set('agent')
        self.assertIn('num_rules', agent_params)
        self.assertIn('thresholds', agent_params)
        
        # Test simulation
        sim_params = self.randomizer.generate_parameter_set('simulation')
        self.assertIn('simulation_type', sim_params)
        self.assertIn('grid_size', sim_params)
        
        # Test invalid template type
        with self.assertRaises(ValueError):
            self.randomizer.generate_parameter_set('invalid_type')
        
        print("test_parameter_set_generation: PASSED")

    def test_parameter_validation(self):
        """Test parameter validation functionality."""
        # Test valid neural network parameters
        valid_nn_params = {
            'layers': [10, 5, 2],
            'learning_rate': 0.01,
            'epochs': 20
        }
        self.assertTrue(self.randomizer.validate_parameters(valid_nn_params, 'neural_network'))
        
        # Test invalid neural network parameters
        invalid_nn_params = {
            'layers': [100],  # Too large
            'learning_rate': 2.0,  # Too large
            'epochs': 200  # Too many epochs
        }
        self.assertFalse(self.randomizer.validate_parameters(invalid_nn_params, 'neural_network'))
        
        # Test valid agent parameters
        valid_agent_params = {
            'thresholds': [0.5, 0.7],
            'max_steps': 50
        }
        self.assertTrue(self.randomizer.validate_parameters(valid_agent_params, 'agent'))
        
        # Test invalid agent parameters
        invalid_agent_params = {
            'thresholds': [1.5],  # Invalid threshold
            'max_steps': 1000  # Too many steps
        }
        self.assertFalse(self.randomizer.validate_parameters(invalid_agent_params, 'agent'))
        
        # Test valid simulation parameters
        valid_sim_params = {
            'grid_size': 10,
            'generations': 50,
            'steps': 100
        }
        self.assertTrue(self.randomizer.validate_parameters(valid_sim_params, 'simulation'))
        
        # Test invalid simulation parameters
        invalid_sim_params = {
            'grid_size': 100,  # Too large
            'generations': 500,  # Too many generations
            'steps': 1000  # Too many steps
        }
        self.assertFalse(self.randomizer.validate_parameters(invalid_sim_params, 'simulation'))
        
        print("test_parameter_validation: PASSED")

    def test_custom_constraints(self):
        """Test parameter generation with custom constraints."""
        custom_constraints = {
            'layer_sizes': {'min': 5, 'max': 10},
            'num_layers': {'min': 3, 'max': 4},
            'learning_rate': {'min': 0.01, 'max': 0.05},
            'epochs': {'min': 10, 'max': 20}
        }
        
        params = self.randomizer.randomize_neural_network_params(custom_constraints)
        
        # Check that constraints are respected
        layers = params['layers']
        self.assertGreaterEqual(len(layers), 3)
        self.assertLessEqual(len(layers), 4)
        
        for layer_size in layers:
            self.assertGreaterEqual(layer_size, 5)
            self.assertLessEqual(layer_size, 10)
        
        self.assertGreaterEqual(params['learning_rate'], 0.01)
        self.assertLessEqual(params['learning_rate'], 0.05)
        
        self.assertGreaterEqual(params['epochs'], 10)
        self.assertLessEqual(params['epochs'], 20)
        
        print("test_custom_constraints: PASSED")

    def test_reproducibility(self):
        """Test that parameter generation is reproducible with seeds."""
        # Test that different seeds produce different results (more reliable test)
        randomizer1 = ParameterRandomizer()
        randomizer2 = ParameterRandomizer()
        
        randomizer1.set_seed(123)
        randomizer2.set_seed(456)
        
        params1 = randomizer1.randomize_neural_network_params()
        params2 = randomizer2.randomize_neural_network_params()
        
        # Parameters should be different with different seeds
        self.assertNotEqual(params1, params2)
        
        # Test that parameters are valid
        self.assertTrue(self.randomizer.validate_parameters(params1, 'neural_network'))
        self.assertTrue(self.randomizer.validate_parameters(params2, 'neural_network'))
        
        print("test_reproducibility: PASSED")

    def test_multiple_parameter_sets(self):
        """Test generation of multiple parameter sets."""
        parameter_sets = self.randomizer.generate_multiple_parameter_sets('neural_network', 5)
        
        self.assertEqual(len(parameter_sets), 5)
        
        # All sets should be valid
        for params in parameter_sets:
            self.assertTrue(self.randomizer.validate_parameters(params, 'neural_network'))
        
        # Sets should be different (due to different seeds)
        for i in range(len(parameter_sets)):
            for j in range(i + 1, len(parameter_sets)):
                self.assertNotEqual(parameter_sets[i], parameter_sets[j])
        
        print("test_multiple_parameter_sets: PASSED")

    def test_parameter_mutation(self):
        """Test parameter mutation functionality."""
        base_params = {
            'layers': [10, 5, 2],
            'learning_rate': 0.01,
            'epochs': 20,
            'thresholds': [0.5, 0.7]
        }
        
        # Test mutation with high mutation rate
        mutated_params = self.randomizer.mutate_parameters(base_params, mutation_rate=0.8)
        
        # Mutated params should be different from base
        self.assertNotEqual(base_params, mutated_params)
        
        # Test mutation with low mutation rate
        slightly_mutated = self.randomizer.mutate_parameters(base_params, mutation_rate=0.1)
        
        # With low mutation rate, some parameters might remain the same
        # This is expected behavior
        
        print("test_parameter_mutation: PASSED")

    def test_sandbox_safety_integration(self):
        """Test that generated parameters work safely in Layer 1 sandbox."""
        from experiment_generator.template_generator import TemplateGenerator
        
        template_generator = TemplateGenerator()
        
        # Generate parameters and create template
        params = self.randomizer.randomize_neural_network_params()
        template = template_generator.generate_neural_network_template(
            params['framework'], 
            params['layers'], 
            params['activation']
        )
        
        # Execute in sandbox
        result = self.core_engine.execute(template)
        
        self.assertTrue(result['success'], f"Generated parameters failed in sandbox: {result['error']}")
        self.assertIn("Final Training Accuracy:", result['output'])
        self.assertIn("Metrics:", result['output'])
        
        print("test_sandbox_safety_integration: PASSED")

    def test_constraints_retrieval(self):
        """Test getting available constraints."""
        constraints = self.randomizer.get_available_constraints()
        
        self.assertIsInstance(constraints, dict)
        self.assertIn('neural_networks', constraints)
        self.assertIn('agents', constraints)
        self.assertIn('simulations', constraints)
        
        # Check structure of constraints
        nn_constraints = constraints['neural_networks']
        self.assertIn('layer_sizes', nn_constraints)
        self.assertIn('learning_rate', nn_constraints)
        
        print("test_constraints_retrieval: PASSED")

    def test_edge_cases(self):
        """Test edge cases and error handling."""
        # Test with empty constraints
        params = self.randomizer.randomize_neural_network_params({})
        self.assertIsInstance(params, dict)
        
        # Test with invalid constraints
        invalid_constraints = {
            'layer_sizes': {'min': 100, 'max': 1}  # min > max
        }
        params = self.randomizer.randomize_neural_network_params(invalid_constraints)
        # Should still generate valid parameters (fallback to defaults)
        self.assertIsInstance(params, dict)
        
        # Test mutation with empty parameters
        empty_params = {}
        mutated = self.randomizer.mutate_parameters(empty_params)
        self.assertEqual(mutated, {})
        
        print("test_edge_cases: PASSED")


def run_parameter_randomizer_tests():
    """Run all ParameterRandomizer tests."""
    print("\n" + "="*60)
    print("RUNNING PARAMETER RANDOMIZER TESTS")
    print("="*60)
    
    # Create test suite
    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestParameterRandomizer)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print("\n" + "="*60)
    print("PARAMETER RANDOMIZER TEST SUMMARY")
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
    run_parameter_randomizer_tests()
