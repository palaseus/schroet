"""
Unit tests for Layer 11 SandboxManager
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
from self_improvement.sandbox_manager import SandboxManager, SandboxEnvironment


class TestSandboxManager(unittest.TestCase):
    """Test cases for SandboxManager."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'sandbox_config': {
                'use_layer9_simulator': True,
                'dedicated_sandbox_enabled': True,
                'sandbox_timeout_seconds': 300,
                'max_parallel_sandboxes': 2
            },
            'integration': {
                'layer9_evolution_ledger': ':memory:',
                'layer10_governance_ledger': ':memory:'
            }
        }
        self.sandbox_manager = SandboxManager(self.config)
    
    def test_initialization(self):
        """Test SandboxManager initialization."""
        self.assertTrue(self.sandbox_manager.use_layer9_simulator)
        self.assertTrue(self.sandbox_manager.dedicated_sandbox_enabled)
        self.assertEqual(self.sandbox_manager.sandbox_timeout, 300)
        self.assertEqual(self.sandbox_manager.max_parallel_sandboxes, 2)
        self.assertEqual(len(self.sandbox_manager.active_sandboxes), 0)
    
    def test_create_sandbox_auto_type(self):
        """Test creating sandbox with auto type determination."""
        proposal_data = {
            'proposal_type': 'parameter_tuning',
            'target_layer': 6
        }
        
        sandbox = self.sandbox_manager.create_sandbox(proposal_data=proposal_data)
        
        self.assertIsInstance(sandbox, SandboxEnvironment)
        self.assertEqual(sandbox.sandbox_type, 'dedicated')
        self.assertTrue(sandbox.active)
        self.assertIn(sandbox.sandbox_id, self.sandbox_manager.active_sandboxes)
    
    def test_create_sandbox_layer9_simulator(self):
        """Test creating Layer 9 simulator sandbox."""
        proposal_data = {
            'proposal_type': 'architectural_optimization',
            'target_layer': 9
        }
        
        sandbox = self.sandbox_manager.create_sandbox(proposal_data=proposal_data)
        
        self.assertEqual(sandbox.sandbox_type, 'layer9_simulator')
        self.assertIn('layer9_simulator', sandbox.state)
    
    def test_create_sandbox_dedicated(self):
        """Test creating dedicated sandbox."""
        proposal_data = {
            'proposal_type': 'strategy_refinement',
            'target_layer': 8
        }
        
        sandbox = self.sandbox_manager.create_sandbox(sandbox_type='dedicated', proposal_data=proposal_data)
        
        self.assertEqual(sandbox.sandbox_type, 'dedicated')
        self.assertIn('dedicated_sandbox', sandbox.state)
    
    def test_create_sandbox_max_parallel_exceeded(self):
        """Test creating sandbox when max parallel limit is exceeded."""
        # Fill up sandboxes to max limit
        for i in range(self.sandbox_manager.max_parallel_sandboxes):
            self.sandbox_manager.create_sandbox()
        
        # Try to create one more
        with self.assertRaises(RuntimeError):
            self.sandbox_manager.create_sandbox()
    
    def test_determine_sandbox_type_architectural(self):
        """Test sandbox type determination for architectural changes."""
        proposal_data = {
            'proposal_type': 'architectural_optimization',
            'target_layer': 9
        }
        
        sandbox_type = self.sandbox_manager._determine_sandbox_type(proposal_data)
        self.assertEqual(sandbox_type, 'layer9_simulator')
    
    def test_determine_sandbox_type_strategy(self):
        """Test sandbox type determination for strategy changes."""
        proposal_data = {
            'proposal_type': 'strategy_refinement',
            'target_layer': 8
        }
        
        sandbox_type = self.sandbox_manager._determine_sandbox_type(proposal_data)
        self.assertEqual(sandbox_type, 'dedicated')
    
    def test_determine_sandbox_type_default(self):
        """Test sandbox type determination default case."""
        sandbox_type = self.sandbox_manager._determine_sandbox_type()
        self.assertEqual(sandbox_type, 'dedicated')
    
    def test_initialize_sandbox_state_layer9(self):
        """Test initializing Layer 9 simulator state."""
        state = self.sandbox_manager._initialize_sandbox_state('layer9_simulator')
        
        self.assertEqual(state['sandbox_type'], 'layer9_simulator')
        self.assertIn('layer9_simulator', state)
        self.assertIn('evolution_proposals', state['layer9_simulator'])
        self.assertIn('architectural_changes', state['layer9_simulator'])
        self.assertIn('simulation_results', state['layer9_simulator'])
    
    def test_initialize_sandbox_state_dedicated(self):
        """Test initializing dedicated sandbox state."""
        state = self.sandbox_manager._initialize_sandbox_state('dedicated')
        
        self.assertEqual(state['sandbox_type'], 'dedicated')
        self.assertIn('dedicated_sandbox', state)
        self.assertIn('experiments', state['dedicated_sandbox'])
        self.assertIn('cross_layer_interactions', state['dedicated_sandbox'])
        self.assertIn('rollback_points', state['dedicated_sandbox'])
    
    def test_execute_in_sandbox_layer9_simulator(self):
        """Test executing proposal in Layer 9 simulator."""
        sandbox = self.sandbox_manager.create_sandbox(sandbox_type='layer9_simulator')
        proposal = {
            'proposal_type': 'architectural_optimization',
            'target_layer': 9
        }
        
        # Mock the execution methods to avoid actual execution
        with patch.object(self.sandbox_manager, '_execute_layer9_simulation') as mock_exec:
            mock_exec.return_value = {
                'simulation_id': 'test_sim_123',
                'success': True,
                'outcome': 'test_success'
            }
            
            result = self.sandbox_manager.execute_in_sandbox(sandbox.sandbox_id, proposal)
        
        self.assertIsInstance(result, dict)
        self.assertIn('simulation_id', result)
        self.assertIn('success', result)
        self.assertIn('outcome', result)
    
    def test_execute_in_sandbox_dedicated(self):
        """Test executing proposal in dedicated sandbox."""
        sandbox = self.sandbox_manager.create_sandbox(sandbox_type='dedicated')
        proposal = {
            'proposal_type': 'strategy_refinement',
            'target_layer': 8
        }
        
        # Mock the execution methods to avoid actual execution
        with patch.object(self.sandbox_manager, '_execute_dedicated_sandbox') as mock_exec:
            mock_exec.return_value = {
                'execution_id': 'test_exec_123',
                'success': True,
                'outcome': 'test_success',
                'rollback_point': 'test_rollback_123'
            }
            
            result = self.sandbox_manager.execute_in_sandbox(sandbox.sandbox_id, proposal)
        
        self.assertIsInstance(result, dict)
        self.assertIn('execution_id', result)
        self.assertIn('success', result)
        self.assertIn('outcome', result)
        self.assertIn('rollback_point', result)
    
    def test_execute_in_sandbox_nonexistent(self):
        """Test executing proposal in nonexistent sandbox."""
        with self.assertRaises(ValueError):
            self.sandbox_manager.execute_in_sandbox('nonexistent_sandbox', {})
    
    def test_execute_in_sandbox_inactive(self):
        """Test executing proposal in inactive sandbox."""
        sandbox = self.sandbox_manager.create_sandbox()
        sandbox.active = False
        
        with self.assertRaises(RuntimeError):
            self.sandbox_manager.execute_in_sandbox(sandbox.sandbox_id, {})
    
    def test_execute_in_sandbox_timed_out(self):
        """Test executing proposal in timed out sandbox."""
        sandbox = self.sandbox_manager.create_sandbox()
        # Mock sandbox as timed out
        with patch.object(self.sandbox_manager, '_is_sandbox_timed_out', return_value=True):
            with self.assertRaises(RuntimeError):
                self.sandbox_manager.execute_in_sandbox(sandbox.sandbox_id, {})
    
    def test_compare_sandbox_vs_live(self):
        """Test comparing sandbox vs live results."""
        sandbox = self.sandbox_manager.create_sandbox()
        live_metrics = {
            'performance_score': 0.8,
            'stability_score': 0.9
        }
        
        comparison = self.sandbox_manager.compare_sandbox_vs_live(sandbox.sandbox_id, live_metrics)
        
        self.assertIn('sandbox_id', comparison)
        self.assertIn('comparison_timestamp', comparison)
        self.assertIn('sandbox_metrics', comparison)
        self.assertIn('live_metrics', comparison)
        self.assertIn('performance_delta', comparison)
        self.assertIn('stability_delta', comparison)
        self.assertIn('overall_delta', comparison)
        self.assertIn('validation_result', comparison)
    
    def test_compare_sandbox_vs_live_nonexistent(self):
        """Test comparing nonexistent sandbox vs live."""
        with self.assertRaises(ValueError):
            self.sandbox_manager.compare_sandbox_vs_live('nonexistent_sandbox', {})
    
    def test_rollback_sandbox_dedicated(self):
        """Test rolling back dedicated sandbox."""
        sandbox = self.sandbox_manager.create_sandbox(sandbox_type='dedicated')
        
        # Add a rollback point
        rollback_point = {
            'point_id': 'test_point_1',
            'timestamp': '2024-01-01T00:00:00',
            'state_snapshot': {'test': 'data'}
        }
        sandbox.state['dedicated_sandbox']['rollback_points'].append(rollback_point)
        
        success = self.sandbox_manager.rollback_sandbox(sandbox.sandbox_id, 'test_point_1')
        self.assertTrue(success)
    
    def test_rollback_sandbox_layer9_simulator(self):
        """Test rolling back Layer 9 simulator sandbox."""
        sandbox = self.sandbox_manager.create_sandbox(sandbox_type='layer9_simulator')
        
        success = self.sandbox_manager.rollback_sandbox(sandbox.sandbox_id)
        self.assertTrue(success)
    
    def test_rollback_sandbox_nonexistent(self):
        """Test rolling back nonexistent sandbox."""
        success = self.sandbox_manager.rollback_sandbox('nonexistent_sandbox')
        self.assertFalse(success)
    
    def test_destroy_sandbox(self):
        """Test destroying sandbox."""
        sandbox = self.sandbox_manager.create_sandbox()
        sandbox_id = sandbox.sandbox_id
        
        success = self.sandbox_manager.destroy_sandbox(sandbox_id)
        self.assertTrue(success)
        self.assertNotIn(sandbox_id, self.sandbox_manager.active_sandboxes)
    
    def test_destroy_sandbox_nonexistent(self):
        """Test destroying nonexistent sandbox."""
        success = self.sandbox_manager.destroy_sandbox('nonexistent_sandbox')
        self.assertFalse(success)
    
    def test_is_sandbox_timed_out(self):
        """Test sandbox timeout detection."""
        sandbox = self.sandbox_manager.create_sandbox()
        
        # Should not be timed out immediately
        self.assertFalse(self.sandbox_manager._is_sandbox_timed_out(sandbox))
        
        # Mock sandbox as old
        sandbox.created_at = sandbox.created_at.replace(year=2020)
        self.assertTrue(self.sandbox_manager._is_sandbox_timed_out(sandbox))
    
    def test_cleanup_timed_out_sandboxes(self):
        """Test cleanup of timed out sandboxes."""
        # Create sandboxes
        sandbox1 = self.sandbox_manager.create_sandbox()
        sandbox2 = self.sandbox_manager.create_sandbox()
        
        # Mock one as timed out and mock destroy_sandbox to avoid actual cleanup
        with patch.object(self.sandbox_manager, '_is_sandbox_timed_out', side_effect=[True, False]), \
             patch.object(self.sandbox_manager, 'destroy_sandbox', return_value=True) as mock_destroy:
            
            self.sandbox_manager.cleanup_timed_out_sandboxes()
            
            # Verify destroy was called for the timed out sandbox
            mock_destroy.assert_called_once_with(sandbox1.sandbox_id)
    
    def test_get_sandbox_status(self):
        """Test getting sandbox status."""
        sandbox = self.sandbox_manager.create_sandbox()
        
        status = self.sandbox_manager.get_sandbox_status()
        
        self.assertEqual(status['total_sandboxes'], 1)
        self.assertEqual(status['max_parallel'], 2)
        self.assertIn(sandbox.sandbox_id, status['sandboxes'])
        
        sandbox_info = status['sandboxes'][sandbox.sandbox_id]
        self.assertEqual(sandbox_info['type'], sandbox.sandbox_type)
        self.assertTrue(sandbox_info['active'])
        self.assertIn('created_at', sandbox_info)
        self.assertIn('elapsed_seconds', sandbox_info)
    
    def test_export_sandbox_data(self):
        """Test exporting sandbox data."""
        sandbox = self.sandbox_manager.create_sandbox()
        
        json_export = self.sandbox_manager.export_sandbox_data(sandbox.sandbox_id, format='json')
        str_export = self.sandbox_manager.export_sandbox_data(sandbox.sandbox_id, format='text')
        
        self.assertIsInstance(json_export, str)
        self.assertIsInstance(str_export, str)
        
        # Test JSON parsing
        import json
        parsed_json = json.loads(json_export)
        self.assertIn('sandbox_type', parsed_json)
    
    def test_export_sandbox_data_nonexistent(self):
        """Test exporting data from nonexistent sandbox."""
        with self.assertRaises(ValueError):
            self.sandbox_manager.export_sandbox_data('nonexistent_sandbox')


if __name__ == '__main__':
    unittest.main()
