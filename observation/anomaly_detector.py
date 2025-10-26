"""
AnomalyDetector Module for Layer 5 Observation & Meta-Metrics

This module provides statistical anomaly detection using Z-scores, percentiles,
and rolling window analysis to identify unusual patterns, failures, and
performance issues in the Meta Automation AI system.

Key Features:
- Statistical anomaly detection using Z-scores and percentiles
- Rolling window analysis for trend-based anomalies
- Configurable thresholds for different anomaly types
- Severity levels (LOW, MEDIUM, HIGH, CRITICAL)
- Multiple anomaly detection methods:
  - High failure rate detection
  - Resource usage anomalies
  - Execution time outliers
  - Scheduler bottlenecks
  - Repetitive failures
  - Fitness score degradation
"""

import time
import statistics
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple, Union
from collections import defaultdict, Counter

from .metrics_database import MetricsDatabase


class AnomalyDetector:
    """
    Statistical anomaly detector for identifying unusual patterns and failures.
    
    Uses Z-scores, percentiles, and rolling window analysis to detect anomalies
    in experiment success rates, resource usage, execution times, and system
    performance metrics.
    """
    
    def __init__(self, database: MetricsDatabase, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the AnomalyDetector.
        
        Args:
            database (MetricsDatabase): Database instance for querying metrics
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.database = database
        self.config = config or {}
        
        # Default configuration
        self.default_config = {
            'z_score_threshold': 2.5,           # Z-score threshold for anomalies
            'percentile_threshold': 95,         # Percentile threshold (95th percentile)
            'rolling_window_size': 50,         # Rolling window size for analysis
            'min_samples_for_analysis': 10,    # Minimum samples for statistical analysis
            'failure_rate_threshold': 0.5,     # Failure rate threshold (50%)
            'resource_usage_threshold': 0.8,   # Resource usage threshold (80%)
            'execution_time_multiplier': 3.0,  # Execution time outlier multiplier
            'scheduler_queue_threshold': 20,   # Scheduler queue size threshold
            'fitness_degradation_threshold': 0.2,  # Fitness degradation threshold
            'enable_caching': True,             # Enable result caching
            'cache_ttl_seconds': 300,          # Cache time-to-live
            'severity_levels': {
                'LOW': {'z_score': 2.0, 'percentile': 90},
                'MEDIUM': {'z_score': 2.5, 'percentile': 95},
                'HIGH': {'z_score': 3.0, 'percentile': 98},
                'CRITICAL': {'z_score': 3.5, 'percentile': 99}
            }
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Cache for computed anomalies
        self._cache = {}
        self._cache_timestamps = {}
    
    def detect_anomalies(self, start_time: Optional[float] = None,
                        end_time: Optional[float] = None,
                        anomaly_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Detect anomalies across all monitored metrics.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            anomaly_types (List[str], optional): Specific anomaly types to detect
            
        Returns:
            Dict[str, Any]: Comprehensive anomaly detection results
        """
        cache_key = f"anomalies_{start_time}_{end_time}_{anomaly_types}"
        if self._is_cached(cache_key):
            return self._cache[cache_key]
        
        # Default anomaly types to check
        if anomaly_types is None:
            anomaly_types = [
                'failure_rate',
                'resource_usage',
                'execution_time',
                'scheduler_bottleneck',
                'repetitive_failures',
                'fitness_degradation'
            ]
        
        results = {
            'detection_timestamp': time.time(),
            'analysis_period': {
                'start': start_time,
                'end': end_time
            },
            'anomalies_detected': [],
            'summary': {
                'total_anomalies': 0,
                'severity_counts': {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0, 'CRITICAL': 0},
                'type_counts': {}
            }
        }
        
        # Detect each type of anomaly
        for anomaly_type in anomaly_types:
            anomalies = self._detect_anomaly_type(anomaly_type, start_time, end_time)
            results['anomalies_detected'].extend(anomalies)
        
        # Generate summary
        results['summary']['total_anomalies'] = len(results['anomalies_detected'])
        
        for anomaly in results['anomalies_detected']:
            severity = anomaly['severity']
            results['summary']['severity_counts'][severity] += 1
            
            anomaly_type = anomaly['anomaly_type']
            if anomaly_type not in results['summary']['type_counts']:
                results['summary']['type_counts'][anomaly_type] = 0
            results['summary']['type_counts'][anomaly_type] += 1
        
        self._cache_result(cache_key, results)
        return results
    
    def check_failure_rate(self, start_time: Optional[float] = None,
                          end_time: Optional[float] = None,
                          experiment_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Check for high failure rate anomalies.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            experiment_type (str, optional): Experiment type filter
            
        Returns:
            List[Dict[str, Any]]: List of failure rate anomalies
        """
        anomalies = []
        
        # Query experiments
        experiments = self.database.query_experiments(
            start_time=start_time,
            end_time=end_time,
            experiment_type=experiment_type
        )
        
        if len(experiments) < self.config['min_samples_for_analysis']:
            return anomalies
        
        # Calculate overall failure rate
        failed_experiments = [exp for exp in experiments if exp['status'] == 'FAILED']
        overall_failure_rate = len(failed_experiments) / len(experiments)
        
        # Check if overall failure rate is anomalous
        if overall_failure_rate > self.config['failure_rate_threshold']:
            anomaly = {
                'timestamp': time.time(),
                'anomaly_type': 'failure_rate',
                'severity': self._determine_severity(overall_failure_rate, 'failure_rate'),
                'description': f'High overall failure rate: {overall_failure_rate:.1%}',
                'metric_name': 'failure_rate',
                'metric_value': overall_failure_rate,
                'threshold_value': self.config['failure_rate_threshold'],
                'context': {
                    'total_experiments': len(experiments),
                    'failed_experiments': len(failed_experiments),
                    'experiment_type': experiment_type
                }
            }
            anomalies.append(anomaly)
        
        # Check rolling failure rates
        window_size = min(self.config['rolling_window_size'], len(experiments))
        experiments.sort(key=lambda x: x['timestamp'])
        
        for i in range(window_size - 1, len(experiments)):
            window_experiments = experiments[i - window_size + 1:i + 1]
            window_failed = [exp for exp in window_experiments if exp['status'] == 'FAILED']
            window_failure_rate = len(window_failed) / len(window_experiments)
            
            if window_failure_rate > self.config['failure_rate_threshold']:
                anomaly = {
                    'timestamp': experiments[i]['timestamp'],
                    'anomaly_type': 'failure_rate',
                    'severity': self._determine_severity(window_failure_rate, 'failure_rate'),
                    'description': f'High rolling failure rate: {window_failure_rate:.1%}',
                    'metric_name': 'failure_rate',
                    'metric_value': window_failure_rate,
                    'threshold_value': self.config['failure_rate_threshold'],
                    'context': {
                        'window_size': len(window_experiments),
                        'failed_in_window': len(window_failed),
                        'experiment_type': experiment_type
                    }
                }
                anomalies.append(anomaly)
        
        return anomalies
    
    def check_resource_usage(self, start_time: Optional[float] = None,
                           end_time: Optional[float] = None) -> List[Dict[str, Any]]:
        """
        Check for resource usage anomalies.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            
        Returns:
            List[Dict[str, Any]]: List of resource usage anomalies
        """
        anomalies = []
        
        # Query resource usage data
        resource_usage = self.database.query_time_series(
            'resource_usage',
            start_time=start_time,
            end_time=end_time
        )
        
        if len(resource_usage) < self.config['min_samples_for_analysis']:
            return anomalies
        
        # Analyze CPU usage
        cpu_usage = [r['cpu_percent'] for r in resource_usage]
        cpu_anomalies = self._detect_value_anomalies(
            cpu_usage, 'cpu_usage', 'CPU usage', resource_usage
        )
        anomalies.extend(cpu_anomalies)
        
        # Analyze memory usage
        memory_usage = [r['memory_mb'] for r in resource_usage]
        memory_anomalies = self._detect_value_anomalies(
            memory_usage, 'memory_usage', 'Memory usage', resource_usage
        )
        anomalies.extend(memory_anomalies)
        
        # Check for sustained high resource usage
        high_cpu_periods = self._detect_sustained_high_usage(
            cpu_usage, self.config['resource_usage_threshold'], 'CPU'
        )
        for period in high_cpu_periods:
            anomaly = {
                'timestamp': time.time(),
                'anomaly_type': 'resource_usage',
                'severity': 'MEDIUM',
                'description': f'Sustained high CPU usage: {period["avg_usage"]:.1f}% for {period["duration"]} samples',
                'metric_name': 'cpu_usage',
                'metric_value': period['avg_usage'],
                'threshold_value': self.config['resource_usage_threshold'] * 100,
                'context': {
                    'duration_samples': period['duration'],
                    'max_usage': period['max_usage'],
                    'min_usage': period['min_usage']
                }
            }
            anomalies.append(anomaly)
        
        return anomalies
    
    def check_execution_times(self, start_time: Optional[float] = None,
                            end_time: Optional[float] = None,
                            experiment_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Check for execution time anomalies.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            experiment_type (str, optional): Experiment type filter
            
        Returns:
            List[Dict[str, Any]]: List of execution time anomalies
        """
        anomalies = []
        
        # Query completed experiments
        experiments = self.database.query_experiments(
            start_time=start_time,
            end_time=end_time,
            experiment_type=experiment_type,
            status='COMPLETED'
        )
        
        if len(experiments) < self.config['min_samples_for_analysis']:
            return anomalies
        
        # Filter experiments with execution times
        timed_experiments = [exp for exp in experiments if exp['execution_time']]
        
        if len(timed_experiments) < self.config['min_samples_for_analysis']:
            return anomalies
        
        execution_times = [exp['execution_time'] for exp in timed_experiments]
        
        # Detect outliers using Z-score
        mean_time = statistics.mean(execution_times)
        std_time = statistics.stdev(execution_times) if len(execution_times) > 1 else 0
        
        if std_time > 0:
            for i, exp in enumerate(timed_experiments):
                z_score = abs(exp['execution_time'] - mean_time) / std_time
                
                if z_score > self.config['z_score_threshold']:
                    anomaly = {
                        'timestamp': exp['timestamp'],
                        'anomaly_type': 'execution_time',
                        'severity': self._determine_severity(z_score, 'z_score'),
                        'description': f'Execution time outlier: {exp["execution_time"]:.2f}s (Z-score: {z_score:.2f})',
                        'metric_name': 'execution_time',
                        'metric_value': exp['execution_time'],
                        'threshold_value': mean_time + self.config['z_score_threshold'] * std_time,
                        'context': {
                            'experiment_id': exp['experiment_id'],
                            'experiment_type': exp['experiment_type'],
                            'z_score': z_score,
                            'mean_execution_time': mean_time,
                            'std_execution_time': std_time
                        }
                    }
                    anomalies.append(anomaly)
        
        # Detect experiments taking significantly longer than average
        multiplier = self.config['execution_time_multiplier']
        threshold = mean_time * multiplier
        
        for exp in timed_experiments:
            if exp['execution_time'] > threshold:
                anomaly = {
                    'timestamp': exp['timestamp'],
                    'anomaly_type': 'execution_time',
                    'severity': 'HIGH',
                    'description': f'Execution time {multiplier}x above average: {exp["execution_time"]:.2f}s',
                    'metric_name': 'execution_time',
                    'metric_value': exp['execution_time'],
                    'threshold_value': threshold,
                    'context': {
                        'experiment_id': exp['experiment_id'],
                        'experiment_type': exp['experiment_type'],
                        'multiplier': multiplier,
                        'average_execution_time': mean_time
                    }
                }
                anomalies.append(anomaly)
        
        return anomalies
    
    def check_scheduler_health(self, start_time: Optional[float] = None,
                             end_time: Optional[float] = None) -> List[Dict[str, Any]]:
        """
        Check for scheduler bottlenecks and health issues.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            
        Returns:
            List[Dict[str, Any]]: List of scheduler health anomalies
        """
        anomalies = []
        
        # Query scheduler statistics
        scheduler_stats = self.database.query_time_series(
            'scheduler_stats',
            start_time=start_time,
            end_time=end_time
        )
        
        if len(scheduler_stats) < self.config['min_samples_for_analysis']:
            return anomalies
        
        # Check for queue buildup
        pending_jobs = [stat['pending_jobs'] for stat in scheduler_stats]
        queue_threshold = self.config['scheduler_queue_threshold']
        
        for i, stat in enumerate(scheduler_stats):
            if stat['pending_jobs'] > queue_threshold:
                anomaly = {
                    'timestamp': stat['timestamp'],
                    'anomaly_type': 'scheduler_bottleneck',
                    'severity': self._determine_severity(stat['pending_jobs'], 'queue_size'),
                    'description': f'High queue size: {stat["pending_jobs"]} pending jobs',
                    'metric_name': 'pending_jobs',
                    'metric_value': stat['pending_jobs'],
                    'threshold_value': queue_threshold,
                    'context': {
                        'running_jobs': stat['running_jobs'],
                        'completed_jobs': stat['completed_jobs'],
                        'failed_jobs': stat['failed_jobs']
                    }
                }
                anomalies.append(anomaly)
        
        # Check for low throughput
        completed_jobs = [stat['completed_jobs'] for stat in scheduler_stats]
        if len(completed_jobs) > 1:
            throughput_trend = self._analyze_trend(completed_jobs)
            
            if throughput_trend == 'decreasing':
                anomaly = {
                    'timestamp': time.time(),
                    'anomaly_type': 'scheduler_bottleneck',
                    'severity': 'MEDIUM',
                    'description': 'Decreasing scheduler throughput trend',
                    'metric_name': 'throughput_trend',
                    'metric_value': 0,  # Trend doesn't have a specific value
                    'threshold_value': 0,
                    'context': {
                        'trend': throughput_trend,
                        'recent_completed': completed_jobs[-5:] if len(completed_jobs) >= 5 else completed_jobs
                    }
                }
                anomalies.append(anomaly)
        
        return anomalies
    
    def check_repetitive_failures(self, start_time: Optional[float] = None,
                                end_time: Optional[float] = None) -> List[Dict[str, Any]]:
        """
        Check for repetitive failures of the same experiment type or parameters.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            
        Returns:
            List[Dict[str, Any]]: List of repetitive failure anomalies
        """
        anomalies = []
        
        # Query failed experiments
        failed_experiments = self.database.query_experiments(
            start_time=start_time,
            end_time=end_time,
            status='FAILED'
        )
        
        if len(failed_experiments) < self.config['min_samples_for_analysis']:
            return anomalies
        
        # Count failures by experiment type
        failure_counts = Counter(exp['experiment_type'] for exp in failed_experiments)
        
        for exp_type, count in failure_counts.items():
            if count >= 3:  # Threshold for repetitive failures
                anomaly = {
                    'timestamp': time.time(),
                    'anomaly_type': 'repetitive_failures',
                    'severity': self._determine_severity(count, 'failure_count'),
                    'description': f'Repetitive failures for {exp_type}: {count} failures',
                    'metric_name': 'failure_count',
                    'metric_value': count,
                    'threshold_value': 3,
                    'context': {
                        'experiment_type': exp_type,
                        'total_failures': count,
                        'failure_rate': count / len(failed_experiments)
                    }
                }
                anomalies.append(anomaly)
        
        # Check for failures with similar parameters
        # This is a simplified check - in practice, you might want more sophisticated similarity detection
        parameter_failures = defaultdict(list)
        
        for exp in failed_experiments:
            if exp['parameters']:
                # Create a simple parameter signature
                param_sig = str(sorted(exp['parameters'].items()))
                parameter_failures[param_sig].append(exp)
        
        for param_sig, failures in parameter_failures.items():
            if len(failures) >= 2:  # Threshold for parameter-based repetitive failures
                anomaly = {
                    'timestamp': time.time(),
                    'anomaly_type': 'repetitive_failures',
                    'severity': 'MEDIUM',
                    'description': f'Repetitive failures with similar parameters: {len(failures)} failures',
                    'metric_name': 'parameter_failure_count',
                    'metric_value': len(failures),
                    'threshold_value': 2,
                    'context': {
                        'parameter_signature': param_sig[:100],  # Truncate for readability
                        'failure_count': len(failures),
                        'experiment_types': list(set(exp['experiment_type'] for exp in failures))
                    }
                }
                anomalies.append(anomaly)
        
        return anomalies
    
    def check_fitness_degradation(self, start_time: Optional[float] = None,
                                end_time: Optional[float] = None,
                                experiment_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Check for fitness score degradation over time.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            experiment_type (str, optional): Experiment type filter
            
        Returns:
            List[Dict[str, Any]]: List of fitness degradation anomalies
        """
        anomalies = []
        
        # Query completed experiments with fitness scores
        experiments = self.database.query_experiments(
            start_time=start_time,
            end_time=end_time,
            experiment_type=experiment_type,
            status='COMPLETED'
        )
        
        # Filter experiments with fitness scores
        scored_experiments = [exp for exp in experiments if exp['fitness_score'] is not None]
        
        if len(scored_experiments) < self.config['min_samples_for_analysis']:
            return anomalies
        
        # Sort by timestamp
        scored_experiments.sort(key=lambda x: x['timestamp'])
        
        # Calculate fitness trend
        fitness_scores = [exp['fitness_score'] for exp in scored_experiments]
        trend = self._analyze_trend(fitness_scores)
        
        if trend == 'decreasing':
            # Calculate degradation amount
            first_half = fitness_scores[:len(fitness_scores)//2]
            second_half = fitness_scores[len(fitness_scores)//2:]
            
            if first_half and second_half:
                first_avg = statistics.mean(first_half)
                second_avg = statistics.mean(second_half)
                degradation = first_avg - second_avg
                
                if degradation > self.config['fitness_degradation_threshold']:
                    anomaly = {
                        'timestamp': time.time(),
                        'anomaly_type': 'fitness_degradation',
                        'severity': self._determine_severity(degradation, 'fitness_degradation'),
                        'description': f'Fitness score degradation: {degradation:.3f} decrease',
                        'metric_name': 'fitness_degradation',
                        'metric_value': degradation,
                        'threshold_value': self.config['fitness_degradation_threshold'],
                        'context': {
                            'trend': trend,
                            'first_half_average': first_avg,
                            'second_half_average': second_avg,
                            'total_samples': len(scored_experiments),
                            'experiment_type': experiment_type
                        }
                    }
                    anomalies.append(anomaly)
        
        return anomalies
    
    def _detect_anomaly_type(self, anomaly_type: str, start_time: Optional[float],
                           end_time: Optional[float]) -> List[Dict[str, Any]]:
        """Detect specific type of anomaly."""
        if anomaly_type == 'failure_rate':
            return self.check_failure_rate(start_time, end_time)
        elif anomaly_type == 'resource_usage':
            return self.check_resource_usage(start_time, end_time)
        elif anomaly_type == 'execution_time':
            return self.check_execution_times(start_time, end_time)
        elif anomaly_type == 'scheduler_bottleneck':
            return self.check_scheduler_health(start_time, end_time)
        elif anomaly_type == 'repetitive_failures':
            return self.check_repetitive_failures(start_time, end_time)
        elif anomaly_type == 'fitness_degradation':
            return self.check_fitness_degradation(start_time, end_time)
        else:
            return []
    
    def _detect_value_anomalies(self, values: List[float], metric_name: str,
                               description: str, source_data: List[Dict]) -> List[Dict[str, Any]]:
        """Detect anomalies in a list of values using Z-score and percentile methods."""
        anomalies = []
        
        if len(values) < self.config['min_samples_for_analysis']:
            return anomalies
        
        # Z-score based detection
        mean_val = statistics.mean(values)
        std_val = statistics.stdev(values) if len(values) > 1 else 0
        
        if std_val > 0:
            for i, value in enumerate(values):
                z_score = abs(value - mean_val) / std_val
                
                if z_score > self.config['z_score_threshold']:
                    anomaly = {
                        'timestamp': source_data[i]['timestamp'],
                        'anomaly_type': 'resource_usage',
                        'severity': self._determine_severity(z_score, 'z_score'),
                        'description': f'{description} outlier: {value:.2f} (Z-score: {z_score:.2f})',
                        'metric_name': metric_name,
                        'metric_value': value,
                        'threshold_value': mean_val + self.config['z_score_threshold'] * std_val,
                        'context': {
                            'z_score': z_score,
                            'mean_value': mean_val,
                            'std_value': std_val
                        }
                    }
                    anomalies.append(anomaly)
        
        # Percentile based detection
        percentile_threshold = self.config['percentile_threshold']
        threshold_value = self._calculate_percentile(values, percentile_threshold)
        
        for i, value in enumerate(values):
            if value > threshold_value:
                anomaly = {
                    'timestamp': source_data[i]['timestamp'],
                    'anomaly_type': 'resource_usage',
                    'severity': self._determine_severity(value, 'percentile'),
                    'description': f'{description} above {percentile_threshold}th percentile: {value:.2f}',
                    'metric_name': metric_name,
                    'metric_value': value,
                    'threshold_value': threshold_value,
                    'context': {
                        'percentile': percentile_threshold,
                        'threshold_value': threshold_value
                    }
                }
                anomalies.append(anomaly)
        
        return anomalies
    
    def _detect_sustained_high_usage(self, values: List[float], threshold: float,
                                   resource_type: str) -> List[Dict[str, Any]]:
        """Detect sustained high resource usage periods."""
        periods = []
        current_period = None
        
        for i, value in enumerate(values):
            if value > threshold:
                if current_period is None:
                    current_period = {
                        'start_index': i,
                        'values': [value]
                    }
                else:
                    current_period['values'].append(value)
            else:
                if current_period is not None:
                    # End current period
                    if len(current_period['values']) >= 3:  # Minimum duration
                        periods.append({
                            'duration': len(current_period['values']),
                            'avg_usage': statistics.mean(current_period['values']),
                            'max_usage': max(current_period['values']),
                            'min_usage': min(current_period['values'])
                        })
                    current_period = None
        
        # Handle case where period extends to end
        if current_period is not None and len(current_period['values']) >= 3:
            periods.append({
                'duration': len(current_period['values']),
                'avg_usage': statistics.mean(current_period['values']),
                'max_usage': max(current_period['values']),
                'min_usage': min(current_period['values'])
            })
        
        return periods
    
    def _determine_severity(self, value: float, metric_type: str) -> str:
        """Determine severity level based on value and metric type."""
        severity_levels = self.config['severity_levels']
        
        if metric_type == 'z_score':
            if value >= severity_levels['CRITICAL']['z_score']:
                return 'CRITICAL'
            elif value >= severity_levels['HIGH']['z_score']:
                return 'HIGH'
            elif value >= severity_levels['MEDIUM']['z_score']:
                return 'MEDIUM'
            else:
                return 'LOW'
        
        elif metric_type == 'failure_rate':
            if value >= 0.8:
                return 'CRITICAL'
            elif value >= 0.6:
                return 'HIGH'
            elif value >= 0.4:
                return 'MEDIUM'
            else:
                return 'LOW'
        
        elif metric_type == 'queue_size':
            if value >= 50:
                return 'CRITICAL'
            elif value >= 30:
                return 'HIGH'
            elif value >= 15:
                return 'MEDIUM'
            else:
                return 'LOW'
        
        elif metric_type == 'fitness_degradation':
            if value >= 0.5:
                return 'CRITICAL'
            elif value >= 0.3:
                return 'HIGH'
            elif value >= 0.2:
                return 'MEDIUM'
            else:
                return 'LOW'
        
        else:
            return 'MEDIUM'  # Default severity
    
    def _analyze_trend(self, values: List[float]) -> str:
        """Analyze trend in a list of values."""
        if len(values) < 3:
            return 'insufficient_data'
        
        # Calculate linear regression slope
        n = len(values)
        x_values = list(range(n))
        
        x_mean = statistics.mean(x_values)
        y_mean = statistics.mean(values)
        
        numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_values, values))
        denominator = sum((x - x_mean) ** 2 for x in x_values)
        
        if denominator == 0:
            return 'stable'
        
        slope = numerator / denominator
        
        if slope > 0.01:
            return 'increasing'
        elif slope < -0.01:
            return 'decreasing'
        else:
            return 'stable'
    
    def _calculate_percentile(self, values: List[float], percentile: float) -> float:
        """Calculate percentile value."""
        if not values:
            return 0.0
        
        sorted_values = sorted(values)
        index = (percentile / 100) * (len(sorted_values) - 1)
        
        if index.is_integer():
            return sorted_values[int(index)]
        else:
            lower_index = int(index)
            upper_index = lower_index + 1
            weight = index - lower_index
            
            return sorted_values[lower_index] * (1 - weight) + sorted_values[upper_index] * weight
    
    def _is_cached(self, cache_key: str) -> bool:
        """Check if result is cached and not expired."""
        if not self.config['enable_caching']:
            return False
        
        if cache_key not in self._cache:
            return False
        
        cache_time = self._cache_timestamps.get(cache_key, 0)
        current_time = time.time()
        
        return (current_time - cache_time) < self.config['cache_ttl_seconds']
    
    def _cache_result(self, cache_key: str, result: Any):
        """Cache a result with timestamp."""
        if self.config['enable_caching']:
            self._cache[cache_key] = result
            self._cache_timestamps[cache_key] = time.time()
    
    def clear_cache(self):
        """Clear the anomaly detection cache."""
        self._cache.clear()
        self._cache_timestamps.clear()
