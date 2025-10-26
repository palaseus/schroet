"""
Integration tests for Layer 9: Meta-Architectural Evolution Engine

This module provides comprehensive integration tests that verify the
interaction between Layer 9 components and end-to-end functionality.
"""

import unittest
import tempfile
import os
import json
from unittest.mock import Mock, patch, MagicMock

from meta_arch.layer9_interface import Layer9Interface


class TestLayer9Integration(unittest.TestCase):
    """Test Layer 9 integration and end-to-end functionality."""
    
    def setUp(self):
        """Set up test environment."""
        import tempfile
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        self.config = {
            'evolution_mode': 'observer',
            'simulation_mode': 'heuristic',
            'confidence_threshold': 0.75,
            'max_structural_shift': 0.25,
            'immutable_layers': [1, 2],
            'ledger_path': self.temp_db.name,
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
    
    def tearDown(self):
        """Clean up test environment."""
        import os
        if hasattr(self, 'temp_db'):
            try:
                os.unlink(self.temp_db.name)
            except:
                pass
    
    def test_end_to_end_evolution_cycle(self):
        """Test complete end-to-end evolution cycle."""
        # Mock high readiness score to trigger proposal generation
        with patch.object(self.interface.architecture_monitor, 'calculate_readiness_score', return_value=0.8):
            with patch.object(self.interface.architecture_monitor, 'get_trigger_events', return_value=[{'type': 'performance_plateau', 'details': {}}]):
                # Run evolution cycle
                result = self.interface.run_evolution_cycle(dry_run=True)
        
        # Verify cycle completed successfully
        self.assertTrue(result['success'])
        self.assertIn('cycle_timestamp', result)
        self.assertIn('readiness_score', result)
        self.assertIn('trigger_events', result)
        self.assertIn('proposals_generated', result)
        self.assertIn('proposals_simulated', result)
        self.assertIn('proposals_applied', result)
        
        # Verify statistics were updated
        stats = self.interface.get_statistics()
        self.assertGreaterEqual(stats['layer9_stats']['evolution_cycles_run'], 1)
    
    def test_architecture_monitoring_integration(self):
        """Test integration between architecture monitoring and other components."""
        # Analyze architecture
        analysis = self.interface.analyze_architecture()
        
        self.assertTrue(analysis['success'])
        self.assertIn('health_score', analysis)
        self.assertIn('readiness_score', analysis)
        self.assertIn('trigger_events', analysis)
        
        # Verify monitoring components are working
        self.assertIsNotNone(self.interface.architecture_monitor)
        self.assertIsNotNone(self.interface.architecture_monitor.layer_trackers)
        self.assertIsNotNone(self.interface.architecture_monitor.dependency_analyzer)
        self.assertIsNotNone(self.interface.architecture_monitor.readiness_detector)
    
    def test_evolution_simulation_integration(self):
        """Test integration between evolution simulation and other components."""
        # Create a test proposal
        proposal = {
            'proposal_id': 'test_proposal',
            'change_specification': {
                'type': 'parameter_adjustment',
                'target_layers': ['layer2'],
                'parameters': {'mutation_rate': 0.2}
            }
        }
        
        # Simulate proposal
        simulation_result = self.interface.simulate_proposal(proposal)
        
        self.assertIn('success', simulation_result)
        if simulation_result.get('success', False):
            self.assertIn('predicted_metrics', simulation_result)
            self.assertIn('confidence_intervals', simulation_result)
        
        # Verify simulation components are working
        self.assertIsNotNone(self.interface.evolution_simulator)
        self.assertIsNotNone(self.interface.evolution_simulator.change_applicator)
        self.assertIsNotNone(self.interface.evolution_simulator.outcome_predictor)
        self.assertIsNotNone(self.interface.evolution_simulator.rollback_manager)
    
    def test_evolution_controller_integration(self):
        """Test integration between evolution controller and other components."""
        # Test proposal generation
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        evidence = {'performance_plateau': True}
        confidence = 0.85
        
        proposal = self.interface.evolution_controller.propose_change(change_spec, evidence, confidence)
        
        self.assertIn('proposal_id', proposal)
        self.assertIn('dependency_check', proposal)
        self.assertIn('safety_validation', proposal)
        self.assertIn('approval_requirements', proposal)
        
        # Verify controller components are working
        self.assertIsNotNone(self.interface.evolution_controller.proposal_generator)
        self.assertIsNotNone(self.interface.evolution_controller.dependency_manager)
        self.assertIsNotNone(self.interface.evolution_controller.version_controller)
        self.assertIsNotNone(self.interface.evolution_controller.safety_validator)
    
    def test_meta_evolution_ledger_integration(self):
        """Test integration between meta-evolution ledger and other components."""
        # Record a proposal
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
        self.assertIsNotNone(proposal_id)
        
        # Record simulation
        simulation_results = {
            'simulation_type': 'heuristic',
            'predicted_metrics': {'throughput': 0.8, 'latency': 0.2},
            'confidence_intervals': {'throughput': {'lower': 0.75, 'upper': 0.85}},
            'simulation_duration_sec': 0.5,
            'sandbox_id': 'sandbox_001'
        }
        
        simulation_id = self.interface.meta_evolution_ledger.record_simulation(proposal_id, simulation_results)
        self.assertIsNotNone(simulation_id)
        
        # Record outcome
        actual_metrics = {'throughput': 0.82, 'latency': 0.18}
        outcome_id = self.interface.meta_evolution_ledger.record_outcome(proposal_id, actual_metrics, 'success')
        self.assertIsNotNone(outcome_id)
        
        # Query comprehensive outcomes
        outcomes = self.interface.meta_evolution_ledger.get_strategy_outcomes(proposal_id)
        self.assertIn('proposal', outcomes)
        self.assertIn('simulations', outcomes)
        self.assertIn('outcomes', outcomes)
        self.assertIn('triggers', outcomes)
    
    def test_architectural_policy_engine_integration(self):
        """Test integration between architectural policy engine and other components."""
        # Test proposal validation
        proposal = {
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'confidence': 0.9,
            'overall_risk_score': 0.3,
            'evidence': {'metric1': 1, 'metric2': 2, 'metric3': 3}
        }
        
        validation = self.interface.policy_engine.validate_proposal(proposal)
        
        self.assertIn('valid', validation)
        self.assertIn('violations', validation)
        self.assertIn('warnings', validation)
        
        # Test dependency checking
        dependency_check = self.interface.policy_engine.check_dependencies(['layer2'])
        
        self.assertIn('valid', dependency_check)
        self.assertIn('issues', dependency_check)
        self.assertIn('warnings', dependency_check)
        
        # Test risk scoring
        risk_score = self.interface.policy_engine.calculate_risk_score(proposal)
        
        self.assertGreaterEqual(risk_score, 0.0)
        self.assertLessEqual(risk_score, 1.0)
        
        # Test approval requirements
        approval_reqs = self.interface.policy_engine.get_approval_requirements(proposal)
        
        self.assertIn('requires_manual_approval', approval_reqs)
        self.assertIn('requires_simulation', approval_reqs)
        self.assertIn('approval_level', approval_reqs)
    
    def test_component_interaction_flow(self):
        """Test the flow of data between components."""
        # Step 1: Architecture analysis
        analysis = self.interface.analyze_architecture()
        self.assertTrue(analysis['success'])
        
        # Step 2: Generate proposal based on analysis
        if analysis.get('trigger_events'):
            trigger = analysis['trigger_events'][0]
            proposal = self.interface._generate_proposal_for_trigger(trigger, analysis)
            
            if proposal:
                # Step 3: Validate proposal
                validation = self.interface.evolution_controller.validate_proposal(proposal)
                self.assertIn('valid', validation)
                
                # Step 4: Simulate proposal
                simulation_result = self.interface.simulate_proposal(proposal)
                self.assertIn('success', simulation_result)
                
                # Step 5: Record in ledger
                if not simulation_result.get('success', False):
                    # Create a mock successful simulation for testing
                    simulation_result = {
                        'success': True,
                        'simulation_type': 'heuristic',
                        'predicted_metrics': {'throughput': 0.8, 'latency': 0.2},
                        'confidence_intervals': {'throughput': {'lower': 0.75, 'upper': 0.85}},
                        'simulation_duration_sec': 0.5,
                        'sandbox_id': 'test_sandbox'
                    }
                
                proposal_id = self.interface.meta_evolution_ledger.record_proposal(proposal)
                simulation_id = self.interface.meta_evolution_ledger.record_simulation(proposal_id, simulation_result)
                
                self.assertIsNotNone(proposal_id)
                self.assertIsNotNone(simulation_id)
    
    def test_system_health_report_integration(self):
        """Test comprehensive system health report integration."""
        # Generate system health report
        health_report = self.interface.get_system_health_report()
        
        # Verify all components contributed to the report
        self.assertIn('timestamp', health_report)
        self.assertIn('architecture_health', health_report)
        self.assertIn('layer_performance', health_report)
        self.assertIn('dependency_analysis', health_report)
        self.assertIn('inefficiencies', health_report)
        self.assertIn('readiness_score', health_report)
        self.assertIn('trigger_events', health_report)
        self.assertIn('evolution_statistics', health_report)
        self.assertIn('policy_summary', health_report)
        self.assertIn('dependency_summary', health_report)
        self.assertIn('version_summary', health_report)
        self.assertIn('layer9_statistics', health_report)
        
        # Verify statistics integration
        stats = self.interface.get_statistics()
        self.assertIn('layer9_stats', stats)
        self.assertIn('ledger_stats', stats)
        self.assertIn('timestamp', stats)
    
    def test_error_handling_integration(self):
        """Test error handling across component interactions."""
        # Test with invalid proposal
        invalid_proposal = {
            'proposal_id': 'invalid_proposal',
            'change_specification': {
                'type': 'invalid_type',
                'target_layers': ['layer1'],  # Immutable layer
                'parameters': {'invalid_param': 'invalid_value'}
            }
        }
        
        # Simulate proposal should handle errors gracefully
        simulation_result = self.interface.simulate_proposal(invalid_proposal)
        self.assertIn('success', simulation_result)
        
        # Test with invalid configuration
        invalid_config = {
            'evolution_mode': 'invalid_mode',
            'simulation_mode': 'invalid_simulation',
            'confidence_threshold': 2.0,  # Invalid threshold
            'max_structural_shift': -0.1,  # Invalid shift
            'immutable_layers': 'invalid',  # Invalid type
            'ledger_path': ':memory:',
            'policy_path': ':memory:',
            'monitoring_config': {},
            'simulation_config': {}
        }
        
        # Interface should handle invalid config gracefully
        try:
            invalid_interface = Layer9Interface(invalid_config)
            self.assertIsNotNone(invalid_interface)
        except Exception as e:
            # Should handle gracefully or raise informative error
            self.assertIsInstance(e, (ValueError, TypeError, KeyError))
    
    def test_performance_integration(self):
        """Test performance characteristics of integrated components."""
        import time
        
        # Test evolution cycle performance
        start_time = time.time()
        result = self.interface.run_evolution_cycle(dry_run=True)
        end_time = time.time()
        
        cycle_duration = end_time - start_time
        
        self.assertTrue(result['success'])
        self.assertLess(cycle_duration, 10.0)  # Should complete within 10 seconds
        
        # Test architecture analysis performance
        start_time = time.time()
        analysis = self.interface.analyze_architecture()
        end_time = time.time()
        
        analysis_duration = end_time - start_time
        
        self.assertTrue(analysis['success'])
        self.assertLess(analysis_duration, 5.0)  # Should complete within 5 seconds
        
        # Test system health report performance
        start_time = time.time()
        health_report = self.interface.get_system_health_report()
        end_time = time.time()
        
        report_duration = end_time - start_time
        
        self.assertIn('timestamp', health_report)
        self.assertLess(report_duration, 3.0)  # Should complete within 3 seconds


if __name__ == '__main__':
    unittest.main()
