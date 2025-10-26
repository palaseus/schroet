"""
Unit tests for ArchitecturalPolicyEngine component of Layer 9.
"""

import unittest
import tempfile
import os
import json
from unittest.mock import Mock, patch, MagicMock

from meta_arch.architectural_policy_engine import ArchitecturalPolicyEngine


class TestArchitecturalPolicyEngine(unittest.TestCase):
    """Test ArchitecturalPolicyEngine functionality."""
    
    def setUp(self):
        """Set up test policy engine."""
        self.temp_policy = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_policy.write(json.dumps({
            "safety_rules": {
                "min_confidence_threshold": 0.85,
                "max_simultaneous_changes": 3,
                "immutable_layers": [1, 2],
                "require_simulation": True,
                "require_manual_approval": True,
                "max_performance_degradation": 0.05,
                "enable_automatic_rollback": False,
                "max_risk_score": 0.7,
                "min_evidence_count": 3
            },
            "change_constraints": {
                "parameter_adjustment": {
                    "max_shift_percentage": 0.25,
                    "require_evidence_count": 3,
                    "allowed_parameters": ["learning_rate", "mutation_rate"],
                    "parameter_ranges": {
                        "learning_rate": {"min": 0.001, "max": 0.1},
                        "mutation_rate": {"min": 0.0, "max": 1.0}
                    }
                },
                "layer_toggle": {
                    "min_confidence": 0.90,
                    "require_dependency_check": True,
                    "allowed_layers": [3, 4, 5, 6, 7, 8, 9],
                    "critical_path_layers": [1, 2, 3],
                    "max_disabled_layers": 2
                }
            },
            "trigger_thresholds": {
                "performance_plateau_window": 10,
                "performance_degradation_threshold": 0.10,
                "bottleneck_utilization_threshold": 0.85,
                "feedback_decay_threshold": 0.20
            }
        }))
        self.temp_policy.close()
        
        self.policy_engine = ArchitecturalPolicyEngine(self.temp_policy.name)
    
    def tearDown(self):
        """Clean up test files."""
        os.unlink(self.temp_policy.name)
    
    def test_initialization(self):
        """Test policy engine initialization."""
        self.assertIsNotNone(self.policy_engine.policies)
        self.assertIn('safety_rules', self.policy_engine.policies)
        self.assertIn('change_constraints', self.policy_engine.policies)
        self.assertIn('trigger_thresholds', self.policy_engine.policies)
    
    def test_validate_proposal(self):
        """Test proposal validation."""
        proposal = {
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'confidence': 0.9,
            'overall_risk_score': 0.3,
            'evidence': {'metric1': 1, 'metric2': 2, 'metric3': 3}
        }
        
        result = self.policy_engine.validate_proposal(proposal)
        
        self.assertIn('valid', result)
        self.assertIn('violations', result)
        self.assertIn('warnings', result)
        self.assertIn('policy_version', result)
        self.assertIn('validation_timestamp', result)
    
    def test_validate_proposal_low_confidence(self):
        """Test proposal validation with low confidence."""
        proposal = {
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'confidence': 0.7,  # Below threshold
            'overall_risk_score': 0.3,
            'evidence': {'metric1': 1, 'metric2': 2, 'metric3': 3}
        }
        
        result = self.policy_engine.validate_proposal(proposal)
        
        self.assertFalse(result['valid'])
        self.assertGreater(len(result['violations']), 0)
        self.assertIn('Confidence', result['violations'][0])
    
    def test_validate_proposal_immutable_layer(self):
        """Test proposal validation with immutable layer."""
        proposal = {
            'proposal_type': 'parameter_adjustment',
            'target_layers': [1],  # Immutable layer
            'confidence': 0.9,
            'overall_risk_score': 0.3,
            'evidence': {'metric1': 1, 'metric2': 2, 'metric3': 3}
        }
        
        result = self.policy_engine.validate_proposal(proposal)
        
        self.assertFalse(result['valid'])
        self.assertGreater(len(result['violations']), 0)
        self.assertIn('immutable', result['violations'][0])
    
    def test_validate_proposal_too_many_changes(self):
        """Test proposal validation with too many simultaneous changes."""
        proposal = {
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2', 'layer3', 'layer4', 'layer5'],  # Too many
            'confidence': 0.9,
            'overall_risk_score': 0.3,
            'evidence': {'metric1': 1, 'metric2': 2, 'metric3': 3}
        }
        
        result = self.policy_engine.validate_proposal(proposal)
        
        self.assertFalse(result['valid'])
        self.assertGreater(len(result['violations']), 0)
        self.assertIn('Too many simultaneous changes', result['violations'][0])
    
    def test_check_dependencies(self):
        """Test dependency checking."""
        affected_layers = ['layer2', 'layer4']
        
        result = self.policy_engine.check_dependencies(affected_layers)
        
        self.assertIn('valid', result)
        self.assertIn('issues', result)
        self.assertIn('warnings', result)
        self.assertIn('dependency_graph', result)
        self.assertIn('affected_layers', result)
    
    def test_check_dependencies_immutable_layer(self):
        """Test dependency checking with immutable layer."""
        affected_layers = [1, 2]  # layer1 is immutable
        
        result = self.policy_engine.check_dependencies(affected_layers)
        
        self.assertFalse(result['valid'])
        self.assertGreater(len(result['issues']), 0)
        self.assertIn('immutable', result['issues'][0])
    
    def test_enforce_constraints_parameter_adjustment(self):
        """Test constraint enforcement for parameter adjustment."""
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'learning_rate': 0.2}  # Above max
        }
        
        enforced_spec = self.policy_engine.enforce_constraints('parameter_adjustment', change_spec)
        
        self.assertEqual(enforced_spec['parameters']['learning_rate'], 0.1)  # Clamped to max
    
    def test_enforce_constraints_layer_toggle(self):
        """Test constraint enforcement for layer toggle."""
        change_spec = {
            'type': 'layer_toggle',
            'target_layers': [1, 2, 3],  # layer1 and layer2 not allowed
            'parameters': {'enabled': False}
        }
        
        enforced_spec = self.policy_engine.enforce_constraints('layer_toggle', change_spec)
        
        self.assertEqual(enforced_spec['target_layers'], [3])  # Only allowed layer
    
    def test_calculate_risk_score(self):
        """Test risk score calculation."""
        proposal = {
            'confidence': 0.8,
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'evidence': {'metric1': 1, 'metric2': 2}
        }
        
        risk_score = self.policy_engine.calculate_risk_score(proposal)
        
        self.assertGreaterEqual(risk_score, 0.0)
        self.assertLessEqual(risk_score, 1.0)
    
    def test_calculate_risk_score_immutable_layer(self):
        """Test risk score calculation with immutable layer."""
        proposal = {
            'confidence': 0.8,
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer1'],  # Immutable layer
            'evidence': {'metric1': 1, 'metric2': 2}
        }
        
        risk_score = self.policy_engine.calculate_risk_score(proposal)
        
        self.assertGreater(risk_score, 0.25)  # Should be higher due to immutable layer
    
    def test_get_approval_requirements(self):
        """Test approval requirements determination."""
        proposal = {
            'proposal_type': 'parameter_adjustment',
            'confidence': 0.8,
            'target_layers': ['layer2']
        }
        
        requirements = self.policy_engine.get_approval_requirements(proposal)
        
        self.assertIn('requires_manual_approval', requirements)
        self.assertIn('requires_simulation', requirements)
        self.assertIn('requires_dry_run', requirements)
        self.assertIn('approval_level', requirements)
    
    def test_get_approval_requirements_high_risk(self):
        """Test approval requirements for high risk proposal."""
        proposal = {
            'proposal_type': 'layer_toggle',
            'confidence': 0.7,  # Low confidence
            'target_layers': ['layer3']
        }
        
        requirements = self.policy_engine.get_approval_requirements(proposal)
        
        self.assertTrue(requirements['requires_manual_approval'])
        self.assertTrue(requirements['requires_simulation'])
    
    def test_get_policy_summary(self):
        """Test policy summary retrieval."""
        summary = self.policy_engine.get_policy_summary()
        
        self.assertIn('policy_file', summary)
        self.assertIn('safety_rules', summary)
        self.assertIn('change_types', summary)
        self.assertIn('trigger_thresholds', summary)
        self.assertIn('approval_workflows', summary)
        self.assertIn('rollback_policies', summary)
    
    def test_update_policy(self):
        """Test policy update."""
        new_safety_rules = {
            "min_confidence_threshold": 0.9,
            "max_simultaneous_changes": 2,
            "immutable_layers": [1, 2, 3]
        }
        
        success = self.policy_engine.update_policy('safety_rules', new_safety_rules)
        
        self.assertTrue(success)
        self.assertEqual(self.policy_engine.policies['safety_rules']['min_confidence_threshold'], 0.9)
        self.assertEqual(self.policy_engine.policies['safety_rules']['max_simultaneous_changes'], 2)
    
    def test_default_policies(self):
        """Test default policy creation."""
        # Create policy engine with non-existent file
        temp_policy = tempfile.NamedTemporaryFile(delete=False, suffix='.json')
        temp_policy.close()
        os.unlink(temp_policy.name)
        
        policy_engine = ArchitecturalPolicyEngine(temp_policy.name)
        
        self.assertIsNotNone(policy_engine.policies)
        self.assertIn('safety_rules', policy_engine.policies)
        self.assertIn('change_constraints', policy_engine.policies)
        self.assertIn('trigger_thresholds', policy_engine.policies)
        
        # Clean up
        os.unlink(temp_policy.name)


if __name__ == '__main__':
    unittest.main()
