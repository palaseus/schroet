"""
Unit tests for EvolutionController component of Layer 9.
"""

import unittest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
import json

from meta_arch.evolution_controller import EvolutionController, ChangeProposalGenerator, DependencyGraphManager, VersionController, SafetyValidator


class TestChangeProposalGenerator(unittest.TestCase):
    """Test ChangeProposalGenerator functionality."""
    
    def setUp(self):
        self.config = {
            'max_structural_shift': 0.25,
            'immutable_layers': [1, 2]
        }
        self.generator = ChangeProposalGenerator(self.config)
    
    def test_propose_change(self):
        """Test proposal generation."""
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        evidence = {'performance_plateau': True}
        confidence = 0.85
        
        proposal = self.generator.propose_change(change_spec, evidence, confidence)
        
        self.assertIn('proposal_id', proposal)
        self.assertEqual(proposal['proposal_type'], 'parameter_adjustment')
        self.assertEqual(proposal['confidence'], confidence)
        self.assertIn('risk_assessment', proposal)
        self.assertIn('implementation_complexity', proposal)
        self.assertIn('expected_impact', proposal)
        self.assertIn('rollback_plan', proposal)
    
    def test_assess_risk(self):
        """Test risk assessment."""
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        confidence = 0.85
        
        risk_assessment = self.generator._assess_risk(change_spec, confidence)
        
        self.assertIn('risk_level', risk_assessment)
        self.assertIn('risk_score', risk_assessment)
        self.assertIn('risk_factors', risk_assessment)
        self.assertGreaterEqual(risk_assessment['risk_score'], 0.0)
        self.assertLessEqual(risk_assessment['risk_score'], 1.0)
    
    def test_assess_complexity(self):
        """Test complexity assessment."""
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        
        complexity = self.generator._assess_complexity(change_spec)
        
        self.assertIn('complexity_level', complexity)
        self.assertIn('complexity_score', complexity)
        self.assertIn('complexity_factors', complexity)
    
    def test_estimate_impact(self):
        """Test impact estimation."""
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        
        impact = self.generator._estimate_impact(change_spec)
        
        self.assertIn('performance_change', impact)
        self.assertIn('stability_change', impact)
        self.assertIn('resource_change', impact)
        self.assertIn('maintainability_change', impact)


class TestDependencyGraphManager(unittest.TestCase):
    """Test DependencyGraphManager functionality."""
    
    def setUp(self):
        self.manager = DependencyGraphManager()
    
    def test_check_dependencies(self):
        """Test dependency checking."""
        affected_layers = ['layer2', 'layer4']
        
        result = self.manager.check_dependencies(affected_layers)
        
        self.assertIn('valid', result)
        self.assertIn('issues', result)
        self.assertIn('warnings', result)
        self.assertIn('dependency_graph', result)
        self.assertIn('affected_layers', result)
    
    def test_get_dependency_summary(self):
        """Test dependency summary generation."""
        summary = self.manager.get_dependency_summary()
        
        self.assertIn('total_layers', summary)
        self.assertIn('total_dependencies', summary)
        self.assertIn('dependency_graph', summary)
        self.assertIn('constraints', summary)
        self.assertIn('critical_paths', summary)


class TestVersionController(unittest.TestCase):
    """Test VersionController functionality."""
    
    def setUp(self):
        self.controller = VersionController()
        self.test_config = {'layer1': {'enabled': True}}
    
    def test_create_version_snapshot(self):
        """Test version snapshot creation."""
        version_id = self.controller.create_version_snapshot(self.test_config, None, "Test version")
        
        self.assertIsNotNone(version_id)
        self.assertIn(version_id, self.controller.versions)
        self.assertEqual(self.controller.versions[version_id]['config'], self.test_config)
    
    def test_get_version(self):
        """Test version retrieval."""
        version_id = self.controller.create_version_snapshot(self.test_config, None, "Test version")
        
        version = self.controller.get_version(version_id)
        
        self.assertIsNotNone(version)
        self.assertEqual(version['version_id'], version_id)
        self.assertEqual(version['config'], self.test_config)
    
    def test_list_versions(self):
        """Test version listing."""
        import time
        self.controller.create_version_snapshot(self.test_config, None, "Version 1")
        time.sleep(0.01)  # Small delay to ensure different timestamps
        self.controller.create_version_snapshot(self.test_config, None, "Version 2")
        
        versions = self.controller.list_versions()
        
        self.assertEqual(len(versions), 2)
    
    def test_activate_version(self):
        """Test version activation."""
        version_id = self.controller.create_version_snapshot(self.test_config, None, "Test version")
        
        success = self.controller.activate_version(version_id)
        
        self.assertTrue(success)
        self.assertEqual(self.controller.current_version, version_id)
        self.assertTrue(self.controller.versions[version_id]['is_active'])


