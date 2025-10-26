"""
Unit tests for Layer 11 Layer11Interface
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import json
import tempfile
import os
from self_improvement.layer11_interface import Layer11Interface


class TestLayer11Interface(unittest.TestCase):
    """Test cases for Layer11Interface."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'autonomy_mode': 'advisory_conditional',
            'confidence_threshold_auto_apply': 0.85,
            'risk_threshold_max': 0.4,
            'monitored_layers': [5, 6, 7, 8, 9, 10],
            'monitoring_config': {
                'performance_window': 10,
                'anomaly_detection_threshold': 2.0,
                'plateau_detection_window': 5,
                'metrics_collection_interval': 60
            },
            'stress_test_config': {
                'high_volume_multiplier': 10,
                'conflict_injection_count': 3,
                'violation_test_severity': ['warning', 'critical'],
                'cascade_failure_layers': [6, 7],
                'enable_rollback_snapshots': True
            },
            'sandbox_config': {
                'use_layer9_simulator': True,
                'dedicated_sandbox_enabled': True,
                'sandbox_timeout_seconds': 300,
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
    
    def test_initialization(self):
        """Test Layer11Interface initialization."""
        self.assertEqual(self.interface.autonomy_mode, 'advisory_conditional')
        self.assertEqual(self.interface.confidence_threshold, 0.85)
        self.assertEqual(self.interface.risk_threshold, 0.4)
        self.assertIsNotNone(self.interface.improvement_ledger)
        self.assertIsNotNone(self.interface.performance_monitor)
        self.assertIsNotNone(self.interface.improvement_generator)
        self.assertIsNotNone(self.interface.stress_test_suite)
        self.assertIsNotNone(self.interface.sandbox_manager)
        self.assertIsNotNone(self.interface.risk_assessor)
    
    def test_load_config_from_file(self):
        """Test loading configuration from file."""
        # Create temporary config file
        temp_config = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        json.dump(self.config, temp_config)
        temp_config.close()
        
        try:
            interface = Layer11Interface(temp_config.name)
            self.assertEqual(interface.config, self.config)
        finally:
            os.unlink(temp_config.name)
    
    def test_run_improvement_cycle_dry_run(self):
        """Test running improvement cycle in dry run mode."""
        with patch.object(self.interface.performance_monitor, 'get_performance_summary', return_value={'layers': {}}):
            with patch.object(self.interface.improvement_generator, 'generate_proposals', return_value=[]):
                result = self.interface.run_improvement_cycle(dry_run=True)
        
        self.assertEqual(result['status'], 'completed')
        self.assertTrue(result['dry_run'])
        self.assertEqual(result['proposals_generated'], 0)
        self.assertEqual(result['proposals_applied'], 0)
    
    def test_run_improvement_cycle_with_proposals(self):
        """Test running improvement cycle with proposals."""
        from self_improvement.improvement_generator import ImprovementProposal, ProposalType
        
        # Mock performance summary
        performance_summary = {
            'layers': {
                'layer_5': {
                    'anomalies': [],
                    'plateaus': [],
                    'current_metrics': {'success_rate': 0.6}
                }
            }
        }
        
        # Mock proposals
        proposals = [
            ImprovementProposal(
                proposal_type=ProposalType.PARAMETER_TUNING,
                target_layer=5,
                proposal_data={'parameter': 'timeout'},
                rationale='Test proposal',
                expected_outcome='Test outcome',
                performance_gain=0.5,
                risk_score=0.2,
                coherence_impact=0.1,
                complexity=0.3,
                confidence=0.9,
                dependencies=[],
                implementation_steps=[]
            )
        ]
        
        with patch.object(self.interface.performance_monitor, 'get_performance_summary', return_value=performance_summary):
            with patch.object(self.interface.improvement_generator, 'generate_proposals', return_value=proposals):
                with patch.object(self.interface.risk_assessor, 'assess_proposal_risk', return_value=Mock(overall_risk_score=0.2, confidence=0.9)):
                    with patch.object(self.interface.risk_assessor, 'apply_pareto_optimization', return_value=[(proposals[0].__dict__, Mock())]):
                        with patch.object(self.interface, '_should_apply_proposal', return_value=False):
                            result = self.interface.run_improvement_cycle(dry_run=False)
        
        self.assertEqual(result['status'], 'completed')
        self.assertEqual(result['proposals_generated'], 1)
        self.assertEqual(result['proposals_applied'], 0)
    
    def test_run_stress_tests_all_types(self):
        """Test running all stress test types."""
        with patch.object(self.interface.stress_test_suite, 'run_stress_tests', return_value=[]):
            result = self.interface.run_stress_tests()
        
        self.assertIn('timestamp', result)
        self.assertEqual(result['total_tests'], 0)
        self.assertEqual(result['passed_tests'], 0)
        self.assertEqual(result['failed_tests'], 0)
    
    def test_run_stress_tests_specific_types(self):
        """Test running specific stress test types."""
        test_types = ['high_volume_load', 'conflict_injection']
        
        with patch.object(self.interface.stress_test_suite, 'run_stress_tests', return_value=[]):
            result = self.interface.run_stress_tests(test_types)
        
        self.assertIn('timestamp', result)
        self.assertEqual(result['total_tests'], 0)
    
    def test_evaluate_proposal(self):
        """Test proposal evaluation."""
        proposal = {
            'proposal_type': 'parameter_tuning',
            'target_layer': 6,
            'proposal_data': {'parameter': 'timeout'},
            'rationale': 'Test proposal',
            'expected_outcome': 'Test outcome',
            'performance_gain': 0.5,
            'risk_score': 0.2,
            'coherence_impact': 0.1,
            'complexity': 0.3,
            'confidence': 0.9,
            'dependencies': [],
            'implementation_steps': []
        }
        
        mock_assessment = Mock()
        mock_assessment.overall_risk_score = 0.2
        mock_assessment.confidence = 0.9
        mock_assessment.risk_level.value = 'low'
        mock_assessment.recommendations = ['Test recommendation']
        
        with patch.object(self.interface.risk_assessor, 'assess_proposal_risk', return_value=mock_assessment):
            with patch.object(self.interface, '_should_apply_proposal', return_value=True):
                result = self.interface.evaluate_proposal(proposal)
        
        self.assertIn('proposal', result)
        self.assertIn('risk_assessment', result)
        self.assertIn('should_apply', result)
        self.assertTrue(result['should_apply'])
    
    def test_get_system_health_report(self):
        """Test getting system health report."""
        mock_performance_summary = {
            'overall_health': 'good',
            'overall_health_score': 0.8,
            'layers': {
                'layer_5': {'health_score': 0.8},
                'layer_6': {'health_score': 0.7}
            }
        }
        
        mock_ledger_stats = {
            'total_proposals': 5,
            'applied_proposals': 3,
            'avg_coherence_score': 0.85
        }
        
        mock_stress_stats = {
            'total_tests': 10,
            'passed_tests': 8,
            'success_rate': 0.8
        }
        
        mock_sandbox_status = {
            'total_sandboxes': 1,
            'max_parallel': 2
        }
        
        with patch.object(self.interface.performance_monitor, 'get_performance_summary', return_value=mock_performance_summary):
            with patch.object(self.interface.improvement_ledger, 'get_statistics', return_value=mock_ledger_stats):
                with patch.object(self.interface.stress_test_suite, 'get_test_statistics', return_value=mock_stress_stats):
                    with patch.object(self.interface.sandbox_manager, 'get_sandbox_status', return_value=mock_sandbox_status):
                        result = self.interface.get_system_health_report()
        
        self.assertEqual(result['overall_health'], 'good')
        self.assertEqual(result['overall_health_score'], 0.8)
        self.assertEqual(result['layer11_status'], 'operational')
        self.assertIn('performance_summary', result)
        self.assertIn('improvement_statistics', result)
        self.assertIn('stress_test_statistics', result)
        self.assertIn('sandbox_status', result)
    
    def test_export_improvement_report(self):
        """Test exporting improvement report."""
        mock_health_report = {'overall_health': 'good'}
        mock_proposals = [{'id': 1, 'proposal_type': 'test'}]
        mock_stress_tests = [{'id': 1, 'test_type': 'test'}]
        mock_health_snapshots = [{'id': 1, 'coherence_score': 0.8}]
        
        with patch.object(self.interface, 'get_system_health_report', return_value=mock_health_report):
            with patch.object(self.interface.improvement_ledger, 'get_proposals', return_value=mock_proposals):
                with patch.object(self.interface.improvement_ledger, 'get_stress_tests', return_value=mock_stress_tests):
                    with patch.object(self.interface.improvement_ledger, 'get_health_snapshots', return_value=mock_health_snapshots):
                        report = self.interface.export_improvement_report(format='json')
        
        self.assertIsInstance(report, str)
        
        # Test JSON parsing
        parsed_report = json.loads(report)
        self.assertIn('report_timestamp', parsed_report)
        self.assertIn('health_report', parsed_report)
        self.assertIn('recent_proposals', parsed_report)
        self.assertIn('recent_stress_tests', parsed_report)
        self.assertIn('health_snapshots', parsed_report)
    
    def test_rollback_improvement(self):
        """Test rolling back improvement."""
        improvement_id = 1
        
        with patch.object(self.interface.improvement_ledger, 'get_applied_improvements', return_value=[{'id': improvement_id, 'rollback_snapshot': 'snapshot_123'}]):
            with patch.object(self.interface, '_execute_rollback', return_value={'status': 'success'}):
                result = self.interface.rollback_improvement(improvement_id)
        
        self.assertEqual(result['status'], 'success')
    
    def test_rollback_improvement_not_found(self):
        """Test rolling back nonexistent improvement."""
        improvement_id = 999
        
        with patch.object(self.interface.improvement_ledger, 'get_applied_improvements', return_value=[]):
            result = self.interface.rollback_improvement(improvement_id)
        
        self.assertEqual(result['status'], 'failed')
        self.assertIn('not found', result['error'])
    
    def test_rollback_improvement_no_snapshot(self):
        """Test rolling back improvement without snapshot."""
        improvement_id = 1
        
        with patch.object(self.interface.improvement_ledger, 'get_applied_improvements', return_value=[{'id': improvement_id, 'rollback_snapshot': None}]):
            result = self.interface.rollback_improvement(improvement_id)
        
        self.assertEqual(result['status'], 'failed')
        self.assertIn('No rollback snapshot', result['error'])
    
    def test_set_autonomy_mode(self):
        """Test setting autonomy mode."""
        self.interface.set_autonomy_mode('observer')
        self.assertEqual(self.interface.autonomy_mode, 'observer')
        
        self.interface.set_autonomy_mode('advisory')
        self.assertEqual(self.interface.autonomy_mode, 'advisory')
        
        self.interface.set_autonomy_mode('conditional_auto')
        self.assertEqual(self.interface.autonomy_mode, 'conditional_auto')
    
    def test_set_autonomy_mode_invalid(self):
        """Test setting invalid autonomy mode."""
        with self.assertRaises(ValueError):
            self.interface.set_autonomy_mode('invalid_mode')
    
    def test_should_apply_proposal_observer_mode(self):
        """Test proposal application decision in observer mode."""
        self.interface.set_autonomy_mode('observer')
        
        should_apply = self.interface._should_apply_proposal(None, None, dry_run=False)
        self.assertFalse(should_apply)
    
    def test_should_apply_proposal_advisory_mode(self):
        """Test proposal application decision in advisory mode."""
        self.interface.set_autonomy_mode('advisory')
        
        should_apply = self.interface._should_apply_proposal(None, None, dry_run=False)
        self.assertFalse(should_apply)
    
    def test_should_apply_proposal_conditional_mode(self):
        """Test proposal application decision in conditional mode."""
        self.interface.set_autonomy_mode('advisory_conditional')
        
        mock_assessment = Mock()
        mock_assessment.overall_risk_score = 0.2
        mock_assessment.confidence = 0.9
        
        with patch.object(self.interface.risk_assessor, 'should_auto_apply', return_value=True):
            should_apply = self.interface._should_apply_proposal(None, mock_assessment, dry_run=False)
            self.assertTrue(should_apply)
    
    def test_should_apply_proposal_dry_run(self):
        """Test proposal application decision in dry run mode."""
        should_apply = self.interface._should_apply_proposal(None, None, dry_run=True)
        self.assertFalse(should_apply)
    
    def test_execute_proposal_sandbox_failure(self):
        """Test proposal execution with sandbox failure."""
        from self_improvement.improvement_generator import ImprovementProposal, ProposalType
        
        proposal = ImprovementProposal(
            proposal_type=ProposalType.PARAMETER_TUNING,
            target_layer=5,
            proposal_data={},
            rationale='Test',
            expected_outcome='Test',
            performance_gain=0.5,
            risk_score=0.2,
            coherence_impact=0.1,
            complexity=0.3,
            confidence=0.9,
            dependencies=[],
            implementation_steps=[]
        )
        
        mock_assessment = Mock()
        mock_assessment.overall_risk_score = 0.2
        mock_assessment.confidence = 0.9
        
        with patch.object(self.interface.sandbox_manager, 'create_sandbox', side_effect=Exception('Sandbox error')):
            result = self.interface._execute_proposal(proposal, mock_assessment, dry_run=False)
        
        self.assertEqual(result['outcome'], 'execution_failed')
        self.assertIn('Sandbox error', result['error'])
    
    def test_get_governance_context(self):
        """Test getting governance context."""
        mock_governance_health = {
            'coherence_score': 0.85,
            'violation_count': 2,
            'status': 'healthy'
        }
        
        with patch.object(self.interface.layer10_interface, 'get_governance_health', return_value=mock_governance_health):
            context = self.interface._get_governance_context()
        
        self.assertEqual(context['coherence_score'], 0.85)
        self.assertEqual(context['violation_count'], 2)
        self.assertEqual(context['governance_status'], 'healthy')
    
    def test_get_governance_context_no_layer10(self):
        """Test getting governance context without Layer 10."""
        self.interface.layer10_interface = None
        
        context = self.interface._get_governance_context()
        self.assertEqual(context, {})
    
    def test_get_applied_improvements(self):
        """Test getting applied improvements."""
        with patch.object(self.interface.improvement_ledger, 'get_applied_improvements', return_value=[]):
            improvements = self.interface.get_applied_improvements()
        
        self.assertIsInstance(improvements, list)


if __name__ == '__main__':
    unittest.main()
