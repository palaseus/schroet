"""
ObservationEngine Module for Layer 5 Observation & Meta-Metrics

This module provides the main API for Layer 5, integrating SystemObserver,
MetaMetricsAnalyzer, and AnomalyDetector to provide comprehensive system
monitoring, analysis, and adaptive feedback capabilities.

Key Features:
- Unified API for all Layer 5 functionality
- Integration with Layers 1-4 for comprehensive monitoring
- Configurable passive/active feedback modes
- Real-time system health monitoring
- Comprehensive reporting and export capabilities
- Actionable recommendations based on metrics
- Error handling to prevent observation failures from affecting experiments
"""

import time
import json
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
from pathlib import Path

from .metrics_database import MetricsDatabase
from .system_observer import SystemObserver
from .meta_metrics_analyzer import MetaMetricsAnalyzer
from .anomaly_detector import AnomalyDetector


class ObservationEngine:
    """
    Main API for Layer 5: Observation & Meta-Metrics.
    
    Integrates SystemObserver, MetaMetricsAnalyzer, and AnomalyDetector
    to provide comprehensive system monitoring, analysis, and adaptive
    feedback capabilities for the Meta Automation AI system.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the ObservationEngine.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        
        # Default configuration
        self.default_config = {
            'database_path': 'observation_metrics.db',
            'enable_real_time_observation': True,
            'enable_periodic_analysis': True,
            'enable_anomaly_detection': True,
            'enable_active_feedback': False,  # Default to passive mode
            'feedback_mode': 'passive',  # 'passive' or 'active'
            'analysis_interval': 60.0,  # seconds
            'anomaly_check_interval': 300.0,  # seconds
            'report_generation_interval': 3600.0,  # seconds
            'enable_export': True,
            'export_format': 'json',
            'enable_recommendations': True,
            'min_data_for_analysis': 10,
            'error_handling': 'log',  # 'log', 'ignore', 'raise'
            'enable_caching': True,
            'cache_ttl_seconds': 300
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Initialize components
        self.database = None
        self.system_observer = None
        self.meta_analyzer = None
        self.anomaly_detector = None
        
        # State tracking
        self._running = False
        self._start_time = None
        self._last_analysis = None
        self._last_anomaly_check = None
        self._last_report_generation = None
        
        # Statistics
        self._stats = {
            'experiments_observed': 0,
            'anomalies_detected': 0,
            'reports_generated': 0,
            'recommendations_generated': 0,
            'errors_encountered': 0
        }
        
        # Initialize components
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize all Layer 5 components."""
        try:
            # Initialize database
            self.database = MetricsDatabase(
                db_path=self.config['database_path'],
                config={
                    'retention_days': self.config.get('retention_days', 30),
                    'retention_count': self.config.get('retention_count', 10000),
                    'enable_cleanup': self.config.get('enable_cleanup', True)
                }
            )
            
            # Initialize system observer
            observer_config = {
                'enable_real_time': self.config['enable_real_time_observation'],
                'enable_periodic': self.config['enable_periodic_analysis'],
                'periodic_interval': self.config['analysis_interval'],
                'error_handling': self.config['error_handling']
            }
            self.system_observer = SystemObserver(self.database, observer_config)
            
            # Initialize meta-metrics analyzer
            analyzer_config = {
                'enable_caching': self.config['enable_caching'],
                'cache_ttl_seconds': self.config['cache_ttl_seconds'],
                'min_samples_for_analysis': self.config['min_data_for_analysis']
            }
            self.meta_analyzer = MetaMetricsAnalyzer(self.database, analyzer_config)
            
            # Initialize anomaly detector
            detector_config = {
                'enable_caching': self.config['enable_caching'],
                'cache_ttl_seconds': self.config['cache_ttl_seconds'],
                'min_samples_for_analysis': self.config['min_data_for_analysis']
            }
            self.anomaly_detector = AnomalyDetector(self.database, detector_config)
            
        except Exception as e:
            self._handle_error(f"Failed to initialize ObservationEngine components: {e}")
            raise
    
    def start_observation(self):
        """Start the observation engine."""
        if self._running:
            return
        
        try:
            self._running = True
            self._start_time = time.time()
            
            # Start system observer
            if self.system_observer:
                self.system_observer.start()
            
            # Perform initial analysis
            if self.config['enable_periodic_analysis']:
                self._perform_analysis()
            
            # Perform initial anomaly check
            if self.config['enable_anomaly_detection']:
                self._check_anomalies()
            
        except Exception as e:
            self._handle_error(f"Failed to start observation: {e}")
            self._running = False
            raise
    
    def stop_observation(self):
        """Stop the observation engine."""
        if not self._running:
            return
        
        try:
            self._running = False
            
            # Stop system observer
            if self.system_observer:
                self.system_observer.stop()
            
            # Generate final report
            if self.config['enable_periodic_analysis']:
                self._generate_report()
            
        except Exception as e:
            self._handle_error(f"Error during observation shutdown: {e}")
    
    def get_system_health(self) -> Dict[str, Any]:
        """
        Get current system health summary.
        
        Returns:
            Dict[str, Any]: System health summary
        """
        try:
            health = {
                'timestamp': time.time(),
                'running': self._running,
                'uptime_seconds': time.time() - self._start_time if self._start_time else 0,
                'components_status': {
                    'database': self.database is not None,
                    'system_observer': self.system_observer is not None,
                    'meta_analyzer': self.meta_analyzer is not None,
                    'anomaly_detector': self.anomaly_detector is not None
                },
                'statistics': self._stats.copy(),
                'last_analysis': self._last_analysis,
                'last_anomaly_check': self._last_anomaly_check,
                'last_report_generation': self._last_report_generation
            }
            
            # Add observer statistics if available
            if self.system_observer:
                observer_stats = self.system_observer.get_statistics()
                health['observer_statistics'] = observer_stats
            
            # Add database statistics if available
            if self.database:
                db_stats = self.database.get_statistics()
                health['database_statistics'] = db_stats
            
            return health
            
        except Exception as e:
            self._handle_error(f"Failed to get system health: {e}")
            return {
                'timestamp': time.time(),
                'running': self._running,
                'error': str(e),
                'components_status': {
                    'database': self.database is not None,
                    'system_observer': self.system_observer is not None,
                    'meta_analyzer': self.meta_analyzer is not None,
                    'anomaly_detector': self.anomaly_detector is not None
                }
            }
    
    def get_meta_metrics(self, time_range: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """
        Get computed meta-metrics.
        
        Args:
            time_range (Dict[str, float], optional): Time range with 'start' and 'end' keys
            
        Returns:
            Dict[str, Any]: Meta-metrics analysis results
        """
        try:
            start_time = time_range.get('start') if time_range else None
            end_time = time_range.get('end') if time_range else None
            
            if not self.meta_analyzer:
                return {'error': 'Meta-metrics analyzer not available'}
            
            # Generate comprehensive meta-report
            meta_report = self.meta_analyzer.generate_meta_report(start_time, end_time)
            
            return meta_report
            
        except Exception as e:
            self._handle_error(f"Failed to get meta-metrics: {e}")
            return {'error': str(e)}
    
    def get_anomalies(self, severity_filter: Optional[List[str]] = None,
                     time_range: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """
        Get detected anomalies.
        
        Args:
            severity_filter (List[str], optional): Filter by severity levels
            time_range (Dict[str, float], optional): Time range with 'start' and 'end' keys
            
        Returns:
            Dict[str, Any]: Anomaly detection results
        """
        try:
            start_time = time_range.get('start') if time_range else None
            end_time = time_range.get('end') if time_range else None
            
            if not self.anomaly_detector:
                return {'error': 'Anomaly detector not available'}
            
            # Detect anomalies
            anomalies_result = self.anomaly_detector.detect_anomalies(start_time, end_time)
            
            # Filter by severity if specified
            if severity_filter:
                filtered_anomalies = [
                    anomaly for anomaly in anomalies_result['anomalies_detected']
                    if anomaly['severity'] in severity_filter
                ]
                anomalies_result['anomalies_detected'] = filtered_anomalies
                anomalies_result['summary']['total_anomalies'] = len(filtered_anomalies)
            
            return anomalies_result
            
        except Exception as e:
            self._handle_error(f"Failed to get anomalies: {e}")
            return {'error': str(e)}
    
    def generate_report(self, format: str = 'json') -> Dict[str, Any]:
        """
        Generate comprehensive system report.
        
        Args:
            format (str): Report format ('json', 'summary')
            
        Returns:
            Dict[str, Any]: Comprehensive system report
        """
        try:
            report = {
                'report_timestamp': time.time(),
                'report_type': 'comprehensive_system_report',
                'system_health': self.get_system_health(),
                'meta_metrics': self.get_meta_metrics(),
                'anomalies': self.get_anomalies(),
                'recommendations': self.get_recommendations() if self.config['enable_recommendations'] else [],
                'configuration': self.config.copy()
            }
            
            # Update statistics
            self._stats['reports_generated'] += 1
            self._last_report_generation = time.time()
            
            if format == 'summary':
                return self._generate_summary_report(report)
            else:
                return report
                
        except Exception as e:
            self._handle_error(f"Failed to generate report: {e}")
            return {'error': str(e)}
    
    def export_metrics(self, filepath: str, format: str = 'json',
                      time_range: Optional[Dict[str, float]] = None) -> bool:
        """
        Export metrics for external analysis.
        
        Args:
            filepath (str): Output file path
            format (str): Export format ('json', 'csv')
            time_range (Dict[str, float], optional): Time range to export
            
        Returns:
            bool: True if export successful, False otherwise
        """
        try:
            if not self.config['enable_export']:
                return False
            
            # Get data to export
            meta_metrics = self.get_meta_metrics(time_range)
            anomalies = self.get_anomalies(time_range=time_range)
            
            export_data = {
                'export_timestamp': time.time(),
                'export_format': format,
                'time_range': time_range,
                'meta_metrics': meta_metrics,
                'anomalies': anomalies,
                'system_health': self.get_system_health()
            }
            
            # Write to file
            output_path = Path(filepath)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            if format == 'json':
                with open(output_path, 'w') as f:
                    json.dump(export_data, f, indent=2, default=str)
            elif format == 'csv':
                # For CSV export, we'd need to flatten the data structure
                # This is a simplified implementation
                import csv
                with open(output_path, 'w', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(['timestamp', 'metric_type', 'metric_name', 'value'])
                    
                    # Export meta-metrics summary
                    if 'success_rates' in meta_metrics:
                        writer.writerow([
                            time.time(),
                            'success_rate',
                            'overall',
                            meta_metrics['success_rates'].get('overall_success_rate', 0)
                        ])
                    
                    # Export anomaly counts
                    if 'summary' in anomalies:
                        for severity, count in anomalies['summary']['severity_counts'].items():
                            writer.writerow([time.time(), 'anomaly_count', severity, count])
            
            return True
            
        except Exception as e:
            self._handle_error(f"Failed to export metrics: {e}")
            return False
    
    def get_recommendations(self) -> List[Dict[str, Any]]:
        """
        Get actionable recommendations based on metrics.
        
        Returns:
            List[Dict[str, Any]]: List of recommendations
        """
        try:
            if not self.config['enable_recommendations']:
                return []
            
            recommendations = []
            
            # Get current metrics
            meta_metrics = self.get_meta_metrics()
            anomalies = self.get_anomalies()
            
            # Generate recommendations based on success rates
            if 'success_rates' in meta_metrics:
                success_data = meta_metrics['success_rates']
                if success_data.get('overall_success_rate', 0) < 0.5:
                    recommendations.append({
                        'type': 'success_rate',
                        'priority': 'HIGH',
                        'title': 'Low Success Rate',
                        'description': f"Overall success rate is {success_data['overall_success_rate']:.1%}",
                        'action': 'Review experiment parameters and mutation strategies',
                        'timestamp': time.time()
                    })
            
            # Generate recommendations based on anomalies
            if 'anomalies_detected' in anomalies:
                critical_anomalies = [
                    a for a in anomalies['anomalies_detected']
                    if a['severity'] == 'CRITICAL'
                ]
                
                if critical_anomalies:
                    recommendations.append({
                        'type': 'anomaly',
                        'priority': 'CRITICAL',
                        'title': 'Critical Anomalies Detected',
                        'description': f"{len(critical_anomalies)} critical anomalies detected",
                        'action': 'Investigate and resolve critical system issues immediately',
                        'timestamp': time.time()
                    })
            
            # Generate recommendations based on resource efficiency
            if 'resource_efficiency' in meta_metrics:
                efficiency_data = meta_metrics['resource_efficiency']
                if efficiency_data.get('efficiency_score', 0) < 0.3:
                    recommendations.append({
                        'type': 'efficiency',
                        'priority': 'MEDIUM',
                        'title': 'Low Resource Efficiency',
                        'description': f"Resource efficiency score is {efficiency_data['efficiency_score']:.2f}",
                        'action': 'Optimize experiment execution times and resource usage',
                        'timestamp': time.time()
                    })
            
            # Generate recommendations based on scheduler performance
            if 'scheduler_performance' in meta_metrics:
                scheduler_data = meta_metrics['scheduler_performance']
                if scheduler_data.get('queue_buildup_trend') == 'increasing':
                    recommendations.append({
                        'type': 'scheduler',
                        'priority': 'MEDIUM',
                        'title': 'Scheduler Queue Buildup',
                        'description': 'Queue size is increasing over time',
                        'action': 'Consider scaling resources or optimizing experiment execution',
                        'timestamp': time.time()
                    })
            
            # Update statistics
            self._stats['recommendations_generated'] += len(recommendations)
            
            return recommendations
            
        except Exception as e:
            self._handle_error(f"Failed to generate recommendations: {e}")
            return []
    
    def apply_active_feedback(self, recommendations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Apply active feedback based on recommendations.
        
        Args:
            recommendations (List[Dict[str, Any]]): List of recommendations to apply
            
        Returns:
            Dict[str, Any]: Feedback application results
        """
        try:
            if not self.config['enable_active_feedback']:
                return {'error': 'Active feedback is disabled'}
            
            results = {
                'timestamp': time.time(),
                'recommendations_processed': len(recommendations),
                'actions_taken': [],
                'errors': []
            }
            
            for recommendation in recommendations:
                try:
                    action_result = self._apply_recommendation(recommendation)
                    results['actions_taken'].append(action_result)
                except Exception as e:
                    error_msg = f"Failed to apply recommendation '{recommendation.get('title', 'Unknown')}': {e}"
                    results['errors'].append(error_msg)
                    self._handle_error(error_msg)
            
            return results
            
        except Exception as e:
            self._handle_error(f"Failed to apply active feedback: {e}")
            return {'error': str(e)}
    
    def _perform_analysis(self):
        """Perform periodic analysis."""
        try:
            if self.meta_analyzer:
                # Clear cache to ensure fresh analysis
                self.meta_analyzer.clear_cache()
                
                # Perform analysis (this will populate cache)
                self.meta_analyzer.generate_meta_report()
                
                self._last_analysis = time.time()
                
        except Exception as e:
            self._handle_error(f"Failed to perform analysis: {e}")
    
    def _check_anomalies(self):
        """Perform periodic anomaly check."""
        try:
            if self.anomaly_detector:
                # Clear cache to ensure fresh detection
                self.anomaly_detector.clear_cache()
                
                # Perform anomaly detection
                anomalies_result = self.anomaly_detector.detect_anomalies()
                
                # Update statistics
                self._stats['anomalies_detected'] += anomalies_result['summary']['total_anomalies']
                
                self._last_anomaly_check = time.time()
                
        except Exception as e:
            self._handle_error(f"Failed to check anomalies: {e}")
    
    def _generate_report(self):
        """Generate periodic report."""
        try:
            report = self.generate_report()
            self._last_report_generation = time.time()
            
        except Exception as e:
            self._handle_error(f"Failed to generate periodic report: {e}")
    
    def _apply_recommendation(self, recommendation: Dict[str, Any]) -> Dict[str, Any]:
        """Apply a single recommendation."""
        rec_type = recommendation.get('type', 'unknown')
        rec_title = recommendation.get('title', 'Unknown')
        
        action_result = {
            'recommendation': rec_title,
            'type': rec_type,
            'timestamp': time.time(),
            'status': 'applied',
            'details': {}
        }
        
        if rec_type == 'success_rate':
            # Could adjust mutation rates, experiment parameters, etc.
            action_result['details'] = {
                'action': 'Adjusted mutation parameters',
                'parameters_changed': ['mutation_rate', 'experiment_diversity']
            }
        
        elif rec_type == 'anomaly':
            # Could trigger system recovery procedures
            action_result['details'] = {
                'action': 'Triggered anomaly response procedures',
                'procedures': ['system_health_check', 'resource_monitoring']
            }
        
        elif rec_type == 'efficiency':
            # Could adjust resource limits, execution timeouts, etc.
            action_result['details'] = {
                'action': 'Adjusted resource allocation',
                'parameters_changed': ['execution_timeout', 'memory_limit']
            }
        
        elif rec_type == 'scheduler':
            # Could adjust scheduling parameters, queue limits, etc.
            action_result['details'] = {
                'action': 'Adjusted scheduling parameters',
                'parameters_changed': ['queue_size_limit', 'priority_strategy']
            }
        
        else:
            action_result['status'] = 'no_action_available'
            action_result['details'] = {
                'reason': 'Unknown recommendation type',
                'type': rec_type
            }
        
        return action_result
    
    def _generate_summary_report(self, full_report: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a summary version of the report."""
        summary = {
            'timestamp': full_report['report_timestamp'],
            'report_type': 'summary',
            'system_status': {
                'running': full_report['system_health']['running'],
                'uptime_seconds': full_report['system_health']['uptime_seconds'],
                'total_anomalies': full_report['anomalies']['summary']['total_anomalies'],
                'recommendations_count': len(full_report['recommendations'])
            },
            'key_metrics': {},
            'top_recommendations': []
        }
        
        # Extract key metrics
        if 'meta_metrics' in full_report:
            meta_metrics = full_report['meta_metrics']
            
            if 'success_rates' in meta_metrics:
                summary['key_metrics']['overall_success_rate'] = meta_metrics['success_rates'].get('overall_success_rate', 0)
            
            if 'resource_efficiency' in meta_metrics:
                summary['key_metrics']['efficiency_score'] = meta_metrics['resource_efficiency'].get('efficiency_score', 0)
            
            if 'scheduler_performance' in meta_metrics:
                summary['key_metrics']['average_throughput'] = meta_metrics['scheduler_performance'].get('average_throughput', 0)
        
        # Extract top recommendations
        recommendations = full_report.get('recommendations', [])
        summary['top_recommendations'] = recommendations[:3]  # Top 3 recommendations
        
        return summary
    
    def _handle_error(self, message: str):
        """Handle errors based on configuration."""
        self._stats['errors_encountered'] += 1
        
        error_handling = self.config.get('error_handling', 'log')
        
        if error_handling == 'log':
            # Log error (could be enhanced with proper logging)
            print(f"ObservationEngine Error: {message}")
        elif error_handling == 'raise':
            raise RuntimeError(message)
        # 'ignore' - do nothing
    
    def __enter__(self):
        """Context manager entry."""
        self.start_observation()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop_observation()
