"""
Test cases for Meta Policy Engine component of Layer 8.
"""

import unittest
import tempfile
import os
from strategy.meta_policy_engine import MetaPolicyEngine


class TestMetaPolicyEngine(unittest.TestCase):
    """Test cases for Meta Policy Engine."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.policy_path = os.path.join(self.temp_dir, 'test_policy.json')
        self.policy_engine = MetaPolicyEngine(self.policy_path)
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test policy engine initialization."""
        self.assertIsNotNone(self.policy_engine)
        self.assertEqual(self.policy_engine.policy_path, self.policy_path)
    
    def test_add_policy(self):
        """Test adding a new policy."""
        policy_definition = {
            'conditions': [
                {
                    'type': 'metric_threshold',
                    'metric': 'performance',
                    'operator': '<',
                    'threshold': 0.7
                }
            ],
            'actions': [
                {
                    'layer': 'layer2',
                    'parameter': 'mutation_ratio',
                    'operation': 'multiply',
                    'value': 1.2
                }
            ],
            'confidence_threshold': 0.8
        }
        
        success = self.policy_engine.add_policy('test_policy', policy_definition)
        
        self.assertTrue(success)
        self.assertIn('test_policy', self.policy_engine.policies)
    
    def test_policy_validation(self):
        """Test policy validation."""
        valid_policy = {
            'conditions': [
                {
                    'type': 'metric_threshold',
                    'metric': 'performance',
                    'operator': '<',
                    'threshold': 0.7
                }
            ],
            'actions': [
                {
                    'layer': 'layer2',
                    'parameter': 'mutation_ratio',
                    'operation': 'multiply',
                    'value': 1.2
                }
            ],
            'confidence_threshold': 0.8
        }
        
        self.assertTrue(self.policy_engine._validate_policy(valid_policy))
        
        invalid_policy = {
            'conditions': [],
            'actions': []
        }
        
        self.assertFalse(self.policy_engine._validate_policy(invalid_policy))


if __name__ == '__main__':
    unittest.main()
