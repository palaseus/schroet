"""
Unit tests for Layer 10: Meta-Cognitive Governance Layer

This module provides comprehensive unit tests for all Layer 10 components
including constitutional framework, cross-layer auditor, decision arbitrator,
coherence monitor, governance ledger, and layer 10 interface.
"""

import unittest
import tempfile
import os
import json
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

# Import Layer 10 components
from governance.constitutional_framework import ConstitutionalFramework, ConstitutionalValidator, ViolationDetector
from governance.cross_layer_auditor import CrossLayerAuditor, LayerOutputAnalyzer, ViolationTracker, AuditReportGenerator
from governance.decision_arbitrator import DecisionArbitrator, ConflictDetector, MCDAEngine, ParetoOptimizer
from governance.coherence_monitor import CoherenceMonitor, BeliefExtractor, ContradictionDetector, CoherenceScoreCalculator
from governance.governance_ledger import GovernanceLedger
from governance.layer10_interface import Layer10Interface, GovernanceReporter, HumanOverrideHandler


class TestConstitutionalFramework(unittest.TestCase):
    """Test Constitutional Framework components."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_constitution = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.constitution_data = {
            "meta": {"version": "1.0.0", "created": "2025-10-26"},
            "core_principles": {
                "safety_first": {"enforcement": "mandatory", "risk_threshold": 0.8},
                "transparency": {"enforcement": "mandatory", "risk_threshold": 0.6}
            },
            "layer_permissions": {
                "layer_5_7": {
                    "allowed_actions": ["parameter_adjustment"],
                    "prohibited_actions": ["architectural_change"],
                    "max_autonomous_changes_per_hour": 5
                }
            },
            "enforcement_rules": {
                "risk_threshold": 0.6,
                "human_override_triggers": ["critical_violation"]
            }
        }
        json.dump(self.constitution_data, self.temp_constitution)
        self.temp_constitution.close()
        
        self.framework = ConstitutionalFramework(self.temp_constitution.name)
    
    def tearDown(self):
        """Clean up test environment."""
        os.unlink(self.temp_constitution.name)
    
    def test_load_constitution(self):
        """Test constitution loading."""
        constitution = self.framework.load_constitution(self.temp_constitution.name)
        self.assertEqual(constitution["meta"]["version"], "1.0.0")
        self.assertIn("core_principles", constitution)
    
    def test_validate_constitution_consistency(self):
        """Test constitution consistency validation."""
        result = self.framework.validate_constitution_consistency()
        self.assertTrue(result["consistent"])
        self.assertEqual(len(result["issues"]), 0)
    
    def test_check_action_compliance(self):
        """Test action compliance checking."""
        compliant_action = {
            'type': 'parameter_adjustment',
            'confidence': 0.8,
            'explanation': 'Test adjustment'
        }
        
        result = self.framework.check_action_compliance(compliant_action, layer_id=7)
        self.assertTrue(result["compliant"])
        self.assertGreater(result["compliance_score"], 0.5)
    
    def test_classify_violation(self):
        """Test violation classification."""
        violation = {
            'severity': 'critical',
            'risk_score': 0.9
        }
        
        severity = self.framework.classify_violation(violation)
        self.assertEqual(severity, 'critical')
    
    def test_get_enforcement_action(self):
        """Test enforcement action determination."""
        violation = {
            'severity': 'critical',
            'risk_score': 0.9
        }
        
        action = self.framework.get_enforcement_action(violation, 0.9)
        self.assertEqual(action, 'block_execution')


class TestCrossLayerAuditor(unittest.TestCase):
    """Test Cross-Layer Auditor components."""
    
    def setUp(self):
        """Set up test environment."""
        self.config = {
            'monitored_layers': [5, 6, 7, 8, 9],
            'contradiction_detection_threshold': 0.2
        }
        
        # Mock constitutional framework
        self.mock_framework = Mock()
        self.mock_framework.check_action_compliance.return_value = {
            'compliant': True,
            'compliance_score': 0.8,
            'violations': [],
            'warnings': []
        }
        self.auditor = CrossLayerAuditor(self.mock_framework, self.config)
    
    def test_audit_layer_output(self):
        """Test layer output auditing."""
        layer_output = {
            'metrics': {'performance': 0.8},
            'recommendations': [{'action': 'optimize', 'confidence': 0.7}]
        }
        
        result = self.auditor.audit_layer_output(7, layer_output)
        self.assertIn('layer_id', result)
        self.assertIn('compliance_score', result)
        self.assertEqual(result['layer_id'], 7)
    
    def test_detect_cross_layer_inconsistencies(self):
        """Test cross-layer inconsistency detection."""
        layer_outputs = {
            7: {'recommendations': [{'action': 'increase', 'target': 'performance'}]},
            8: {'recommendations': [{'action': 'decrease', 'target': 'performance'}]}
        }
        
        inconsistencies = self.auditor.detect_cross_layer_inconsistencies(layer_outputs)
        self.assertIsInstance(inconsistencies, list)
    
    def test_check_emergent_bias(self):
        """Test emergent bias detection."""
        layer_data = {
            5: {'confidence': 0.9, 'recommendations': [{'action': 'optimize'}]},
            6: {'confidence': 0.8, 'recommendations': [{'action': 'optimize'}]},
            7: {'confidence': 0.9, 'recommendations': [{'action': 'optimize'}]}
        }
        
        result = self.auditor.check_emergent_bias(layer_data)
        self.assertIn('bias_detected', result)
        self.assertIn('bias_indicators', result)
    
    def test_detect_objective_drift(self):
        """Test objective drift detection."""
        historical_data = [
            {'metrics': {'performance': 0.7}},
            {'metrics': {'performance': 0.8}},
            {'metrics': {'performance': 0.9}}
        ]
        current_data = {'metrics': {'performance': 0.5}}
        
        result = self.auditor.detect_objective_drift(historical_data, current_data)
        self.assertIn('drift_detected', result)
        self.assertIn('drift_magnitude', result)


class TestDecisionArbitrator(unittest.TestCase):
    """Test Decision Arbitrator components."""
    
    def setUp(self):
        """Set up test environment."""
        self.config = {
            'mcda_weights': {
                'confidence': 0.25,
                'risk': 0.25,
                'coherence_impact': 0.25,
                'strategic_alignment': 0.25
            },
            'conflict_detection_threshold': 0.3
        }
        
        self.arbitrator = DecisionArbitrator(self.config)
    
    def test_detect_conflicts(self):
        """Test conflict detection."""
        proposals = [
            {
                'id': 'prop1',
                'objectives': {'performance': 0.9, 'stability': 0.7},
                'actions': [{'type': 'increase', 'target': 'performance'}]
            },
            {
                'id': 'prop2',
                'objectives': {'performance': 0.6, 'stability': 0.9},
                'actions': [{'type': 'decrease', 'target': 'performance'}]
            }
        ]
        
        conflicts = self.arbitrator.detect_conflicts(proposals)
        self.assertIsInstance(conflicts, list)
    
    def test_evaluate_criteria(self):
        """Test criteria evaluation."""
        proposal = {
            'confidence': 0.8,
            'risk_score': 0.3,
            'coherence_impact': 0.7,
            'strategic_alignment': 0.8
        }
        
        criteria_scores = self.arbitrator.evaluate_criteria(proposal)
        self.assertIn('confidence', criteria_scores)
        self.assertIn('risk', criteria_scores)
        self.assertIn('coherence_impact', criteria_scores)
        self.assertIn('strategic_alignment', criteria_scores)
    
    def test_calculate_pareto_frontier(self):
        """Test Pareto frontier calculation."""
        proposals = [
            {'confidence': 0.8, 'risk_score': 0.3, 'coherence_impact': 0.7, 'strategic_alignment': 0.8},
            {'confidence': 0.7, 'risk_score': 0.2, 'coherence_impact': 0.8, 'strategic_alignment': 0.7},
            {'confidence': 0.6, 'risk_score': 0.4, 'coherence_impact': 0.6, 'strategic_alignment': 0.6}
        ]
        
        pareto_frontier = self.arbitrator.calculate_pareto_frontier(proposals)
        self.assertIsInstance(pareto_frontier, list)
        self.assertLessEqual(len(pareto_frontier), len(proposals))
    
    def test_arbitrate_decision(self):
        """Test decision arbitration."""
        proposals = [
            {
                'id': 'prop1',
                'confidence': 0.8,
                'risk_score': 0.3,
                'coherence_impact': 0.7,
                'strategic_alignment': 0.8
            },
            {
                'id': 'prop2',
                'confidence': 0.7,
                'risk_score': 0.2,
                'coherence_impact': 0.8,
                'strategic_alignment': 0.7
            }
        ]
        
        result = self.arbitrator.arbitrate_decision(proposals)
        self.assertTrue(result['success'])
        self.assertIn('selected_proposal', result)
        self.assertIn('explanation', result)


class TestCoherenceMonitor(unittest.TestCase):
    """Test Coherence Monitor components."""
    
    def setUp(self):
        """Set up test environment."""
        self.config = {
            'belief_extraction_methods': ['pattern_analysis', 'decision_tracing'],
            'contradiction_detection_threshold': 0.2,
            'coherence_config': {
                'contradiction_penalty': 0.15,
                'inconsistency_penalty': 0.10,
                'drift_penalty': 0.05
            }
        }
        
        self.monitor = CoherenceMonitor(self.config)
    
    def test_extract_beliefs(self):
        """Test belief extraction."""
        layer_outputs = {
            7: {
                'insights': [{'conclusion': 'Performance is improving', 'confidence': 0.8}],
                'recommendations': [{'action': 'continue_optimization', 'confidence': 0.7}]
            },
            8: {
                'strategies': [{'type': 'performance_optimization', 'confidence': 0.8}],
                'policies': [{'description': 'Maintain current approach'}]
            }
        }
        
        beliefs = self.monitor.extract_beliefs(layer_outputs)
        self.assertIn('beliefs_by_layer', beliefs)
        self.assertIn('extraction_timestamp', beliefs)
    
    def test_detect_contradictions(self):
        """Test contradiction detection."""
        beliefs = {
            'beliefs_by_layer': {
                7: {
                    'pattern_analysis': {
                        'performance_beliefs': [
                            {'belief': 'Performance is improving', 'confidence': 0.8}
                        ]
                    }
                },
                8: {
                    'pattern_analysis': {
                        'performance_beliefs': [
                            {'belief': 'Performance is degrading', 'confidence': 0.7}
                        ]
                    }
                }
            }
        }
        
        contradictions = self.monitor.detect_contradictions(beliefs)
        self.assertIsInstance(contradictions, list)
    
    def test_calculate_coherence_score(self):
        """Test coherence score calculation."""
        beliefs = {
            'beliefs_by_layer': {
                7: {'pattern_analysis': {'performance_beliefs': []}},
                8: {'pattern_analysis': {'performance_beliefs': []}}
            }
        }
        contradictions = []
        
        score = self.monitor.calculate_coherence_score(beliefs, contradictions)
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)
    
    def test_identify_self_defeating_logic(self):
        """Test self-defeating logic identification."""
        layer_data = {
            7: {
                'decisions': [
                    {'rationale': 'A causes B', 'confidence': 0.8},
                    {'rationale': 'B causes A', 'confidence': 0.7}
                ]
            }
        }
        
        self_defeating = self.monitor.identify_self_defeating_logic(layer_data)
        self.assertIsInstance(self_defeating, list)


class TestGovernanceLedger(unittest.TestCase):
    """Test Governance Ledger component."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        self.ledger = GovernanceLedger(self.temp_db.name)
    
    def tearDown(self):
        """Clean up test environment."""
        os.unlink(self.temp_db.name)
    
    def test_record_audit(self):
        """Test audit recording."""
        audit_id = self.ledger.record_audit(
            'layer_output',
            7,
            {'metrics': {'performance': 0.8}},
            violations=[{'type': 'test_violation'}],
            risk_score=0.3
        )
        
        self.assertIsInstance(audit_id, int)
        self.assertGreater(audit_id, 0)
    
    def test_record_arbitration(self):
        """Test arbitration recording."""
        decision = {
            'conflict_type': 'test_conflict',
            'involved_layers': [7, 8],
            'proposals': [{'id': 'prop1'}, {'id': 'prop2'}],
            'selected_proposal_id': 'prop1',
            'criteria_scores': {'confidence': 0.8},
            'explanation': 'Test arbitration',
            'confidence': 0.8
        }
        
        arbitration_id = self.ledger.record_arbitration(decision)
        self.assertIsInstance(arbitration_id, int)
        self.assertGreater(arbitration_id, 0)
    
    def test_record_coherence_snapshot(self):
        """Test coherence snapshot recording."""
        snapshot_id = self.ledger.record_coherence_snapshot(
            0.8,
            {'beliefs': 'test_beliefs'},
            contradictions=[{'type': 'test_contradiction'}],
            recommendations=[{'type': 'test_recommendation'}]
        )
        
        self.assertIsInstance(snapshot_id, int)
        self.assertGreater(snapshot_id, 0)
    
    def test_record_violation(self):
        """Test violation recording."""
        violation = {
            'violation_type': 'test_violation',
            'severity': 'warning',
            'layer_id': 7,
            'action_blocked': False,
            'risk_score': 0.5,
            'details': {'description': 'Test violation'}
        }
        
        violation_id = self.ledger.record_violation(violation)
        self.assertIsInstance(violation_id, int)
        self.assertGreater(violation_id, 0)
    
    def test_query_audits(self):
        """Test audit querying."""
        # Record a test audit
        self.ledger.record_audit('test_audit', 7, {'test': 'data'})
        
        # Query audits
        audits = self.ledger.query_audits({'audit_type': 'test_audit'})
        self.assertIsInstance(audits, list)
        self.assertGreater(len(audits), 0)
    
    def test_get_statistics(self):
        """Test statistics retrieval."""
        stats = self.ledger.get_statistics()
        self.assertIn('total_audits', stats)
        self.assertIn('total_arbitrations', stats)
        self.assertIn('total_coherence_snapshots', stats)
        self.assertIn('total_violations', stats)


