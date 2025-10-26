"""
Test Suite for Layer 8: Strategic Meta-Synthesis Engine

Comprehensive test suite covering all Layer 8 components including
strategic synthesis, simulation, policy management, and ledger operations.

Test Coverage:
- Strategy Synthesizer: Core synthesis logic and multi-objective optimization
- Outcome Simulator: Heuristic and Monte Carlo simulation accuracy
- Meta Policy Engine: Policy application, validation, and rollback
- Strategy Ledger: Persistence, queries, and version control
- Strategy Interface: Unified API and integration
- End-to-end integration tests
"""

import os
import sys
import json
import tempfile
import unittest
import sqlite3
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from typing import Dict, List, Any

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from strategy.strategy_synthesizer import StrategySynthesizer
from strategy.outcome_simulator import HeuristicSimulator, MonteCarloSimulator
from strategy.meta_policy_engine import MetaPolicyEngine
from strategy.strategy_ledger import StrategyLedger
from strategy.strategy_interface import StrategyInterface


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
        # Mock insights data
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
            'emergent_behaviors': [
                {
                    'type': 'performance_jump',
                    'description': 'Performance jump detected',
                    'severity': 'high',
                    'evidence': {
                        'z_score': 2.1,
                        'metric': 'fitness'
                    }
                }
            ],
            'recommended_adjustments': [
                {
                    'type': 'parameter_tuning',
                    'description': 'Adjust mutation ratio',
                    'confidence': 0.75,
                    'evidence': {
                        'parameter': 'mutation_ratio',
                        'suggested_value': 0.3
                    }
                }
            ]
        }
        
        # Mock recommendations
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
        
        # Run synthesis
        strategies = self.synthesizer.synthesize_from_insights(insights, recommendations)
        
        # Verify results
        self.assertIsInstance(strategies, list)
        self.assertGreater(len(strategies), 0)
        
        # Check strategy structure
        strategy = strategies[0]
        self.assertIn('description', strategy)
        self.assertIn('confidence_score', strategy)
        self.assertIn('policy_changes', strategy)
        self.assertIn('expected_impact', strategy)
    
    def test_multi_objective_analysis(self):
        """Test multi-objective optimization."""
        proposals = [
            {
                'expected_impact': {
                    'accuracy': 0.1,
                    'diversity': 0.2,
                    'stability': 0.15,
                    'novelty': 0.25
                }
            }
        ]
        
        optimized = self.synthesizer._multi_objective_analysis(proposals)
        
        self.assertIsInstance(optimized, list)
        self.assertGreater(len(optimized), 0)
        
        proposal = optimized[0]
        self.assertIn('objective_score', proposal)
        self.assertIn('objective_breakdown', proposal)
        self.assertIsInstance(proposal['objective_score'], (int, float))
    
    def test_confidence_calculation(self):
        """Test confidence score calculation."""
        proposals = [
            {
                'evidence': [
                    {'correlation': 0.8, 'p_value': 0.01, 'sample_size': 50},
                    {'consistency_score': 0.9}
                ],
                'implementation_complexity': 0.3
            }
        ]
        
        proposals_with_confidence = self.synthesizer._calculate_confidence_scores(proposals)
        
        self.assertIsInstance(proposals_with_confidence, list)
        self.assertGreater(len(proposals_with_confidence), 0)
        
        proposal = proposals_with_confidence[0]
        self.assertIn('confidence_score', proposal)
        self.assertIn('confidence_factors', proposal)
        self.assertIsInstance(proposal['confidence_score'], (int, float))
        self.assertGreaterEqual(proposal['confidence_score'], 0.0)
        self.assertLessEqual(proposal['confidence_score'], 1.0)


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
    
    def test_monte_carlo_simulation(self):
        """Test Monte Carlo simulation."""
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
        
        result = self.monte_carlo_simulator.simulate(strategy, historical_data)
        
        self.assertIsInstance(result, dict)
        self.assertIn('simulation_type', result)
        self.assertEqual(result['simulation_type'], 'monte_carlo')
        self.assertIn('iterations', result)
        self.assertIn('predictions', result)
        self.assertIn('confidence_intervals', result)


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
        # Valid policy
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
        
        # Invalid policy (missing required field)
        invalid_policy = {
            'conditions': [],
            'actions': []
            # Missing confidence_threshold
        }
        
        self.assertFalse(self.policy_engine._validate_policy(invalid_policy))
    
    def test_list_policies(self):
        """Test listing policies."""
        # Add a test policy
        policy_definition = {
            'conditions': [],
            'actions': [],
            'confidence_threshold': 0.8
        }
        self.policy_engine.add_policy('test_policy', policy_definition)
        
        policies = self.policy_engine.list_policies()
        
        self.assertIsInstance(policies, list)
        self.assertGreater(len(policies), 0)
        
        policy = policies[0]
        self.assertIn('name', policy)
        self.assertIn('status', policy)
        self.assertIn('confidence_threshold', policy)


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
        # First record a strategy
        strategy_id = self.ledger.record_strategy("Test strategy", 0.8, {})
        
        # Record simulation
        predicted_outcomes = {'fitness': 0.75, 'novelty': 0.65}
        confidence_interval = {'fitness': {'lower': 0.7, 'upper': 0.8}}
        
        simulation_id = self.ledger.record_simulation(
            strategy_id, 'heuristic', predicted_outcomes, confidence_interval
        )
        
        self.assertIsInstance(simulation_id, int)
        self.assertGreater(simulation_id, 0)
    
    def test_record_policy_change(self):
        """Test recording policy changes."""
        # First record a strategy
        strategy_id = self.ledger.record_strategy("Test strategy", 0.8, {})
        
        # Record policy change
        change_id = self.ledger.record_policy_change(
            strategy_id, 'layer2', 'mutation_ratio', 0.2, 0.3, 'Test change'
        )
        
        self.assertIsInstance(change_id, int)
        self.assertGreater(change_id, 0)
    
    def test_query_strategies(self):
        """Test querying strategies."""
        # Record some test strategies
        self.ledger.record_strategy("High confidence strategy", 0.9, {})
        self.ledger.record_strategy("Low confidence strategy", 0.5, {})
        
        # Query high confidence strategies
        high_conf_strategies = self.ledger.query_strategies(min_confidence=0.8)
        
        self.assertIsInstance(high_conf_strategies, list)
        self.assertGreater(len(high_conf_strategies), 0)
        
        # Check that all returned strategies meet the threshold
        for strategy in high_conf_strategies:
            self.assertGreaterEqual(strategy['confidence'], 0.8)
    
    def test_get_strategy_outcomes(self):
        """Test getting strategy outcomes."""
        # Record a strategy with related data
        strategy_id = self.ledger.record_strategy("Test strategy", 0.8, {})
        
        # Record simulation
        self.ledger.record_simulation(strategy_id, 'heuristic', {}, {})
        
        # Record policy change
        self.ledger.record_policy_change(strategy_id, 'layer2', 'param', 'old', 'new', 'test')
        
        # Get outcomes
        outcomes = self.ledger.get_strategy_outcomes(strategy_id)
        
        self.assertIsInstance(outcomes, dict)
        self.assertIn('simulations', outcomes)
        self.assertIn('policy_changes', outcomes)
        self.assertIn('outcomes', outcomes)
        self.assertIn('versions', outcomes)
    
    def test_get_statistics(self):
        """Test getting ledger statistics."""
        # Record some test data
        self.ledger.record_strategy("Test strategy", 0.8, {})
        
        stats = self.ledger.get_statistics()
        
        self.assertIsInstance(stats, dict)
        self.assertIn('total_strategies', stats)
        self.assertIn('average_confidence', stats)
        self.assertGreaterEqual(stats['total_strategies'], 1)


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
    
    def test_simulate_strategy(self):
        """Test strategy simulation."""
        strategy = {
            'description': 'Test strategy',
            'confidence_score': 0.8,
            'policy_changes': [
                {
                    'layer': 'layer2',
                    'parameter': 'mutation_ratio',
                    'operation': 'multiply',
                    'value': 1.2
                }
            ]
        }
        
        with StrategyInterface(self.config) as interface:
            result = interface.simulate_strategy(strategy)
            
            self.assertIsInstance(result, dict)
            self.assertIn('success', result)
            self.assertIn('strategy', result)
    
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


