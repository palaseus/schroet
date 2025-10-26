"""
Tests for NoveltyTracker Module

This module contains comprehensive unit tests for the NoveltyTracker class,
covering novelty computation, similarity detection, history management,
and duplicate detection.
"""

import unittest
import json
from datetime import datetime
from evaluation.novelty_tracker import NoveltyTracker


class TestNoveltyTracker(unittest.TestCase):
    """Test cases for NoveltyTracker class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.tracker = NoveltyTracker()
        
        # Sample neural network experiments
        self.nn_experiment_1 = {
            'experiment_id': 'nn_001',
            'experiment_type': 'neural_network',
            'code': 'print("Neural network 1")',
            'parameters': {
                'framework': 'pytorch',
                'layers': [10, 5, 2],
                'learning_rate': 0.01
            },
            'execution_result': {
                'success': True,
                'output': 'Neural network 1\nAccuracy: 85.0%',
                'metrics': {'accuracy': 85.0}
            }
        }
        
        self.nn_experiment_2 = {
            'experiment_id': 'nn_002',
            'experiment_type': 'neural_network',
            'code': 'print("Neural network 2")',
            'parameters': {
                'framework': 'pytorch',
                'layers': [20, 10, 5, 2],
                'learning_rate': 0.005
            },
            'execution_result': {
                'success': True,
                'output': 'Neural network 2\nAccuracy: 90.0%',
                'metrics': {'accuracy': 90.0}
            }
        }
        
        # Duplicate experiment (same parameters)
        self.nn_experiment_duplicate = {
            'experiment_id': 'nn_003',
            'experiment_type': 'neural_network',
            'code': 'print("Neural network 1")',  # Same code
            'parameters': {
                'framework': 'pytorch',
                'layers': [10, 5, 2],
                'learning_rate': 0.01
            },
            'execution_result': {
                'success': True,
                'output': 'Neural network 1\nAccuracy: 85.0%',
                'metrics': {'accuracy': 85.0}
            }
        }
        
        # Agent experiment
        self.agent_experiment = {
            'experiment_id': 'agent_001',
            'experiment_type': 'agent',
            'code': 'print("Agent simulation")',
            'parameters': {
                'agent_type': 'if_then',
                'decision_threshold': 0.5
            },
            'execution_result': {
                'success': True,
                'output': 'Agent simulation\nScore: 75',
                'metrics': {'score': 75}
            }
        }
        
        # Simulation experiment
        self.simulation_experiment = {
            'experiment_id': 'sim_001',
            'experiment_type': 'simulation',
            'code': 'print("Cellular automata")',
            'parameters': {
                'simulation_type': 'cellular_automata',
                'grid_size': 10
            },
            'execution_result': {
                'success': True,
                'output': 'Cellular automata\nStability: 0.8',
                'metrics': {'stability': 0.8}
            }
        }
    
    def test_initialization(self):
        """Test NoveltyTracker initialization."""
        tracker = NoveltyTracker()
        self.assertIsInstance(tracker.config, dict)
        self.assertIn('novelty_threshold', tracker.config)
        self.assertIn('similarity_threshold', tracker.config)
        self.assertEqual(len(tracker.experiment_history), 0)
        self.assertEqual(len(tracker.experiment_signatures), 0)
        
        # Test custom config
        custom_config = {'novelty_threshold': 0.5, 'max_history_size': 500}
        tracker_custom = NoveltyTracker(custom_config)
        self.assertEqual(tracker_custom.config['novelty_threshold'], 0.5)
        self.assertEqual(tracker_custom.config['max_history_size'], 500)
        self.assertEqual(tracker_custom.config['similarity_threshold'], 0.8)  # default
    
    def test_first_experiment_novelty(self):
        """Test novelty computation for first experiment."""
        novelty = self.tracker.compute_novelty(self.nn_experiment_1)
        self.assertEqual(novelty, 1.0)  # First experiment should be completely novel
    
    def test_novelty_after_adding_experiments(self):
        """Test novelty computation after adding experiments to history."""
        # Add first experiment to history
        self.tracker.add_to_history(self.nn_experiment_1)
        
        # Second experiment should have some novelty
        novelty = self.tracker.compute_novelty(self.nn_experiment_2)
        self.assertGreater(novelty, 0.0)
        self.assertLessEqual(novelty, 1.0)
        
        # Duplicate experiment should have low novelty
        novelty_dup = self.tracker.compute_novelty(self.nn_experiment_duplicate)
        self.assertLess(novelty_dup, novelty)
    
    def test_add_to_history(self):
        """Test adding experiments to history."""
        # Initially empty
        self.assertEqual(len(self.tracker.experiment_history), 0)
        
        # Add experiment
        self.tracker.add_to_history(self.nn_experiment_1)
        self.assertEqual(len(self.tracker.experiment_history), 1)
        
        # Check experiment record structure
        record = self.tracker.experiment_history[0]
        self.assertIn('experiment_id', record)
        self.assertIn('experiment_type', record)
        self.assertIn('parameters', record)
        self.assertIn('output', record)
        self.assertIn('timestamp', record)
        self.assertIn('signature', record)
        
        # Add another experiment
        self.tracker.add_to_history(self.nn_experiment_2)
        self.assertEqual(len(self.tracker.experiment_history), 2)
    
    def test_find_similar_experiments(self):
        """Test finding similar experiments."""
        # Add experiments to history
        self.tracker.add_to_history(self.nn_experiment_1)
        self.tracker.add_to_history(self.nn_experiment_2)
        
        # Find similar experiments
        similar = self.tracker.find_similar_experiments(self.nn_experiment_1, max_results=2)
        self.assertEqual(len(similar), 2)
        
        # Check structure of similar experiments
        for sim_exp in similar:
            self.assertIn('experiment', sim_exp)
            self.assertIn('similarity_score', sim_exp)
            self.assertGreaterEqual(sim_exp['similarity_score'], 0.0)
            self.assertLessEqual(sim_exp['similarity_score'], 1.0)
        
        # Most similar should be the same experiment
        most_similar = similar[0]
        self.assertEqual(most_similar['experiment']['experiment_id'], 'nn_001')
        self.assertEqual(most_similar['similarity_score'], 1.0)
    
    def test_is_duplicate(self):
        """Test duplicate detection."""
        # Add experiment to history
        self.tracker.add_to_history(self.nn_experiment_1)
        
        # Check duplicate
        is_dup = self.tracker.is_duplicate(self.nn_experiment_duplicate)
        self.assertTrue(is_dup)
        
        # Check non-duplicate
        is_dup = self.tracker.is_duplicate(self.nn_experiment_2)
        self.assertFalse(is_dup)
    
    def test_parameter_distance_computation(self):
        """Test parameter distance computation."""
        params1 = {'learning_rate': 0.01, 'layers': [10, 5, 2]}
        params2 = {'learning_rate': 0.02, 'layers': [20, 10, 5]}
        
        distance = self.tracker._compute_parameter_distance(params1, params2)
        self.assertGreaterEqual(distance, 0.0)
        self.assertLessEqual(distance, 1.0)
        
        # Same parameters should have distance 0
        distance_same = self.tracker._compute_parameter_distance(params1, params1)
        self.assertEqual(distance_same, 0.0)
    
    def test_output_similarity_computation(self):
        """Test output similarity computation."""
        output1 = "Neural network training\nAccuracy: 85.0%"
        output2 = "Neural network training\nAccuracy: 90.0%"
        
        similarity = self.tracker._compute_output_similarity(output1, output2)
        self.assertGreaterEqual(similarity, 0.0)
        self.assertLessEqual(similarity, 1.0)
        
        # Identical outputs should have similarity 1.0
        similarity_same = self.tracker._compute_output_similarity(output1, output1)
        self.assertEqual(similarity_same, 1.0)
        
        # Completely different outputs should have low similarity
        output3 = "Completely different content"
        similarity_diff = self.tracker._compute_output_similarity(output1, output3)
        self.assertLess(similarity_diff, 0.5)
    
    def test_architectural_feature_extraction(self):
        """Test architectural feature extraction."""
        # Neural network features
        nn_features = self.tracker._extract_architectural_features(
            'neural_network', 
            {'layers': [10, 5, 2], 'learning_rate': 0.01, 'framework': 'pytorch'}
        )
        self.assertIn('num_layers', nn_features)
        self.assertIn('total_neurons', nn_features)
        self.assertIn('learning_rate', nn_features)
        self.assertEqual(nn_features['num_layers'], 3)
        self.assertEqual(nn_features['total_neurons'], 17)
        
        # Agent features
        agent_features = self.tracker._extract_architectural_features(
            'agent',
            {'agent_type': 'if_then', 'decision_threshold': 0.5}
        )
        self.assertIn('agent_type', agent_features)
        self.assertIn('decision_threshold', agent_features)
        
        # Simulation features
        sim_features = self.tracker._extract_architectural_features(
            'simulation',
            {'simulation_type': 'cellular_automata', 'grid_size': 10}
        )
        self.assertIn('simulation_type', sim_features)
        self.assertIn('grid_size', sim_features)
    
    def test_architectural_distance_computation(self):
        """Test architectural distance computation."""
        features1 = {'num_layers': 3, 'total_neurons': 17, 'learning_rate': 0.01}
        features2 = {'num_layers': 4, 'total_neurons': 25, 'learning_rate': 0.02}
        
        distance = self.tracker._compute_architectural_distance(features1, features2)
        self.assertGreaterEqual(distance, 0.0)
        self.assertLessEqual(distance, 1.0)
        
        # Same features should have distance 0
        distance_same = self.tracker._compute_architectural_distance(features1, features1)
        self.assertEqual(distance_same, 0.0)
    
    def test_signature_computation(self):
        """Test experiment signature computation."""
        signature1 = self.tracker._compute_signature(self.nn_experiment_1)
        signature2 = self.tracker._compute_signature(self.nn_experiment_2)
        signature_dup = self.tracker._compute_signature(self.nn_experiment_duplicate)
        
        # Signatures should be different for different experiments
        self.assertNotEqual(signature1, signature2)
        
        # Signatures should be same for duplicate experiments
        self.assertEqual(signature1, signature_dup)
        
        # Signatures should be consistent
        signature1_again = self.tracker._compute_signature(self.nn_experiment_1)
        self.assertEqual(signature1, signature1_again)
    
    def test_parameter_normalization(self):
        """Test parameter normalization."""
        # Add some experiments to establish parameter ranges
        self.tracker.add_to_history(self.nn_experiment_1)
        self.tracker.add_to_history(self.nn_experiment_2)
        
        # Test normalization
        params = {'learning_rate': 0.01, 'layers': [10, 5, 2]}
        normalized = self.tracker._normalize_parameters(params)
        
        # Check that normalized values are in [0, 1] range
        for key, value in normalized.items():
            if isinstance(value, (int, float)):
                self.assertGreaterEqual(value, 0.0)
                self.assertLessEqual(value, 1.0)
    
    def test_parameters_to_vector(self):
        """Test parameter to vector conversion."""
        params = {'learning_rate': 0.01, 'layers': [10, 5, 2], 'framework': 'pytorch'}
        vector = self.tracker._parameters_to_vector(params)
        
        self.assertIsInstance(vector, list)
        self.assertGreater(len(vector), 0)
        
        # All elements should be floats
        for value in vector:
            self.assertIsInstance(value, float)
    
    def test_features_to_vector(self):
        """Test features to vector conversion."""
        features = {'num_layers': 3, 'total_neurons': 17, 'learning_rate': 0.01}
        vector = self.tracker._features_to_vector(features)
        
        self.assertIsInstance(vector, list)
        self.assertEqual(len(vector), 3)
        
        # All elements should be floats
        for value in vector:
            self.assertIsInstance(value, float)
    
    def test_novelty_statistics(self):
        """Test novelty statistics computation."""
        # Empty history
        stats = self.tracker.get_novelty_statistics()
        self.assertEqual(stats['total_experiments'], 0)
        self.assertEqual(stats['average_novelty'], 0.0)
        
        # Add experiments
        self.tracker.add_to_history(self.nn_experiment_1)
        self.tracker.add_to_history(self.nn_experiment_2)
        
        stats = self.tracker.get_novelty_statistics()
        self.assertEqual(stats['total_experiments'], 2)
        self.assertGreater(stats['average_novelty'], 0.0)
        self.assertLessEqual(stats['average_novelty'], 1.0)
        
        # Check novelty distribution
        self.assertIn('novelty_distribution', stats)
        dist = stats['novelty_distribution']
        self.assertIn('high_novelty', dist)
        self.assertIn('medium_novelty', dist)
        self.assertIn('low_novelty', dist)
    
    def test_history_size_limit(self):
        """Test history size limit enforcement."""
        # Set small history size limit
        tracker = NoveltyTracker({'max_history_size': 2})
        
        # Add experiments beyond limit
        tracker.add_to_history(self.nn_experiment_1)
        tracker.add_to_history(self.nn_experiment_2)
        tracker.add_to_history(self.agent_experiment)
        
        # Should only keep the last 2 experiments
        self.assertEqual(len(tracker.experiment_history), 2)
        self.assertEqual(len(tracker.experiment_signatures), 2)
        
        # Should have the most recent experiments
        experiment_ids = [exp['experiment_id'] for exp in tracker.experiment_history]
        self.assertIn('nn_002', experiment_ids)
        self.assertIn('agent_001', experiment_ids)
        self.assertNotIn('nn_001', experiment_ids)
    
    def test_different_experiment_types(self):
        """Test novelty computation across different experiment types."""
        # Add different types of experiments
        self.tracker.add_to_history(self.nn_experiment_1)
        self.tracker.add_to_history(self.agent_experiment)
        self.tracker.add_to_history(self.simulation_experiment)
        
        # Test novelty for each type
        nn_novelty = self.tracker.compute_novelty(self.nn_experiment_2)
        agent_novelty = self.tracker.compute_novelty(self.agent_experiment)
        sim_novelty = self.tracker.compute_novelty(self.simulation_experiment)
        
        # All should be valid novelty scores
        for novelty in [nn_novelty, agent_novelty, sim_novelty]:
            self.assertGreaterEqual(novelty, 0.0)
            self.assertLessEqual(novelty, 1.0)
    
    def test_edge_cases(self):
        """Test edge cases and error handling."""
        # Empty experiment
        empty_exp = {}
        novelty = self.tracker.compute_novelty(empty_exp)
        self.assertGreaterEqual(novelty, 0.0)
        self.assertLessEqual(novelty, 1.0)
        
        # Experiment with no parameters
        no_params_exp = {
            'experiment_id': 'no_params',
            'experiment_type': 'unknown',
            'parameters': {},
            'execution_result': {'output': ''}
        }
        novelty = self.tracker.compute_novelty(no_params_exp)
        self.assertGreaterEqual(novelty, 0.0)
        self.assertLessEqual(novelty, 1.0)
        
        # Experiment with no output
        no_output_exp = {
            'experiment_id': 'no_output',
            'experiment_type': 'neural_network',
            'parameters': {'learning_rate': 0.01},
            'execution_result': {'output': ''}
        }
        novelty = self.tracker.compute_novelty(no_output_exp)
        self.assertGreaterEqual(novelty, 0.0)
        self.assertLessEqual(novelty, 1.0)
    
    def test_caching_behavior(self):
        """Test similarity caching behavior."""
        # Enable caching
        tracker = NoveltyTracker({'enable_caching': True})
        
        # Add experiments
        tracker.add_to_history(self.nn_experiment_1)
        tracker.add_to_history(self.nn_experiment_2)
        
        # Compute similarity (should cache)
        similar = tracker.find_similar_experiments(self.nn_experiment_1)
        self.assertGreater(len(tracker.similarity_cache), 0)
        
        # Add new experiment (should clear cache)
        tracker.add_to_history(self.agent_experiment)
        self.assertEqual(len(tracker.similarity_cache), 0)


if __name__ == '__main__':
    unittest.main()