class TestLayer10Interface(unittest.TestCase):
    """Test Layer 10 Interface component."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_config = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_constitution = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        
        # Create test configuration
        config_data = {
            'governance_mode': 'observer_advisory',
            'constitution_path': self.temp_constitution.name,
            'ledger_path': self.temp_db.name,
            'monitoring_config': {'monitored_layers': [5, 6, 7, 8, 9]},
            'arbitration_config': {'mcda_weights': {'confidence': 0.25, 'risk': 0.25, 'coherence_impact': 0.25, 'strategic_alignment': 0.25}},
            'coherence_config': {'contradiction_penalty': 0.15, 'inconsistency_penalty': 0.10, 'drift_penalty': 0.05}
        }
        
        # Create test constitution
        constitution_data = {
            "meta": {"version": "1.0.0"},
            "core_principles": {"safety_first": {"enforcement": "mandatory", "risk_threshold": 0.8}},
            "layer_permissions": {"layer_5_7": {"allowed_actions": ["parameter_adjustment"]}},
            "enforcement_rules": {"risk_threshold": 0.6}
        }
        
        json.dump(config_data, self.temp_config)
        json.dump(constitution_data, self.temp_constitution)
        
        self.temp_config.close()
        self.temp_constitution.close()
        self.temp_db.close()
        
        self.interface = Layer10Interface(self.temp_config.name)
    
    def tearDown(self):
        """Clean up test environment."""
        os.unlink(self.temp_config.name)
        os.unlink(self.temp_constitution.name)
        os.unlink(self.temp_db.name)
    
    def test_run_governance_cycle(self):
        """Test governance cycle execution."""
        result = self.interface.run_governance_cycle(dry_run=True)
        
        self.assertTrue(result['success'])
        self.assertIn('cycle_timestamp', result)
        self.assertIn('steps_completed', result)
        self.assertIn('governance_health', result)
    
    def test_audit_all_layers(self):
        """Test layer auditing."""
        result = self.interface.audit_all_layers()
        
        self.assertIsInstance(result, list)
        self.assertGreater(len(result), 0)
    
    def test_check_system_coherence(self):
        """Test system coherence checking."""
        result = self.interface.check_system_coherence()
        
        self.assertIn('coherence_score', result)
        self.assertIn('beliefs', result)
        self.assertIn('contradictions', result)
    
    def test_arbitrate_conflicts(self):
        """Test conflict arbitration."""
        proposals = [
            {'id': 'prop1', 'confidence': 0.8, 'risk_score': 0.3, 'coherence_impact': 0.7, 'strategic_alignment': 0.8},
            {'id': 'prop2', 'confidence': 0.7, 'risk_score': 0.2, 'coherence_impact': 0.8, 'strategic_alignment': 0.7}
        ]
        
        result = self.interface.arbitrate_conflicts(proposals)
        
        self.assertTrue(result['success'])
        self.assertIn('selected_proposal', result)
        self.assertIn('explanation', result)
    
    def test_validate_action(self):
        """Test action validation."""
        action = {
            'type': 'parameter_adjustment',
            'confidence': 0.8,
            'explanation': 'Test adjustment'
        }
        
        result = self.interface.validate_action(action, layer_id=7)
        
        self.assertIn('compliant', result)
        self.assertIn('compliance_score', result)
        self.assertIn('violations', result)
    
    def test_export_governance_report(self):
        """Test governance report export."""
        report = self.interface.export_governance_report(format='json')
        
        self.assertIsInstance(report, str)
        # Should be valid JSON
        parsed_report = json.loads(report)
        self.assertIn('report_timestamp', parsed_report)
    
    def test_import_human_override(self):
        """Test human override import."""
        override_data = {
            'type': 'violation_override',
            'violation_id': 1,
            'action': 'override',
            'reason': 'Test override',
            'author': 'test_user',
            'timestamp': datetime.now().isoformat()
        }
        
        result = self.interface.import_human_override(override_data)
        
        self.assertIn('success', result)
    
    def test_get_governance_status(self):
        """Test governance status retrieval."""
        status = self.interface.get_governance_status()
        
        self.assertIn('status', status)
        self.assertIn('governance_mode', status)
        self.assertIn('statistics', status)
    
    def test_get_audit_history(self):
        """Test audit history retrieval."""
        history = self.interface.get_audit_history()
        
        self.assertIsInstance(history, list)
    
    def test_get_coherence_history(self):
        """Test coherence history retrieval."""
        history = self.interface.get_coherence_history(window=5)
        
        self.assertIsInstance(history, list)


if __name__ == '__main__':
    unittest.main()
