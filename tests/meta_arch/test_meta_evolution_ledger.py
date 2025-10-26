"""
Unit tests for MetaEvolutionLedger component of Layer 9.
"""

import unittest
import tempfile
import os
import sqlite3
from unittest.mock import Mock, patch, MagicMock
import json

from meta_arch.meta_evolution_ledger import MetaEvolutionLedger


class TestMetaEvolutionLedger(unittest.TestCase):
    """Test MetaEvolutionLedger functionality."""
    
    def setUp(self):
        """Set up test database."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.ledger = MetaEvolutionLedger(self.temp_db.name)
    
    def tearDown(self):
        """Clean up test database."""
        self.ledger.close()
        os.unlink(self.temp_db.name)
    
    def test_initialization(self):
        """Test ledger initialization."""
        self.assertIsNotNone(self.ledger.db_path)
        self.assertEqual(self.ledger.db_path, self.temp_db.name)
    
    def test_record_proposal(self):
        """Test proposal recording."""
        proposal = {
            'proposal_id': 'test_proposal_001',
            'timestamp': '2024-01-01T00:00:00',
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'change_specification': {'type': 'parameter_adjustment', 'parameters': {'mutation_rate': 0.2}},
            'confidence': 0.85,
            'evidence': {'performance_plateau': True},
            'status': 'proposed',
            'risk_assessment': {'risk_level': 'low'},
            'implementation_complexity': {'complexity_level': 'low'},
            'expected_impact': {'performance_change': 0.1},
            'rollback_plan': {'rollback_steps': []},
            'dependency_check': {'valid': True},
            'safety_validation': {'valid': True},
            'approval_requirements': {'requires_manual_approval': False},
            'overall_risk_score': 0.2
        }
        
        proposal_id = self.ledger.record_proposal(proposal)
        
        self.assertIsNotNone(proposal_id)
        self.assertGreater(proposal_id, 0)
    
    def test_record_simulation(self):
        """Test simulation recording."""
        # First record a proposal
        proposal = {
            'proposal_id': 'test_proposal_001',
            'timestamp': '2024-01-01T00:00:00',
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'change_specification': {'type': 'parameter_adjustment', 'parameters': {'mutation_rate': 0.2}},
            'confidence': 0.85,
            'evidence': {'performance_plateau': True},
            'status': 'proposed',
            'risk_assessment': {'risk_level': 'low'},
            'implementation_complexity': {'complexity_level': 'low'},
            'expected_impact': {'performance_change': 0.1},
            'rollback_plan': {'rollback_steps': []},
            'dependency_check': {'valid': True},
            'safety_validation': {'valid': True},
            'approval_requirements': {'requires_manual_approval': False},
            'overall_risk_score': 0.2
        }
        proposal_id = self.ledger.record_proposal(proposal)
        
        # Record simulation
        simulation_results = {
            'simulation_type': 'heuristic',
            'predicted_metrics': {'throughput': 0.8, 'latency': 0.2},
            'confidence_intervals': {'throughput': {'lower': 0.75, 'upper': 0.85}},
            'simulation_duration_sec': 0.5,
            'sandbox_id': 'sandbox_001'
        }
        
        simulation_id = self.ledger.record_simulation(proposal_id, simulation_results)
        
        self.assertIsNotNone(simulation_id)
        self.assertGreater(simulation_id, 0)
    
    def test_record_outcome(self):
        """Test outcome recording."""
        # First record a proposal
        proposal = {
            'proposal_id': 'test_proposal_001',
            'timestamp': '2024-01-01T00:00:00',
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'change_specification': {'type': 'parameter_adjustment', 'parameters': {'mutation_rate': 0.2}},
            'confidence': 0.85,
            'evidence': {'performance_plateau': True},
            'status': 'proposed',
            'risk_assessment': {'risk_level': 'low'},
            'implementation_complexity': {'complexity_level': 'low'},
            'expected_impact': {'performance_change': 0.1},
            'rollback_plan': {'rollback_steps': []},
            'dependency_check': {'valid': True},
            'safety_validation': {'valid': True},
            'approval_requirements': {'requires_manual_approval': False},
            'overall_risk_score': 0.2
        }
        proposal_id = self.ledger.record_proposal(proposal)
        
        # Record outcome
        actual_metrics = {'throughput': 0.82, 'latency': 0.18}
        validation_status = 'success'
        
        outcome_id = self.ledger.record_outcome(proposal_id, actual_metrics, validation_status)
        
        self.assertIsNotNone(outcome_id)
        self.assertGreater(outcome_id, 0)
    
    def test_create_version_snapshot(self):
        """Test version snapshot creation."""
        config = {'layer1': {'enabled': True}, 'layer2': {'mutation_rate': 0.1}}
        proposal_id = 1
        description = "Test version"
        
        version_tag = self.ledger.create_version_snapshot(config, proposal_id, description)
        
        self.assertIsNotNone(version_tag)
        self.assertTrue(version_tag.startswith('v'))
    
    def test_record_trigger(self):
        """Test trigger recording."""
        trigger_type = 'performance_plateau'
        trigger_data = {'plateau_duration': 10}
        severity = 'medium'
        proposal_id = 1
        
        trigger_id = self.ledger.record_trigger(trigger_type, trigger_data, severity, proposal_id)
        
        self.assertIsNotNone(trigger_id)
        self.assertGreater(trigger_id, 0)
    
    def test_query_proposals(self):
        """Test proposal querying."""
        # Record some test proposals
        for i in range(3):
            proposal = {
                'proposal_id': f'test_proposal_{i:03d}',
                'timestamp': f'2024-01-0{i+1}T00:00:00',
                'proposal_type': 'parameter_adjustment',
                'target_layers': ['layer2'],
                'change_specification': {'type': 'parameter_adjustment', 'parameters': {'mutation_rate': 0.2}},
                'confidence': 0.8 + i * 0.05,
                'evidence': {'performance_plateau': True},
                'status': 'proposed',
                'risk_assessment': {'risk_level': 'low'},
                'implementation_complexity': {'complexity_level': 'low'},
                'expected_impact': {'performance_change': 0.1},
                'rollback_plan': {'rollback_steps': []},
                'dependency_check': {'valid': True},
                'safety_validation': {'valid': True},
                'approval_requirements': {'requires_manual_approval': False},
                'overall_risk_score': 0.2
            }
            self.ledger.record_proposal(proposal)
        
        # Query proposals
        proposals = self.ledger.query_proposals({'limit': 5})
        
        self.assertEqual(len(proposals), 3)
        self.assertIn('id', proposals[0])
        self.assertIn('proposal_type', proposals[0])
        self.assertIn('confidence', proposals[0])
    
    def test_get_evolution_history(self):
        """Test evolution history retrieval."""
        # Record a proposal with simulation and outcome
        proposal = {
            'proposal_id': 'test_proposal_001',
            'timestamp': '2024-01-01T00:00:00',
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'change_specification': {'type': 'parameter_adjustment', 'parameters': {'mutation_rate': 0.2}},
            'confidence': 0.85,
            'evidence': {'performance_plateau': True},
            'status': 'proposed',
            'risk_assessment': {'risk_level': 'low'},
            'implementation_complexity': {'complexity_level': 'low'},
            'expected_impact': {'performance_change': 0.1},
            'rollback_plan': {'rollback_steps': []},
            'dependency_check': {'valid': True},
            'safety_validation': {'valid': True},
            'approval_requirements': {'requires_manual_approval': False},
            'overall_risk_score': 0.2
        }
        proposal_id = self.ledger.record_proposal(proposal)
        
        # Record simulation
        simulation_results = {
            'simulation_type': 'heuristic',
            'predicted_metrics': {'throughput': 0.8, 'latency': 0.2},
            'confidence_intervals': {'throughput': {'lower': 0.75, 'upper': 0.85}},
            'simulation_duration_sec': 0.5,
            'sandbox_id': 'sandbox_001'
        }
        self.ledger.record_simulation(proposal_id, simulation_results)
        
        # Record outcome
        actual_metrics = {'throughput': 0.82, 'latency': 0.18}
        self.ledger.record_outcome(proposal_id, actual_metrics, 'success')
        
        # Get evolution history
        history = self.ledger.get_evolution_history(limit=10)
        
        self.assertGreater(len(history), 0)
        self.assertIn('id', history[0])
        self.assertIn('predicted_metrics', history[0])
        self.assertIn('actual_metrics_after', history[0])
    
    def test_get_rollback_candidates(self):
        """Test rollback candidates retrieval."""
        # Record a proposal with outcome
        proposal = {
            'proposal_id': 'test_proposal_001',
            'timestamp': '2024-01-01T00:00:00',
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'change_specification': {'type': 'parameter_adjustment', 'parameters': {'mutation_rate': 0.2}},
            'confidence': 0.85,
            'evidence': {'performance_plateau': True},
            'status': 'applied',
            'risk_assessment': {'risk_level': 'low'},
            'implementation_complexity': {'complexity_level': 'low'},
            'expected_impact': {'performance_change': 0.1},
            'rollback_plan': {'rollback_steps': []},
            'dependency_check': {'valid': True},
            'safety_validation': {'valid': True},
            'approval_requirements': {'requires_manual_approval': False},
            'overall_risk_score': 0.2
        }
        proposal_id = self.ledger.record_proposal(proposal)
        
        # Record outcome
        actual_metrics = {'throughput': 0.82, 'latency': 0.18}
        self.ledger.record_outcome(proposal_id, actual_metrics, 'success')
        
        # Get rollback candidates
        candidates = self.ledger.get_rollback_candidates()
        
        self.assertGreaterEqual(len(candidates), 0)
        if candidates:
            self.assertIn('id', candidates[0])
            self.assertIn('change_specification', candidates[0])
            self.assertIn('rollback_plan', candidates[0])
    
    def test_mark_proposal_rolled_back(self):
        """Test marking proposal as rolled back."""
        # Record a proposal
        proposal = {
            'proposal_id': 'test_proposal_001',
            'timestamp': '2024-01-01T00:00:00',
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'change_specification': {'type': 'parameter_adjustment', 'parameters': {'mutation_rate': 0.2}},
            'confidence': 0.85,
            'evidence': {'performance_plateau': True},
            'status': 'applied',
            'risk_assessment': {'risk_level': 'low'},
            'implementation_complexity': {'complexity_level': 'low'},
            'expected_impact': {'performance_change': 0.1},
            'rollback_plan': {'rollback_steps': []},
            'dependency_check': {'valid': True},
            'safety_validation': {'valid': True},
            'approval_requirements': {'requires_manual_approval': False},
            'overall_risk_score': 0.2
        }
        proposal_id = self.ledger.record_proposal(proposal)
        
        # Record outcome
        actual_metrics = {'throughput': 0.82, 'latency': 0.18}
        self.ledger.record_outcome(proposal_id, actual_metrics, 'success')
        
        # Mark as rolled back
        reason = "Performance degradation detected"
        success = self.ledger.mark_proposal_rolled_back(proposal_id, reason)
        
        self.assertTrue(success)
    
    def test_get_strategy_outcomes(self):
        """Test comprehensive strategy outcomes retrieval."""
        # Record a proposal
        proposal = {
            'proposal_id': 'test_proposal_001',
            'timestamp': '2024-01-01T00:00:00',
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'change_specification': {'type': 'parameter_adjustment', 'parameters': {'mutation_rate': 0.2}},
            'confidence': 0.85,
            'evidence': {'performance_plateau': True},
            'status': 'proposed',
            'risk_assessment': {'risk_level': 'low'},
            'implementation_complexity': {'complexity_level': 'low'},
            'expected_impact': {'performance_change': 0.1},
            'rollback_plan': {'rollback_steps': []},
            'dependency_check': {'valid': True},
            'safety_validation': {'valid': True},
            'approval_requirements': {'requires_manual_approval': False},
            'overall_risk_score': 0.2
        }
        proposal_id = self.ledger.record_proposal(proposal)
        
        # Record simulation
        simulation_results = {
            'simulation_type': 'heuristic',
            'predicted_metrics': {'throughput': 0.8, 'latency': 0.2},
            'confidence_intervals': {'throughput': {'lower': 0.75, 'upper': 0.85}},
            'simulation_duration_sec': 0.5,
            'sandbox_id': 'sandbox_001'
        }
        self.ledger.record_simulation(proposal_id, simulation_results)
        
        # Record outcome
        actual_metrics = {'throughput': 0.82, 'latency': 0.18}
        self.ledger.record_outcome(proposal_id, actual_metrics, 'success')
        
        # Record trigger
        self.ledger.record_trigger('performance_plateau', {'plateau_duration': 10}, 'medium', proposal_id)
        
        # Get comprehensive outcomes
        outcomes = self.ledger.get_strategy_outcomes(proposal_id)
        
        self.assertIn('proposal', outcomes)
        self.assertIn('simulations', outcomes)
        self.assertIn('outcomes', outcomes)
        self.assertIn('triggers', outcomes)
        self.assertEqual(len(outcomes['simulations']), 1)
        self.assertEqual(len(outcomes['outcomes']), 1)
        self.assertEqual(len(outcomes['triggers']), 1)
    
    def test_get_statistics(self):
        """Test statistics retrieval."""
        # Record some test data
        for i in range(3):
            proposal = {
                'proposal_id': f'test_proposal_{i:03d}',
                'timestamp': f'2024-01-0{i+1}T00:00:00',
                'proposal_type': 'parameter_adjustment',
                'target_layers': ['layer2'],
                'change_specification': {'type': 'parameter_adjustment', 'parameters': {'mutation_rate': 0.2}},
                'confidence': 0.8 + i * 0.05,
                'evidence': {'performance_plateau': True},
                'status': 'proposed',
                'risk_assessment': {'risk_level': 'low'},
                'implementation_complexity': {'complexity_level': 'low'},
                'expected_impact': {'performance_change': 0.1},
                'rollback_plan': {'rollback_steps': []},
                'dependency_check': {'valid': True},
                'safety_validation': {'valid': True},
                'approval_requirements': {'requires_manual_approval': False},
                'overall_risk_score': 0.2
            }
            proposal_id = self.ledger.record_proposal(proposal)
            
            # Record simulation
            simulation_results = {
                'simulation_type': 'heuristic',
                'predicted_metrics': {'throughput': 0.8, 'latency': 0.2},
                'confidence_intervals': {'throughput': {'lower': 0.75, 'upper': 0.85}},
                'simulation_duration_sec': 0.5,
                'sandbox_id': f'sandbox_{i:03d}'
            }
            self.ledger.record_simulation(proposal_id, simulation_results)
            
            # Record outcome
            actual_metrics = {'throughput': 0.82, 'latency': 0.18}
            self.ledger.record_outcome(proposal_id, actual_metrics, 'success')
        
        # Get statistics
        stats = self.ledger.get_statistics()
        
        self.assertIn('total_proposals', stats)
        self.assertIn('proposals_by_status', stats)
        self.assertIn('proposals_by_type', stats)
        self.assertIn('average_confidence', stats)
        self.assertIn('average_risk_score', stats)
        self.assertIn('total_simulations', stats)
        self.assertIn('total_outcomes', stats)
        self.assertIn('total_rollbacks', stats)
        self.assertIn('recent_activity_7_days', stats)
        
        self.assertEqual(stats['total_proposals'], 3)
        self.assertEqual(stats['total_simulations'], 3)
        self.assertEqual(stats['total_outcomes'], 3)


if __name__ == '__main__':
    unittest.main()