class TestSafetyValidator(unittest.TestCase):
    """Test SafetyValidator functionality."""
    
    def setUp(self):
        self.config = {
            'safety_rules': {
                'min_confidence_threshold': 0.85,
                'max_simultaneous_changes': 3,
                'immutable_layers': [1, 2],
                'require_simulation': True,
                'require_manual_approval': True,
                'max_performance_degradation': 0.05,
                'max_risk_score': 0.7,
                'min_evidence_count': 3
            }
        }
        self.validator = SafetyValidator(self.config)
    
    def test_validate_proposal(self):
        """Test proposal validation."""
        proposal = {
            'confidence': 0.9,
            'target_layers': ['layer2'],
            'overall_risk_score': 0.3,
            'evidence': {'metric1': 1, 'metric2': 2, 'metric3': 3}
        }
        
        result = self.validator.validate_proposal(proposal)
        
        self.assertIn('valid', result)
        self.assertIn('violations', result)
        self.assertIn('warnings', result)
        self.assertIn('requires_manual_approval', result)
        self.assertIn('requires_simulation', result)
    
    def test_calculate_risk_score(self):
        """Test risk score calculation."""
        proposal = {
            'confidence': 0.8,
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'evidence': {'metric1': 1, 'metric2': 2}
        }
        
        risk_score = self.validator.calculate_risk_score(proposal)
        
        self.assertGreaterEqual(risk_score, 0.0)
        self.assertLessEqual(risk_score, 1.0)
    
    def test_get_approval_requirements(self):
        """Test approval requirements determination."""
        proposal = {
            'confidence': 0.8,
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2']
        }
        
        requirements = self.validator.get_approval_requirements(proposal)
        
        self.assertIn('requires_manual_approval', requirements)
        self.assertIn('requires_simulation', requirements)
        self.assertIn('requires_dry_run', requirements)
        self.assertIn('approval_level', requirements)


class TestEvolutionController(unittest.TestCase):
    """Test EvolutionController functionality."""
    
    def setUp(self):
        self.config = {
            'max_structural_shift': 0.25,
            'immutable_layers': [1, 2],
            'safety_rules': {
                'min_confidence_threshold': 0.85,
                'max_simultaneous_changes': 3,
                'immutable_layers': [1, 2],
                'require_simulation': True,
                'require_manual_approval': True,
                'max_performance_degradation': 0.05,
                'max_risk_score': 0.7,
                'min_evidence_count': 3
            }
        }
        self.controller = EvolutionController(self.config)
    
    def test_propose_change(self):
        """Test change proposal generation."""
        change_spec = {
            'type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'parameters': {'mutation_rate': 0.2}
        }
        evidence = {'performance_plateau': True}
        confidence = 0.9
        
        proposal = self.controller.propose_change(change_spec, evidence, confidence)
        
        self.assertIn('proposal_id', proposal)
        self.assertEqual(proposal['proposal_type'], 'parameter_adjustment')
        self.assertEqual(proposal['confidence'], confidence)
        self.assertIn('dependency_check', proposal)
        self.assertIn('safety_validation', proposal)
        self.assertIn('overall_risk_score', proposal)
        self.assertIn('approval_requirements', proposal)
    
    def test_validate_proposal(self):
        """Test proposal validation."""
        proposal = {
            'proposal_id': 'test_proposal',
            'proposal_type': 'parameter_adjustment',
            'target_layers': ['layer2'],
            'confidence': 0.9,
            'overall_risk_score': 0.3,
            'evidence': {'metric1': 1, 'metric2': 2, 'metric3': 3}
        }
        
        validation = self.controller.validate_proposal(proposal)
        
        self.assertIn('proposal_id', validation)
        self.assertIn('dependency_check', validation)
        self.assertIn('safety_validation', validation)
        self.assertIn('overall_risk_score', validation)
        self.assertIn('approval_requirements', validation)
    
    def test_generate_rollback_plan(self):
        """Test rollback plan generation."""
        proposal = {
            'proposal_id': 'test_proposal',
            'target_layers': ['layer2'],
            'change_specification': {
                'type': 'parameter_adjustment',
                'parameters': {'mutation_rate': 0.2}
            },
            'rollback_plan': {'rollback_steps': []},
            'dependency_check': {'valid': True},
            'safety_validation': {'warnings': []}
        }
        
        rollback_plan = self.controller.generate_rollback_plan(proposal)
        
        self.assertIn('rollback_steps', rollback_plan)
        self.assertIn('dependency_safe', rollback_plan)
        self.assertIn('safety_considerations', rollback_plan)
    
    def test_export_proposal(self):
        """Test proposal export."""
        proposal = {
            'proposal_id': 'test_proposal',
            'proposal_type': 'parameter_adjustment',
            'confidence': 0.9,
            'risk_assessment': {'risk_level': 'low'},
            'expected_impact': {'performance_change': 0.1}
        }
        
        export_result = self.controller.export_proposal(proposal, 'json')
        
        self.assertTrue(export_result['success'])
        self.assertEqual(export_result['format'], 'json')
        self.assertIn('data', export_result)
    
    def test_get_dependency_summary(self):
        """Test dependency summary retrieval."""
        summary = self.controller.get_dependency_summary()
        
        self.assertIn('total_layers', summary)
        self.assertIn('total_dependencies', summary)
        self.assertIn('dependency_graph', summary)
    
    def test_get_version_summary(self):
        """Test version summary retrieval."""
        summary = self.controller.get_version_summary()
        
        self.assertIn('total_versions', summary)
        self.assertIn('current_version', summary)
        self.assertIn('version_history', summary)


if __name__ == '__main__':
    unittest.main()
