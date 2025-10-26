"""
Outcome Simulator Module for Layer 8: Strategic Meta-Synthesis Engine

This module provides predictive modeling capabilities for strategy change impact
assessment, enabling the system to simulate potential outcomes before implementing
strategic adjustments.

Key Features:
- Heuristic simulation using historical data patterns (fast, simple)
- Monte Carlo simulation for probabilistic outcome modeling (comprehensive)
- Confidence intervals based on historical variance
- Performance impact estimation (accuracy, diversity, stability, novelty)
- Integration with Layer 6 archives for historical data
"""

import os
import json
import glob
import tarfile
import tempfile
import logging
import statistics
import random
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime
from abc import ABC, abstractmethod
import numpy as np


class OutcomeSimulator(ABC):
    """
    Abstract base class for outcome simulators.
    
    Defines the interface for simulating the impact of strategic changes
    on system performance.
    """
    
    @abstractmethod
    def simulate(self, strategy: Dict[str, Any], historical_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Simulate the outcome of a strategy.
        
        Args:
            strategy (Dict[str, Any]): Strategy to simulate
            historical_data (List[Dict[str, Any]]): Historical experiment data
            
        Returns:
            Dict[str, Any]: Simulation results with predictions and confidence
        """
        pass


class HeuristicSimulator(OutcomeSimulator):
    """
    Fast heuristic simulator using pattern-based predictions.
    
    Uses historical data patterns to estimate the impact of strategic changes
    without complex probabilistic modeling.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Heuristic Simulator.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.default_config = {
            'historical_data_window': 5,
            'confidence_level': 0.95,
            'pattern_threshold': 0.7,
            'trend_weight': 0.3,
            'correlation_weight': 0.7
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        self.logger.info("HeuristicSimulator initialized")
    
    def simulate(self, strategy: Dict[str, Any], historical_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Simulate strategy outcome using heuristic patterns.
        
        Args:
            strategy (Dict[str, Any]): Strategy to simulate
            historical_data (List[Dict[str, Any]]): Historical experiment data
            
        Returns:
            Dict[str, Any]: Simulation results
        """
        try:
            # Extract historical patterns
            patterns = self._extract_patterns(historical_data)
            
            # Analyze strategy impact
            impact_analysis = self._analyze_strategy_impact(strategy, patterns)
            
            # Generate predictions
            predictions = self._generate_predictions(impact_analysis, patterns)
            
            # Calculate confidence intervals
            confidence_intervals = self._calculate_confidence_intervals(predictions, patterns)
            
            results = {
                'simulation_type': 'heuristic',
                'strategy': strategy,
                'predictions': predictions,
                'confidence_intervals': confidence_intervals,
                'patterns_used': len(patterns),
                'confidence_score': self._calculate_overall_confidence(predictions, patterns),
                'simulation_timestamp': datetime.now().isoformat()
            }
            
            self.logger.info(f"Heuristic simulation completed: {len(predictions)} predictions generated")
            return results
            
        except Exception as e:
            self.logger.error(f"Heuristic simulation failed: {e}")
            return {
                'simulation_type': 'heuristic',
                'error': str(e),
                'success': False
            }
    
    def _extract_patterns(self, historical_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract patterns from historical data."""
        patterns = []
        
        if not historical_data:
            return patterns
        
        # Extract performance trends
        performance_trends = self._extract_performance_trends(historical_data)
        patterns.extend(performance_trends)
        
        # Extract parameter correlations
        parameter_correlations = self._extract_parameter_correlations(historical_data)
        patterns.extend(parameter_correlations)
        
        # Extract success patterns
        success_patterns = self._extract_success_patterns(historical_data)
        patterns.extend(success_patterns)
        
        return patterns
    
    def _extract_performance_trends(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract performance trends from historical data."""
        trends = []
        
        # Group by time periods
        time_groups = self._group_by_time_periods(data)
        
        for period, experiments in time_groups.items():
            if len(experiments) < 3:  # Need minimum data for trend analysis
                continue
            
            # Calculate average metrics
            avg_fitness = statistics.mean([exp.get('fitness', 0) for exp in experiments])
            avg_novelty = statistics.mean([exp.get('novelty', 0) for exp in experiments])
            success_rate = sum(1 for exp in experiments if exp.get('success', False)) / len(experiments)
            
            trends.append({
                'type': 'performance_trend',
                'period': period,
                'avg_fitness': avg_fitness,
                'avg_novelty': avg_novelty,
                'success_rate': success_rate,
                'sample_size': len(experiments)
            })
        
        return trends
    
    def _extract_parameter_correlations(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract parameter-performance correlations."""
        correlations = []
        
        # Extract parameter values and outcomes
        parameter_data = {}
        for exp in data:
            params = exp.get('parameters', {})
            for param, value in params.items():
                if param not in parameter_data:
                    parameter_data[param] = []
                parameter_data[param].append({
                    'value': value,
                    'fitness': exp.get('fitness', 0),
                    'novelty': exp.get('novelty', 0),
                    'success': exp.get('success', False)
                })
        
        # Calculate correlations for each parameter
        for param, values in parameter_data.items():
            if len(values) < 5:  # Need minimum data for correlation
                continue
            
            # Simple correlation calculation
            fitness_correlation = self._calculate_correlation(
                [v['value'] for v in values],
                [v['fitness'] for v in values]
            )
            
            novelty_correlation = self._calculate_correlation(
                [v['value'] for v in values],
                [v['novelty'] for v in values]
            )
            
            if abs(fitness_correlation) > 0.3 or abs(novelty_correlation) > 0.3:
                correlations.append({
                    'type': 'parameter_correlation',
                    'parameter': param,
                    'fitness_correlation': fitness_correlation,
                    'novelty_correlation': novelty_correlation,
                    'sample_size': len(values)
                })
        
        return correlations
    
    def _extract_success_patterns(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract patterns that lead to success."""
        patterns = []
        
        # Group successful vs unsuccessful experiments
        successful = [exp for exp in data if exp.get('success', False)]
        unsuccessful = [exp for exp in data if not exp.get('success', False)]
        
        if len(successful) < 3 or len(unsuccessful) < 3:
            return patterns
        
        # Find common characteristics of successful experiments
        success_characteristics = self._find_common_characteristics(successful)
        failure_characteristics = self._find_common_characteristics(unsuccessful)
        
        patterns.append({
            'type': 'success_pattern',
            'successful_count': len(successful),
            'unsuccessful_count': len(unsuccessful),
            'success_characteristics': success_characteristics,
            'failure_characteristics': failure_characteristics
        })
        
        return patterns
    
    def _group_by_time_periods(self, data: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Group experiments by time periods."""
        groups = {}
        
        for exp in data:
            timestamp = exp.get('timestamp', '')
            if timestamp:
                # Group by day (simplified)
                day = timestamp.split('T')[0]
                if day not in groups:
                    groups[day] = []
                groups[day].append(exp)
        
        return groups
    
    def _calculate_correlation(self, x_values: List[float], y_values: List[float]) -> float:
        """Calculate simple correlation coefficient."""
        if len(x_values) != len(y_values) or len(x_values) < 2:
            return 0.0
        
        try:
            # Convert to numpy arrays for easier calculation
            x = np.array(x_values)
            y = np.array(y_values)
            
            # Calculate correlation coefficient
            correlation = np.corrcoef(x, y)[0, 1]
            return float(correlation) if not np.isnan(correlation) else 0.0
            
        except Exception:
            return 0.0
    
    def _find_common_characteristics(self, experiments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Find common characteristics in a group of experiments."""
        characteristics = {}
        
        if not experiments:
            return characteristics
        
        # Analyze parameter ranges
        param_ranges = {}
        for exp in experiments:
            params = exp.get('parameters', {})
            for param, value in params.items():
                if param not in param_ranges:
                    param_ranges[param] = []
                param_ranges[param].append(value)
        
        # Calculate statistics for each parameter
        for param, values in param_ranges.items():
            if len(values) > 1:
                characteristics[param] = {
                    'min': min(values),
                    'max': max(values),
                    'mean': statistics.mean(values),
                    'median': statistics.median(values)
                }
        
        return characteristics
    
    def _analyze_strategy_impact(self, strategy: Dict[str, Any], patterns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze the potential impact of a strategy based on patterns."""
        impact = {
            'fitness_change': 0.0,
            'novelty_change': 0.0,
            'stability_change': 0.0,
            'diversity_change': 0.0,
            'confidence': 0.0
        }
        
        # Analyze each policy change in the strategy
        policy_changes = strategy.get('policy_changes', [])
        
        for change in policy_changes:
            layer = change.get('layer')
            parameter = change.get('parameter')
            new_value = change.get('new_value')
            
            # Find relevant patterns
            relevant_patterns = [p for p in patterns if self._is_pattern_relevant(p, layer, parameter)]
            
            # Estimate impact based on patterns
            for pattern in relevant_patterns:
                pattern_impact = self._estimate_pattern_impact(pattern, change)
                impact['fitness_change'] += pattern_impact.get('fitness', 0)
                impact['novelty_change'] += pattern_impact.get('novelty', 0)
                impact['stability_change'] += pattern_impact.get('stability', 0)
                impact['diversity_change'] += pattern_impact.get('diversity', 0)
        
        # Calculate overall confidence based on pattern strength
        impact['confidence'] = self._calculate_impact_confidence(impact, patterns)
        
        return impact
    
    def _is_pattern_relevant(self, pattern: Dict[str, Any], layer: str, parameter: str) -> bool:
        """Check if a pattern is relevant to a specific layer/parameter change."""
        if pattern['type'] == 'parameter_correlation':
            return pattern['parameter'] == parameter
        elif pattern['type'] == 'success_pattern':
            return True  # Success patterns are generally relevant
        elif pattern['type'] == 'performance_trend':
            return True  # Performance trends are generally relevant
        
        return False
    
    def _estimate_pattern_impact(self, pattern: Dict[str, Any], change: Dict[str, Any]) -> Dict[str, float]:
        """Estimate the impact of a change based on a pattern."""
        impact = {'fitness': 0.0, 'novelty': 0.0, 'stability': 0.0, 'diversity': 0.0}
        
        if pattern['type'] == 'parameter_correlation':
            # Use correlation to estimate impact
            fitness_corr = pattern.get('fitness_correlation', 0)
            novelty_corr = pattern.get('novelty_correlation', 0)
            
            # Estimate change magnitude (simplified)
            change_magnitude = 0.1  # Placeholder
            
            impact['fitness'] = fitness_corr * change_magnitude
            impact['novelty'] = novelty_corr * change_magnitude
        
        elif pattern['type'] == 'success_pattern':
            # Use success patterns to estimate impact
            success_rate = pattern.get('successful_count', 0) / (
                pattern.get('successful_count', 0) + pattern.get('unsuccessful_count', 1)
            )
            
            # Higher success rate suggests positive impact
            impact['fitness'] = (success_rate - 0.5) * 0.2
            impact['novelty'] = (success_rate - 0.5) * 0.1
        
        return impact
    
    def _calculate_impact_confidence(self, impact: Dict[str, float], patterns: List[Dict[str, Any]]) -> float:
        """Calculate confidence in impact estimation."""
        if not patterns:
            return 0.0
        
        # Base confidence on pattern strength and sample sizes
        total_confidence = 0.0
        total_weight = 0.0
        
        for pattern in patterns:
            weight = pattern.get('sample_size', 1)
            pattern_strength = abs(pattern.get('fitness_correlation', 0)) + abs(pattern.get('novelty_correlation', 0))
            
            confidence = min(pattern_strength * weight / 10, 1.0)  # Normalize
            total_confidence += confidence * weight
            total_weight += weight
        
        return total_confidence / total_weight if total_weight > 0 else 0.0
    
    def _generate_predictions(self, impact_analysis: Dict[str, Any], patterns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate specific predictions based on impact analysis."""
        predictions = {
            'performance_metrics': {
                'fitness': impact_analysis['fitness_change'],
                'novelty': impact_analysis['novelty_change'],
                'stability': impact_analysis['stability_change'],
                'diversity': impact_analysis['diversity_change']
            },
            'system_behavior': {
                'success_rate_change': impact_analysis['fitness_change'] * 0.5,  # Simplified
                'convergence_speed': impact_analysis['stability_change'] * 0.3,
                'exploration_efficiency': impact_analysis['novelty_change'] * 0.4
            },
            'resource_impact': {
                'cpu_usage_change': 0.0,  # Placeholder
                'memory_usage_change': 0.0,  # Placeholder
                'execution_time_change': impact_analysis['fitness_change'] * 0.1
            }
        }
        
        return predictions
    
    def _calculate_confidence_intervals(self, predictions: Dict[str, Any], patterns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate confidence intervals for predictions."""
        confidence_level = self.config['confidence_level']
        
        # Simplified confidence interval calculation
        intervals = {}
        
        for category, metrics in predictions.items():
            intervals[category] = {}
            for metric, value in metrics.items():
                # Estimate uncertainty based on pattern strength
                uncertainty = abs(value) * (1 - self._calculate_impact_confidence({'confidence': 1.0}, patterns))
                
                intervals[category][metric] = {
                    'lower': value - uncertainty,
                    'upper': value + uncertainty,
                    'confidence_level': confidence_level
                }
        
        return intervals
    
    def _calculate_overall_confidence(self, predictions: Dict[str, Any], patterns: List[Dict[str, Any]]) -> float:
        """Calculate overall confidence in the simulation."""
        if not patterns:
            return 0.0
        
        # Base confidence on pattern quality and quantity
        pattern_confidence = sum(
            min(p.get('sample_size', 1) / 10, 1.0) for p in patterns
        ) / len(patterns)
        
        # Adjust based on prediction magnitude (smaller changes are more predictable)
        prediction_magnitude = sum(
            abs(v) for category in predictions.values() 
            for v in category.values() if isinstance(v, (int, float))
        )
        
        magnitude_factor = max(0.5, 1.0 - prediction_magnitude)
        
        return min(pattern_confidence * magnitude_factor, 1.0)


class MonteCarloSimulator(OutcomeSimulator):
    """
    Probabilistic Monte Carlo simulator for comprehensive outcome modeling.
    
    Uses statistical sampling to estimate the distribution of possible outcomes
    for strategic changes.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Monte Carlo Simulator.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.default_config = {
            'iterations': 1000,
            'confidence_level': 0.95,
            'historical_data_window': 10,
            'sampling_method': 'bootstrap',
            'random_seed': 42
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Set random seed for reproducibility
        random.seed(self.config['random_seed'])
        np.random.seed(self.config['random_seed'])
        
        self.logger.info("MonteCarloSimulator initialized")
    
    def simulate(self, strategy: Dict[str, Any], historical_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Simulate strategy outcome using Monte Carlo methods.
        
        Args:
            strategy (Dict[str, Any]): Strategy to simulate
            historical_data (List[Dict[str, Any]]): Historical experiment data
            
        Returns:
            Dict[str, Any]: Simulation results
        """
        try:
            iterations = self.config['iterations']
            results = []
            
            # Run Monte Carlo iterations
            for i in range(iterations):
                iteration_result = self._run_single_iteration(strategy, historical_data)
                results.append(iteration_result)
            
            # Analyze results
            analysis = self._analyze_monte_carlo_results(results)
            
            # Generate final predictions
            predictions = self._generate_monte_carlo_predictions(analysis)
            
            # Calculate confidence intervals
            confidence_intervals = self._calculate_monte_carlo_intervals(analysis)
            
            simulation_results = {
                'simulation_type': 'monte_carlo',
                'strategy': strategy,
                'iterations': iterations,
                'predictions': predictions,
                'confidence_intervals': confidence_intervals,
                'distribution_stats': analysis,
                'confidence_score': self._calculate_monte_carlo_confidence(analysis),
                'simulation_timestamp': datetime.now().isoformat()
            }
            
            self.logger.info(f"Monte Carlo simulation completed: {iterations} iterations")
            return simulation_results
            
        except Exception as e:
            self.logger.error(f"Monte Carlo simulation failed: {e}")
            return {
                'simulation_type': 'monte_carlo',
                'error': str(e),
                'success': False
            }
    
    def _run_single_iteration(self, strategy: Dict[str, Any], historical_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Run a single Monte Carlo iteration."""
        # Sample historical data
        sampled_data = self._sample_historical_data(historical_data)
        
        # Apply strategy changes to sampled data
        modified_data = self._apply_strategy_to_data(strategy, sampled_data)
        
        # Calculate outcomes
        outcomes = self._calculate_outcomes(modified_data)
        
        return outcomes
    
    def _sample_historical_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sample historical data for Monte Carlo iteration."""
        sampling_method = self.config['sampling_method']
        
        if sampling_method == 'bootstrap':
            # Bootstrap sampling with replacement
            sample_size = min(len(data), 50)  # Limit sample size
            return random.choices(data, k=sample_size)
        
        elif sampling_method == 'random':
            # Random sampling without replacement
            sample_size = min(len(data), 50)
            return random.sample(data, sample_size)
        
        else:
            # Use all data
            return data
    
    def _apply_strategy_to_data(self, strategy: Dict[str, Any], data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply strategy changes to sampled data."""
        modified_data = []
        
        for exp in data:
            modified_exp = exp.copy()
            
            # Apply each policy change
            policy_changes = strategy.get('policy_changes', [])
            for change in policy_changes:
                layer = change.get('layer')
                parameter = change.get('parameter')
                operation = change.get('operation')
                value = change.get('value')
                
                # Modify experiment based on strategy
                modified_exp = self._apply_change_to_experiment(modified_exp, layer, parameter, operation, value)
            
            modified_data.append(modified_exp)
        
        return modified_data
    
    def _apply_change_to_experiment(self, exp: Dict[str, Any], layer: str, parameter: str, 
                                   operation: str, value: Any) -> Dict[str, Any]:
        """Apply a single change to an experiment."""
        # This is a simplified model - in practice, this would be more complex
        # For now, we'll just add some noise to simulate the change
        
        if 'fitness' in exp:
            noise_factor = random.uniform(0.9, 1.1)
            exp['fitness'] *= noise_factor
        
        if 'novelty' in exp:
            noise_factor = random.uniform(0.9, 1.1)
            exp['novelty'] *= noise_factor
        
        return exp
    
    def _calculate_outcomes(self, data: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate outcomes from modified data."""
        if not data:
            return {'fitness': 0.0, 'novelty': 0.0, 'stability': 0.0, 'diversity': 0.0}
        
        # Calculate average metrics
        fitness_values = [exp.get('fitness', 0) for exp in data]
        novelty_values = [exp.get('novelty', 0) for exp in data]
        
        outcomes = {
            'fitness': statistics.mean(fitness_values),
            'novelty': statistics.mean(novelty_values),
            'stability': 1.0 - statistics.stdev(fitness_values) if len(fitness_values) > 1 else 1.0,
            'diversity': statistics.stdev(novelty_values) if len(novelty_values) > 1 else 0.0
        }
        
        return outcomes
    
    def _analyze_monte_carlo_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze Monte Carlo simulation results."""
        analysis = {}
        
        # Extract metrics
        metrics = ['fitness', 'novelty', 'stability', 'diversity']
        
        for metric in metrics:
            values = [result.get(metric, 0) for result in results]
            
            analysis[metric] = {
                'mean': statistics.mean(values),
                'median': statistics.median(values),
                'std': statistics.stdev(values) if len(values) > 1 else 0.0,
                'min': min(values),
                'max': max(values),
                'percentile_25': np.percentile(values, 25),
                'percentile_75': np.percentile(values, 75)
            }
        
        return analysis
    
    def _generate_monte_carlo_predictions(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate predictions from Monte Carlo analysis."""
        predictions = {
            'performance_metrics': {
                metric: analysis[metric]['mean'] 
                for metric in ['fitness', 'novelty', 'stability', 'diversity']
            },
            'uncertainty': {
                metric: analysis[metric]['std'] 
                for metric in ['fitness', 'novelty', 'stability', 'diversity']
            },
            'risk_assessment': {
                'high_performance_probability': self._calculate_high_performance_probability(analysis),
                'low_performance_probability': self._calculate_low_performance_probability(analysis)
            }
        }
        
        return predictions
    
    def _calculate_high_performance_probability(self, analysis: Dict[str, Any]) -> float:
        """Calculate probability of high performance."""
        # Simplified calculation - in practice, this would be more sophisticated
        fitness_mean = analysis['fitness']['mean']
        fitness_std = analysis['fitness']['std']
        
        # Assume high performance is > mean + 0.5 * std
        threshold = fitness_mean + 0.5 * fitness_std
        
        # Estimate probability using normal distribution approximation
        if fitness_std > 0:
            z_score = (threshold - fitness_mean) / fitness_std
            # Simplified probability calculation
            probability = max(0.0, min(1.0, 0.5 - z_score * 0.1))
        else:
            probability = 0.5
        
        return probability
    
    def _calculate_low_performance_probability(self, analysis: Dict[str, Any]) -> float:
        """Calculate probability of low performance."""
        # Simplified calculation
        fitness_mean = analysis['fitness']['mean']
        fitness_std = analysis['fitness']['std']
        
        # Assume low performance is < mean - 0.5 * std
        threshold = fitness_mean - 0.5 * fitness_std
        
        if fitness_std > 0:
            z_score = (threshold - fitness_mean) / fitness_std
            probability = max(0.0, min(1.0, 0.5 + z_score * 0.1))
        else:
            probability = 0.5
        
        return probability
    
    def _calculate_monte_carlo_intervals(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate confidence intervals from Monte Carlo results."""
        confidence_level = self.config['confidence_level']
        
        intervals = {}
        
        for metric, stats in analysis.items():
            mean = stats['mean']
            std = stats['std']
            
            # Calculate confidence interval using normal approximation
            if std > 0:
                z_score = 1.96 if confidence_level == 0.95 else 2.576  # Simplified
                margin = z_score * std
                
                intervals[metric] = {
                    'lower': mean - margin,
                    'upper': mean + margin,
                    'confidence_level': confidence_level
                }
            else:
                intervals[metric] = {
                    'lower': mean,
                    'upper': mean,
                    'confidence_level': confidence_level
                }
        
        return intervals
    
    def _calculate_monte_carlo_confidence(self, analysis: Dict[str, Any]) -> float:
        """Calculate overall confidence in Monte Carlo simulation."""
        # Base confidence on iteration count and variance
        iterations = self.config['iterations']
        iteration_confidence = min(iterations / 1000, 1.0)
        
        # Calculate average coefficient of variation
        cv_values = []
        for metric, stats in analysis.items():
            if stats['mean'] != 0:
                cv = stats['std'] / abs(stats['mean'])
                cv_values.append(cv)
        
        if cv_values:
            avg_cv = statistics.mean(cv_values)
            variance_confidence = max(0.0, 1.0 - avg_cv)
        else:
            variance_confidence = 1.0
        
        # Combine confidences
        overall_confidence = (iteration_confidence + variance_confidence) / 2
        
        return overall_confidence


def load_historical_data(archive_paths: Union[str, List[str]]) -> List[Dict[str, Any]]:
    """
    Load historical experiment data from Layer 6 archives.
    
    Args:
        archive_paths (Union[str, List[str]]): Path(s) to Layer 6 archives
        
    Returns:
        List[Dict[str, Any]]: Historical experiment data
    """
    if isinstance(archive_paths, str):
        archive_paths = [archive_paths]
    
    historical_data = []
    
    for archive_path in archive_paths:
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                # Extract archive
                with tarfile.open(archive_path, 'r:gz') as tar:
                    tar.extractall(temp_dir)
                
                # Find experiments.json
                experiments_file = None
                for root, dirs, files in os.walk(temp_dir):
                    if 'experiments.json' in files:
                        experiments_file = os.path.join(root, 'experiments.json')
                        break
                
                if experiments_file:
                    with open(experiments_file, 'r') as f:
                        experiments = json.load(f)
                    
                    # Add metadata
                    for exp in experiments:
                        exp['archive_source'] = archive_path
                        exp['loaded_at'] = datetime.now().isoformat()
                    
                    historical_data.extend(experiments)
        
        except Exception as e:
            logging.getLogger(__name__).error(f"Failed to load archive {archive_path}: {e}")
    
    return historical_data
