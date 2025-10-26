"""
Test cases for Strategy Ledger component of Layer 8.
"""

import unittest
import tempfile
import os
from strategy.strategy_ledger import StrategyLedger


class TestStrategyLedger(unittest.TestCase):
    """Test cases for Strategy Ledger."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test_ledger.db')
        self.ledger = StrategyLedger(self.db_path)
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.ledger.close()
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test ledger initialization."""
        self.assertIsNotNone(self.ledger)
        self.assertEqual(self.ledger.db_path, self.db_path)
    
    def test_record_strategy(self):
        """Test recording a strategy."""
        description = "Test strategy"
        confidence = 0.8
        evidence = {'correlation': 0.75, 'sample_size': 50}
        
        strategy_id = self.ledger.record_strategy(description, confidence, evidence)
        
        self.assertIsInstance(strategy_id, int)
        self.assertGreater(strategy_id, 0)
    
    def test_record_simulation(self):
        """Test recording simulation results."""
        strategy_id = self.ledger.record_strategy("Test strategy", 0.8, {})
        
        predicted_outcomes = {'fitness': 0.75, 'novelty': 0.65}
        confidence_interval = {'fitness': {'lower': 0.7, 'upper': 0.8}}
        
        simulation_id = self.ledger.record_simulation(
            strategy_id, 'heuristic', predicted_outcomes, confidence_interval
        )
        
        self.assertIsInstance(simulation_id, int)
        self.assertGreater(simulation_id, 0)
    
    def test_query_strategies(self):
        """Test querying strategies."""
        self.ledger.record_strategy("High confidence strategy", 0.9, {})
        self.ledger.record_strategy("Low confidence strategy", 0.5, {})
        
        high_conf_strategies = self.ledger.query_strategies(min_confidence=0.8)
        
        self.assertIsInstance(high_conf_strategies, list)
        self.assertGreater(len(high_conf_strategies), 0)
        
        for strategy in high_conf_strategies:
            self.assertGreaterEqual(strategy['confidence'], 0.8)


if __name__ == '__main__':
    unittest.main()
