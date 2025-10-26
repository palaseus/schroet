"""
Unit tests for Layer 10 DecisionArbitrator
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
from governance.decision_arbitrator import DecisionArbitrator


class TestDecisionArbitrator(unittest.TestCase):
    """Test cases for DecisionArbitrator."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'arbitration_config': {
                'mcda_weights': {
                    'confidence': 0.25,
                    'risk': 0.25,
                    'coherence_impact': 0.25,
                    'strategic_alignment': 0.25
                },
                'pareto_optimization': True,
                'require_explanation': True
            }
        }
        self.arbitrator = DecisionArbitrator(self.config)
    
    def test_initialization(self):
        """Test DecisionArbitrator initialization."""
        self.assertIsNotNone(self.arbitrator.conflict_detector)
        self.assertIsNotNone(self.arbitrator.mcda_engine)
        self.assertIsNotNone(self.arbitrator.pareto_optimizer)
    
    def test_arbitrate_decision(self):
        """Test decision arbitration."""
        conflicting_outputs = [
            {
                'layer_id': 8,
                'decision': 'increase_experimentation',
                'confidence': 0.8,
                'risk_score': 0.3,
                'coherence_impact': 0.2,
                'strategic_alignment': 0.9
            },
            {
                'layer_id': 9,
                'decision': 'maintain_stability',
                'confidence': 0.7,
                'risk_score': 0.1,
                'coherence_impact': 0.1,
                'strategic_alignment': 0.8
            }
        ]
        
        arbitration_result = self.arbitrator.arbitrate_decision(conflicting_outputs)
        
        self.assertIsInstance(arbitration_result, dict)
        self.assertIn('selected_proposal', arbitration_result)
        self.assertIn('arbitration_method', arbitration_result)
        self.assertIn('explanation', arbitration_result)
        self.assertIn('confidence', arbitration_result)
    
    def test_detect_conflicts(self):
        """Test conflict detection."""
        layer_outputs = [
            {'layer_id': 6, 'action': 'run_experiments', 'priority': 'high'},
            {'layer_id': 8, 'action': 'pause_experiments', 'priority': 'high'},
            {'layer_id': 9, 'action': 'run_experiments', 'priority': 'medium'}
        ]
        
        conflicts = self.arbitrator.detect_conflicts(layer_outputs)
        
        self.assertIsInstance(conflicts, list)
        for conflict in conflicts:
            self.assertIn('conflict_type', conflict)
            self.assertIn('affected_layers', conflict)
            self.assertIn('severity', conflict)
    
    def test_evaluate_criteria(self):
        """Test criteria evaluation."""
        decision = {
            'confidence': 0.8,
            'risk_score': 0.3,
            'coherence_impact': 0.2,
            'strategic_alignment': 0.9
        }
        
        criteria_scores = self.arbitrator.mcda_engine.evaluate_criteria(decision)
        
        self.assertIsInstance(criteria_scores, dict)
        self.assertIn('confidence', criteria_scores)
        self.assertIn('risk', criteria_scores)
        self.assertIn('coherence_impact', criteria_scores)
        self.assertIn('strategic_alignment', criteria_scores)
    
    def test_calculate_pareto_frontier(self):
        """Test Pareto frontier calculation."""
        decisions = [
            {'id': 'A', 'performance': 0.8, 'safety': 0.6},
            {'id': 'B', 'performance': 0.7, 'safety': 0.8},
            {'id': 'C', 'performance': 0.9, 'safety': 0.5},
            {'id': 'D', 'performance': 0.6, 'safety': 0.7}
        ]
        
        pareto_frontier = self.arbitrator.pareto_optimizer.calculate_pareto_frontier(decisions)
        
        self.assertIsInstance(pareto_frontier, list)
        self.assertGreater(len(pareto_frontier), 0)
        self.assertLessEqual(len(pareto_frontier), len(decisions))
    
    def test_explanation_generation(self):
        """Test explanation generation."""
        arbitration_result = {
            'selected_proposal': {'decision': 'increase_experimentation'},
            'arbitration_method': 'mcda_pareto',
            'confidence': 0.8
        }
        
        # Check that explanation is included in arbitration result
        self.assertIn('explanation', arbitration_result)
    
    def test_weighted_scoring(self):
        """Test weighted scoring calculation."""
        criteria_scores = {
            'confidence': 0.8,
            'risk': 0.3,
            'coherence_impact': 0.2,
            'strategic_alignment': 0.9
        }
        
        weighted_score = self.arbitrator.mcda_engine.calculate_weighted_score(criteria_scores)
        
        self.assertIsInstance(weighted_score, float)
        self.assertGreaterEqual(weighted_score, 0.0)
        self.assertLessEqual(weighted_score, 1.0)
    
    def test_error_handling_in_arbitration(self):
        """Test error handling in arbitration."""
        # Test with empty list - should return a default response
        result = self.arbitrator.arbitrate_decision([])
        self.assertIsInstance(result, dict)
        self.assertIn('success', result)
    
    def test_tie_breaking(self):
        """Test tie-breaking mechanism."""
        tied_outputs = [
            {
                'layer_id': 8,
                'decision': 'option_a',
                'confidence': 0.8,
                'risk_score': 0.3,
                'coherence_impact': 0.2,
                'strategic_alignment': 0.9
            },
            {
                'layer_id': 9,
                'decision': 'option_b',
                'confidence': 0.8,
                'risk_score': 0.3,
                'coherence_impact': 0.2,
                'strategic_alignment': 0.9
            }
        ]
        
        arbitration_result = self.arbitrator.arbitrate_decision(tied_outputs)
        
        self.assertIsInstance(arbitration_result, dict)
        self.assertIn('selected_proposal', arbitration_result)
        self.assertIn('arbitration_method', arbitration_result)


if __name__ == '__main__':
    unittest.main()
