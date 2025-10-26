"""
BehaviorDetector Module for Layer 7 Emergent Insight Engine

This module detects emergent behaviors in experiment data, including
performance jumps, feedback loops, degenerative patterns, and convergence behaviors.

Key Features:
- Performance jump detection using statistical analysis
- Feedback loop identification in experiment sequences
- Degenerative pattern detection (trivial optimization traps)
- Convergence analysis and trend detection
- Severity scoring and evidence collection
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import logging
from collections import deque
from scipy import stats
import json


class BehaviorDetector:
    """
    Detects emergent behaviors in experiment data.
    
    Identifies non-linear performance improvements, self-reinforcing behaviors,
    degenerative patterns, and convergence trends in experiment sequences.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the BehaviorDetector.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.default_config = {
            'performance_jump_threshold': 2.0,  # Standard deviations
            'feedback_loop_window': 10,  # Experiments to analyze
            'degenerative_threshold': 0.1,  # Minimum improvement threshold
            'convergence_window': 20,  # Window for convergence analysis
            'convergence_threshold': 0.01,  # Improvement threshold for convergence
            'min_samples_for_analysis': 5,
            'severity_levels': {
                'low': 0.3,
                'medium': 0.6,
                'high': 0.8,
                'critical': 0.9
            }
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Statistics
        self._stats = {
            'performance_jumps_detected': 0,
            'feedback_loops_detected': 0,
            'degenerative_patterns_detected': 0,
            'convergence_patterns_detected': 0,
            'experiments_analyzed': 0
        }
    
    def detect_performance_jumps(self, time_series: List[Dict[str, Any]], 
                               metric: str = 'fitness') -> List[Dict[str, Any]]:
        """
        Detect non-linear performance jumps in time series data.
        
        Args:
            time_series (List[Dict[str, Any]]): Time series experiment data
            metric (str): Metric to analyze for jumps
            
        Returns:
            List[Dict[str, Any]]: List of detected performance jumps
        """
        try:
            if len(time_series) < self.config['min_samples_for_analysis']:
                return []
            
            # Extract metric values
            values = []
            timestamps = []
            
            for data_point in time_series:
                if metric in data_point:
                    value = data_point[metric]
                    if isinstance(value, (int, float)) and not np.isnan(value):
                        values.append(float(value))
                        timestamps.append(data_point.get('timestamp', len(values)))
            
            if len(values) < 3:
                return []
            
            values = np.array(values)
            jumps = []
            
            # Calculate rolling statistics
            window_size = min(5, len(values) // 2)
            if window_size < 2:
                return []
            
            for i in range(window_size, len(values)):
                # Previous window
                prev_window = values[i-window_size:i]
                prev_mean = np.mean(prev_window)
                prev_std = np.std(prev_window)
                
                if prev_std == 0:
                    continue
                
                # Current value
                current_value = values[i]
                
                # Calculate z-score
                z_score = (current_value - prev_mean) / prev_std
                
                # Check if it's a significant jump
                if abs(z_score) >= self.config['performance_jump_threshold']:
                    # Determine severity
                    severity = self._calculate_severity(abs(z_score))
                    
                    jump_info = {
                        'type': 'performance_jump',
                        'timestamp': timestamps[i],
                        'index': i,
                        'metric': metric,
                        'previous_mean': prev_mean,
                        'previous_std': prev_std,
                        'current_value': current_value,
                        'z_score': z_score,
                        'severity': severity,
                        'direction': 'improvement' if z_score > 0 else 'degradation',
                        'evidence': {
                            'window_size': window_size,
                            'threshold': self.config['performance_jump_threshold'],
                            'previous_values': prev_window.tolist(),
                            'current_value': current_value
                        }
                    }
                    
                    jumps.append(jump_info)
            
            self._stats['performance_jumps_detected'] += len(jumps)
            self._stats['experiments_analyzed'] += len(time_series)
            
            self.logger.info(f"Detected {len(jumps)} performance jumps in {metric}")
            
            return jumps
            
        except Exception as e:
            self.logger.error(f"Failed to detect performance jumps: {e}")
            raise
    
    def detect_feedback_loops(self, experiments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect self-reinforcing behaviors (positive feedback loops).
        
        Args:
            experiments (List[Dict[str, Any]]): List of experiment data
            
        Returns:
            List[Dict[str, Any]]: List of detected feedback loops
        """
        try:
            if len(experiments) < self.config['feedback_loop_window']:
                return []
            
            feedback_loops = []
            window_size = self.config['feedback_loop_window']
            
            # Analyze different metrics for feedback loops
            metrics_to_analyze = ['fitness', 'novelty', 'success_rate', 'execution_time']
            
            for metric in metrics_to_analyze:
                # Extract metric values
                values = []
                for exp in experiments:
                    if metric in exp:
                        value = exp[metric]
                    elif 'execution_result' in exp and 'metrics' in exp['execution_result']:
                        value = exp['execution_result']['metrics'].get(metric, 0)
                    else:
                        value = 0
                    
                    if isinstance(value, (int, float)) and not np.isnan(value):
                        values.append(float(value))
                    else:
                        values.append(0.0)
                
                if len(values) < window_size:
                    continue
                
                # Look for feedback patterns
                for i in range(window_size, len(values)):
                    window = values[i-window_size:i]
                    
                    # Check for increasing trend (positive feedback)
                    if self._is_increasing_trend(window):
                        # Calculate trend strength
                        trend_strength = self._calculate_trend_strength(window)
                        
                        if trend_strength > 0.7:  # Strong positive trend
                            severity = self._calculate_severity(trend_strength)
                            
                            feedback_loop = {
                                'type': 'positive_feedback_loop',
                                'metric': metric,
                                'start_index': i - window_size,
                                'end_index': i,
                                'trend_strength': trend_strength,
                                'severity': severity,
                                'evidence': {
                                    'window_values': window,
                                    'window_size': window_size,
                                    'trend_slope': np.polyfit(range(len(window)), window, 1)[0],
                                    'correlation': np.corrcoef(range(len(window)), window)[0, 1]
                                }
                            }
                            
                            feedback_loops.append(feedback_loop)
                    
                    # Check for decreasing trend (negative feedback)
                    elif self._is_decreasing_trend(window):
                        trend_strength = self._calculate_trend_strength(window)
                        
                        if trend_strength > 0.7:  # Strong negative trend
                            severity = self._calculate_severity(trend_strength)
                            
                            feedback_loop = {
                                'type': 'negative_feedback_loop',
                                'metric': metric,
                                'start_index': i - window_size,
                                'end_index': i,
                                'trend_strength': trend_strength,
                                'severity': severity,
                                'evidence': {
                                    'window_values': window,
                                    'window_size': window_size,
                                    'trend_slope': np.polyfit(range(len(window)), window, 1)[0],
                                    'correlation': np.corrcoef(range(len(window)), window)[0, 1]
                                }
                            }
                            
                            feedback_loops.append(feedback_loop)
            
            self._stats['feedback_loops_detected'] += len(feedback_loops)
            
            self.logger.info(f"Detected {len(feedback_loops)} feedback loops")
            
            return feedback_loops
            
        except Exception as e:
            self.logger.error(f"Failed to detect feedback loops: {e}")
            raise
    
    def detect_degenerative_patterns(self, experiments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect degenerative patterns and trivial optimization traps.
        
        Args:
            experiments (List[Dict[str, Any]]): List of experiment data
            
        Returns:
            List[Dict[str, Any]]: List of detected degenerative patterns
        """
        try:
            degenerative_patterns = []
            
            # Check for trivial optimization patterns
            trivial_patterns = self._detect_trivial_optimizations(experiments)
            degenerative_patterns.extend(trivial_patterns)
            
            # Check for stagnation patterns
            stagnation_patterns = self._detect_stagnation(experiments)
            degenerative_patterns.extend(stagnation_patterns)
            
            # Check for overfitting patterns
            overfitting_patterns = self._detect_overfitting(experiments)
            degenerative_patterns.extend(overfitting_patterns)
            
            self._stats['degenerative_patterns_detected'] += len(degenerative_patterns)
            
            self.logger.info(f"Detected {len(degenerative_patterns)} degenerative patterns")
            
            return degenerative_patterns
            
        except Exception as e:
            self.logger.error(f"Failed to detect degenerative patterns: {e}")
            raise
    
    def _detect_trivial_optimizations(self, experiments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect trivial optimization patterns."""
        patterns = []
        
        # Check for experiments with very simple architectures
        for i, exp in enumerate(experiments):
            params = exp.get('parameters', {})
            
            # Check for trivial layer configurations
            if 'layers' in params:
                layers = params['layers']
                if isinstance(layers, list) and len(layers) <= 2:
                    # Check if it's just input -> output
                    if len(layers) == 2 and layers[0] <= 10 and layers[1] <= 2:
                        patterns.append({
                            'type': 'trivial_architecture',
                            'experiment_index': i,
                            'experiment_id': exp.get('experiment_id', f'exp_{i}'),
                            'severity': 'medium',
                            'description': f'Trivial architecture: {layers}',
                            'evidence': {
                                'layers': layers,
                                'total_parameters': sum(layers) if isinstance(layers, list) else layers
                            }
                        })
            
            # Check for trivial parameter values
            trivial_params = ['learning_rate', 'batch_size', 'epochs']
            trivial_count = 0
            
            for param in trivial_params:
                if param in params:
                    value = params[param]
                    if isinstance(value, (int, float)):
                        if param == 'learning_rate' and value >= 0.1:
                            trivial_count += 1
                        elif param == 'batch_size' and value <= 4:
                            trivial_count += 1
                        elif param == 'epochs' and value <= 3:
                            trivial_count += 1
            
            if trivial_count >= 2:
                patterns.append({
                    'type': 'trivial_parameters',
                    'experiment_index': i,
                    'experiment_id': exp.get('experiment_id', f'exp_{i}'),
                    'severity': 'low',
                    'description': f'Trivial parameter configuration',
                    'evidence': {
                        'trivial_params_count': trivial_count,
                        'parameters': params
                    }
                })
        
        return patterns
    
    def _detect_stagnation(self, experiments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect stagnation patterns."""
        patterns = []
        
        # Extract fitness values
        fitness_values = []
        for exp in experiments:
            exec_result = exp.get('execution_result', {})
            metrics = exec_result.get('metrics', {})
            fitness = metrics.get('final_train_accuracy', 0.0)
            fitness_values.append(fitness)
        
        if len(fitness_values) < 10:
            return patterns
        
        # Check for stagnation (no improvement over time)
        window_size = min(10, len(fitness_values) // 2)
        
        for i in range(window_size, len(fitness_values)):
            window = fitness_values[i-window_size:i]
            
            # Check if all values are very similar (stagnation)
            if np.std(window) < 0.01:  # Very low variance
                patterns.append({
                    'type': 'stagnation',
                    'start_index': i - window_size,
                    'end_index': i,
                    'severity': 'medium',
                    'description': f'Stagnation detected: fitness variance = {np.std(window):.4f}',
                    'evidence': {
                        'window_values': window,
                        'mean_fitness': np.mean(window),
                        'std_fitness': np.std(window),
                        'window_size': window_size
                    }
                })
        
        return patterns
    
    def _detect_overfitting(self, experiments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect overfitting patterns."""
        patterns = []
        
        for i, exp in enumerate(experiments):
            exec_result = exp.get('execution_result', {})
            metrics = exec_result.get('metrics', {})
            
            train_acc = metrics.get('final_train_accuracy', 0.0)
            test_acc = metrics.get('test_accuracy', 0.0)
            
            if train_acc > 0 and test_acc > 0:
                # Check for significant gap between train and test accuracy
                gap = train_acc - test_acc
                if gap > 20.0:  # 20% gap indicates potential overfitting
                    severity = 'high' if gap > 40.0 else 'medium'
                    
                    patterns.append({
                        'type': 'overfitting',
                        'experiment_index': i,
                        'experiment_id': exp.get('experiment_id', f'exp_{i}'),
                        'severity': severity,
                        'description': f'Potential overfitting: train={train_acc:.1f}%, test={test_acc:.1f}%',
                        'evidence': {
                            'train_accuracy': train_acc,
                            'test_accuracy': test_acc,
                            'accuracy_gap': gap,
                            'parameters': exp.get('parameters', {})
                        }
                    })
        
        return patterns
    
    def detect_convergence(self, metrics: List[Dict[str, Any]], 
                          metric_name: str = 'fitness') -> List[Dict[str, Any]]:
        """
        Analyze convergence patterns in metrics.
        
        Args:
            metrics (List[Dict[str, Any]]): List of metric data points
            metric_name (str): Name of the metric to analyze
            
        Returns:
            List[Dict[str, Any]]: List of convergence patterns
        """
        try:
            if len(metrics) < self.config['convergence_window']:
                return []
            
            convergence_patterns = []
            window_size = self.config['convergence_window']
            threshold = self.config['convergence_threshold']
            
            # Extract metric values
            values = []
            for metric in metrics:
                if metric_name in metric:
                    value = metric[metric_name]
                    if isinstance(value, (int, float)) and not np.isnan(value):
                        values.append(float(value))
                    else:
                        values.append(0.0)
                else:
                    values.append(0.0)
            
            if len(values) < window_size:
                return []
            
            # Analyze convergence
            for i in range(window_size, len(values)):
                window = values[i-window_size:i]
                
                # Check for convergence (low variance in recent window)
                recent_window = values[i-window_size//2:i]
                variance = np.var(recent_window)
                
                if variance < threshold:
                    # Check if it's actually converging to a good value
                    mean_value = np.mean(recent_window)
                    
                    convergence_type = 'converged'
                    if mean_value < 0.3:  # Low performance
                        convergence_type = 'converged_to_poor_performance'
                    elif mean_value > 0.8:  # High performance
                        convergence_type = 'converged_to_good_performance'
                    
                    severity = self._calculate_severity(1.0 - variance)  # Lower variance = higher severity
                    
                    convergence_pattern = {
                        'type': convergence_type,
                        'start_index': i - window_size,
                        'end_index': i,
                        'convergence_value': mean_value,
                        'variance': variance,
                        'severity': severity,
                        'evidence': {
                            'window_values': window,
                            'recent_values': recent_window,
                            'convergence_threshold': threshold,
                            'window_size': window_size
                        }
                    }
                    
                    convergence_patterns.append(convergence_pattern)
            
            self._stats['convergence_patterns_detected'] += len(convergence_patterns)
            
            self.logger.info(f"Detected {len(convergence_patterns)} convergence patterns")
            
            return convergence_patterns
            
        except Exception as e:
            self.logger.error(f"Failed to detect convergence: {e}")
            raise
    
    def _is_increasing_trend(self, values: List[float]) -> bool:
        """Check if values show an increasing trend."""
        if len(values) < 3:
            return False
        
        # Use linear regression to check trend
        x = np.arange(len(values))
        slope, _ = np.polyfit(x, values, 1)
        
        return slope > 0.01  # Positive slope threshold
    
    def _is_decreasing_trend(self, values: List[float]) -> bool:
        """Check if values show a decreasing trend."""
        if len(values) < 3:
            return False
        
        # Use linear regression to check trend
        x = np.arange(len(values))
        slope, _ = np.polyfit(x, values, 1)
        
        return slope < -0.01  # Negative slope threshold
    
    def _calculate_trend_strength(self, values: List[float]) -> float:
        """Calculate the strength of a trend."""
        if len(values) < 2:
            return 0.0
        
        x = np.arange(len(values))
        correlation = np.corrcoef(x, values)[0, 1]
        
        return abs(correlation) if not np.isnan(correlation) else 0.0
    
    def _calculate_severity(self, score: float) -> str:
        """Calculate severity level based on score."""
        severity_levels = self.config['severity_levels']
        
        if score >= severity_levels['critical']:
            return 'critical'
        elif score >= severity_levels['high']:
            return 'high'
        elif score >= severity_levels['medium']:
            return 'medium'
        else:
            return 'low'
    
    def analyze_all_behaviors(self, experiments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Run all behavior detection analyses.
        
        Args:
            experiments (List[Dict[str, Any]]): List of experiment data
            
        Returns:
            Dict[str, Any]: Complete behavior analysis results
        """
        try:
            # Convert experiments to time series format
            time_series = []
            for i, exp in enumerate(experiments):
                exec_result = exp.get('execution_result', {})
                metrics = exec_result.get('metrics', {})
                
                time_point = {
                    'timestamp': i,
                    'fitness': metrics.get('final_train_accuracy', 0.0),
                    'novelty': 0.0,  # Would need evaluation data
                    'success_rate': 1.0 if exec_result.get('success', False) else 0.0,
                    'execution_time': exec_result.get('execution_time', 0.0)
                }
                time_series.append(time_point)
            
            # Run all analyses
            performance_jumps = self.detect_performance_jumps(time_series)
            feedback_loops = self.detect_feedback_loops(experiments)
            degenerative_patterns = self.detect_degenerative_patterns(experiments)
            convergence_patterns = self.detect_convergence(time_series)
            
            # Combine results
            all_behaviors = {
                'performance_jumps': performance_jumps,
                'feedback_loops': feedback_loops,
                'degenerative_patterns': degenerative_patterns,
                'convergence_patterns': convergence_patterns,
                'summary': {
                    'total_experiments': len(experiments),
                    'performance_jumps_count': len(performance_jumps),
                    'feedback_loops_count': len(feedback_loops),
                    'degenerative_patterns_count': len(degenerative_patterns),
                    'convergence_patterns_count': len(convergence_patterns),
                    'total_behaviors_detected': (
                        len(performance_jumps) + len(feedback_loops) + 
                        len(degenerative_patterns) + len(convergence_patterns)
                    )
                }
            }
            
            self.logger.info(f"Completed behavior analysis for {len(experiments)} experiments")
            
            return all_behaviors
            
        except Exception as e:
            self.logger.error(f"Failed to analyze behaviors: {e}")
            raise
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get processing statistics.
        
        Returns:
            Dict[str, Any]: Processing statistics
        """
        return self._stats.copy()
