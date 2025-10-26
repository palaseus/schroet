"""
FitnessCalculator Module for Layer 3 Evaluation & Feedback

This module provides fitness score computation capabilities for AI experiments,
including:
- Multi-factor fitness scoring
- Configurable fitness functions
- Performance-based scoring
- Success-based scoring
- Quality-based scoring
- Novelty-based scoring

Key Features:
- Computes overall fitness scores for experiments
- Supports configurable fitness functions
- Provides detailed fitness breakdowns
- Handles different experiment types
- Normalizes scores to [0, 1] range
"""

import math
from typing import Dict, Any, Optional, Callable, List
from datetime import datetime


class FitnessCalculator:
    """
    Fitness calculation module for AI experiments.
    
    This class handles the computation of fitness scores for experiments based on
    multiple factors including execution success, performance metrics, novelty,
    and output quality. It supports configurable fitness functions and provides
    detailed breakdowns for interpretability.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the FitnessCalculator.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        
        # Default configuration
        self.default_config = {
            'success_weight': 0.4,  # Weight for execution success
            'performance_weight': 0.3,  # Weight for performance metrics
            'novelty_weight': 0.2,  # Weight for novelty score
            'quality_weight': 0.1,  # Weight for output quality
            'enable_breakdown': True,  # Enable detailed fitness breakdown
            'normalize_scores': True,  # Normalize scores to [0, 1] range
            'min_fitness_threshold': 0.0,  # Minimum fitness threshold
            'max_fitness_threshold': 1.0,  # Maximum fitness threshold
            'experiment_type_weights': {  # Type-specific weight adjustments
                'neural_network': {'performance_weight': 0.4, 'novelty_weight': 0.15},
                'agent': {'performance_weight': 0.25, 'novelty_weight': 0.25},
                'simulation': {'performance_weight': 0.25, 'novelty_weight': 0.25}
            }
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Fitness function registry
        self.fitness_functions = {
            'default': self._default_fitness_function,
            'performance_focused': self._performance_focused_function,
            'novelty_focused': self._novelty_focused_function,
            'balanced': self._balanced_function,
            'conservative': self._conservative_function
        }
    
    def calculate_fitness(self, evaluation_data: Dict[str, Any], 
                         fitness_function: Optional[str] = None) -> float:
        """
        Calculate overall fitness score for an experiment.
        
        Args:
            evaluation_data (Dict[str, Any]): Evaluation data from MetricsEvaluator
            fitness_function (str, optional): Name of fitness function to use
            
        Returns:
            float: Fitness score (0.0 to 1.0)
        """
        if not evaluation_data:
            return 0.0
        
        # Select fitness function
        func_name = fitness_function or 'default'
        if func_name not in self.fitness_functions:
            func_name = 'default'
        
        fitness_func = self.fitness_functions[func_name]
        
        # Calculate fitness using selected function
        fitness_score = fitness_func(evaluation_data)
        
        # Apply normalization if enabled
        if self.config['normalize_scores']:
            fitness_score = self._normalize_fitness_score(fitness_score)
        
        # Apply thresholds
        fitness_score = max(self.config['min_fitness_threshold'], 
                           min(self.config['max_fitness_threshold'], fitness_score))
        
        return fitness_score
    
    def get_fitness_breakdown(self, evaluation_data: Dict[str, Any], 
                             fitness_function: Optional[str] = None) -> Dict[str, Any]:
        """
        Get detailed breakdown of fitness calculation.
        
        Args:
            evaluation_data (Dict[str, Any]): Evaluation data
            fitness_function (str, optional): Name of fitness function to use
            
        Returns:
            Dict[str, Any]: Detailed fitness breakdown
        """
        if not self.config['enable_breakdown']:
            return {'fitness_score': self.calculate_fitness(evaluation_data, fitness_function)}
        
        # Calculate individual components
        success_score = self.compute_success_score(evaluation_data)
        performance_score = self.compute_performance_score(evaluation_data)
        novelty_score = evaluation_data.get('novelty_score', 0.0)
        quality_score = self.compute_quality_score(evaluation_data)
        
        # Get experiment type for weight adjustments
        experiment_type = evaluation_data.get('experiment_type', 'unknown')
        weights = self._get_experiment_weights(experiment_type)
        
        # Calculate weighted components
        weighted_success = weights['success_weight'] * success_score
        weighted_performance = weights['performance_weight'] * performance_score
        weighted_novelty = weights['novelty_weight'] * novelty_score
        weighted_quality = weights['quality_weight'] * quality_score
        
        # Calculate total fitness
        total_fitness = weighted_success + weighted_performance + weighted_novelty + weighted_quality
        
        breakdown = {
            'fitness_score': total_fitness,
            'components': {
                'success_score': success_score,
                'performance_score': performance_score,
                'novelty_score': novelty_score,
                'quality_score': quality_score
            },
            'weights': weights,
            'weighted_components': {
                'weighted_success': weighted_success,
                'weighted_performance': weighted_performance,
                'weighted_novelty': weighted_novelty,
                'weighted_quality': weighted_quality
            },
            'experiment_type': experiment_type,
            'fitness_function': fitness_function or 'default'
        }
        
        return breakdown
    
    def compute_success_score(self, evaluation_data: Dict[str, Any]) -> float:
        """
        Compute success component of fitness.
        
        Args:
            evaluation_data (Dict[str, Any]): Evaluation data
            
        Returns:
            float: Success score (0.0 to 1.0)
        """
        execution_metrics = evaluation_data.get('execution_metrics', {})
        
        # Base success score
        success = execution_metrics.get('success', False)
        base_score = 1.0 if success else 0.0
        
        # Adjust for execution validity
        execution_valid = execution_metrics.get('execution_valid', False)
        if not execution_valid:
            base_score *= 0.5
        
        # Adjust for timeout
        timeout_occurred = execution_metrics.get('timeout_occurred', False)
        if timeout_occurred:
            base_score *= 0.3
        
        # Adjust for error type
        error_type = execution_metrics.get('error_type')
        if error_type:
            error_penalties = {
                'timeout': 0.1,
                'memory': 0.2,
                'syntax': 0.0,  # Syntax errors get no penalty (expected for some experiments)
                'import': 0.0,  # Import errors get no penalty (expected for some experiments)
                'attribute': 0.3,
                'type': 0.3,
                'runtime': 0.4
            }
            penalty = error_penalties.get(error_type, 0.5)
            base_score *= (1.0 - penalty)
        
        return max(0.0, min(1.0, base_score))
    
    def compute_performance_score(self, evaluation_data: Dict[str, Any]) -> float:
        """
        Compute performance component of fitness.
        
        Args:
            evaluation_data (Dict[str, Any]): Evaluation data
            
        Returns:
            float: Performance score (0.0 to 1.0)
        """
        performance_metrics = evaluation_data.get('performance_metrics', {})
        experiment_type = evaluation_data.get('experiment_type', 'unknown')
        
        if not performance_metrics:
            return 0.0
        
        # Type-specific performance scoring
        if experiment_type == 'neural_network':
            return self._compute_neural_network_performance(performance_metrics)
        elif experiment_type == 'agent':
            return self._compute_agent_performance(performance_metrics)
        elif experiment_type == 'simulation':
            return self._compute_simulation_performance(performance_metrics)
        else:
            return self._compute_generic_performance(performance_metrics)
    
    def compute_quality_score(self, evaluation_data: Dict[str, Any]) -> float:
        """
        Compute quality component of fitness.
        
        Args:
            evaluation_data (Dict[str, Any]): Evaluation data
            
        Returns:
            float: Quality score (0.0 to 1.0)
        """
        output_validation = evaluation_data.get('output_validation', {})
        derived_metrics = evaluation_data.get('derived_metrics', {})
        
        quality_score = 0.0
        
        # Output validity
        if output_validation.get('output_valid', False):
            quality_score += 0.3
        
        # Expected content
        if output_validation.get('expected_content', False):
            quality_score += 0.2
        
        # Format validity
        if output_validation.get('format_valid', False):
            quality_score += 0.2
        
        # Metrics completeness
        if output_validation.get('has_metrics', False):
            quality_score += 0.2
        
        # Derived quality metrics
        if derived_metrics:
            quality_score += derived_metrics.get('quality_score', 0.0) * 0.1
        
        return min(1.0, quality_score)
    
    def register_fitness_function(self, name: str, function: Callable[[Dict[str, Any]], float]) -> None:
        """
        Register a custom fitness function.
        
        Args:
            name (str): Name of the fitness function
            function (Callable): Fitness function that takes evaluation_data and returns float
        """
        self.fitness_functions[name] = function
    
    def get_available_fitness_functions(self) -> List[str]:
        """
        Get list of available fitness functions.
        
        Returns:
            List[str]: List of fitness function names
        """
        return list(self.fitness_functions.keys())
    
    def _default_fitness_function(self, evaluation_data: Dict[str, Any]) -> float:
        """Default fitness function using weighted components."""
        success_score = self.compute_success_score(evaluation_data)
        performance_score = self.compute_performance_score(evaluation_data)
        novelty_score = evaluation_data.get('novelty_score', 0.0)
        quality_score = self.compute_quality_score(evaluation_data)
        
        experiment_type = evaluation_data.get('experiment_type', 'unknown')
        weights = self._get_experiment_weights(experiment_type)
        
        fitness = (
            weights['success_weight'] * success_score +
            weights['performance_weight'] * performance_score +
            weights['novelty_weight'] * novelty_score +
            weights['quality_weight'] * quality_score
        )
        
        return fitness
    
    def _performance_focused_function(self, evaluation_data: Dict[str, Any]) -> float:
        """Performance-focused fitness function."""
        success_score = self.compute_success_score(evaluation_data)
        performance_score = self.compute_performance_score(evaluation_data)
        novelty_score = evaluation_data.get('novelty_score', 0.0)
        quality_score = self.compute_quality_score(evaluation_data)
        
        # Higher weight on performance
        fitness = (
            0.2 * success_score +
            0.6 * performance_score +
            0.1 * novelty_score +
            0.1 * quality_score
        )
        
        return fitness
    
    def _novelty_focused_function(self, evaluation_data: Dict[str, Any]) -> float:
        """Novelty-focused fitness function."""
        success_score = self.compute_success_score(evaluation_data)
        performance_score = self.compute_performance_score(evaluation_data)
        novelty_score = evaluation_data.get('novelty_score', 0.0)
        quality_score = self.compute_quality_score(evaluation_data)
        
        # Higher weight on novelty
        fitness = (
            0.2 * success_score +
            0.2 * performance_score +
            0.5 * novelty_score +
            0.1 * quality_score
        )
        
        return fitness
    
    def _balanced_function(self, evaluation_data: Dict[str, Any]) -> float:
        """Balanced fitness function with equal weights."""
        success_score = self.compute_success_score(evaluation_data)
        performance_score = self.compute_performance_score(evaluation_data)
        novelty_score = evaluation_data.get('novelty_score', 0.0)
        quality_score = self.compute_quality_score(evaluation_data)
        
        # Equal weights
        fitness = 0.25 * (success_score + performance_score + novelty_score + quality_score)
        
        return fitness
    
    def _conservative_function(self, evaluation_data: Dict[str, Any]) -> float:
        """Conservative fitness function emphasizing success and quality."""
        success_score = self.compute_success_score(evaluation_data)
        performance_score = self.compute_performance_score(evaluation_data)
        novelty_score = evaluation_data.get('novelty_score', 0.0)
        quality_score = self.compute_quality_score(evaluation_data)
        
        # Higher weight on success and quality
        fitness = (
            0.5 * success_score +
            0.2 * performance_score +
            0.1 * novelty_score +
            0.2 * quality_score
        )
        
        return fitness
    
    def _compute_neural_network_performance(self, metrics: Dict[str, Any]) -> float:
        """Compute performance score for neural network experiments."""
        score = 0.0
        
        # Accuracy-based scoring
        accuracy = metrics.get('final_train_accuracy', 0.0)
        if accuracy > 0:
            # Normalize accuracy to [0, 1] (assuming 0-100% range)
            normalized_accuracy = min(1.0, accuracy / 100.0)
            score += normalized_accuracy * 0.6
        
        # Loss-based scoring
        loss = metrics.get('final_loss', float('inf'))
        if loss < float('inf'):
            # Lower loss is better (inverse relationship)
            normalized_loss = max(0.0, 1.0 - min(1.0, loss / 10.0))
            score += normalized_loss * 0.3
        
        # Efficiency scoring
        epochs = metrics.get('epochs', 0)
        if epochs > 0:
            # Fewer epochs for same performance is better
            normalized_epochs = max(0.0, 1.0 - min(1.0, epochs / 50.0))
            score += normalized_epochs * 0.1
        
        return min(1.0, score)
    
    def _compute_agent_performance(self, metrics: Dict[str, Any]) -> float:
        """Compute performance score for agent experiments."""
        score = 0.0
        
        # Score-based scoring
        agent_score = metrics.get('score', 0.0)
        if agent_score > 0:
            # Normalize score to [0, 1] (assuming 0-100 range)
            normalized_score = min(1.0, agent_score / 100.0)
            score += normalized_score * 0.5
        
        # Success rate scoring
        success_rate = metrics.get('success_rate', 0.0)
        if success_rate > 0:
            score += success_rate * 0.3
        
        # Steps efficiency
        steps = metrics.get('steps', 0)
        if steps > 0:
            # Fewer steps for same performance is better
            normalized_steps = max(0.0, 1.0 - min(1.0, steps / 100.0))
            score += normalized_steps * 0.2
        
        return min(1.0, score)
    
    def _compute_simulation_performance(self, metrics: Dict[str, Any]) -> float:
        """Compute performance score for simulation experiments."""
        score = 0.0
        
        # Stability scoring
        stability = metrics.get('stability', 0.0)
        if stability > 0:
            score += stability * 0.6
        
        # Population scoring
        population = metrics.get('population', 0)
        if population > 0:
            # Higher population is generally better (up to a point)
            normalized_population = min(1.0, population / 1000.0)
            score += normalized_population * 0.2
        
        # Generations efficiency
        generations = metrics.get('generations', 0)
        if generations > 0:
            # More generations can be good (shows persistence)
            normalized_generations = min(1.0, generations / 100.0)
            score += normalized_generations * 0.2
        
        return min(1.0, score)
    
    def _compute_generic_performance(self, metrics: Dict[str, Any]) -> float:
        """Compute performance score for generic experiments."""
        if not metrics:
            return 0.0
        
        # Count valid metrics
        valid_metrics = 0
        total_metrics = len(metrics)
        
        for key, value in metrics.items():
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                if not (isinstance(value, float) and (value != value)):  # Not NaN
                    valid_metrics += 1
        
        if total_metrics == 0:
            return 0.0
        
        # Base score on metric completeness
        completeness_score = valid_metrics / total_metrics
        
        # Add bonus for having multiple metrics
        diversity_bonus = min(0.2, total_metrics / 10.0)
        
        return min(1.0, completeness_score + diversity_bonus)
    
    def _get_experiment_weights(self, experiment_type: str) -> Dict[str, float]:
        """Get weights for specific experiment type."""
        base_weights = {
            'success_weight': self.config['success_weight'],
            'performance_weight': self.config['performance_weight'],
            'novelty_weight': self.config['novelty_weight'],
            'quality_weight': self.config['quality_weight']
        }
        
        # Apply type-specific adjustments
        type_weights = self.config['experiment_type_weights'].get(experiment_type, {})
        adjusted_weights = {**base_weights, **type_weights}
        
        # Normalize weights to sum to 1.0
        total_weight = sum(adjusted_weights.values())
        if total_weight > 0:
            for key in adjusted_weights:
                adjusted_weights[key] /= total_weight
        
        return adjusted_weights
    
    def _normalize_fitness_score(self, score: float) -> float:
        """Normalize fitness score to [0, 1] range."""
        # Apply sigmoid normalization for better distribution
        if score <= 0:
            return 0.0
        
        # Sigmoid function: 1 / (1 + e^(-k*(x-0.5)))
        k = 10.0  # Steepness parameter
        normalized = 1.0 / (1.0 + math.exp(-k * (score - 0.5)))
        
        return normalized
