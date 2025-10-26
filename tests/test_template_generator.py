"""
Test suite for TemplateGenerator module

This module tests the TemplateGenerator class to ensure it correctly
generates experiment templates that can execute safely in Layer 1's sandbox.
"""

import unittest
import sys
import os
import tempfile

# Add the core directory to the path so we can import Layer 1
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Add the experiment_generator directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'experiment_generator'))

from core.engine import CoreEngine
from template_generator import TemplateGenerator


class TestTemplateGenerator(unittest.TestCase):
    """Test cases for TemplateGenerator class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.template_gen = TemplateGenerator(seed=42)
        
        # Create a temporary log file for testing
        self.temp_log_file = tempfile.mktemp(suffix='.log')
        
        # Initialize Layer 1 CoreEngine for testing
        config = {
            'timeout': 30,
            'memory_limit_mb': 100,
            'cpu_limit_sec': 60,
            'log_file': self.temp_log_file,
            'log_level': 'INFO'
        }
        self.core_engine = CoreEngine(config)
    
    def tearDown(self):
        """Clean up after each test method."""
        # Remove temporary log file if it exists
        if os.path.exists(self.temp_log_file):
            os.unlink(self.temp_log_file)
    
    def test_initialization(self):
        """Test that TemplateGenerator initializes correctly."""
        self.assertIsNotNone(self.template_gen.template_version)
        self.assertIsNotNone(self.template_gen.generation_timestamp)
        self.assertEqual(self.template_gen.template_version, "1.0.0")
    
    def test_get_available_templates(self):
        """Test getting available template types."""
        templates = self.template_gen.get_available_templates()
        
        self.assertIn('neural_networks', templates)
        self.assertIn('rule_based_agents', templates)
        self.assertIn('simulations', templates)
        
        self.assertIn('pytorch', templates['neural_networks'])
        self.assertIn('tensorflow', templates['neural_networks'])
        self.assertIn('keras', templates['neural_networks'])
        
        self.assertIn('if_then', templates['rule_based_agents'])
        self.assertIn('threshold', templates['rule_based_agents'])
        self.assertIn('decision_tree', templates['rule_based_agents'])
        
        self.assertIn('cellular_automata', templates['simulations'])
        self.assertIn('predator_prey', templates['simulations'])
        self.assertIn('game_of_life', templates['simulations'])
    
    def test_pytorch_template_generation(self):
        """Test PyTorch neural network template generation."""
        layers = [10, 5, 2]
        activation = "relu"
        
        template = self.template_gen.generate_neural_network_template('pytorch', layers, activation)
        
        # Check that template contains expected elements
        self.assertIn('import torch', template)
        self.assertIn('class SimpleNet', template)
        self.assertIn('nn.Sequential', template)
        self.assertIn('CrossEntropyLoss', template)
        self.assertIn('Adam', template)
        self.assertIn('MAX_EPOCHS = 50', template)
        self.assertIn('MAX_SAMPLES = 1000', template)
        
        # Check that template can execute in Layer 1
        result = self.core_engine.execute(template)
        self.assertTrue(result['success'], f"PyTorch template failed: {result['error']}")
        self.assertIn('PyTorch Neural Network Experiment', result['output'])
    
    def test_tensorflow_template_generation(self):
        """Test TensorFlow neural network template generation."""
        layers = [8, 4, 1]
        activation = "sigmoid"
        
        template = self.template_gen.generate_neural_network_template('tensorflow', layers, activation)
        
        # Check that template contains expected elements
        self.assertIn('import tensorflow as tf', template)
        self.assertIn('tf.keras.Sequential', template)
        self.assertIn('categorical_crossentropy', template)
        self.assertIn('adam', template)
        self.assertIn('MAX_EPOCHS = 50', template)
        self.assertIn('MAX_SAMPLES = 1000', template)
        
        # Check that template can execute in Layer 1
        result = self.core_engine.execute(template)
        self.assertTrue(result['success'], f"TensorFlow template failed: {result['error']}")
        self.assertIn('TensorFlow Neural Network Experiment', result['output'])
    
    def test_keras_template_generation(self):
        """Test Keras neural network template generation."""
        layers = [12, 6, 3]
        activation = "tanh"
        
        template = self.template_gen.generate_neural_network_template('keras', layers, activation)
        
        # Check that template contains expected elements
        self.assertIn('from keras.models import Sequential', template)
        self.assertIn('from keras.layers import Dense', template)
        self.assertIn('Sequential()', template)
        self.assertIn('Adam', template)
        self.assertIn('MAX_EPOCHS = 50', template)
        self.assertIn('MAX_SAMPLES = 1000', template)
        
        # Check that template can execute in Layer 1
        result = self.core_engine.execute(template)
        self.assertTrue(result['success'], f"Keras template failed: {result['error']}")
        self.assertIn('Keras Neural Network Experiment', result['output'])
    
    def test_if_then_agent_template_generation(self):
        """Test if-then rule-based agent template generation."""
        conditions = ["temperature > 50", "pressure < 30", "humidity > 70"]
        
        template = self.template_gen.generate_rule_based_agent_template('if_then', conditions)
        
        # Check that template contains expected elements
        self.assertIn('class IfThenAgent', template)
        self.assertIn('evaluate_condition', template)
        self.assertIn('MAX_STEPS = 100', template)
        self.assertIn('Rule 1:', template)
        self.assertIn('Rule 2:', template)
        self.assertIn('Rule 3:', template)
        
        # Check that template can execute in Layer 1
        result = self.core_engine.execute(template)
        self.assertTrue(result['success'], f"If-then agent template failed: {result['error']}")
        self.assertIn('If-Then Rule-Based Agent Experiment', result['output'])
    
    def test_threshold_agent_template_generation(self):
        """Test threshold-based agent template generation."""
        conditions = ["sensor_1 > 0.5", "sensor_2 < 0.3", "sensor_3 > 0.7"]
        
        template = self.template_gen.generate_rule_based_agent_template('threshold', conditions)
        
        # Check that template contains expected elements
        self.assertIn('class ThresholdAgent', template)
        self.assertIn('evaluate_thresholds', template)
        self.assertIn('MAX_STEPS = 100', template)
        self.assertIn('threshold_1', template)
        self.assertIn('threshold_2', template)
        self.assertIn('threshold_3', template)
        
        # Check that template can execute in Layer 1
        result = self.core_engine.execute(template)
        self.assertTrue(result['success'], f"Threshold agent template failed: {result['error']}")
        self.assertIn('Threshold-Based Agent Experiment', result['output'])
    
    def test_decision_tree_template_generation(self):
        """Test decision tree agent template generation."""
        conditions = ["condition_1", "condition_2", "condition_3"]
        
        template = self.template_gen.generate_rule_based_agent_template('decision_tree', conditions)
        
        # Check that template contains expected elements
        self.assertIn('class DecisionTreeAgent', template)
        self.assertIn('traverse_tree', template)
        self.assertIn('MAX_STEPS = 100', template)
        self.assertIn('_build_tree', template)
        
        # Check that template can execute in Layer 1
        result = self.core_engine.execute(template)
        self.assertTrue(result['success'], f"Decision tree template failed: {result['error']}")
        self.assertIn('Decision Tree Agent Experiment', result['output'])
    
    def test_cellular_automata_template_generation(self):
        """Test cellular automata simulation template generation."""
        parameters = {'grid_size': 15, 'generations': 30}
        
        template = self.template_gen.generate_simulation_template('cellular_automata', parameters)
        
        # Check that template contains expected elements
        self.assertIn('class CellularAutomata', template)
        self.assertIn('count_neighbors', template)
        self.assertIn('MAX_GENERATIONS = 30', template)
        self.assertIn('GRID_SIZE = 15', template)
        self.assertIn('Conway', template)
        
        # Check that template can execute in Layer 1
        result = self.core_engine.execute(template)
        self.assertTrue(result['success'], f"Cellular automata template failed: {result['error']}")
        self.assertIn('Cellular Automata Simulation', result['output'])
    
    def test_predator_prey_template_generation(self):
        """Test predator-prey simulation template generation."""
        parameters = {'grid_size': 12, 'steps': 80}
        
        template = self.template_gen.generate_simulation_template('predator_prey', parameters)
        
        # Check that template contains expected elements
        self.assertIn('class PredatorPreySimulation', template)
        self.assertIn('count_neighbors', template)
        self.assertIn('MAX_STEPS = 80', template)
        self.assertIn('GRID_SIZE = 12', template)
        self.assertIn('prey', template)
        self.assertIn('predator', template)
        
        # Check that template can execute in Layer 1
        result = self.core_engine.execute(template)
        self.assertTrue(result['success'], f"Predator-prey template failed: {result['error']}")
        self.assertIn('Predator-Prey Simulation', result['output'])
    
    def test_game_of_life_template_generation(self):
        """Test Game of Life simulation template generation."""
        parameters = {'grid_size': 20, 'generations': 25}
        
        template = self.template_gen.generate_simulation_template('game_of_life', parameters)
        
        # Check that template contains expected elements
        self.assertIn('class GameOfLife', template)
        self.assertIn('count_living_neighbors', template)
        self.assertIn('MAX_GENERATIONS = 25', template)
        self.assertIn('GRID_SIZE = 20', template)
        self.assertIn('Conway', template)
        
        # Check that template can execute in Layer 1
        result = self.core_engine.execute(template)
        self.assertTrue(result['success'], f"Game of Life template failed: {result['error']}")
        self.assertIn("Conway's Game of Life Simulation", result['output'])
    
    def test_invalid_framework_error(self):
        """Test error handling for invalid framework."""
        with self.assertRaises(ValueError):
            self.template_gen.generate_neural_network_template('invalid_framework', [10, 5, 1])
    
    def test_invalid_rule_type_error(self):
        """Test error handling for invalid rule type."""
        with self.assertRaises(ValueError):
            self.template_gen.generate_rule_based_agent_template('invalid_type', ['condition1'])
    
    def test_invalid_simulation_type_error(self):
        """Test error handling for invalid simulation type."""
        with self.assertRaises(ValueError):
            self.template_gen.generate_simulation_template('invalid_sim', {})
    
    def test_template_safety_constraints(self):
        """Test that all templates include safety constraints."""
        # Test neural network template
        pytorch_template = self.template_gen.generate_neural_network_template('pytorch', [10, 5, 1])
        self.assertIn('MAX_EPOCHS = 50', pytorch_template)
        self.assertIn('MAX_SAMPLES = 1000', pytorch_template)
        
        # Test agent template
        agent_template = self.template_gen.generate_rule_based_agent_template('if_then', ['cond1'])
        self.assertIn('MAX_STEPS = 100', agent_template)
        
        # Test simulation template
        sim_template = self.template_gen.generate_simulation_template('game_of_life', {'grid_size': 10})
        self.assertIn('MAX_GENERATIONS', sim_template)
    
    def test_template_contains_metrics_output(self):
        """Test that all templates output metrics for Layer 3."""
        # Test neural network template
        pytorch_template = self.template_gen.generate_neural_network_template('pytorch', [10, 5, 1])
        result = self.core_engine.execute(pytorch_template)
        self.assertTrue(result['success'])
        self.assertIn('Metrics:', result['output'])
        
        # Test agent template
        agent_template = self.template_gen.generate_rule_based_agent_template('if_then', ['cond1'])
        result = self.core_engine.execute(agent_template)
        self.assertTrue(result['success'])
        self.assertIn('Metrics:', result['output'])
        
        # Test simulation template
        sim_template = self.template_gen.generate_simulation_template('game_of_life', {'grid_size': 10})
        result = self.core_engine.execute(sim_template)
        self.assertTrue(result['success'])
        self.assertIn('Metrics:', result['output'])
    
    def test_reproducible_generation(self):
        """Test that templates are reproducible with same seed."""
        gen1 = TemplateGenerator(seed=123)
        gen2 = TemplateGenerator(seed=123)
        
        template1 = gen1.generate_neural_network_template('pytorch', [10, 5, 1])
        template2 = gen2.generate_neural_network_template('pytorch', [10, 5, 1])
        
        # Templates should be identical with same seed
        self.assertEqual(template1, template2)


def run_template_generator_tests():
    """Run all TemplateGenerator tests and print results."""
    print("=" * 60)
    print("Testing TemplateGenerator Module")
    print("=" * 60)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestTemplateGenerator)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print("TemplateGenerator Test Summary")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback}")
    
    success = len(result.failures) == 0 and len(result.errors) == 0
    print(f"\nTemplateGenerator tests: {'PASSED' if success else 'FAILED'}")
    
    return success


if __name__ == '__main__':
    run_template_generator_tests()
