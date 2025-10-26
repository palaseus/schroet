"""
Test cases for Strategy Synthesizer component of Layer 8.
"""

import unittest
from strategy.strategy_synthesizer import StrategySynthesizer


class TestStrategySynthesizer(unittest.TestCase):
    """Test cases for Strategy Synthesizer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'objectives': {
                'accuracy': 0.3,
                'diversity': 0.25,
                'stability': 0.25,
                'novelty': 0.2
            },
            'min_evidence_count': 2,
            'cross_layer_optimization': True,
            'confidence_threshold': 0.7
        }
        self.synthesizer = StrategySynthesizer(self.config)
    
    def test_initialization(self):
        """Test synthesizer initialization."""
        self.assertIsNotNone(self.synthesizer)
        self.assertEqual(self.synthesizer.config['min_evidence_count'], 2)
        self.assertTrue(self.synthesizer.config['cross_layer_optimization'])
    
    def test_synthesize_from_insights(self):
        """Test strategic synthesis from insights."""
        insights = {
            'what_we_learned': [
                {
                    'type': 'correlation_discovery',
                    'description': 'Learning rate correlates with performance',
                    'confidence': 0.8,
                    'evidence': {
                        'correlation': 0.75,
                        'p_value': 0.01,
                        'feature': 'learning_rate',
                        'outcome': 'performance'
                    }
                }
            ],
            'emergent_behaviors': [],
            'recommended_adjustments': []
        }
        
        recommendations = {
            'layer2_recommendations': [
                {
                    'description': 'Increase mutation ratio',
                    'action': 'increase_mutation_ratio',
                    'confidence': 0.8,
                    'evidence': {'current_value': 0.2, 'suggested_value': 0.3},
                    'priority': 'high',
                    'parameter': 'mutation_ratio',
                    'suggested_value': 0.3
                }
            ],
            'layer3_recommendations': [],
            'layer5_recommendations': []
        }
        
        strategies = self.synthesizer.synthesize_from_insights(insights, recommendations)
        
        self.assertIsInstance(strategies, list)
        self.assertGreater(len(strategies), 0)
        
        strategy = strategies[0]
        self.assertIn('description', strategy)
        self.assertIn('confidence_score', strategy)
        self.assertIn('policy_changes', strategy)
        self.assertIn('expected_impact', strategy)


if __name__ == '__main__':
    unittest.main()
