"""
Test cases for Outcome Simulator component of Layer 8.
"""

import unittest
from datetime import datetime
from strategy.outcome_simulator import HeuristicSimulator, MonteCarloSimulator


class TestOutcomeSimulator(unittest.TestCase):
    """Test cases for Outcome Simulator."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'historical_data_window': 3,
            'confidence_level': 0.95,
            'pattern_threshold': 0.7
        }
        self.heuristic_simulator = HeuristicSimulator(self.config)
        self.monte_carlo_simulator = MonteCarloSimulator(self.config)
    
    def test_heuristic_simulator_initialization(self):
        """Test heuristic simulator initialization."""
        self.assertIsNotNone(self.heuristic_simulator)
        self.assertEqual(self.heuristic_simulator.config['confidence_level'], 0.95)
    
    def test_monte_carlo_simulator_initialization(self):
        """Test Monte Carlo simulator initialization."""
        self.assertIsNotNone(self.monte_carlo_simulator)
        self.assertEqual(self.monte_carlo_simulator.config['confidence_level'], 0.95)
    
    def test_heuristic_simulation(self):
        """Test heuristic simulation."""
        strategy = {
            'description': 'Test strategy',
            'policy_changes': [
                {
                    'layer': 'layer2',
                    'parameter': 'mutation_ratio',
                    'operation': 'multiply',
                    'value': 1.2
                }
            ]
        }
        
        historical_data = [
            {
                'experiment_id': 'exp_001',
                'fitness': 0.7,
                'novelty': 0.6,
                'success': True,
                'parameters': {
                    'learning_rate': 0.01,
                    'batch_size': 32
                },
                'timestamp': datetime.now().isoformat()
            }
        ]
        
        result = self.heuristic_simulator.simulate(strategy, historical_data)
        
        self.assertIsInstance(result, dict)
        self.assertIn('simulation_type', result)
        self.assertEqual(result['simulation_type'], 'heuristic')
        self.assertIn('predictions', result)
        self.assertIn('confidence_intervals', result)


if __name__ == '__main__':
    unittest.main()
