"""
Unit tests for Layer 11 RiskAssessor
"""

import unittest
from unittest.mock import Mock, patch
from self_improvement.risk_assessor import RiskAssessor, RiskAssessment, RiskLevel


class TestRiskAssessor(unittest.TestCase):
    """Test cases for RiskAssessor."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'risk_threshold_max': 0.4,
            'confidence_threshold_auto_apply': 0.85,
            'improvement_config': {
                'mcda_weights': {
                    'performance_gain': 0.3,
                    'risk': 0.25,
                    'coherence_impact': 0.25,
                    'complexity': 0.2
                }
            }
        }
        self.risk_assessor = RiskAssessor(self.config)
    
    def test_initialization(self):
        """Test RiskAssessor initialization."""
        self.assertEqual(self.risk_assessor.risk_threshold_max, 0.4)
        self.assertEqual(self.risk_assessor.confidence_threshold_auto_apply, 0.85)
        self.assertEqual(self.risk_assessor.mcda_weights['performance_gain'], 0.3)
    
    def test_assess_proposal_risk_low_risk(self):
        """Test risk assessment for low-risk proposal."""
        proposal = {
            'proposal_type': 'parameter_tuning',
            'target_layer': 6,
            'proposal_data': {
                'parameter': 'timeout',
                'current_value': 5.0,
                'proposed_value': 4.5,
                'adjustment_type': 'decrease'
            },
            'rationale': 'Minor timeout adjustment',
            'expected_outcome': 'Slight improvement',
            'performance_gain': 0.3,
            'risk_score': 0.1,
            'coherence_impact': 0.1,
            'complexity': 0.2,
            'confidence': 0.9,
            'dependencies': [],
            'implementation_steps': ['Update timeout']
        }
        
        assessment = self.risk_assessor.assess_proposal_risk(proposal)
        
        self.assertIsInstance(assessment, RiskAssessment)
        self.assertLess(assessment.overall_risk_score, 0.4)
        self.assertEqual(assessment.risk_level, RiskLevel.LOW)
        self.assertGreaterEqual(assessment.confidence, 0.8)
        self.assertIsInstance(assessment.recommendations, list)
        self.assertIsInstance(assessment.mitigation_strategies, list)
    
    def test_assess_proposal_risk_high_risk(self):
        """Test risk assessment for high-risk proposal."""
        proposal = {
            'proposal_type': 'architectural_optimization',
            'target_layer': 9,
            'proposal_data': {
                'optimization_type': 'parallel_processing',
                'current_efficiency': 0.6,
                'target_efficiency': 0.9,
                'method': 'task_parallelization'
            },
            'rationale': 'Major architectural change',
            'expected_outcome': 'Significant improvement',
            'performance_gain': 0.8,
            'risk_score': 0.7,
            'coherence_impact': 0.4,
            'complexity': 0.9,
            'confidence': 0.6,
            'dependencies': ['Layer 8 coordination', 'Layer 10 approval'],
            'implementation_steps': ['Implement parallel processing', 'Configure thread pools', 'Validate performance', 'Test rollback']
        }
        
        assessment = self.risk_assessor.assess_proposal_risk(proposal)
        
        self.assertIsInstance(assessment, RiskAssessment)
        self.assertGreaterEqual(assessment.overall_risk_score, 0.3)
        self.assertIn(assessment.risk_level, [RiskLevel.LOW, RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL])
        self.assertLess(assessment.confidence, 0.8)
        self.assertGreater(len(assessment.recommendations), 0)
        self.assertGreater(len(assessment.mitigation_strategies), 0)
    
    def test_assess_constitutional_risk_low(self):
        """Test constitutional risk assessment for low-risk proposal."""
        proposal = {
            'proposal_type': 'parameter_tuning',
            'target_layer': 6
        }
        
        risk_score = self.risk_assessor._assess_constitutional_risk(proposal)
        self.assertLess(risk_score, 0.3)
    
    def test_assess_constitutional_risk_high(self):
        """Test constitutional risk assessment for high-risk proposal."""
        proposal = {
            'proposal_type': 'governance_adjustment',
            'target_layer': 10
        }
        
        governance_context = {
            'violation_count': 3,
            'coherence_score': 0.5
        }
        
        risk_score = self.risk_assessor._assess_constitutional_risk(proposal, governance_context)
        self.assertGreater(risk_score, 0.3)
    
    def test_assess_coherence_risk_low(self):
        """Test coherence risk assessment for low-risk proposal."""
        proposal = {
            'proposal_type': 'parameter_tuning',
            'target_layer': 6
        }
        
        risk_score = self.risk_assessor._assess_coherence_risk(proposal)
        self.assertLess(risk_score, 0.3)
    
    def test_assess_coherence_risk_high(self):
        """Test coherence risk assessment for high-risk proposal."""
        proposal = {
            'proposal_type': 'coherence_improvement',
            'target_layer': 8
        }
        
        risk_score = self.risk_assessor._assess_coherence_risk(proposal)
        self.assertGreater(risk_score, 0.3)
    
    def test_assess_performance_variance_risk_low(self):
        """Test performance variance risk assessment for low-risk proposal."""
        proposal = {
            'proposal_type': 'parameter_tuning',
            'proposal_data': {
                'current_value': 5.0,
                'proposed_value': 4.8
            }
        }
        
        risk_score = self.risk_assessor._assess_performance_variance_risk(proposal)
        self.assertLess(risk_score, 0.3)
    
    def test_assess_performance_variance_risk_high(self):
        """Test performance variance risk assessment for high-risk proposal."""
        proposal = {
            'proposal_type': 'architectural_optimization',
            'proposal_data': {
                'current_value': 1.0,
                'proposed_value': 3.0  # 200% increase
            }
        }
        
        risk_score = self.risk_assessor._assess_performance_variance_risk(proposal)
        self.assertGreater(risk_score, 0.3)
    
    def test_assess_rollback_risk_low(self):
        """Test rollback risk assessment for low-risk proposal."""
        proposal = {
            'proposal_type': 'parameter_tuning',
            'target_layer': 6,
            'implementation_steps': ['Update parameter']
        }
        
        risk_score = self.risk_assessor._assess_rollback_risk(proposal)
        self.assertLess(risk_score, 0.3)
    
    def test_assess_rollback_risk_high(self):
        """Test rollback risk assessment for high-risk proposal."""
        proposal = {
            'proposal_type': 'architectural_optimization',
            'target_layer': 9,
            'implementation_steps': ['Step 1', 'Step 2', 'Step 3', 'Step 4', 'Step 5', 'Step 6']
        }
        
        risk_score = self.risk_assessor._assess_rollback_risk(proposal)
        self.assertGreater(risk_score, 0.3)
    
    def test_assess_dependency_risk_low(self):
        """Test dependency risk assessment for low-risk proposal."""
        proposal = {
            'proposal_type': 'parameter_tuning',
            'target_layer': 6,
            'dependencies': []
        }
        
        risk_score = self.risk_assessor._assess_dependency_risk(proposal)
        self.assertLess(risk_score, 0.3)
    
    def test_assess_dependency_risk_high(self):
        """Test dependency risk assessment for high-risk proposal."""
        proposal = {
            'proposal_type': 'cross_layer_optimization',
            'target_layer': 5,
            'dependencies': ['Layer 6', 'Layer 7', 'Layer 8', 'Layer 9']
        }
        
        risk_score = self.risk_assessor._assess_dependency_risk(proposal)
        self.assertGreater(risk_score, 0.3)
    
    def test_calculate_weighted_risk_score(self):
        """Test weighted risk score calculation."""
        risk_factors = {
            'constitutional_compliance': 0.2,
            'coherence_impact': 0.3,
            'performance_variance': 0.1,
            'rollback_complexity': 0.4,
            'cross_layer_dependencies': 0.5
        }
        
        weighted_score = self.risk_assessor._calculate_weighted_risk_score(risk_factors)
        self.assertIsInstance(weighted_score, float)
        self.assertGreaterEqual(weighted_score, 0.0)
        self.assertLessEqual(weighted_score, 1.0)
    
    def test_determine_risk_level(self):
        """Test risk level determination."""
        self.assertEqual(self.risk_assessor._determine_risk_level(0.2), RiskLevel.LOW)
        self.assertEqual(self.risk_assessor._determine_risk_level(0.5), RiskLevel.MEDIUM)
        self.assertEqual(self.risk_assessor._determine_risk_level(0.7), RiskLevel.HIGH)
        self.assertEqual(self.risk_assessor._determine_risk_level(0.9), RiskLevel.CRITICAL)
    
    def test_calculate_confidence(self):
        """Test confidence calculation."""
        risk_factors = {
            'constitutional_compliance': 0.2,
            'coherence_impact': 0.1,
            'performance_variance': 0.1,
            'rollback_complexity': 0.1,
            'cross_layer_dependencies': 0.1
        }
        
        proposal = {
            'implementation_steps': ['Step 1', 'Step 2'],
            'proposal_type': 'parameter_tuning'
        }
        
        confidence = self.risk_assessor._calculate_confidence(risk_factors, proposal)
        self.assertIsInstance(confidence, float)
        self.assertGreaterEqual(confidence, 0.1)
        self.assertLessEqual(confidence, 1.0)
    
    def test_generate_recommendations(self):
        """Test recommendation generation."""
        risk_factors = {
            'constitutional_compliance': 0.7,
            'coherence_impact': 0.6,
            'performance_variance': 0.5,
            'rollback_complexity': 0.8,
            'cross_layer_dependencies': 0.4
        }
        
        recommendations = self.risk_assessor._generate_recommendations(risk_factors, RiskLevel.HIGH)
        
        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)
        
        # Check for specific recommendations
        recommendation_text = ' '.join(recommendations)
        self.assertIn('governance', recommendation_text.lower())
        self.assertIn('rollback', recommendation_text.lower())
    
    def test_generate_mitigation_strategies(self):
        """Test mitigation strategy generation."""
        risk_factors = {
            'constitutional_compliance': 0.5,
            'coherence_impact': 0.4,
            'performance_variance': 0.6,
            'rollback_complexity': 0.3,
            'cross_layer_dependencies': 0.7
        }
        
        strategies = self.risk_assessor._generate_mitigation_strategies(risk_factors, RiskLevel.MEDIUM)
        
        self.assertIsInstance(strategies, list)
        self.assertGreater(len(strategies), 0)
    
    def test_assess_stress_test_risk_passed(self):
        """Test stress test risk assessment for passed test."""
        stress_test_result = {
            'test_type': 'high_volume_load',
            'outcome': 'passed',
            'success': True
        }
        
        assessment = self.risk_assessor.assess_stress_test_risk(stress_test_result)
        
        self.assertIsInstance(assessment, RiskAssessment)
        self.assertLess(assessment.overall_risk_score, 0.5)
        self.assertGreaterEqual(assessment.confidence, 0.8)
    
    def test_assess_stress_test_risk_failed(self):
        """Test stress test risk assessment for failed test."""
        stress_test_result = {
            'test_type': 'cascade_failure',
            'outcome': 'failed',
            'success': False
        }
        
        assessment = self.risk_assessor.assess_stress_test_risk(stress_test_result)
        
        self.assertIsInstance(assessment, RiskAssessment)
        self.assertGreater(assessment.overall_risk_score, 0.5)
        self.assertLess(assessment.confidence, 0.8)
    
    def test_apply_pareto_optimization(self):
        """Test Pareto optimization of proposals."""
        proposals = [
            {
                'performance_gain': 0.8,
                'risk_score': 0.2,
                'coherence_impact': 0.3,
                'complexity': 0.4
            },
            {
                'performance_gain': 0.6,
                'risk_score': 0.7,
                'coherence_impact': 0.2,
                'complexity': 0.8
            }
        ]
        
        risk_assessments = [
            RiskAssessment(0.2, RiskLevel.LOW, {}, 0.9, [], []),
            RiskAssessment(0.7, RiskLevel.HIGH, {}, 0.6, [], [])
        ]
        
        pareto_proposals = self.risk_assessor.apply_pareto_optimization(proposals, risk_assessments)
        
        self.assertIsInstance(pareto_proposals, list)
        self.assertLessEqual(len(pareto_proposals), len(proposals))
        self.assertGreaterEqual(len(pareto_proposals), 1)
    
    def test_should_auto_apply_low_risk_high_confidence(self):
        """Test auto-apply decision for low risk, high confidence proposal."""
        assessment = RiskAssessment(
            overall_risk_score=0.2,
            risk_level=RiskLevel.LOW,
            risk_factors={},
            confidence=0.9,
            recommendations=[],
            mitigation_strategies=[]
        )
        
        should_apply = self.risk_assessor.should_auto_apply(assessment)
        self.assertTrue(should_apply)
    
    def test_should_auto_apply_high_risk(self):
        """Test auto-apply decision for high risk proposal."""
        assessment = RiskAssessment(
            overall_risk_score=0.8,
            risk_level=RiskLevel.HIGH,
            risk_factors={},
            confidence=0.9,
            recommendations=[],
            mitigation_strategies=[]
        )
        
        should_apply = self.risk_assessor.should_auto_apply(assessment)
        self.assertFalse(should_apply)
    
    def test_should_auto_apply_low_confidence(self):
        """Test auto-apply decision for low confidence proposal."""
        assessment = RiskAssessment(
            overall_risk_score=0.2,
            risk_level=RiskLevel.LOW,
            risk_factors={},
            confidence=0.5,
            recommendations=[],
            mitigation_strategies=[]
        )
        
        should_apply = self.risk_assessor.should_auto_apply(assessment, confidence_threshold=0.8)
        self.assertFalse(should_apply)
    
    def test_export_risk_assessment(self):
        """Test risk assessment export."""
        assessment = RiskAssessment(
            overall_risk_score=0.3,
            risk_level=RiskLevel.MEDIUM,
            risk_factors={'test': 0.5},
            confidence=0.8,
            recommendations=['Test recommendation'],
            mitigation_strategies=['Test strategy']
        )
        
        json_export = self.risk_assessor.export_risk_assessment(assessment, format='json')
        str_export = self.risk_assessor.export_risk_assessment(assessment, format='text')
        
        self.assertIsInstance(json_export, str)
        self.assertIsInstance(str_export, str)
        
        # Test JSON parsing
        import json
        parsed_json = json.loads(json_export)
        self.assertEqual(parsed_json['overall_risk_score'], 0.3)
        self.assertEqual(parsed_json['risk_level'], 'medium')
    
    def test_error_handling_in_assessment(self):
        """Test error handling in risk assessment."""
        # Test with invalid proposal
        invalid_proposal = None
        
        assessment = self.risk_assessor.assess_proposal_risk(invalid_proposal)
        
        self.assertEqual(assessment.overall_risk_score, 1.0)
        self.assertEqual(assessment.risk_level, RiskLevel.CRITICAL)
        self.assertEqual(assessment.confidence, 0.0)
        self.assertIn('failed', assessment.recommendations[0].lower())


if __name__ == '__main__':
    unittest.main()
