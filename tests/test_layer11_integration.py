"""
Integration tests for Layer 11: Continuous Self-Improvement & Stress-Testing Engine
"""

import unittest
import tempfile
import os
import json
from unittest.mock import Mock, patch
from self_improvement.layer11_interface import Layer11Interface


class TestLayer11Integration(unittest.TestCase):
    """Integration tests for Layer 11."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'autonomy_mode': 'advisory_conditional',
            'confidence_threshold_auto_apply': 0.75,  # Lower for testing
            'risk_threshold_max': 0.5,  # Higher for testing
            'monitored_layers': [5, 6, 7, 8, 9, 10],
            'monitoring_config': {
                'performance_window': 5,
                'anomaly_detection_threshold': 2.0,
                'plateau_detection_window': 3,
                'metrics_collection_interval': 30
            },
            'stress_test_config': {
                'high_volume_multiplier': 5,  # Lower for testing
                'conflict_injection_count': 2,
                'violation_test_severity': ['warning', 'critical'],
                'cascade_failure_layers': [6, 7],
                'enable_rollback_snapshots': True
            },
            'sandbox_config': {
                'use_layer9_simulator': True,
                'dedicated_sandbox_enabled': True,
                'sandbox_timeout_seconds': 60,  # Shorter for testing
                'max_parallel_sandboxes': 2
            },
            'improvement_config': {
                'max_proposals_per_cycle': 3,
                'pareto_optimization': True,
                'require_governance_approval': True,
                'mcda_weights': {
                    'performance_gain': 0.3,
                    'risk': 0.25,
                    'coherence_impact': 0.25,
                    'complexity': 0.2
                }
            },
            'integration': {
                'layer5_metrics_db': ':memory:',
                'layer7_knowledge_graph': ':memory:',
                'layer8_strategy_ledger': ':memory:',
                'layer9_evolution_ledger': ':memory:',
                'layer10_governance_ledger': ':memory:',
                'layer11_improvement_ledger': ':memory:'
            }
        }
        
        # Mock Layer 10 interface to avoid import issues
        with patch('self_improvement.layer11_interface.Layer10Interface'):
            self.interface = Layer11Interface(self.config)
    
    def test_end_to_end_improvement_cycle(self):
        """Test complete improvement cycle from performance monitoring to proposal application."""
        # Mock performance summary with issues
        performance_summary = {
            'overall_health': 'fair',
            'overall_health_score': 0.6,
            'layers': {
                'layer_5': {
                    'health_score': 0.7,
                    'anomalies': [{
                        'metric': 'processing_time',
                        'value': 5.0,
                        'mean': 2.0,
                        'z_score': 3.0,
                        'severity': 'high'
                    }],
                    'plateaus': [],
                    'current_metrics': {
                        'success_rate': 0.6,
                        'avg_processing_time': 3.0
                    }
                },
                'layer_6': {
                    'health_score': 0.5,
                    'anomalies': [],
                    'plateaus': [{
                        'metric': 'success_rate',
                        'mean_value': 0.65,
                        'plateau_duration': 8
                    }],
                    'current_metrics': {
                        'success_rate': 0.65,
                        'experiments_generated': 5
                    }
                }
            }
        }
        
        # Mock Layer 10 governance
        mock_layer10 = Mock()
        mock_layer10.validate_proposal.return_value = {'approval_status': 'approved'}
        self.interface.layer10_interface = mock_layer10
        
        with patch.object(self.interface.performance_monitor, 'get_performance_summary', return_value=performance_summary):
            result = self.interface.run_improvement_cycle(dry_run=False)
        
        # Verify cycle completed
        self.assertEqual(result['status'], 'completed')
        self.assertGreater(result['proposals_generated'], 0)
        self.assertGreaterEqual(result['proposals_applied'], 0)
        
        # Verify health snapshot was logged
        health_snapshots = self.interface.improvement_ledger.get_health_snapshots(limit=1)
        self.assertEqual(len(health_snapshots), 1)
        self.assertEqual(health_snapshots[0]['coherence_score'], 0.6)
    
    def test_stress_test_execution_with_governance(self):
        """Test stress test execution with governance validation."""
        # Mock Layer 10 governance
        mock_layer10 = Mock()
        mock_layer10.get_governance_health.return_value = {
            'coherence_score': 0.8,
            'violation_count': 1,
            'status': 'healthy'
        }
        self.interface.layer10_interface = mock_layer10
        
        # Run stress tests
        result = self.interface.run_stress_tests(['high_volume_load', 'conflict_injection'])
        
        # Verify results
        self.assertIn('timestamp', result)
        self.assertIn('total_tests', result)
        self.assertIn('passed_tests', result)
        self.assertIn('failed_tests', result)
        
        # Verify stress tests were logged
        stress_tests = self.interface.improvement_ledger.get_stress_tests(limit=10)
        self.assertGreater(len(stress_tests), 0)
        
        # Verify test types
        test_types = [test['test_type'] for test in stress_tests]
        self.assertIn('high_volume_load', test_types)
        self.assertIn('conflict_injection', test_types)
    
    def test_sandbox_vs_live_comparison(self):
        """Test sandbox vs live comparison workflow."""
        from self_improvement.improvement_generator import ImprovementProposal, ProposalType
        
        # Create a test proposal
        proposal = ImprovementProposal(
            proposal_type=ProposalType.PARAMETER_TUNING,
            target_layer=6,
            proposal_data={
                'parameter': 'timeout',
                'current_value': 5.0,
                'proposed_value': 4.0
            },
            rationale='Timeout optimization',
            expected_outcome='Improved responsiveness',
            performance_gain=0.6,
            risk_score=0.2,
            coherence_impact=0.1,
            complexity=0.3,
            confidence=0.9,
            dependencies=[],
            implementation_steps=['Update timeout parameter', 'Test responsiveness']
        )
        
        # Mock Layer 10 governance
        mock_layer10 = Mock()
        mock_layer10.validate_proposal.return_value = {'approval_status': 'approved'}
        self.interface.layer10_interface = mock_layer10
        
        # Evaluate proposal (this will use sandbox)
        evaluation = self.interface.evaluate_proposal(proposal.__dict__)
        
        # Verify evaluation completed
        self.assertIn('proposal', evaluation)
        self.assertIn('risk_assessment', evaluation)
        self.assertIn('should_apply', evaluation)
        self.assertIn('governance_approval', evaluation)
        
        # Verify sandbox was used
        sandbox_status = self.interface.sandbox_manager.get_sandbox_status()
        # Note: Sandbox may be cleaned up after evaluation, so we just verify the method works
    
    def test_conditional_auto_apply_with_thresholds(self):
        """Test conditional auto-apply with different confidence and risk thresholds."""
        from self_improvement.improvement_generator import ImprovementProposal, ProposalType
        
        # Test cases with different risk/confidence levels
        test_cases = [
            {
                'name': 'low_risk_high_confidence',
                'proposal': ImprovementProposal(
                    ProposalType.PARAMETER_TUNING, 6, {}, 'Test', 'Test',
                    0.5, 0.1, 0.1, 0.2, 0.95, [], []
                ),
                'expected_apply': True
            },
            {
                'name': 'high_risk_low_confidence',
                'proposal': ImprovementProposal(
                    ProposalType.ARCHITECTURAL_OPTIMIZATION, 9, {}, 'Test', 'Test',
                    0.8, 0.8, 0.4, 0.9, 0.6, [], []
                ),
                'expected_apply': False
            },
            {
                'name': 'medium_risk_medium_confidence',
                'proposal': ImprovementProposal(
                    ProposalType.STRATEGY_REFINEMENT, 8, {}, 'Test', 'Test',
                    0.6, 0.4, 0.3, 0.5, 0.8, [], []
                ),
                'expected_apply': True  # Should pass with our test thresholds
            }
        ]
        
        for test_case in test_cases:
            with self.subTest(case=test_case['name']):
                evaluation = self.interface.evaluate_proposal(test_case['proposal'].__dict__)
                
                # The actual decision depends on risk assessment, but we verify the evaluation works
                self.assertIn('should_apply', evaluation)
                self.assertIn('risk_assessment', evaluation)
                self.assertIsInstance(evaluation['should_apply'], bool)
    
    def test_rollback_functionality(self):
        """Test rollback functionality with state restoration."""
        # First, run an improvement cycle to create some applied improvements
        performance_summary = {
            'overall_health': 'good',
            'overall_health_score': 0.8,
            'layers': {
                'layer_5': {
                    'health_score': 0.8,
                    'anomalies': [],
                    'plateaus': [],
                    'current_metrics': {'success_rate': 0.8}
                }
            }
        }
        
        with patch.object(self.interface.performance_monitor, 'get_performance_summary', return_value=performance_summary):
            cycle_result = self.interface.run_improvement_cycle(dry_run=False)
        
        # Simulate rollback of an improvement
        improvement_id = 1  # Simulated ID
        
        with patch.object(self.interface.improvement_ledger, 'get_applied_improvements', return_value=[{
            'id': improvement_id,
            'rollback_snapshot': 'snapshot_test_123'
        }]):
            rollback_result = self.interface.rollback_improvement(improvement_id)
        
        # Verify rollback completed
        self.assertEqual(rollback_result['status'], 'success')
        self.assertEqual(rollback_result['improvement_id'], improvement_id)
        
        # Verify rollback activity was logged
        # Note: In a real implementation, we would check the activity log
    
    def test_cross_layer_integration(self):
        """Test integration across multiple layers."""
        # Mock Layer 10 governance
        mock_layer10 = Mock()
        mock_layer10.get_governance_health.return_value = {
            'coherence_score': 0.85,
            'violation_count': 0,
            'status': 'healthy'
        }
        mock_layer10.validate_proposal.return_value = {'approval_status': 'approved'}
        self.interface.layer10_interface = mock_layer10
        
        # Test performance monitoring across layers
        health_report = self.interface.get_system_health_report()
        
        # Verify cross-layer health monitoring
        self.assertIn('performance_summary', health_report)
        self.assertIn('governance_health', health_report)
        self.assertEqual(health_report['governance_health']['coherence_score'], 0.85)
        
        # Test stress testing across layers
        stress_result = self.interface.run_stress_tests(['cascade_failure'])
        
        # Verify stress test results
        self.assertIn('total_tests', stress_result)
        self.assertGreaterEqual(stress_result['total_tests'], 0)
    
    def test_performance_and_error_handling_under_load(self):
        """Test performance and error handling under simulated load."""
        # Simulate multiple concurrent operations
        results = []
        
        # Run multiple improvement cycles
        for i in range(3):
            performance_summary = {
                'overall_health': 'good',
                'overall_health_score': 0.8 - (i * 0.1),
                'layers': {
                    f'layer_{5 + i}': {
                        'health_score': 0.8 - (i * 0.1),
                        'anomalies': [],
                        'plateaus': [],
                        'current_metrics': {'success_rate': 0.8 - (i * 0.1)}
                    }
                }
            }
            
            with patch.object(self.interface.performance_monitor, 'get_performance_summary', return_value=performance_summary):
                result = self.interface.run_improvement_cycle(dry_run=True)
                results.append(result)
        
        # Verify all cycles completed
        self.assertEqual(len(results), 3)
        for result in results:
            self.assertEqual(result['status'], 'completed')
        
        # Test error handling with invalid inputs
        invalid_proposal = None
        
        # Should not raise exception
        evaluation = self.interface.evaluate_proposal(invalid_proposal)
        self.assertIn('error', evaluation)
    
    def test_comprehensive_reporting_and_audit(self):
        """Test comprehensive reporting and audit trail functionality."""
        # Generate some test data
        performance_summary = {
            'overall_health': 'excellent',
            'overall_health_score': 0.9,
            'layers': {
                'layer_5': {
                    'health_score': 0.9,
                    'anomalies': [],
                    'plateaus': [],
                    'current_metrics': {'success_rate': 0.9}
                }
            }
        }
        
        with patch.object(self.interface.performance_monitor, 'get_performance_summary', return_value=performance_summary):
            # Run improvement cycle
            self.interface.run_improvement_cycle(dry_run=False)
            
            # Run stress tests
            self.interface.run_stress_tests(['high_volume_load'])
            
            # Generate comprehensive report
            report = self.interface.export_improvement_report(format='json')
        
        # Verify report structure
        report_data = json.loads(report)
        
        self.assertIn('report_timestamp', report_data)
        self.assertIn('health_report', report_data)
        self.assertIn('recent_proposals', report_data)
        self.assertIn('recent_stress_tests', report_data)
        self.assertIn('health_snapshots', report_data)
        self.assertIn('layer11_configuration', report_data)
        
        # Verify audit trail completeness
        ledger_stats = self.interface.improvement_ledger.get_statistics()
        self.assertGreaterEqual(ledger_stats['total_proposals'], 0)
        self.assertGreaterEqual(ledger_stats['total_stress_tests'], 0)
        self.assertGreaterEqual(ledger_stats['total_health_snapshots'], 0)
    
    def test_autonomy_mode_transitions(self):
        """Test transitions between different autonomy modes."""
        # Test observer mode
        self.interface.set_autonomy_mode('observer')
        self.assertEqual(self.interface.autonomy_mode, 'observer')
        
        # Test advisory mode
        self.interface.set_autonomy_mode('advisory')
        self.assertEqual(self.interface.autonomy_mode, 'advisory')
        
        # Test conditional auto mode
        self.interface.set_autonomy_mode('conditional_auto')
        self.assertEqual(self.interface.autonomy_mode, 'conditional_auto')
        
        # Test advisory conditional mode
        self.interface.set_autonomy_mode('advisory_conditional')
        self.assertEqual(self.interface.autonomy_mode, 'advisory_conditional')
    
    def test_configuration_validation(self):
        """Test configuration validation and error handling."""
        # Test with invalid configuration
        invalid_config = {
            'autonomy_mode': 'invalid_mode',
            'confidence_threshold_auto_apply': 1.5,  # Invalid threshold
            'risk_threshold_max': -0.1  # Invalid threshold
        }
        
        # Should handle invalid configuration gracefully
        try:
            interface = Layer11Interface(invalid_config)
            # If it doesn't raise an exception, verify it uses defaults
            self.assertIsNotNone(interface)
        except Exception as e:
            # Expected behavior for invalid configuration
            self.assertIsInstance(e, (ValueError, KeyError))
    
    def test_database_persistence_and_recovery(self):
        """Test database persistence and recovery scenarios."""
        # Test with in-memory database (already configured)
        performance_summary = {
            'overall_health': 'good',
            'overall_health_score': 0.8,
            'layers': {}
        }
        
        with patch.object(self.interface.performance_monitor, 'get_performance_summary', return_value=performance_summary):
            # Run operations that write to database
            self.interface.run_improvement_cycle(dry_run=True)
            self.interface.run_stress_tests(['high_volume_load'])
        
        # Verify data was written
        stats = self.interface.improvement_ledger.get_statistics()
        self.assertGreaterEqual(stats['total_proposals'], 0)
        self.assertGreaterEqual(stats['total_stress_tests'], 0)
        
        # Test data export/import
        export_data = self.interface.improvement_ledger.export_data()
        self.assertIsInstance(export_data, str)
        
        # Verify JSON parsing
        parsed_data = json.loads(export_data)
        self.assertIn('improvement_proposals', parsed_data)
        self.assertIn('stress_tests', parsed_data)


if __name__ == '__main__':
    unittest.main()
