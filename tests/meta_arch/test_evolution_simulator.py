"""
Unit tests for EvolutionSimulator component of Layer 9.
"""

import unittest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
import json

from meta_arch.evolution_simulator import EvolutionSimulator, SandboxEnvironment, ArchitecturalChangeApplicator, OutcomePredictor, RollbackManager


class TestSandboxEnvironment(unittest.TestCase):
    """Test SandboxEnvironment functionality."""
    
    def setUp(self):
        self.base_config = {
            'layer1': {'enabled': True, 'timeout': 30},
            'layer2': {'enabled': True, 'mutation_rate': 0.1},
            'layer3': {'enabled': True, 'fitness_threshold': 0.7}
        }
        self.sandbox = SandboxEnvironment(self.base_config)
    
    def test_initialization(self):
        """Test sandbox initialization."""
        self.assertEqual(self.sandbox.base_config, self.base_config)
        self.assertEqual(self.sandbox.current_config, self.base_config)
        self.assertEqual(len(self.sandbox.version_history), 1)
        self.assertEqual(self.sandbox.version_history[0]['version_name'], 'initial')
    
    def test_apply_parameter_adjustment(self):
        """Test parameter adjustment application."""
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        
        success = self.sandbox.apply_change(change_spec)
        
        self.assertTrue(success)
        self.assertEqual(self.sandbox.current_config['layer2']['mutation_rate'], 0.2)
        self.assertEqual(len(self.sandbox.version_history), 2)
    
    def test_apply_layer_toggle(self):
        """Test layer toggle application."""
        change_spec = {
            'type': 'layer_toggle',
            'target_layers': ['layer3'],
            'parameters': {'enabled': False}
        }
        
        success = self.sandbox.apply_change(change_spec)
        
        self.assertTrue(success)
        self.assertFalse(self.sandbox.current_config['layer3']['enabled'])
    
    def test_apply_connection_weight(self):
        """Test connection weight application."""
        change_spec = {
            'type': 'connection_weight',
            'target_layers': [],
            'parameters': {'weight_changes': {'layer1->layer2': 1.5}}
        }
        
        success = self.sandbox.apply_change(change_spec)
        
        self.assertTrue(success)
        self.assertEqual(self.sandbox.current_config['inter_layer_weights']['layer1->layer2'], 1.5)
    
    def test_rollback_to_version(self):
        """Test rollback functionality."""
        # Apply a change first
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.3}
        }
        self.sandbox.apply_change(change_spec)
        
        # Rollback to initial version
        success = self.sandbox.rollback_to_version('initial')
        
        self.assertTrue(success)
        self.assertEqual(self.sandbox.current_config['layer2']['mutation_rate'], 0.1)
    
    def test_get_current_config(self):
        """Test getting current configuration."""
        config = self.sandbox.get_current_config()
        
        self.assertEqual(config, self.base_config)
        # Ensure it's a copy
        config['layer1']['timeout'] = 60
        self.assertNotEqual(self.sandbox.current_config['layer1']['timeout'], 60)


