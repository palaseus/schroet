"""
MetaMetricsAnalyzer Module for Layer 5 Observation & Meta-Metrics

This module provides higher-order metrics computation and analysis from raw
observation data, including success rate trends, mutation effectiveness,
resource efficiency, scheduler performance, and novelty vs fitness trade-offs.

Key Features:
- Success rate trends with rolling windows
- Mutation effectiveness analysis
- Resource efficiency calculations
- Scheduler performance metrics
- Novelty vs fitness trade-off analysis
- Experiment type distribution tracking
- Time-series analysis with trends and moving averages
"""

import time
import statistics
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple, Union
from collections import defaultdict, Counter

from .metrics_database import MetricsDatabase


class MetaMetricsAnalyzer:
    """
    Analyzer for computing higher-order metrics from raw observation data.
    
    Provides comprehensive analysis of system performance, experiment effectiveness,
    resource utilization, and evolutionary trends to inform adaptive strategies.
    """
    
    def __init__(self, database: MetricsDatabase, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the MetaMetricsAnalyzer.
        
        Args:
            database (MetricsDatabase): Database instance for querying metrics
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.database = database
        self.config = config or {}
        
        # Default configuration
        self.default_config = {
            'rolling_window_size': 100,  # Number of experiments for rolling windows
            'time_window_hours': 24,      # Hours for time-based windows
            'min_samples_for_analysis': 10,  # Minimum samples for statistical analysis
            'trend_analysis_periods': 5,     # Number of periods for trend analysis
            'enable_caching': True,           # Enable result caching
            'cache_ttl_seconds': 300,         # Cache time-to-live
            'enable_detailed_analysis': True   # Enable detailed analysis features
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Cache for computed metrics
        self._cache = {}
        self._cache_timestamps = {}
    
    def compute_success_rates(self, start_time: Optional[float] = None, 
                           end_time: Optional[float] = None,
                           experiment_type: Optional[str] = None,
                           window_size: Optional[int] = None) -> Dict[str, Any]:
        """
        Compute success rate trends with rolling windows.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            experiment_type (str, optional): Experiment type filter
            window_size (int, optional): Rolling window size
            
        Returns:
            Dict[str, Any]: Success rate analysis results
        """
        cache_key = f"success_rates_{start_time}_{end_time}_{experiment_type}_{window_size}"
        if self._is_cached(cache_key):
            return self._cache[cache_key]
        
        window_size = window_size or self.config['rolling_window_size']
        
        # Query experiments
        experiments = self.database.query_experiments(
            start_time=start_time,
            end_time=end_time,
            experiment_type=experiment_type
        )
        
        if len(experiments) < self.config['min_samples_for_analysis']:
            return {
                'overall_success_rate': 0.0,
                'rolling_success_rates': [],
                'trend': 'insufficient_data',
                'sample_count': len(experiments),
                'analysis_period': {
                    'start': start_time,
                    'end': end_time
                }
            }
        
        # Sort by timestamp
        experiments.sort(key=lambda x: x['timestamp'])
        
        # Calculate overall success rate
        completed_experiments = [exp for exp in experiments if exp['status'] == 'COMPLETED']
        overall_success_rate = len(completed_experiments) / len(experiments)
        
        # Calculate rolling success rates
        rolling_success_rates = []
        for i in range(window_size - 1, len(experiments)):
            window_experiments = experiments[i - window_size + 1:i + 1]
            window_completed = [exp for exp in window_experiments if exp['status'] == 'COMPLETED']
            window_success_rate = len(window_completed) / len(window_experiments)
            
            rolling_success_rates.append({
                'timestamp': experiments[i]['timestamp'],
                'success_rate': window_success_rate,
                'window_size': len(window_experiments),
                'completed_count': len(window_completed),
                'total_count': len(window_experiments)
            })
        
        # Analyze trend
        trend = self._analyze_trend([rate['success_rate'] for rate in rolling_success_rates])
        
        result = {
            'overall_success_rate': overall_success_rate,
            'rolling_success_rates': rolling_success_rates,
            'trend': trend,
            'sample_count': len(experiments),
            'completed_count': len(completed_experiments),
            'failed_count': len(experiments) - len(completed_experiments),
            'analysis_period': {
                'start': start_time,
                'end': end_time
            },
            'window_size': window_size
        }
        
        self._cache_result(cache_key, result)
        return result
    
    def analyze_mutation_effectiveness(self, start_time: Optional[float] = None,
                                     end_time: Optional[float] = None,
                                     mutation_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze mutation effectiveness by comparing parent and child experiments.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            mutation_type (str, optional): Mutation type filter
            
        Returns:
            Dict[str, Any]: Mutation effectiveness analysis results
        """
        cache_key = f"mutation_effectiveness_{start_time}_{end_time}_{mutation_type}"
        if self._is_cached(cache_key):
            return self._cache[cache_key]
        
        # Query mutation effectiveness data
        mutations = self.database.query_time_series(
            'mutation_effectiveness',
            start_time=start_time,
            end_time=end_time
        )
        
        # Filter by mutation type if specified
        if mutation_type:
            mutations = [m for m in mutations if m['mutation_type'] == mutation_type]
        
        if len(mutations) < self.config['min_samples_for_analysis']:
            return {
                'overall_success_rate': 0.0,
                'average_fitness_improvement': 0.0,
                'average_novelty_change': 0.0,
                'mutation_type_breakdown': {},
                'trend': 'insufficient_data',
                'sample_count': len(mutations)
            }
        
        # Analyze overall effectiveness
        successful_mutations = [m for m in mutations if m['success']]
        overall_success_rate = len(successful_mutations) / len(mutations)
        
        # Calculate fitness improvements
        fitness_deltas = [m['fitness_delta'] for m in mutations if m['fitness_delta'] is not None]
        average_fitness_improvement = statistics.mean(fitness_deltas) if fitness_deltas else 0.0
        
        # Calculate novelty changes
        novelty_deltas = [m['novelty_delta'] for m in mutations if m['novelty_delta'] is not None]
        average_novelty_change = statistics.mean(novelty_deltas) if novelty_deltas else 0.0
        
        # Analyze by mutation type
        mutation_type_breakdown = defaultdict(lambda: {
            'count': 0,
            'successful': 0,
            'fitness_deltas': [],
            'novelty_deltas': []
        })
        
        for mutation in mutations:
            mut_type = mutation['mutation_type']
            breakdown = mutation_type_breakdown[mut_type]
            breakdown['count'] += 1
            if mutation['success']:
                breakdown['successful'] += 1
            if mutation['fitness_delta'] is not None:
                breakdown['fitness_deltas'].append(mutation['fitness_delta'])
            if mutation['novelty_delta'] is not None:
                breakdown['novelty_deltas'].append(mutation['novelty_delta'])
        
        # Calculate success rates and averages for each mutation type
        for mut_type, breakdown in mutation_type_breakdown.items():
            breakdown['success_rate'] = breakdown['successful'] / breakdown['count']
            breakdown['avg_fitness_delta'] = statistics.mean(breakdown['fitness_deltas']) if breakdown['fitness_deltas'] else 0.0
            breakdown['avg_novelty_delta'] = statistics.mean(breakdown['novelty_deltas']) if breakdown['novelty_deltas'] else 0.0
        
        # Analyze trend over time
        mutations_by_time = sorted(mutations, key=lambda x: x['timestamp'])
        success_rates_over_time = []
        window_size = min(20, len(mutations_by_time) // 5)  # Adaptive window size
        
        for i in range(window_size - 1, len(mutations_by_time)):
            window_mutations = mutations_by_time[i - window_size + 1:i + 1]
            window_successful = [m for m in window_mutations if m['success']]
            window_success_rate = len(window_successful) / len(window_mutations)
            success_rates_over_time.append(window_success_rate)
        
        trend = self._analyze_trend(success_rates_over_time) if success_rates_over_time else 'insufficient_data'
        
        result = {
            'overall_success_rate': overall_success_rate,
            'average_fitness_improvement': average_fitness_improvement,
            'average_novelty_change': average_novelty_change,
            'mutation_type_breakdown': dict(mutation_type_breakdown),
            'trend': trend,
            'sample_count': len(mutations),
            'successful_count': len(successful_mutations),
            'failed_count': len(mutations) - len(successful_mutations),
            'analysis_period': {
                'start': start_time,
                'end': end_time
            }
        }
        
        self._cache_result(cache_key, result)
        return result
    
    def compute_resource_efficiency(self, start_time: Optional[float] = None,
                                  end_time: Optional[float] = None) -> Dict[str, Any]:
        """
        Compute resource efficiency metrics.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            
        Returns:
            Dict[str, Any]: Resource efficiency analysis results
        """
        cache_key = f"resource_efficiency_{start_time}_{end_time}"
        if self._is_cached(cache_key):
            return self._cache[cache_key]
        
        # Query experiments and resource usage
        experiments = self.database.query_experiments(
            start_time=start_time,
            end_time=end_time,
            status='COMPLETED'
        )
        
        resource_usage = self.database.query_time_series(
            'resource_usage',
            start_time=start_time,
            end_time=end_time
        )
        
        if len(experiments) < self.config['min_samples_for_analysis']:
            return {
                'average_execution_time': 0.0,
                'execution_time_vs_fitness_correlation': 0.0,
                'resource_utilization_trends': {},
                'efficiency_score': 0.0,
                'sample_count': len(experiments)
            }
        
        # Calculate execution time metrics
        execution_times = [exp['execution_time'] for exp in experiments if exp['execution_time']]
        average_execution_time = statistics.mean(execution_times) if execution_times else 0.0
        
        # Calculate execution time vs fitness correlation
        execution_fitness_pairs = [
            (exp['execution_time'], exp['fitness_score'])
            for exp in experiments
            if exp['execution_time'] and exp['fitness_score']
        ]
        
        if len(execution_fitness_pairs) >= 2:
            execution_times_only = [pair[0] for pair in execution_fitness_pairs]
            fitness_scores_only = [pair[1] for pair in execution_fitness_pairs]
            correlation = self._calculate_correlation(execution_times_only, fitness_scores_only)
        else:
            correlation = 0.0
        
        # Analyze resource utilization trends
        resource_trends = {}
        if resource_usage:
            cpu_usage = [r['cpu_percent'] for r in resource_usage]
            memory_usage = [r['memory_mb'] for r in resource_usage]
            
            resource_trends = {
                'average_cpu_usage': statistics.mean(cpu_usage),
                'average_memory_usage': statistics.mean(memory_usage),
                'cpu_usage_trend': self._analyze_trend(cpu_usage),
                'memory_usage_trend': self._analyze_trend(memory_usage),
                'cpu_usage_std': statistics.stdev(cpu_usage) if len(cpu_usage) > 1 else 0.0,
                'memory_usage_std': statistics.stdev(memory_usage) if len(memory_usage) > 1 else 0.0
            }
        
        # Calculate efficiency score (higher fitness per unit time)
        efficiency_scores = []
        for exp in experiments:
            if exp['execution_time'] and exp['fitness_score'] and exp['execution_time'] > 0:
                efficiency = exp['fitness_score'] / exp['execution_time']
                efficiency_scores.append(efficiency)
        
        average_efficiency_score = statistics.mean(efficiency_scores) if efficiency_scores else 0.0
        
        result = {
            'average_execution_time': average_execution_time,
            'execution_time_vs_fitness_correlation': correlation,
            'resource_utilization_trends': resource_trends,
            'efficiency_score': average_efficiency_score,
            'sample_count': len(experiments),
            'efficiency_samples': len(efficiency_scores),
            'analysis_period': {
                'start': start_time,
                'end': end_time
            }
        }
        
        self._cache_result(cache_key, result)
        return result
    
    def analyze_scheduler_performance(self, start_time: Optional[float] = None,
                                    end_time: Optional[float] = None) -> Dict[str, Any]:
        """
        Analyze scheduler performance metrics.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            
        Returns:
            Dict[str, Any]: Scheduler performance analysis results
        """
        cache_key = f"scheduler_performance_{start_time}_{end_time}"
        if self._is_cached(cache_key):
            return self._cache[cache_key]
        
        # Query scheduler statistics
        scheduler_stats = self.database.query_time_series(
            'scheduler_stats',
            start_time=start_time,
            end_time=end_time
        )
        
        if len(scheduler_stats) < self.config['min_samples_for_analysis']:
            return {
                'average_throughput': 0.0,
                'average_queue_time': 0.0,
                'queue_buildup_trend': 'insufficient_data',
                'utilization_efficiency': 0.0,
                'sample_count': len(scheduler_stats)
            }
        
        # Calculate throughput (completed jobs per time period)
        completed_jobs = [stat['completed_jobs'] for stat in scheduler_stats]
        average_throughput = statistics.mean(completed_jobs) if completed_jobs else 0.0
        
        # Calculate queue metrics
        queue_times = [stat['avg_queue_time'] for stat in scheduler_stats if stat['avg_queue_time']]
        average_queue_time = statistics.mean(queue_times) if queue_times else 0.0
        
        # Analyze queue buildup trend
        pending_jobs = [stat['pending_jobs'] for stat in scheduler_stats]
        queue_buildup_trend = self._analyze_trend(pending_jobs)
        
        # Calculate utilization efficiency (running jobs / total capacity)
        running_jobs = [stat['running_jobs'] for stat in scheduler_stats]
        total_jobs = [stat['pending_jobs'] + stat['running_jobs'] for stat in scheduler_stats]
        
        utilization_ratios = []
        for running, total in zip(running_jobs, total_jobs):
            if total > 0:
                utilization_ratios.append(running / total)
        
        utilization_efficiency = statistics.mean(utilization_ratios) if utilization_ratios else 0.0
        
        # Analyze execution time trends
        execution_times = [stat['avg_execution_time'] for stat in scheduler_stats if stat['avg_execution_time']]
        execution_time_trend = self._analyze_trend(execution_times) if execution_times else 'insufficient_data'
        
        result = {
            'average_throughput': average_throughput,
            'average_queue_time': average_queue_time,
            'queue_buildup_trend': queue_buildup_trend,
            'utilization_efficiency': utilization_efficiency,
            'execution_time_trend': execution_time_trend,
            'sample_count': len(scheduler_stats),
            'average_pending_jobs': statistics.mean(pending_jobs),
            'average_running_jobs': statistics.mean(running_jobs),
            'analysis_period': {
                'start': start_time,
                'end': end_time
            }
        }
        
        self._cache_result(cache_key, result)
        return result
    
    def analyze_novelty_fitness_tradeoffs(self, start_time: Optional[float] = None,
                                        end_time: Optional[float] = None) -> Dict[str, Any]:
        """
        Analyze novelty vs fitness trade-offs over time.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            
        Returns:
            Dict[str, Any]: Novelty vs fitness trade-off analysis results
        """
        cache_key = f"novelty_fitness_tradeoffs_{start_time}_{end_time}"
        if self._is_cached(cache_key):
            return self._cache[cache_key]
        
        # Query completed experiments with both fitness and novelty scores
        experiments = self.database.query_experiments(
            start_time=start_time,
            end_time=end_time,
            status='COMPLETED'
        )
        
        # Filter experiments with both fitness and novelty scores
        scored_experiments = [
            exp for exp in experiments
            if exp['fitness_score'] is not None and exp['novelty_score'] is not None
        ]
        
        if len(scored_experiments) < self.config['min_samples_for_analysis']:
            return {
                'fitness_novelty_correlation': 0.0,
                'average_fitness': 0.0,
                'average_novelty': 0.0,
                'tradeoff_trend': 'insufficient_data',
                'sample_count': len(scored_experiments)
            }
        
        # Calculate correlation between fitness and novelty
        fitness_scores = [exp['fitness_score'] for exp in scored_experiments]
        novelty_scores = [exp['novelty_score'] for exp in scored_experiments]
        
        fitness_novelty_correlation = self._calculate_correlation(fitness_scores, novelty_scores)
        
        # Calculate averages
        average_fitness = statistics.mean(fitness_scores)
        average_novelty = statistics.mean(novelty_scores)
        
        # Analyze trade-off trend over time
        scored_experiments.sort(key=lambda x: x['timestamp'])
        
        # Calculate moving averages
        window_size = min(20, len(scored_experiments) // 5)
        fitness_trend = []
        novelty_trend = []
        
        for i in range(window_size - 1, len(scored_experiments)):
            window_experiments = scored_experiments[i - window_size + 1:i + 1]
            window_fitness = [exp['fitness_score'] for exp in window_experiments]
            window_novelty = [exp['novelty_score'] for exp in window_experiments]
            
            fitness_trend.append(statistics.mean(window_fitness))
            novelty_trend.append(statistics.mean(window_novelty))
        
        # Analyze trends
        fitness_trend_direction = self._analyze_trend(fitness_trend)
        novelty_trend_direction = self._analyze_trend(novelty_trend)
        
        # Determine trade-off trend
        if fitness_trend_direction == 'increasing' and novelty_trend_direction == 'decreasing':
            tradeoff_trend = 'fitness_focused'
        elif fitness_trend_direction == 'decreasing' and novelty_trend_direction == 'increasing':
            tradeoff_trend = 'novelty_focused'
        elif fitness_trend_direction == 'increasing' and novelty_trend_direction == 'increasing':
            tradeoff_trend = 'balanced_improvement'
        elif fitness_trend_direction == 'decreasing' and novelty_trend_direction == 'decreasing':
            tradeoff_trend = 'declining_performance'
        else:
            tradeoff_trend = 'stable'
        
        result = {
            'fitness_novelty_correlation': fitness_novelty_correlation,
            'average_fitness': average_fitness,
            'average_novelty': average_novelty,
            'tradeoff_trend': tradeoff_trend,
            'fitness_trend': fitness_trend_direction,
            'novelty_trend': novelty_trend_direction,
            'sample_count': len(scored_experiments),
            'fitness_scores': fitness_scores,
            'novelty_scores': novelty_scores,
            'analysis_period': {
                'start': start_time,
                'end': end_time
            }
        }
        
        self._cache_result(cache_key, result)
        return result
    
    def analyze_experiment_type_distribution(self, start_time: Optional[float] = None,
                                           end_time: Optional[float] = None) -> Dict[str, Any]:
        """
        Analyze experiment type distribution and success rates.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            
        Returns:
            Dict[str, Any]: Experiment type distribution analysis results
        """
        cache_key = f"experiment_type_distribution_{start_time}_{end_time}"
        if self._is_cached(cache_key):
            return self._cache[cache_key]
        
        # Query all experiments
        experiments = self.database.query_experiments(
            start_time=start_time,
            end_time=end_time
        )
        
        if len(experiments) < self.config['min_samples_for_analysis']:
            return {
                'type_distribution': {},
                'success_rates_by_type': {},
                'trends_by_type': {},
                'sample_count': len(experiments)
            }
        
        # Count experiments by type
        type_counts = Counter(exp['experiment_type'] for exp in experiments)
        type_distribution = dict(type_counts)
        
        # Calculate success rates by type
        success_rates_by_type = {}
        trends_by_type = {}
        
        for exp_type in type_distribution.keys():
            type_experiments = [exp for exp in experiments if exp['experiment_type'] == exp_type]
            completed_count = len([exp for exp in type_experiments if exp['status'] == 'COMPLETED'])
            success_rate = completed_count / len(type_experiments) if type_experiments else 0.0
            success_rates_by_type[exp_type] = success_rate
            
            # Analyze trend for this type
            if len(type_experiments) >= 10:  # Need enough samples for trend analysis
                type_experiments.sort(key=lambda x: x['timestamp'])
                success_over_time = []
                window_size = min(10, len(type_experiments) // 3)
                
                for i in range(window_size - 1, len(type_experiments)):
                    window_experiments = type_experiments[i - window_size + 1:i + 1]
                    window_completed = len([exp for exp in window_experiments if exp['status'] == 'COMPLETED'])
                    window_success_rate = window_completed / len(window_experiments)
                    success_over_time.append(window_success_rate)
                
                trends_by_type[exp_type] = self._analyze_trend(success_over_time)
            else:
                trends_by_type[exp_type] = 'insufficient_data'
        
        result = {
            'type_distribution': type_distribution,
            'success_rates_by_type': success_rates_by_type,
            'trends_by_type': trends_by_type,
            'total_experiments': len(experiments),
            'unique_types': len(type_distribution),
            'sample_count': len(experiments),
            'analysis_period': {
                'start': start_time,
                'end': end_time
            }
        }
        
        self._cache_result(cache_key, result)
        return result
    
    def generate_meta_report(self, start_time: Optional[float] = None,
                           end_time: Optional[float] = None) -> Dict[str, Any]:
        """
        Generate comprehensive meta-metrics report.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            
        Returns:
            Dict[str, Any]: Comprehensive meta-metrics report
        """
        report = {
            'report_timestamp': time.time(),
            'analysis_period': {
                'start': start_time,
                'end': end_time
            },
            'success_rates': self.compute_success_rates(start_time, end_time),
            'mutation_effectiveness': self.analyze_mutation_effectiveness(start_time, end_time),
            'resource_efficiency': self.compute_resource_efficiency(start_time, end_time),
            'scheduler_performance': self.analyze_scheduler_performance(start_time, end_time),
            'novelty_fitness_tradeoffs': self.analyze_novelty_fitness_tradeoffs(start_time, end_time),
            'experiment_type_distribution': self.analyze_experiment_type_distribution(start_time, end_time)
        }
        
        # Add summary insights
        report['summary_insights'] = self._generate_summary_insights(report)
        
        return report
    
    def _analyze_trend(self, values: List[float]) -> str:
        """
        Analyze trend in a list of values.
        
        Args:
            values (List[float]): List of values to analyze
            
        Returns:
            str: Trend direction ('increasing', 'decreasing', 'stable', 'insufficient_data')
        """
        if len(values) < 3:
            return 'insufficient_data'
        
        # Calculate linear regression slope
        n = len(values)
        x_values = list(range(n))
        
        # Calculate slope using least squares
        x_mean = statistics.mean(x_values)
        y_mean = statistics.mean(values)
        
        numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_values, values))
        denominator = sum((x - x_mean) ** 2 for x in x_values)
        
        if denominator == 0:
            return 'stable'
        
        slope = numerator / denominator
        
        # Determine trend based on slope
        if slope > 0.01:  # Threshold for increasing trend
            return 'increasing'
        elif slope < -0.01:  # Threshold for decreasing trend
            return 'decreasing'
        else:
            return 'stable'
    
    def _calculate_correlation(self, x_values: List[float], y_values: List[float]) -> float:
        """
        Calculate Pearson correlation coefficient.
        
        Args:
            x_values (List[float]): X values
            y_values (List[float]): Y values
            
        Returns:
            float: Correlation coefficient
        """
        if len(x_values) != len(y_values) or len(x_values) < 2:
            return 0.0
        
        n = len(x_values)
        x_mean = statistics.mean(x_values)
        y_mean = statistics.mean(y_values)
        
        numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_values, y_values))
        
        x_variance = sum((x - x_mean) ** 2 for x in x_values)
        y_variance = sum((y - y_mean) ** 2 for y in y_values)
        
        denominator = (x_variance * y_variance) ** 0.5
        
        if denominator == 0:
            return 0.0
        
        return numerator / denominator
    
    def _generate_summary_insights(self, report: Dict[str, Any]) -> List[str]:
        """
        Generate summary insights from the meta-report.
        
        Args:
            report (Dict[str, Any]): Meta-report data
            
        Returns:
            List[str]: List of summary insights
        """
        insights = []
        
        # Success rate insights
        success_rates = report['success_rates']
        if success_rates['sample_count'] >= self.config['min_samples_for_analysis']:
            overall_rate = success_rates['overall_success_rate']
            if overall_rate > 0.8:
                insights.append(f"High overall success rate: {overall_rate:.1%}")
            elif overall_rate < 0.5:
                insights.append(f"Low overall success rate: {overall_rate:.1%}")
            
            if success_rates['trend'] == 'increasing':
                insights.append("Success rate is improving over time")
            elif success_rates['trend'] == 'decreasing':
                insights.append("Success rate is declining over time")
        
        # Mutation effectiveness insights
        mutation_eff = report['mutation_effectiveness']
        if mutation_eff['sample_count'] >= self.config['min_samples_for_analysis']:
            if mutation_eff['overall_success_rate'] > 0.6:
                insights.append("Mutation operations are generally effective")
            elif mutation_eff['overall_success_rate'] < 0.3:
                insights.append("Mutation operations need improvement")
        
        # Resource efficiency insights
        resource_eff = report['resource_efficiency']
        if resource_eff['sample_count'] >= self.config['min_samples_for_analysis']:
            if resource_eff['efficiency_score'] > 0.5:
                insights.append("Good resource efficiency (high fitness per unit time)")
            elif resource_eff['efficiency_score'] < 0.2:
                insights.append("Poor resource efficiency (low fitness per unit time)")
        
        # Scheduler performance insights
        scheduler_perf = report['scheduler_performance']
        if scheduler_perf['sample_count'] >= self.config['min_samples_for_analysis']:
            if scheduler_perf['queue_buildup_trend'] == 'increasing':
                insights.append("Queue buildup is increasing - consider scaling resources")
            elif scheduler_perf['utilization_efficiency'] < 0.5:
                insights.append("Low scheduler utilization efficiency")
        
        # Novelty vs fitness insights
        novelty_fitness = report['novelty_fitness_tradeoffs']
        if novelty_fitness['sample_count'] >= self.config['min_samples_for_analysis']:
            correlation = novelty_fitness['fitness_novelty_correlation']
            if correlation > 0.3:
                insights.append("Fitness and novelty are positively correlated")
            elif correlation < -0.3:
                insights.append("Fitness and novelty are negatively correlated (trade-off)")
            
            if novelty_fitness['tradeoff_trend'] == 'fitness_focused':
                insights.append("System is focusing on fitness over novelty")
            elif novelty_fitness['tradeoff_trend'] == 'novelty_focused':
                insights.append("System is focusing on novelty over fitness")
        
        return insights
    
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
        """Clear the analysis cache."""
        self._cache.clear()
        self._cache_timestamps.clear()