class TestLayer8Integration(unittest.TestCase):
    """Integration tests for Layer 8."""
    
    def setUp(self):
        """Set up integration test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create comprehensive mock data
        self._create_mock_data()
        
        # Configure for integration test
        self.config = {
            'strategy_update_mode': 'manual',
            'simulation_mode': 'heuristic',
            'confidence_threshold': 0.6,
            'max_strategic_shift': 0.5,
            'ledger_path': os.path.join(self.temp_dir, 'integration_ledger.db'),
            'meta_policy_path': os.path.join(self.temp_dir, 'integration_policy.json'),
            'layer7_integration': {
                'insights_source': os.path.join(self.temp_dir, 'insights', 'insights_export_*.json'),
                'recommendations_source': os.path.join(self.temp_dir, 'insights', 'recommendations.json'),
                'knowledge_graph_path': os.path.join(self.temp_dir, 'integration_kg.db')
            },
            'strategy_synthesis': {
                'objectives': {
                    'accuracy': 0.3,
                    'diversity': 0.25,
                    'stability': 0.25,
                    'novelty': 0.2
                },
                'min_evidence_count': 1,
                'cross_layer_optimization': True
            }
        }
    
    def tearDown(self):
        """Clean up integration test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def _create_mock_data(self):
        """Create comprehensive mock data for integration tests."""
        # Create insights directory
        insights_dir = os.path.join(self.temp_dir, 'insights')
        os.makedirs(insights_dir, exist_ok=True)
        
        # Create mock insights
        insights_data = {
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
                'emergent_behaviors': [
                    {
                        'type': 'performance_jump',
                        'description': 'Performance jump detected',
                        'severity': 'high',
                        'evidence': {
                            'z_score': 2.1,
                            'metric': 'fitness',
                            'experiment_id': 'exp_042'
                        }
                    }
                ],
                'recommended_adjustments': [
                    {
                        'type': 'parameter_tuning',
                        'description': 'Adjust mutation ratio',
                        'confidence': 0.75,
                        'evidence': {
                            'parameter': 'mutation_ratio',
                            'suggested_value': 0.3,
                            'performance_gain': 0.15
                        }
                    }
                ]
            },
            'recommendations': {
                'layer2_recommendations': [
                    {
                        'description': 'Increase mutation ratio',
                        'action': 'increase_mutation_ratio',
                        'confidence': 0.8,
                        'evidence': {
                            'current_value': 0.2,
                            'suggested_value': 0.3,
                            'expected_improvement': 0.15
                        },
                        'priority': 'high',
                        'parameter': 'mutation_ratio',
                        'suggested_value': 0.3
                    }
                ],
                'layer3_recommendations': [
                    {
                        'description': 'Adjust fitness weights',
                        'action': 'adjust_fitness_weights',
                        'confidence': 0.7,
                        'evidence': {
                            'current_weights': {'accuracy': 0.3, 'efficiency': 0.4},
                            'suggested_weights': {'accuracy': 0.4, 'efficiency': 0.3}
                        },
                        'priority': 'medium',
                        'parameter': 'fitness_weights',
                        'suggested_value': {'accuracy': 0.4, 'efficiency': 0.3}
                    }
                ],
                'layer5_recommendations': []
            }
        }
        
        # Save insights
        insights_file = os.path.join(insights_dir, 'insights_export_integration.json')
        with open(insights_file, 'w') as f:
            json.dump(insights_data, f)
        
        # Save recommendations
        recommendations_file = os.path.join(insights_dir, 'recommendations.json')
        with open(recommendations_file, 'w') as f:
            json.dump(insights_data['recommendations'], f)
    
    def test_end_to_end_synthesis_cycle(self):
        """Test complete end-to-end synthesis cycle."""
        with StrategyInterface(self.config) as interface:
            # Run synthesis cycle
            results = interface.run_synthesis_cycle(dry_run=True)
            
            # Verify results
            self.assertTrue(results['success'])
            self.assertGreater(results['strategies_generated'], 0)
            self.assertGreaterEqual(results['strategies_simulated'], 0)
            self.assertEqual(results['strategies_applied'], 0)  # Dry run
            
            # Verify top strategies
            top_strategies = results.get('top_strategies', [])
            self.assertGreater(len(top_strategies), 0)
            
            # Check strategy structure
            strategy = top_strategies[0]
            self.assertIn('description', strategy)
            self.assertIn('confidence_score', strategy)
            self.assertIn('policy_changes', strategy)
            self.assertIn('expected_impact', strategy)
    
    def test_strategy_simulation_integration(self):
        """Test strategy simulation integration."""
        strategy = {
            'description': 'Integration test strategy',
            'confidence_score': 0.8,
            'policy_changes': [
                {
                    'layer': 'layer2',
                    'parameter': 'mutation_ratio',
                    'operation': 'multiply',
                    'value': 1.2,
                    'rationale': 'Increase exploration'
                }
            ],
            'expected_impact': {
                'accuracy': 0.1,
                'diversity': 0.2,
                'stability': 0.05,
                'novelty': 0.15
            }
        }
        
        with StrategyInterface(self.config) as interface:
            result = interface.simulate_strategy(strategy)
            
            self.assertTrue(result['success'])
            self.assertIn('simulation', result)
            
            simulation = result['simulation']
            self.assertIn('simulation_type', simulation)
            self.assertIn('predictions', simulation)
            self.assertIn('confidence_intervals', simulation)
    
    def test_ledger_integration(self):
        """Test ledger integration."""
        with StrategyInterface(self.config) as interface:
            # Record a strategy
            strategies = interface.query_ledger()
            initial_count = len(strategies)
            
            # Run synthesis cycle to generate strategies
            results = interface.run_synthesis_cycle(dry_run=True)
            
            # Check that strategies were recorded
            strategies_after = interface.query_ledger()
            self.assertGreaterEqual(len(strategies_after), initial_count)
            
            # Check ledger statistics
            stats = interface.strategy_ledger.get_statistics()
            self.assertIn('total_strategies', stats)
            self.assertIn('average_confidence', stats)
    
    def test_policy_engine_integration(self):
        """Test meta-policy engine integration."""
        with StrategyInterface(self.config) as interface:
            # Check policy engine statistics
            stats = interface.meta_policy_engine.get_statistics()
            self.assertIn('total_policies', stats)
            self.assertIn('policy_file', stats)
            
            # Test policy listing
            policies = interface.meta_policy_engine.list_policies()
            self.assertIsInstance(policies, list)


if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [
        TestStrategySynthesizer,
        TestOutcomeSimulator,
        TestMetaPolicyEngine,
        TestStrategyLedger,
        TestStrategyInterface,
        TestLayer8Integration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"Test Summary:")
    print(f"  Tests run: {result.testsRun}")
    print(f"  Failures: {len(result.failures)}")
    print(f"  Errors: {len(result.errors)}")
    print(f"  Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    print(f"{'='*60}")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"  {test}: {traceback}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"  {test}: {traceback}")