class TestArchitecturalChangeApplicator(unittest.TestCase):
    """Test ArchitecturalChangeApplicator functionality."""
    
    def setUp(self):
        self.applicator = ArchitecturalChangeApplicator()
        self.sandbox = SandboxEnvironment({
            'layer1': {'enabled': True},
            'layer2': {'enabled': True, 'mutation_rate': 0.1}
        })
    
    def test_apply_valid_change(self):
        """Test applying valid change."""
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        
        result = self.applicator.apply_change(self.sandbox, change_spec)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['change_applied'], change_spec)
    
    def test_apply_invalid_change_type(self):
        """Test applying invalid change type."""
        change_spec = {
            'type': 'invalid_type',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        
        result = self.applicator.apply_change(self.sandbox, change_spec)
        
        self.assertFalse(result['success'])
        self.assertIn('Unknown change type', result['error'])
    
    def test_validate_parameter_adjustment(self):
        """Test parameter adjustment validation."""
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        
        result = self.applicator._validate_change(change_spec)
        
        self.assertTrue(result['valid'])
    
    def test_validate_layer_toggle(self):
        """Test layer toggle validation."""
        change_spec = {
            'type': 'layer_toggle',
            'target_layers': ['layer2'],
            'parameters': {'enabled': False}
        }
        
        result = self.applicator._validate_change(change_spec)
        
        self.assertTrue(result['valid'])
    
    def test_validate_connection_weight(self):
        """Test connection weight validation."""
        change_spec = {
            'type': 'connection_weight',
            'target_layers': [],
            'parameters': {'weight_changes': {'layer1->layer2': 1.5}}
        }
        
        result = self.applicator._validate_change(change_spec)
        
        self.assertTrue(result['valid'])


class TestOutcomePredictor(unittest.TestCase):
    """Test OutcomePredictor functionality."""
    
    def setUp(self):
        self.config = {
            'simulation_mode': 'heuristic',
            'monte_carlo_iterations': 100,
            'confidence_level': 0.95,
            'historical_baseline_window': 10
        }
        self.predictor = OutcomePredictor(self.config)
        self.sandbox = SandboxEnvironment({
            'layer1': {'enabled': True},
            'layer2': {'enabled': True, 'mutation_rate': 0.1}
        })
    
    def test_heuristic_prediction(self):
        """Test heuristic prediction."""
        baseline_config = {
            'layer1': {'enabled': True},
            'layer2': {'enabled': True, 'mutation_rate': 0.1}
        }
        historical_data = [
            {'metrics': {'throughput': 0.7, 'latency': 0.3, 'success_rate': 0.8}}
        ]
        
        result = self.predictor.predict_outcome(self.sandbox, baseline_config, historical_data)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['simulation_type'], 'heuristic')
        self.assertIn('predicted_metrics', result)
        self.assertIn('confidence_intervals', result)
    
    def test_monte_carlo_prediction(self):
        """Test Monte Carlo prediction."""
        self.predictor.simulation_mode = 'monte_carlo'
        
        baseline_config = {
            'layer1': {'enabled': True},
            'layer2': {'enabled': True, 'mutation_rate': 0.1}
        }
        historical_data = [
            {'metrics': {'throughput': 0.7, 'latency': 0.3, 'success_rate': 0.8}}
        ]
        
        result = self.predictor.predict_outcome(self.sandbox, baseline_config, historical_data)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['simulation_type'], 'monte_carlo')
        self.assertIn('predicted_metrics', result)
        self.assertIn('confidence_intervals', result)
        self.assertIn('simulation_iterations', result)
    
    def test_calculate_baseline_metrics(self):
        """Test baseline metrics calculation."""
        historical_data = [
            {'metrics': {'throughput': 0.7, 'latency': 0.3, 'success_rate': 0.8}},
            {'metrics': {'throughput': 0.72, 'latency': 0.28, 'success_rate': 0.82}}
        ]
        
        baseline_metrics = self.predictor._calculate_baseline_metrics({}, historical_data)
        
        self.assertIn('throughput', baseline_metrics)
        self.assertIn('latency', baseline_metrics)
        self.assertIn('success_rate', baseline_metrics)
    
    def test_calculate_impact_factors(self):
        """Test impact factors calculation."""
        baseline_config = {
            'layer2': {'mutation_rate': 0.1}
        }
        modified_config = {
            'layer2': {'mutation_rate': 0.2}
        }
        
        impact_factors = self.predictor._calculate_impact_factors(baseline_config, modified_config)
        
        self.assertIsInstance(impact_factors, dict)


