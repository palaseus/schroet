"""
PriorityScheduler Module for Layer 4 Scheduler & Orchestrator

This module provides intelligent prioritization of experiments based on:
- Fitness scores from Layer 3 evaluation results
- Novelty scores for exploration vs exploitation
- Resource requirements and efficiency
- Job age to prevent starvation
- Multiple prioritization strategies

Key Features:
- Multiple prioritization strategies: balanced, fitness_focused, novelty_focused, resource_efficient
- Resource estimation for experiments
- Dynamic re-prioritization based on evaluation feedback
- Priority breakdown for transparency
- Configurable weights and parameters
"""

import time
import math
from typing import Dict, Any, List, Optional, Union, Tuple
from datetime import datetime
from enum import Enum


class PriorityStrategy(Enum):
    """Priority calculation strategies."""
    BALANCED = "balanced"
    FITNESS_FOCUSED = "fitness_focused"
    NOVELTY_FOCUSED = "novelty_focused"
    RESOURCE_EFFICIENT = "resource_efficient"


class PriorityScheduler:
    """
    Intelligent priority scheduler for experiment execution.
    
    This class computes priority scores for experiments based on multiple
    factors including fitness, novelty, resource requirements, and age.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the PriorityScheduler.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        
        # Default configuration
        self.default_config = {
            'default_strategy': PriorityStrategy.BALANCED.value,
            'balanced_weights': {
                'fitness_score': 0.4,
                'novelty_score': 0.3,
                'resource_efficiency': 0.2,
                'age_factor': 0.1
            },
            'fitness_focused_weights': {
                'fitness_score': 0.7,
                'novelty_score': 0.1,
                'resource_efficiency': 0.1,
                'age_factor': 0.1
            },
            'novelty_focused_weights': {
                'fitness_score': 0.1,
                'novelty_score': 0.7,
                'resource_efficiency': 0.1,
                'age_factor': 0.1
            },
            'resource_efficient_weights': {
                'fitness_score': 0.2,
                'novelty_score': 0.2,
                'resource_efficiency': 0.5,
                'age_factor': 0.1
            },
            'max_age_factor': 0.2,  # Maximum age boost
            'age_decay_rate': 0.1,  # How quickly age factor increases
            'resource_estimation': {
                'neural_network': {'time_estimate': 30, 'memory_estimate': 50},
                'agent': {'time_estimate': 20, 'memory_estimate': 30},
                'simulation': {'time_estimate': 15, 'memory_estimate': 25},
                'default': {'time_estimate': 25, 'memory_estimate': 40}
            },
            'enable_priority_caching': True,
            'priority_cache_size': 1000
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Priority cache for performance
        self.priority_cache = {} if self.config['enable_priority_caching'] else None
    
    def compute_priority(self, experiment: Dict[str, Any], 
                        evaluation: Optional[Dict[str, Any]] = None,
                        strategy: Optional[Union[str, PriorityStrategy]] = None) -> float:
        """
        Compute priority score for an experiment.
        
        Args:
            experiment (Dict[str, Any]): Experiment object
            evaluation (Dict[str, Any], optional): Evaluation result from Layer 3
            strategy (Union[str, PriorityStrategy], optional): Priority strategy
            
        Returns:
            float: Priority score (0.0 to 1.0)
        """
        # Use default strategy if not specified
        if strategy is None:
            strategy = self.config['default_strategy']
        
        # Convert string to enum if needed
        if isinstance(strategy, str):
            try:
                strategy = PriorityStrategy(strategy.lower())
            except ValueError:
                strategy = PriorityStrategy.BALANCED
        
        # Check cache first
        cache_key = None
        if self.priority_cache is not None:
            cache_key = self._get_cache_key(experiment, evaluation, strategy)
            if cache_key in self.priority_cache:
                return self.priority_cache[cache_key]
        
        # Get weights for strategy
        weights = self._get_strategy_weights(strategy)
        
        # Extract scores
        fitness_score = self._extract_fitness_score(evaluation)
        novelty_score = self._extract_novelty_score(evaluation)
        resource_efficiency = self._compute_resource_efficiency(experiment)
        age_factor = self._compute_age_factor(experiment)
        
        # Compute weighted priority
        priority = (
            weights['fitness_score'] * fitness_score +
            weights['novelty_score'] * novelty_score +
            weights['resource_efficiency'] * resource_efficiency +
            weights['age_factor'] * age_factor
        )
        
        # Ensure priority is in valid range
        priority = max(0.0, min(1.0, priority))
        
        # Cache result
        if self.priority_cache is not None and cache_key:
            if len(self.priority_cache) < self.config['priority_cache_size']:
                self.priority_cache[cache_key] = priority
        
        return priority
    
    def estimate_resources(self, experiment: Dict[str, Any]) -> Dict[str, float]:
        """
        Estimate resource requirements for an experiment.
        
        Args:
            experiment (Dict[str, Any]): Experiment object
            
        Returns:
            Dict[str, float]: Resource estimates with keys 'time_estimate' and 'memory_estimate'
        """
        if experiment is None:
            experiment_type = 'default'
        else:
            experiment_type = experiment.get('experiment_type', 'default')
        
        # Get base estimates for experiment type
        base_estimates = self.config['resource_estimation'].get(
            experiment_type, 
            self.config['resource_estimation']['default']
        )
        
        time_estimate = base_estimates['time_estimate']
        memory_estimate = base_estimates['memory_estimate']
        
        # Adjust estimates based on experiment complexity
        complexity_factor = self._estimate_complexity(experiment)
        
        time_estimate *= complexity_factor
        memory_estimate *= complexity_factor
        
        return {
            'time_estimate': time_estimate,
            'memory_estimate': memory_estimate
        }
    
    def select_next_jobs(self, jobs: List[Dict[str, Any]], 
                        available_resources: Dict[str, float],
                        max_jobs: int = 1,
                        strategy: Optional[Union[str, PriorityStrategy]] = None) -> List[str]:
        """
        Select next jobs to run based on priority and available resources.
        
        Args:
            jobs (List[Dict[str, Any]]): List of job objects
            available_resources (Dict[str, float]): Available resources
            max_jobs (int): Maximum number of jobs to select
            strategy (Union[str, PriorityStrategy], optional): Priority strategy
            
        Returns:
            List[str]: List of selected job IDs
        """
        if not jobs:
            return []
        
        # Filter to pending jobs only
        pending_jobs = [job for job in jobs if job.get('status') == 'PENDING']
        
        if not pending_jobs:
            return []
        
        # Compute priorities for all pending jobs
        job_priorities = []
        for job in pending_jobs:
            priority = self.compute_priority(
                job.get('experiment', {}),
                job.get('result'),
                strategy
            )
            
            # Check resource constraints
            if self._can_run_job(job, available_resources):
                job_priorities.append((job['job_id'], priority, job))
        
        # Sort by priority (highest first)
        job_priorities.sort(key=lambda x: x[1], reverse=True)
        
        # Select top jobs up to max_jobs
        selected_jobs = []
        remaining_resources = available_resources.copy()
        
        for job_id, priority, job in job_priorities[:max_jobs]:
            if self._can_run_job(job, remaining_resources):
                selected_jobs.append(job_id)
                # Update remaining resources
                resources = self.estimate_resources(job.get('experiment', {}))
                remaining_resources['time_estimate'] -= resources['time_estimate']
                remaining_resources['memory_estimate'] -= resources['memory_estimate']
        
        return selected_jobs
    
    def recompute_priorities(self, jobs: List[Dict[str, Any]], 
                           strategy: Optional[Union[str, PriorityStrategy]] = None) -> Dict[str, float]:
        """
        Recompute priorities for a list of jobs.
        
        Args:
            jobs (List[Dict[str, Any]]): List of job objects
            strategy (Union[str, PriorityStrategy], optional): Priority strategy
            
        Returns:
            Dict[str, float]: Dictionary mapping job IDs to priority scores
        """
        priorities = {}
        
        for job in jobs:
            if job.get('status') == 'PENDING':
                priority = self.compute_priority(
                    job.get('experiment', {}),
                    job.get('result'),
                    strategy
                )
                priorities[job['job_id']] = priority
        
        return priorities
    
    def get_priority_breakdown(self, experiment: Dict[str, Any],
                             evaluation: Optional[Dict[str, Any]] = None,
                             strategy: Optional[Union[str, PriorityStrategy]] = None) -> Dict[str, Any]:
        """
        Get detailed breakdown of priority calculation.
        
        Args:
            experiment (Dict[str, Any]): Experiment object
            evaluation (Dict[str, Any], optional): Evaluation result
            strategy (Union[str, PriorityStrategy], optional): Priority strategy
            
        Returns:
            Dict[str, Any]: Priority breakdown with individual components
        """
        # Use default strategy if not specified
        if strategy is None:
            strategy = self.config['default_strategy']
        
        if isinstance(strategy, str):
            try:
                strategy = PriorityStrategy(strategy.lower())
            except ValueError:
                strategy = PriorityStrategy.BALANCED
        
        # Get weights
        weights = self._get_strategy_weights(strategy)
        
        # Extract individual components
        fitness_score = self._extract_fitness_score(evaluation)
        novelty_score = self._extract_novelty_score(evaluation)
        resource_efficiency = self._compute_resource_efficiency(experiment)
        age_factor = self._compute_age_factor(experiment)
        
        # Compute weighted components
        fitness_component = weights['fitness_score'] * fitness_score
        novelty_component = weights['novelty_score'] * novelty_score
        resource_component = weights['resource_efficiency'] * resource_efficiency
        age_component = weights['age_factor'] * age_factor
        
        total_priority = fitness_component + novelty_component + resource_component + age_component
        
        return {
            'total_priority': max(0.0, min(1.0, total_priority)),
            'strategy': strategy.value,
            'weights': weights,
            'components': {
                'fitness_score': fitness_score,
                'novelty_score': novelty_score,
                'resource_efficiency': resource_efficiency,
                'age_factor': age_factor
            },
            'weighted_components': {
                'fitness_component': fitness_component,
                'novelty_component': novelty_component,
                'resource_component': resource_component,
                'age_component': age_component
            }
        }
    
    def clear_cache(self) -> None:
        """Clear the priority cache."""
        if self.priority_cache is not None:
            self.priority_cache.clear()
    
    def _get_strategy_weights(self, strategy: PriorityStrategy) -> Dict[str, float]:
        """Get weights for a specific strategy."""
        weight_key = f"{strategy.value}_weights"
        return self.config.get(weight_key, self.config['balanced_weights'])
    
    def _extract_fitness_score(self, evaluation: Optional[Dict[str, Any]]) -> float:
        """Extract fitness score from evaluation result."""
        if not evaluation:
            return 0.5  # Default neutral score
        
        # Try different possible keys for fitness score
        fitness_score = evaluation.get('fitness_score', 0.0)
        
        # If not found, try to extract from metrics evaluation
        if fitness_score == 0.0:
            metrics_eval = evaluation.get('metrics_evaluation', {})
            fitness_score = metrics_eval.get('fitness_score', 0.0)
        
        return max(0.0, min(1.0, fitness_score))
    
    def _extract_novelty_score(self, evaluation: Optional[Dict[str, Any]]) -> float:
        """Extract novelty score from evaluation result."""
        if not evaluation:
            return 0.5  # Default neutral score
        
        # Try different possible keys for novelty score
        novelty_score = evaluation.get('novelty_score', 0.0)
        
        # If not found, try to extract from metrics evaluation
        if novelty_score == 0.0:
            metrics_eval = evaluation.get('metrics_evaluation', {})
            novelty_score = metrics_eval.get('novelty_score', 0.0)
        
        return max(0.0, min(1.0, novelty_score))
    
    def _compute_resource_efficiency(self, experiment: Dict[str, Any]) -> float:
        """Compute resource efficiency score (higher is better)."""
        resources = self.estimate_resources(experiment)
        
        # Normalize resource usage (lower usage = higher efficiency)
        time_efficiency = max(0.0, 1.0 - (resources['time_estimate'] / 120.0))  # Normalize to 2 minutes
        memory_efficiency = max(0.0, 1.0 - (resources['memory_estimate'] / 200.0))  # Normalize to 200MB
        
        # Average efficiency
        return (time_efficiency + memory_efficiency) / 2.0
    
    def _compute_age_factor(self, experiment: Dict[str, Any]) -> float:
        """Compute age factor to prevent job starvation."""
        if experiment is None:
            return 0.0
        
        # Get submission time from experiment metadata or use current time
        submission_time = experiment.get('submission_time')
        if not submission_time:
            return 0.0
        
        try:
            if isinstance(submission_time, str):
                submission_dt = datetime.fromisoformat(submission_time)
            else:
                submission_dt = submission_time
            
            # Calculate age in hours
            age_hours = (datetime.now() - submission_dt).total_seconds() / 3600.0
            
            # Apply exponential decay with maximum boost
            max_age_factor = self.config['max_age_factor']
            decay_rate = self.config['age_decay_rate']
            
            age_factor = max_age_factor * (1.0 - math.exp(-decay_rate * age_hours))
            
            return min(max_age_factor, age_factor)
        except (ValueError, TypeError):
            return 0.0
    
    def _estimate_complexity(self, experiment: Dict[str, Any]) -> float:
        """Estimate experiment complexity factor."""
        if experiment is None:
            return 1.0
        
        complexity = 1.0
        
        # Check experiment type
        experiment_type = experiment.get('experiment_type', 'default')
        if experiment_type == 'neural_network':
            complexity *= 1.2
        elif experiment_type == 'agent':
            complexity *= 1.1
        elif experiment_type == 'simulation':
            complexity *= 1.0
        
        # Check code length (rough complexity indicator)
        code = experiment.get('code', '')
        if len(code) > 1000:
            complexity *= 1.1
        elif len(code) > 5000:
            complexity *= 1.2
        
        # Check parameters complexity
        parameters = experiment.get('parameters', {})
        if len(parameters) > 10:
            complexity *= 1.1
        
        return complexity
    
    def _can_run_job(self, job: Dict[str, Any], available_resources: Dict[str, float]) -> bool:
        """Check if job can run with available resources."""
        resources = self.estimate_resources(job.get('experiment', {}))
        
        return (
            available_resources.get('time_estimate', 0) >= resources['time_estimate'] and
            available_resources.get('memory_estimate', 0) >= resources['memory_estimate']
        )
    
    def _get_cache_key(self, experiment: Dict[str, Any], 
                      evaluation: Optional[Dict[str, Any]], 
                      strategy: PriorityStrategy) -> str:
        """Generate cache key for priority calculation."""
        if experiment is None:
            experiment_id = 'none'
        else:
            experiment_id = experiment.get('experiment_id', 'unknown')
        fitness_score = self._extract_fitness_score(evaluation)
        novelty_score = self._extract_novelty_score(evaluation)
        
        return f"{experiment_id}_{strategy.value}_{fitness_score:.3f}_{novelty_score:.3f}"
