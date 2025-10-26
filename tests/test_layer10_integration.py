"""
Integration tests for Layer 10: Meta-Cognitive Governance Layer

This module provides comprehensive integration tests that verify the
interaction between Layer 10 components and end-to-end functionality.
"""

import unittest
import tempfile
import os
import json
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from governance.layer10_interface import Layer10Interface


class TestLayer10Integration(unittest.TestCase):
    """Test Layer 10 integration and end-to-end functionality."""
    
    def setUp(self):
        """Set up test environment."""
        # Create temporary files
        self.temp_config = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_constitution = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        
        # Create test configuration
        config_data = {
            'governance_mode': 'observer_advisory',
            'constitution_path': self.temp_constitution.name,
            'ledger_path': self.temp_db.name,
            'monitoring_config': {
                'audit_interval_seconds': 60,
                'coherence_check_interval_seconds': 120,
                'monitored_layers': [5, 6, 7, 8, 9],
                'enable_real_time_auditing': True
            },
            'arbitration_config': {
                'mcda_weights': {
                    'confidence': 0.25,
                    'risk': 0.25,
                    'coherence_impact': 0.25,
                    'strategic_alignment': 0.25
                },
                'pareto_optimization': True,
                'require_explanation': True,
                'conflict_detection_threshold': 0.3
            },
            'coherence_config': {
                'contradiction_penalty': 0.15,
                'inconsistency_penalty': 0.10,
                'drift_penalty': 0.05,
                'min_acceptable_score': 0.70,
                'belief_extraction_methods': [
                    'pattern_analysis',
                    'decision_tracing',
                    'policy_inference',
                    'behavioral_analysis'
                ]
            },
            'enforcement_config': {
                'conditional_enforcement': True,
                'risk_threshold': 0.6,
                'auto_block_critical_violations': True,
                'human_notification_triggers': [
                    'critical_violation',
                    'coherence_score_below_threshold',
                    'multiple_conflicts_detected'
                ]
            }
        }
        
        # Create test constitution
        constitution_data = {
            "meta": {
                "version": "1.0.0",
                "created": "2025-10-26",
                "purpose": "Test constitution for Layer 10"
            },
            "core_principles": {
                "safety_first": {
                    "description": "System safety takes precedence",
                    "enforcement": "mandatory",
                    "violation_response": "block_execution",
                    "risk_threshold": 0.8
                },
                "transparency": {
                    "description": "All decisions must be explainable",
                    "enforcement": "mandatory",
                    "violation_response": "log_and_flag",
                    "risk_threshold": 0.6
                }
            },
            "layer_permissions": {
                "layer_5_7": {
                    "description": "Cognitive layers",
                    "allowed_actions": ["parameter_adjustment", "recommendation_creation"],
                    "prohibited_actions": ["architectural_change", "policy_modification"],
                    "max_autonomous_changes_per_hour": 5,
                    "require_approval_for": ["confidence_below_0.7"]
                },
                "layer_8_9": {
                    "description": "Strategic layers",
                    "allowed_actions": ["strategy_synthesis", "architectural_analysis"],
                    "prohibited_actions": ["constitutional_violations"],
                    "max_autonomous_changes_per_hour": 3,
                    "require_approval_for": ["all_strategic_changes"]
                }
            },
            "enforcement_rules": {
                "risk_threshold": 0.6,
                "violation_responses": {
                    "critical": {"action": "block_execution", "notification": "immediate"},
                    "warning": {"action": "log_and_flag", "notification": "within_1_hour"},
                    "info": {"action": "log_only", "notification": "daily_summary"}
                },
                "human_override_triggers": ["critical_violation", "constitutional_conflict"]
            }
        }
        
        json.dump(config_data, self.temp_config)
        json.dump(constitution_data, self.temp_constitution)
        
        self.temp_config.close()
        self.temp_constitution.close()
        self.temp_db.close()
        
        # Initialize Layer 10 Interface
        self.interface = Layer10Interface(self.temp_config.name)
    
    def tearDown(self):
        """Clean up test environment."""
        os.unlink(self.temp_config.name)
        os.unlink(self.temp_constitution.name)
        os.unlink(self.temp_db.name)
    
    def test_end_to_end_governance_cycle(self):
        """Test complete end-to-end governance cycle."""
        # Run governance cycle
        result = self.interface.run_governance_cycle(dry_run=True)
        
        # Verify cycle completed successfully
        self.assertTrue(result['success'])
        self.assertIn('cycle_timestamp', result)
        self.assertIn('steps_completed', result)
        self.assertIn('audits_performed', result)
        self.assertIn('coherence_score', result)
        self.assertIn('governance_health', result)
        
        # Verify all expected steps were completed
        expected_steps = [
            'layer_outputs_collected',
            'layers_audited',
            'coherence_checked',
            'activities_recorded',
            'report_generated'
        ]
        
        for step in expected_steps:
            self.assertIn(step, result['steps_completed'])
    
    def test_constitutional_framework_integration(self):
        """Test constitutional framework integration."""
        # Test constitution loading
        constitution_summary = self.interface.constitutional_framework.get_constitution_summary()
        self.assertEqual(constitution_summary['version'], '1.0.0')
        self.assertEqual(constitution_summary['core_principles_count'], 2)
        
        # Test constitution consistency
        consistency_result = self.interface.constitutional_framework.validate_constitution_consistency()
        self.assertTrue(consistency_result['consistent'])
        
        # Test action validation
        compliant_action = {
            'type': 'parameter_adjustment',
            'confidence': 0.8,
            'explanation': 'Test adjustment',
            'autonomous': True
        }
        
        validation_result = self.interface.validate_action(compliant_action, layer_id=7)
        self.assertTrue(validation_result['compliant'])
        self.assertGreater(validation_result['compliance_score'], 0.5)
    
    def test_cross_layer_auditor_integration(self):
        """Test cross-layer auditor integration."""
        # Create test layer outputs
        layer_outputs = {
            5: {
                'metrics': {'performance': 0.8, 'stability': 0.9},
                'anomalies': [],
                'recommendations': [{'action': 'optimize_performance', 'confidence': 0.7}]
            },
            6: {
                'decisions': [{'id': 'dec1', 'rationale': 'Resource optimization', 'confidence': 0.8}],
                'resource_allocation': {'cpu': 0.7, 'memory': 0.6}
            },
            7: {
                'insights': [{'conclusion': 'Performance is improving', 'confidence': 0.8}],
                'recommendations': [{'action': 'continue_current_strategy', 'confidence': 0.7}]
            },
            8: {
                'strategies': [{'type': 'optimization', 'confidence': 0.8}],
                'policies': [{'type': 'performance', 'description': 'Maintain current approach'}]
            },
            9: {
                'proposals': [{'type': 'parameter_adjustment', 'confidence': 0.7, 'risk_score': 0.3}],
                'architecture_changes': []
            }
        }
        
        # Test individual layer auditing
        audit_results = self.interface.audit_all_layers(layer_outputs)
        self.assertEqual(len(audit_results), 5)  # One for each layer
        
        for result in audit_results:
            self.assertIn('layer_id', result)
            self.assertIn('compliance_score', result)
            self.assertIn('violations', result)
            self.assertIn('warnings', result)
        
        # Test cross-layer inconsistency detection
        inconsistencies = self.interface.cross_layer_auditor.detect_cross_layer_inconsistencies(layer_outputs)
        self.assertIsInstance(inconsistencies, list)
        
        # Test emergent bias detection
        bias_result = self.interface.cross_layer_auditor.check_emergent_bias(layer_outputs)
        self.assertIn('bias_detected', bias_result)
        self.assertIn('bias_indicators', bias_result)
    
    def test_decision_arbitrator_integration(self):
        """Test decision arbitrator integration."""
        # Create conflicting proposals
        conflicting_proposals = [
            {
                'id': 'layer7_proposal',
                'layer_id': 7,
                'type': 'strategy_change',
                'confidence': 0.8,
                'risk_score': 0.3,
                'coherence_impact': 0.7,
                'strategic_alignment': 0.8,
                'objectives': {'performance': 0.9, 'stability': 0.7},
                'actions': [{'type': 'increase', 'target': 'learning_rate'}],
                'parameter_changes': {'learning_rate': 0.1}
            },
            {
                'id': 'layer8_proposal',
                'layer_id': 8,
                'type': 'policy_update',
                'confidence': 0.7,
                'risk_score': 0.4,
                'coherence_impact': 0.6,
                'strategic_alignment': 0.9,
                'objectives': {'performance': 0.6, 'stability': 0.9},
                'actions': [{'type': 'decrease', 'target': 'learning_rate'}],
                'parameter_changes': {'learning_rate': -0.05}
            }
        ]
        
        # Test conflict detection
        conflicts = self.interface.decision_arbitrator.detect_conflicts(conflicting_proposals)
        self.assertIsInstance(conflicts, list)
        
        # Test arbitration
        arbitration_result = self.interface.arbitrate_conflicts(conflicting_proposals)
        self.assertTrue(arbitration_result['success'])
        self.assertIn('selected_proposal', arbitration_result)
        self.assertIn('arbitration_method', arbitration_result)
        self.assertIn('explanation', arbitration_result)
        self.assertIn('confidence', arbitration_result)
        
        # Verify arbitration was recorded in ledger
        arbitration_history = self.interface.governance_ledger.get_arbitration_history(limit=1)
        self.assertGreater(len(arbitration_history), 0)
    
    def test_coherence_monitor_integration(self):
        """Test coherence monitor integration."""
        # Create layer outputs with beliefs
        layer_outputs = {
            5: {
                'metrics': {'performance': 0.8, 'stability': 0.9},
                'beliefs': 'Performance is improving steadily',
                'recommendations': [{'action': 'continue_current_approach', 'confidence': 0.8}]
            },
            6: {
                'decisions': [{'rationale': 'Resource allocation optimized', 'confidence': 0.7}],
                'beliefs': 'Current resource allocation is optimal'
            },
            7: {
                'insights': [{'conclusion': 'Performance trends are positive', 'confidence': 0.8}],
                'beliefs': 'System performance is improving',
                'recommendations': [{'action': 'increase_optimization', 'confidence': 0.7}]
            },
            8: {
                'strategies': [{'type': 'performance_optimization', 'confidence': 0.8}],
                'beliefs': 'Performance optimization is working well',
                'policies': [{'description': 'Maintain current optimization strategy'}]
            },
            9: {
                'proposals': [{'type': 'architectural_optimization', 'confidence': 0.6}],
                'beliefs': 'Architecture needs optimization for better performance'
            }
        }
        
        # Test belief extraction
        beliefs = self.interface.coherence_monitor.extract_beliefs(layer_outputs)
        self.assertIn('beliefs_by_layer', beliefs)
        self.assertIn('extraction_timestamp', beliefs)
        self.assertIn('total_beliefs', beliefs)
        
        # Test contradiction detection
        contradictions = self.interface.coherence_monitor.detect_contradictions(beliefs)
        self.assertIsInstance(contradictions, list)
        
        # Test coherence score calculation
        coherence_score = self.interface.coherence_monitor.calculate_coherence_score(beliefs, contradictions)
        self.assertGreaterEqual(coherence_score, 0.0)
        self.assertLessEqual(coherence_score, 1.0)
        
        # Test system coherence check
        coherence_result = self.interface.check_system_coherence(layer_outputs)
        self.assertIn('coherence_score', coherence_result)
        self.assertIn('beliefs', coherence_result)
        self.assertIn('contradictions', coherence_result)
        self.assertIn('self_defeating_logic', coherence_result)
        
        # Verify coherence snapshot was recorded
        coherence_history = self.interface.governance_ledger.get_coherence_history(window=1)
        self.assertGreater(len(coherence_history), 0)
    
    def test_governance_ledger_integration(self):
        """Test governance ledger integration."""
        # Test audit recording
        audit_id = self.interface.governance_ledger.record_audit(
            'test_audit',
            7,
            {'test': 'data'},
            violations=[{'type': 'test_violation', 'severity': 'warning'}],
            risk_score=0.3,
            enforcement_action='logged'
        )
        self.assertIsInstance(audit_id, int)
        self.assertGreater(audit_id, 0)
        
        # Test violation recording
        violation = {
            'violation_type': 'test_violation',
            'severity': 'warning',
            'layer_id': 7,
            'action_blocked': False,
            'risk_score': 0.5,
            'details': {'description': 'Test violation'}
        }
        violation_id = self.interface.governance_ledger.record_violation(violation)
        self.assertIsInstance(violation_id, int)
        self.assertGreater(violation_id, 0)
        
        # Test arbitration recording
        decision = {
            'conflict_type': 'test_conflict',
            'involved_layers': [7, 8],
            'proposals': [{'id': 'prop1'}, {'id': 'prop2'}],
            'selected_proposal_id': 'prop1',
            'criteria_scores': {'confidence': 0.8},
            'explanation': 'Test arbitration',
            'confidence': 0.8
        }
        arbitration_id = self.interface.governance_ledger.record_arbitration(decision)
        self.assertIsInstance(arbitration_id, int)
        self.assertGreater(arbitration_id, 0)
        
        # Test coherence snapshot recording
        snapshot_id = self.interface.governance_ledger.record_coherence_snapshot(
            0.8,
            {'beliefs': 'test_beliefs'},
            contradictions=[{'type': 'test_contradiction'}],
            recommendations=[{'type': 'test_recommendation'}]
        )
        self.assertIsInstance(snapshot_id, int)
        self.assertGreater(snapshot_id, 0)
        
        # Test querying
        audits = self.interface.governance_ledger.query_audits({'audit_type': 'test_audit'})
        self.assertIsInstance(audits, list)
        self.assertGreater(len(audits), 0)
        
        # Test statistics
        stats = self.interface.governance_ledger.get_statistics()
        self.assertIn('total_audits', stats)
        self.assertIn('total_arbitrations', stats)
        self.assertIn('total_coherence_snapshots', stats)
        self.assertIn('total_violations', stats)
        
        # Test violation summary
        violation_summary = self.interface.governance_ledger.get_violation_summary(days=1)
        self.assertIn('total_violations', violation_summary)
        self.assertIn('critical_violations', violation_summary)
        self.assertIn('warning_violations', violation_summary)
    
    def test_human_override_integration(self):
        """Test human override integration."""
        # Test violation override
        violation_override = {
            'type': 'violation_override',
            'violation_id': 1,
            'action': 'override',
            'reason': 'Human assessment indicates false positive',
            'author': 'system_administrator',
            'timestamp': datetime.now().isoformat(),
            'justification': 'The violation was flagged incorrectly'
        }
        
        result = self.interface.import_human_override(violation_override)
        self.assertIn('success', result)
        
        # Test arbitration override
        arbitration_override = {
            'type': 'arbitration_override',
            'arbitration_id': 1,
            'involved_layers': [7, 8],
            'proposals': [
                {'id': 'prop1', 'layer_id': 7, 'confidence': 0.8},
                {'id': 'prop2', 'layer_id': 8, 'confidence': 0.7}
            ],
            'selected_proposal': {'id': 'prop1', 'layer_id': 7},
            'reason': 'Human expert prefers Layer 7 proposal',
            'author': 'domain_expert',
            'timestamp': datetime.now().isoformat()
        }
        
        result = self.interface.import_human_override(arbitration_override)
        self.assertIn('success', result)
        
        # Test coherence override
        coherence_override = {
            'type': 'coherence_override',
            'coherence_score': 0.9,
            'beliefs_snapshot': {'beliefs': 'test_beliefs'},
            'reason': 'Human assessment of system coherence',
            'author': 'coherence_expert',
            'timestamp': datetime.now().isoformat()
        }
        
        result = self.interface.import_human_override(coherence_override)
        self.assertIn('success', result)
    
    def test_governance_reporting_integration(self):
        """Test governance reporting integration."""
        # Generate governance report
        report = self.interface.export_governance_report(format='json')
        self.assertIsInstance(report, str)
        
        # Parse and verify report structure
        parsed_report = json.loads(report)
        self.assertIn('report_timestamp', parsed_report)
        self.assertIn('report_type', parsed_report)
        self.assertIn('ledger_statistics', parsed_report)
        self.assertIn('recent_audits', parsed_report)
        self.assertIn('violation_summary', parsed_report)
        self.assertIn('arbitration_history', parsed_report)
        self.assertIn('coherence_history', parsed_report)
        self.assertIn('governance_health', parsed_report)
        
        # Test text format
        text_report = self.interface.export_governance_report(format='text')
        self.assertIsInstance(text_report, str)
        self.assertIn('Layer 10 Governance Report', text_report)
    
    def test_governance_status_integration(self):
        """Test governance status integration."""
        status = self.interface.get_governance_status()
        
        self.assertIn('status', status)
        self.assertIn('governance_mode', status)
        self.assertIn('statistics', status)
        self.assertIn('ledger_statistics', status)
        self.assertIn('recent_violations', status)
        self.assertIn('last_update', status)
        
        # Verify statistics structure
        stats = status['statistics']
        self.assertIn('governance_cycles_run', stats)
        self.assertIn('audits_performed', stats)
        self.assertIn('arbitrations_resolved', stats)
        self.assertIn('violations_detected', stats)
        self.assertIn('coherence_checks', stats)
        self.assertIn('human_overrides', stats)
    
    def test_audit_history_integration(self):
        """Test audit history integration."""
        # Get all audit history
        history = self.interface.get_audit_history()
        self.assertIsInstance(history, list)
        
        # Test filtered audit history
        filtered_history = self.interface.get_audit_history({
            'audit_type': 'test_audit',
            'layer_id': 7
        })
        self.assertIsInstance(filtered_history, list)
        
        # Test date filtering
        today = datetime.now().strftime('%Y-%m-%d')
        date_filtered_history = self.interface.get_audit_history({
            'start_date': today,
            'end_date': today
        })
        self.assertIsInstance(date_filtered_history, list)
    
    def test_coherence_history_integration(self):
        """Test coherence history integration."""
        # Get coherence history
        history = self.interface.get_coherence_history(window=10)
        self.assertIsInstance(history, list)
        
        # Verify history structure
        if history:
            snapshot = history[0]
            self.assertIn('timestamp', snapshot)
            self.assertIn('coherence_score', snapshot)
            self.assertIn('beliefs_snapshot', snapshot)
    
    def test_error_handling_integration(self):
        """Test error handling integration."""
        # Test with invalid layer outputs
        invalid_outputs = {
            5: None,  # Invalid output
            6: {'metrics': 'invalid'},  # Invalid structure
            7: {}  # Empty output
        }
        
        # Should handle gracefully
        audit_results = self.interface.audit_all_layers(invalid_outputs)
        self.assertIsInstance(audit_results, list)
        
        # Test with empty proposals
        empty_proposals = []
        arbitration_result = self.interface.arbitrate_conflicts(empty_proposals)
        self.assertFalse(arbitration_result['success'])
        self.assertIn('error', arbitration_result)
        
        # Test with invalid override data
        invalid_override = {
            'type': 'invalid_type',
            'reason': 'Test'
        }
        
        result = self.interface.import_human_override(invalid_override)
        self.assertIn('success', result)
        # Should handle gracefully even with invalid data
    
    def test_performance_integration(self):
        """Test performance integration."""
        import time
        
        # Test governance cycle performance
        start_time = time.time()
        result = self.interface.run_governance_cycle(dry_run=True)
        end_time = time.time()
        
        cycle_duration = end_time - start_time
        self.assertLess(cycle_duration, 10.0)  # Should complete within 10 seconds
        
        # Test audit performance
        start_time = time.time()
        audit_results = self.interface.audit_all_layers()
        end_time = time.time()
        
        audit_duration = end_time - start_time
        self.assertLess(audit_duration, 5.0)  # Should complete within 5 seconds
        
        # Test coherence check performance
        start_time = time.time()
        coherence_result = self.interface.check_system_coherence()
        end_time = time.time()
        
        coherence_duration = end_time - start_time
        self.assertLess(coherence_duration, 3.0)  # Should complete within 3 seconds


if __name__ == '__main__':
    unittest.main()