class TestRollbackManager(unittest.TestCase):
    """Test RollbackManager functionality."""
    
    def setUp(self):
        self.manager = RollbackManager()
        self.sandbox_id = "test_sandbox"
        self.config = {'layer1': {'enabled': True}}
    
    def test_create_snapshot(self):
        """Test snapshot creation."""
        snapshot_id = self.manager.create_snapshot(self.sandbox_id, self.config, "Test snapshot")
        
        self.assertIsNotNone(snapshot_id)
        self.assertIn(self.sandbox_id, self.manager.snapshots)
        self.assertEqual(len(self.manager.snapshots[self.sandbox_id]), 1)
    
    def test_get_snapshot(self):
        """Test snapshot retrieval."""
        snapshot_id = self.manager.create_snapshot(self.sandbox_id, self.config, "Test snapshot")
        
        snapshot = self.manager.get_snapshot(self.sandbox_id, snapshot_id)
        
        self.assertIsNotNone(snapshot)
        self.assertEqual(snapshot['snapshot_id'], snapshot_id)
        self.assertEqual(snapshot['config'], self.config)
    
    def test_list_snapshots(self):
        """Test snapshot listing."""
        self.manager.create_snapshot(self.sandbox_id, self.config, "Snapshot 1")
        self.manager.create_snapshot(self.sandbox_id, self.config, "Snapshot 2")
        
        snapshots = self.manager.list_snapshots(self.sandbox_id)
        
        self.assertEqual(len(snapshots), 2)
    
    def test_rollback_to_snapshot(self):
        """Test rollback to snapshot."""
        snapshot_id = self.manager.create_snapshot(self.sandbox_id, self.config, "Test snapshot")
        
        sandbox = Mock()
        sandbox.sandbox_id = self.sandbox_id
        sandbox.current_config = {}
        
        success = self.manager.rollback_to_snapshot(sandbox, snapshot_id)
        
        self.assertTrue(success)
        self.assertEqual(sandbox.current_config, self.config)


class TestEvolutionSimulator(unittest.TestCase):
    """Test EvolutionSimulator functionality."""
    
    def setUp(self):
        self.config = {
            'simulation_mode': 'heuristic',
            'monte_carlo_iterations': 100,
            'confidence_level': 0.95,
            'historical_baseline_window': 10
        }
        self.simulator = EvolutionSimulator(self.config)
        self.test_config = {
            'layer1': {'enabled': True, 'timeout': 30},
            'layer2': {'enabled': True, 'mutation_rate': 0.1}
        }
    
    def test_create_sandbox(self):
        """Test sandbox creation."""
        sandbox_id = self.simulator.create_sandbox(self.test_config)
        
        self.assertIsNotNone(sandbox_id)
        self.assertIn(sandbox_id, self.simulator.active_sandboxes)
    
    def test_apply_change(self):
        """Test change application."""
        sandbox_id = self.simulator.create_sandbox(self.test_config)
        
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        
        result = self.simulator.apply_change(sandbox_id, change_spec)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['change_applied'], change_spec)
    
    def test_simulate_outcome(self):
        """Test outcome simulation."""
        sandbox_id = self.simulator.create_sandbox(self.test_config)
        
        # Apply a change first
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        self.simulator.apply_change(sandbox_id, change_spec)
        
        # Simulate outcome
        historical_data = [
            {'metrics': {'throughput': 0.7, 'latency': 0.3, 'success_rate': 0.8}}
        ]
        
        result = self.simulator.simulate_outcome(sandbox_id, self.test_config, historical_data)
        
        self.assertTrue(result['success'])
        self.assertIn('predicted_metrics', result)
        self.assertIn('confidence_intervals', result)
    
    def test_compare_configurations(self):
        """Test configuration comparison."""
        modified_config = {
            'layer1': {'enabled': True, 'timeout': 30},
            'layer2': {'enabled': True, 'mutation_rate': 0.2}  # Changed from 0.1
        }
        
        result = self.simulator.compare_configurations(self.test_config, modified_config)
        
        self.assertTrue(result['success'])
        self.assertIn('differences', result)
        self.assertIn('impact_estimate', result)
    
    def test_rollback_sandbox(self):
        """Test sandbox rollback."""
        sandbox_id = self.simulator.create_sandbox(self.test_config)
        
        # Get snapshots
        snapshots = self.simulator.rollback_manager.list_snapshots(sandbox_id)
        self.assertGreater(len(snapshots), 0)
        
        # Rollback to first snapshot
        snapshot_id = snapshots[0]['snapshot_id']
        result = self.simulator.rollback_sandbox(sandbox_id, snapshot_id)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['snapshot_id'], snapshot_id)
    
    def test_cleanup_sandbox(self):
        """Test sandbox cleanup."""
        sandbox_id = self.simulator.create_sandbox(self.test_config)
        
        success = self.simulator.cleanup_sandbox(sandbox_id)
        
        self.assertTrue(success)
        self.assertNotIn(sandbox_id, self.simulator.active_sandboxes)


if __name__ == '__main__':
    unittest.main()
