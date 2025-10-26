"""
Unit tests for Layer9Interface component of Layer 9.
"""

import unittest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
import json

from meta_arch.layer9_interface import Layer9Interface


class TestLayer9Interface(unittest.TestCase):
    """Test Layer9Interface functionality."""
    
    def setUp(self):
        """Set up test interface."""
        self.config = {
            'evolution_mode': 'observer',
            'simulation_mode': 'heuristic',
            'confidence_threshold': 0.75,
            'max_structural_shift': 0.25,
            'immutable_layers': [1, 2],
            'ledger_path': ':memory:',
            'policy_path': ':memory:',
            'monitoring_config': {
                'metrics_sources': {
                    'layer5_db': ':memory:',
                    'layer7_kg': ':memory:',
                    'layer8_ledger': ':memory:'
                }
            },
            'simulation_config': {
                'simulation_mode': 'heuristic',
                'monte_carlo_iterations': 100,
                'confidence_level': 0.95,
                'historical_baseline_window': 10
            }
        }
        self.interface = Layer9Interface(self.config)
    
    def test_initialization(self):
        """Test interface initialization."""
        self.assertIsNotNone(self.interface.architecture_monitor)
        self.assertIsNotNone(self.interface.evolution_simulator)
        self.assertIsNotNone(self.interface.evolution_controller)
        self.assertIsNotNone(self.interface.meta_evolution_ledger)
        self.assertIsNotNone(self.interface.policy_engine)
        self.assertIsNotNone(self.interface.stats)
    
    def test_analyze_architecture(self):
        """Test architecture analysis."""
        result = self.interface.analyze_architecture()
        
        self.assertIn('timestamp', result)
        self.assertIn('health_score', result)
        self.assertIn('layer_performance', result)
        self.assertIn('dependency_analysis', result)
        self.assertIn('inefficiencies', result)
        self.assertIn('readiness_score', result)
        self.assertIn('trigger_events', result)
    
    def test_simulate_proposal(self):
        """Test proposal simulation."""
        proposal = {
            'proposal_id': 'test_proposal',
            'change_specification': {
                'type': 'parameter_adjustment',
                'target_layers': ['layer2'],
                'parameters': {'mutation_rate': 0.2}
            }
        }
        
        result = self.interface.simulate_proposal(proposal)
        
        self.assertIn('success', result)
        if result.get('success', False):
            self.assertIn('predicted_metrics', result)
            self.assertIn('confidence_intervals', result)
    
    def test_export_proposal(self):
        """Test proposal export."""
        # First create a proposal in the ledger
        proposal = {
            'proposal_id': 'test_proposal',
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
        proposal_id = self.interface.meta_evolution_ledger.record_proposal(proposal)
        
        # Export proposal
        result = self.interface.export_proposal('test_proposal', 'json')
        
        self.assertIn('success', result)
        if result.get('success', False):
            self.assertIn('data', result)
            self.assertIn('export_timestamp', result)
    
    def test_query_evolution_history(self):
        """Test evolution history querying."""
        # Add some test data
        proposal = {
            'proposal_id': 'test_proposal',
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
        proposal_id = self.interface.meta_evolution_ledger.record_proposal(proposal)
        
        # Query history
        history = self.interface.query_evolution_history({'limit': 10})
        
        self.assertIsInstance(history, list)
        if history:
            self.assertIn('proposal', history[0])
            self.assertIn('simulations', history[0])
            self.assertIn('outcomes', history[0])
            self.assertIn('triggers', history[0])
    
    def test_get_system_health_report(self):
        """Test system health report generation."""
        result = self.interface.get_system_health_report()
        
        self.assertIn('timestamp', result)
        self.assertIn('architecture_health', result)
        self.assertIn('layer_performance', result)
        self.assertIn('dependency_analysis', result)
        self.assertIn('inefficiencies', result)
        self.assertIn('readiness_score', result)
        self.assertIn('trigger_events', result)
        self.assertIn('evolution_statistics', result)
        self.assertIn('policy_summary', result)
        self.assertIn('dependency_summary', result)
        self.assertIn('version_summary', result)
        self.assertIn('layer9_statistics', result)
    
    def test_get_statistics(self):
        """Test statistics retrieval."""
        result = self.interface.get_statistics()
        
        self.assertIn('layer9_stats', result)
        self.assertIn('ledger_stats', result)
        self.assertIn('timestamp', result)
        
        layer9_stats = result['layer9_stats']
        self.assertIn('evolution_cycles_run', layer9_stats)
        self.assertIn('proposals_generated', layer9_stats)
        self.assertIn('proposals_simulated', layer9_stats)
        self.assertIn('proposals_applied', layer9_stats)
        self.assertIn('proposals_rolled_back', layer9_stats)
        self.assertIn('last_cycle_timestamp', layer9_stats)
        self.assertIn('total_simulation_time', layer9_stats)
        self.assertIn('average_confidence', layer9_stats)
        self.assertIn('average_risk_score', layer9_stats)
    
    def test_run_evolution_cycle_dry_run(self):
        """Test evolution cycle in dry run mode."""
        # Mock high readiness score to trigger proposal generation
        with patch.object(self.interface.architecture_monitor, 'calculate_readiness_score', return_value=0.8):
            with patch.object(self.interface.architecture_monitor, 'get_trigger_events', return_value=[{'type': 'performance_plateau', 'details': {}}]):
                result = self.interface.run_evolution_cycle(dry_run=True)
        
        self.assertIn('success', result)
        self.assertIn('cycle_timestamp', result)
        self.assertIn('readiness_score', result)
        self.assertIn('trigger_events', result)
        self.assertIn('proposals_generated', result)
        self.assertIn('proposals_simulated', result)
        self.assertIn('proposals_applied', result)
        self.assertIn('architecture_health', result)
        self.assertIn('inefficiencies_detected', result)
    
    def test_run_evolution_cycle_low_readiness(self):
        """Test evolution cycle with low readiness score."""
        # Mock low readiness score
        with patch.object(self.interface.architecture_monitor, 'calculate_readiness_score', return_value=0.1):
            result = self.interface.run_evolution_cycle(dry_run=True)
            
            self.assertTrue(result['success'])
            self.assertEqual(result['readiness_score'], 0.1)
            self.assertIn('No architectural evolution needed', result['message'])
    
    def test_generate_proposal_for_trigger(self):
        """Test proposal generation for trigger."""
        trigger = {
            'type': 'performance_plateau',
            'severity': 'medium',
            'details': {'variance': 0.005, 'improvement': 0.01}
        }
        architecture_analysis = {
            'health_score': 0.7,
            'readiness_score': 0.8,
            'inefficiencies': {}
        }
        
        proposal = self.interface._generate_proposal_for_trigger(trigger, architecture_analysis)
        
        if proposal:  # May be None if no proposal generated
            self.assertIn('proposal_id', proposal)
            self.assertIn('proposal_type', proposal)
            self.assertIn('confidence', proposal)
            self.assertIn('evidence', proposal)
    
    def test_create_change_specification(self):
        """Test change specification creation."""
        trigger_type = 'performance_plateau'
        trigger_details = {'variance': 0.005, 'improvement': 0.01}
        architecture_analysis = {'health_score': 0.7}
        
        change_spec = self.interface._create_change_specification(trigger_type, trigger_details, architecture_analysis)
        
        if change_spec:  # May be None if no change spec created
            self.assertIn('type', change_spec)
            self.assertIn('target_layers', change_spec)
            self.assertIn('parameters', change_spec)
    
    def test_create_evidence(self):
        """Test evidence creation."""
        trigger = {
            'type': 'performance_plateau',
            'severity': 'medium',
            'details': {'variance': 0.005, 'improvement': 0.01}
        }
        architecture_analysis = {
            'health_score': 0.7,
            'readiness_score': 0.8
        }
        
        evidence = self.interface._create_evidence(trigger, architecture_analysis)
        
        self.assertIn('trigger_type', evidence)
        self.assertIn('trigger_severity', evidence)
        self.assertIn('trigger_details', evidence)
        self.assertIn('architecture_health', evidence)
        self.assertIn('readiness_score', evidence)
        self.assertIn('detection_timestamp', evidence)
    
    def test_calculate_confidence(self):
        """Test confidence calculation."""
        trigger = {
            'type': 'performance_plateau',
            'severity': 'medium',
            'details': {'variance': 0.005}
        }
        architecture_analysis = {
            'health_score': 0.7,
            'readiness_score': 0.8
        }
        
        confidence = self.interface._calculate_confidence(trigger, architecture_analysis)
        
        self.assertGreaterEqual(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)
    
    def test_get_current_system_config(self):
        """Test current system configuration retrieval."""
        config = self.interface._get_current_system_config()
        
        self.assertIsInstance(config, dict)
        self.assertIn('layer1', config)
        self.assertIn('layer2', config)
        self.assertIn('layer3', config)
        self.assertIn('inter_layer_weights', config)
    
    def test_load_historical_data(self):
        """Test historical data loading."""
        historical_data = self.interface._load_historical_data()
        
        self.assertIsInstance(historical_data, list)
        if historical_data:
            self.assertIn('metrics', historical_data[0])
    
    def test_update_statistics(self):
        """Test statistics update."""
        initial_cycles = self.interface.stats['evolution_cycles_run']
        
        self.interface._update_statistics(2, 1, 0, 1.5)
        
        self.assertEqual(self.interface.stats['evolution_cycles_run'], initial_cycles + 1)
        self.assertEqual(self.interface.stats['proposals_generated'], 2)
        self.assertEqual(self.interface.stats['proposals_simulated'], 1)
        self.assertEqual(self.interface.stats['proposals_applied'], 0)
        self.assertGreater(self.interface.stats['total_simulation_time'], 0)


if __name__ == '__main__':
    unittest.main()
