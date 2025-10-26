"""
NoveltyTracker Module for Layer 3 Evaluation & Feedback

This module provides novelty detection and tracking capabilities for AI experiments,
including:
- Parameter uniqueness detection
- Output pattern similarity analysis
- Architecture variation tracking
- Historical experiment management
- Duplicate and near-duplicate detection

Key Features:
- Tracks previously seen experiments
- Computes novelty scores based on multiple factors
- Maintains experiment history for comparison
- Detects duplicate or near-duplicate experiments
- Provides similarity analysis for experiment selection
"""

import json
import hashlib
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from collections import defaultdict


class NoveltyTracker:
    """
    Novelty tracking module for AI experiments.
    
    This class handles the detection and tracking of experiment novelty by comparing
    new experiments against previously seen ones. It computes novelty scores based
    on parameter differences, output patterns, and architectural variations.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the NoveltyTracker.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        
        # Default configuration
        self.default_config = {
            'novelty_threshold': 0.3,  # Minimum novelty score to be considered novel
            'similarity_threshold': 0.8,  # Maximum similarity to be considered duplicate
            'max_history_size': 1000,  # Maximum number of experiments to keep in history
            'parameter_weight': 0.4,  # Weight for parameter-based novelty
            'output_weight': 0.3,  # Weight for output-based novelty
            'architecture_weight': 0.3,  # Weight for architecture-based novelty
            'enable_caching': True,  # Enable caching of computed similarities
            'normalize_parameters': True  # Normalize parameters for comparison
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Experiment history storage
        self.experiment_history = []
        self.experiment_signatures = {}  # Hash signatures for quick duplicate detection
        
        # Similarity cache for performance
        self.similarity_cache = {}
        
        # Parameter normalization ranges (learned from history)
        self.parameter_ranges = defaultdict(lambda: {'min': float('inf'), 'max': float('-inf')})
    
    def compute_novelty(self, experiment: Dict[str, Any]) -> float:
        """
        Compute novelty score for an experiment.
        
        Args:
            experiment (Dict[str, Any]): Experiment object to evaluate
            
        Returns:
            float: Novelty score (0.0 to 1.0, where 1.0 is completely novel)
        """
        if not self.experiment_history:
            # First experiment is always novel
            return 1.0
        
        # Compute individual novelty components
        param_novelty = self._compute_parameter_novelty(experiment)
        output_novelty = self._compute_output_novelty(experiment)
        arch_novelty = self._compute_architecture_novelty(experiment)
        
        # Weighted combination
        novelty_score = (
            self.config['parameter_weight'] * param_novelty +
            self.config['output_weight'] * output_novelty +
            self.config['architecture_weight'] * arch_novelty
        )
        
        return min(1.0, max(0.0, novelty_score))
    
    def add_to_history(self, experiment: Dict[str, Any]) -> None:
        """
        Add experiment to history for future novelty comparisons.
        
        Args:
            experiment (Dict[str, Any]): Experiment object to add
        """
        experiment_id = experiment.get('experiment_id', 'unknown')
        
        # Create experiment record
        experiment_record = {
            'experiment_id': experiment_id,
            'experiment_type': experiment.get('experiment_type', 'unknown'),
            'parameters': experiment.get('parameters', {}),
            'output': experiment.get('execution_result', {}).get('output', ''),
            'metrics': experiment.get('execution_result', {}).get('metrics', {}),
            'timestamp': datetime.now().isoformat(),
            'signature': self._compute_signature(experiment)
        }
        
        # Add to history
        self.experiment_history.append(experiment_record)
        
        # Update signatures
        self.experiment_signatures[experiment_id] = experiment_record['signature']
        
        # Update parameter ranges for normalization
        self._update_parameter_ranges(experiment_record['parameters'])
        
        # Maintain history size limit
        if len(self.experiment_history) > self.config['max_history_size']:
            # Remove oldest experiments
            removed = self.experiment_history.pop(0)
            if removed['experiment_id'] in self.experiment_signatures:
                del self.experiment_signatures[removed['experiment_id']]
        
        # Clear similarity cache when history changes
        if self.config['enable_caching']:
            self.similarity_cache.clear()
    
    def find_similar_experiments(self, experiment: Dict[str, Any], 
                                max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Find experiments similar to the given one.
        
        Args:
            experiment (Dict[str, Any]): Experiment to find similarities for
            max_results (int): Maximum number of similar experiments to return
            
        Returns:
            List[Dict[str, Any]]: List of similar experiments with similarity scores
        """
        if not self.experiment_history:
            return []
        
        similarities = []
        
        for hist_exp in self.experiment_history:
            # Check cache first if enabled
            cache_key = f"{experiment.get('experiment_id', 'unknown')}_{hist_exp['experiment_id']}"
            if self.config['enable_caching'] and cache_key in self.similarity_cache:
                similarity = self.similarity_cache[cache_key]
            else:
                similarity = self._compute_overall_similarity(experiment, hist_exp)
                if self.config['enable_caching']:
                    self.similarity_cache[cache_key] = similarity
            
            similarities.append({
                'experiment': hist_exp,
                'similarity_score': similarity
            })
        
        # Sort by similarity (highest first) and return top results
        similarities.sort(key=lambda x: x['similarity_score'], reverse=True)
        return similarities[:max_results]
    
    def is_duplicate(self, experiment: Dict[str, Any]) -> bool:
        """
        Check if experiment is a duplicate of a previously seen one.
        
        Args:
            experiment (Dict[str, Any]): Experiment to check
            
        Returns:
            bool: True if experiment is a duplicate
        """
        signature = self._compute_signature(experiment)
        
        # Check for exact signature match
        if signature in self.experiment_signatures.values():
            return True
        
        # Check for high similarity
        similar_experiments = self.find_similar_experiments(experiment, max_results=1)
        if similar_experiments:
            return similar_experiments[0]['similarity_score'] >= self.config['similarity_threshold']
        
        return False
    
    def get_novelty_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about novelty tracking.
        
        Returns:
            Dict[str, Any]: Novelty statistics
        """
        if not self.experiment_history:
            return {
                'total_experiments': 0,
                'average_novelty': 0.0,
                'duplicate_count': 0,
                'novelty_distribution': {}
            }
        
        # Compute novelty scores for all experiments
        novelty_scores = []
        for exp in self.experiment_history:
            # Temporarily remove from history to compute novelty
            temp_history = self.experiment_history.copy()
            self.experiment_history = [e for e in temp_history if e['experiment_id'] != exp['experiment_id']]
            
            novelty = self.compute_novelty({
                'experiment_id': exp['experiment_id'],
                'experiment_type': exp['experiment_type'],
                'parameters': exp['parameters'],
                'execution_result': {'output': exp['output'], 'metrics': exp['metrics']}
            })
            novelty_scores.append(novelty)
            
            # Restore history
            self.experiment_history = temp_history
        
        # Compute statistics
        avg_novelty = np.mean(novelty_scores) if novelty_scores else 0.0
        
        # Novelty distribution
        novelty_ranges = {
            'high_novelty': sum(1 for score in novelty_scores if score >= 0.7),
            'medium_novelty': sum(1 for score in novelty_scores if 0.3 <= score < 0.7),
            'low_novelty': sum(1 for score in novelty_scores if score < 0.3)
        }
        
        return {
            'total_experiments': len(self.experiment_history),
            'average_novelty': avg_novelty,
            'duplicate_count': len(self.experiment_history) - len(set(self.experiment_signatures.values())),
            'novelty_distribution': novelty_ranges,
            'cache_size': len(self.similarity_cache) if self.config['enable_caching'] else 0
        }
    
    def _compute_parameter_novelty(self, experiment: Dict[str, Any]) -> float:
        """Compute novelty based on parameter differences."""
        parameters = experiment.get('parameters', {})
        if not parameters:
            return 0.5  # Neutral score for experiments without parameters
        
        # Normalize parameters if enabled
        if self.config['normalize_parameters']:
            parameters = self._normalize_parameters(parameters)
        
        # Compute distances to all historical experiments
        distances = []
        for hist_exp in self.experiment_history:
            hist_params = hist_exp['parameters']
            if self.config['normalize_parameters']:
                hist_params = self._normalize_parameters(hist_params)
            
            distance = self._compute_parameter_distance(parameters, hist_params)
            distances.append(distance)
        
        if not distances:
            return 1.0
        
        # Novelty is inverse of minimum distance (higher distance = higher novelty)
        min_distance = min(distances)
        return min(1.0, min_distance)
    
    def _compute_output_novelty(self, experiment: Dict[str, Any]) -> float:
        """Compute novelty based on output pattern differences."""
        output = experiment.get('execution_result', {}).get('output', '')
        if not output:
            return 0.5  # Neutral score for experiments without output
        
        # Compute similarities to all historical experiments
        similarities = []
        for hist_exp in self.experiment_history:
            hist_output = hist_exp['output']
            similarity = self._compute_output_similarity(output, hist_output)
            similarities.append(similarity)
        
        if not similarities:
            return 1.0
        
        # Novelty is inverse of maximum similarity (lower similarity = higher novelty)
        max_similarity = max(similarities)
        return 1.0 - max_similarity
    
    def _compute_architecture_novelty(self, experiment: Dict[str, Any]) -> float:
        """Compute novelty based on architectural differences."""
        experiment_type = experiment.get('experiment_type', 'unknown')
        parameters = experiment.get('parameters', {})
        
        # Extract architectural features based on experiment type
        arch_features = self._extract_architectural_features(experiment_type, parameters)
        
        if not arch_features:
            return 0.5  # Neutral score for experiments without architectural features
        
        # Compute distances to historical experiments of the same type
        distances = []
        for hist_exp in self.experiment_history:
            if hist_exp['experiment_type'] == experiment_type:
                hist_params = hist_exp['parameters']
                hist_features = self._extract_architectural_features(experiment_type, hist_params)
                
                if hist_features:
                    distance = self._compute_architectural_distance(arch_features, hist_features)
                    distances.append(distance)
        
        if not distances:
            return 1.0
        
        # Novelty is inverse of minimum distance
        min_distance = min(distances)
        return min(1.0, min_distance)
    
    def _compute_parameter_distance(self, params1: Dict[str, Any], 
                                  params2: Dict[str, Any]) -> float:
        """Compute Euclidean distance between parameter vectors."""
        # Convert parameters to comparable vectors
        vec1 = self._parameters_to_vector(params1)
        vec2 = self._parameters_to_vector(params2)
        
        if not vec1 or not vec2:
            return 1.0  # Maximum distance for incomparable parameters
        
        # Ensure vectors have same length
        max_len = max(len(vec1), len(vec2))
        vec1.extend([0.0] * (max_len - len(vec1)))
        vec2.extend([0.0] * (max_len - len(vec2)))
        
        # Compute Euclidean distance
        distance = np.sqrt(sum((a - b) ** 2 for a, b in zip(vec1, vec2)))
        
        # Normalize by vector length
        normalized_distance = distance / np.sqrt(len(vec1))
        
        return min(1.0, normalized_distance)
    
    def _compute_output_similarity(self, output1: str, output2: str) -> float:
        """Compute similarity between output strings."""
        if not output1 or not output2:
            return 0.0
        
        # Simple character-level similarity
        set1 = set(output1.lower())
        set2 = set(output2.lower())
        
        if not set1 and not set2:
            return 1.0
        if not set1 or not set2:
            return 0.0
        
        # Jaccard similarity
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        return intersection / union if union > 0 else 0.0
    
    def _compute_architectural_distance(self, features1: Dict[str, Any], 
                                      features2: Dict[str, Any]) -> float:
        """Compute distance between architectural feature vectors."""
        # Convert features to vectors
        vec1 = self._features_to_vector(features1)
        vec2 = self._features_to_vector(features2)
        
        if not vec1 or not vec2:
            return 1.0
        
        # Ensure vectors have same length
        max_len = max(len(vec1), len(vec2))
        vec1.extend([0.0] * (max_len - len(vec1)))
        vec2.extend([0.0] * (max_len - len(vec2)))
        
        # Compute Euclidean distance
        distance = np.sqrt(sum((a - b) ** 2 for a, b in zip(vec1, vec2)))
        
        # Normalize
        normalized_distance = distance / np.sqrt(len(vec1))
        
        return min(1.0, normalized_distance)
    
    def _compute_overall_similarity(self, experiment1: Dict[str, Any], 
                                  experiment2: Dict[str, Any]) -> float:
        """Compute overall similarity between two experiments."""
        # Check for exact signature match first (only if both are original experiments)
        if ('execution_result' in experiment1 and 'execution_result' in experiment2):
            sig1 = self._compute_signature(experiment1)
            sig2 = self._compute_signature(experiment2)
            if sig1 == sig2:
                return 1.0
        
        # Parameter similarity
        params1 = experiment1.get('parameters', {})
        params2 = experiment2.get('parameters', {})
        param_sim = 1.0 - self._compute_parameter_distance(params1, params2)
        
        # Output similarity
        output1 = experiment1.get('execution_result', {}).get('output', '')
        output2 = experiment2.get('output', '') if isinstance(experiment2, dict) and 'output' in experiment2 else experiment2.get('execution_result', {}).get('output', '')
        output_sim = self._compute_output_similarity(output1, output2)
        
        # Check for identical experiments (high similarity in both parameters and output)
        if param_sim > 0.99 and output_sim > 0.99:
            return 1.0
        
        # Weighted combination
        overall_sim = (
            self.config['parameter_weight'] * param_sim +
            self.config['output_weight'] * output_sim
        )
        
        return min(1.0, max(0.0, overall_sim))
    
    def _compute_signature(self, experiment: Dict[str, Any]) -> str:
        """Compute hash signature for experiment."""
        # Create signature from key components
        signature_data = {
            'experiment_type': experiment.get('experiment_type', ''),
            'parameters': experiment.get('parameters', {}),
            'code_hash': hashlib.md5(experiment.get('code', '').encode()).hexdigest()
        }
        
        signature_str = json.dumps(signature_data, sort_keys=True)
        return hashlib.md5(signature_str.encode()).hexdigest()
    
    def _normalize_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize parameters using learned ranges."""
        normalized = {}
        
        for key, value in parameters.items():
            if isinstance(value, (int, float)):
                param_range = self.parameter_ranges[key]
                if param_range['max'] > param_range['min']:
                    # Normalize to [0, 1]
                    normalized[key] = (value - param_range['min']) / (param_range['max'] - param_range['min'])
                else:
                    normalized[key] = 0.5  # Neutral value
            else:
                normalized[key] = value
        
        return normalized
    
    def _update_parameter_ranges(self, parameters: Dict[str, Any]) -> None:
        """Update parameter ranges for normalization."""
        for key, value in parameters.items():
            if isinstance(value, (int, float)):
                self.parameter_ranges[key]['min'] = min(self.parameter_ranges[key]['min'], value)
                self.parameter_ranges[key]['max'] = max(self.parameter_ranges[key]['max'], value)
    
    def _parameters_to_vector(self, parameters: Dict[str, Any]) -> List[float]:
        """Convert parameters to numerical vector."""
        vector = []
        
        for key, value in parameters.items():
            if isinstance(value, (int, float)):
                vector.append(float(value))
            elif isinstance(value, list) and all(isinstance(x, (int, float)) for x in value):
                # Handle list parameters (e.g., layer sizes)
                vector.extend([float(x) for x in value])
            elif isinstance(value, str):
                # Convert string to hash value
                vector.append(float(hash(value) % 1000) / 1000.0)
        
        return vector
    
    def _extract_architectural_features(self, experiment_type: str, 
                                     parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Extract architectural features based on experiment type."""
        features = {}
        
        if experiment_type == 'neural_network':
            # Extract neural network architecture features
            if 'layers' in parameters:
                layers = parameters['layers']
                if isinstance(layers, list):
                    features['num_layers'] = len(layers)
                    features['total_neurons'] = sum(layers)
                    features['max_layer_size'] = max(layers) if layers else 0
                    features['min_layer_size'] = min(layers) if layers else 0
                    features['layer_size_variance'] = np.var(layers) if len(layers) > 1 else 0
            
            if 'learning_rate' in parameters:
                features['learning_rate'] = parameters['learning_rate']
            
            if 'framework' in parameters:
                features['framework'] = hash(parameters['framework']) % 1000
        
        elif experiment_type == 'agent':
            # Extract agent architecture features
            if 'agent_type' in parameters:
                features['agent_type'] = hash(parameters['agent_type']) % 1000
            
            if 'decision_threshold' in parameters:
                features['decision_threshold'] = parameters['decision_threshold']
        
        elif experiment_type == 'simulation':
            # Extract simulation architecture features
            if 'simulation_type' in parameters:
                features['simulation_type'] = hash(parameters['simulation_type']) % 1000
            
            if 'grid_size' in parameters:
                features['grid_size'] = parameters['grid_size']
        
        return features
    
    def _features_to_vector(self, features: Dict[str, Any]) -> List[float]:
        """Convert architectural features to numerical vector."""
        vector = []
        
        for key, value in features.items():
            if isinstance(value, (int, float)):
                vector.append(float(value))
            else:
                vector.append(float(value))
        
        return vector
