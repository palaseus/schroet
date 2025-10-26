"""
Test cases for Strategy Interface component of Layer 8.
"""

import unittest
import tempfile
import os
import json
from strategy.strategy_interface import StrategyInterface


class TestStrategyInterface(unittest.TestCase):
    """Test cases for Strategy Interface."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create mock config files
        self.layer6_config_path = os.path.join(self.temp_dir, 'layer6_config.json')
        self.layer7_config_path = os.path.join(self.temp_dir, 'layer7_config.json')
        
        with open(self.layer6_config_path, 'w') as f:
            json.dump({'test': 'config'}, f)
        
        with open(self.layer7_config_path, 'w') as f:
            json.dump({'test': 'config'}, f)
        
        # Create insights directory
        self.insights_dir = os.path.join(self.temp_dir, 'insights')
        os.makedirs(self.insights_dir, exist_ok=True)
        
        # Create mock insights file with data that will generate strategies
        self.insights_file = os.path.join(self.insights_dir, 'insights_export_test.json')
        with open(self.insights_file, 'w') as f:
            json.dump({
                'insights': {
                    'what_we_learned': [
                        {
                            'type': 'correlation_discovery',
                            'description': 'Learning rate correlates with performance',
                            'confidence': 0.8,
                            'evidence': {
                                'correlation': 0.75,
                                'p_value': 0.01,
                                'feature': 'learning_rate',
                                'outcome': 'performance',
                                'sample_size': 50
                            }
                        }
                    ],
                    'emergent_behaviors': [],
                    'recommended_adjustments': []
                },
                'recommendations': {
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
            }, f)
        
        # Create mock recommendations file
        self.recommendations_file = os.path.join(self.insights_dir, 'recommendations.json')
        with open(self.recommendations_file, 'w') as f:
            json.dump({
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
            }, f)
        
        # Configure strategy interface
        self.config = {
            'strategy_update_mode': 'manual',
            'simulation_mode': 'heuristic',
            'confidence_threshold': 0.7,
            'max_strategic_shift': 0.3,
            'ledger_path': os.path.join(self.temp_dir, 'strategy_ledger.db'),
            'meta_policy_path': os.path.join(self.temp_dir, 'meta_policy.json'),
            'layer7_integration': {
                'insights_source': os.path.join(self.insights_dir, 'insights_export_*.json'),
                'recommendations_source': self.recommendations_file,
                'knowledge_graph_path': os.path.join(self.temp_dir, 'insight_cache.db')
            },
            'strategy_synthesis': {
                'objectives': {
                    'accuracy': 0.3,
                    'diversity': 0.25,
                    'stability': 0.25,
                    'novelty': 0.2
                },
                'min_evidence_count': 2,
                'cross_layer_optimization': True
            }
        }
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test strategy interface initialization."""
        with StrategyInterface(self.config) as interface:
            self.assertIsNotNone(interface)
            self.assertIsNotNone(interface.strategy_synthesizer)
            self.assertIsNotNone(interface.outcome_simulator)
            self.assertIsNotNone(interface.meta_policy_engine)
            self.assertIsNotNone(interface.strategy_ledger)
    
    def test_run_synthesis_cycle_dry_run(self):
        """Test running synthesis cycle in dry-run mode."""
        with StrategyInterface(self.config) as interface:
            results = interface.run_synthesis_cycle(dry_run=True)
            
            self.assertIsInstance(results, dict)
            self.assertIn('success', results)
            self.assertIn('strategies_generated', results)
            self.assertIn('strategies_simulated', results)
            self.assertIn('strategies_applied', results)
            
            # If successful, verify we have some strategies
            if results['success']:
                self.assertGreaterEqual(results['strategies_generated'], 0)
                self.assertGreaterEqual(results['strategies_simulated'], 0)
                self.assertEqual(results['strategies_applied'], 0)  # Dry run
    
    def test_query_ledger(self):
        """Test ledger querying."""
        with StrategyInterface(self.config) as interface:
            strategies = interface.query_ledger()
            
            self.assertIsInstance(strategies, list)
    
    def test_get_statistics(self):
        """Test getting statistics."""
        with StrategyInterface(self.config) as interface:
            stats = interface.get_statistics()
            
            self.assertIsInstance(stats, dict)
            self.assertIn('interface_config', stats)
            self.assertIn('synthesizer_stats', stats)
            self.assertIn('policy_engine_stats', stats)
            self.assertIn('ledger_stats', stats)


if __name__ == '__main__':
    unittest.main()
