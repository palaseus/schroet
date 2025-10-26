"""
Performance Monitor for Layer 11

Monitors Layers 5-10 for performance plateaus, bottlenecks, and degradation.
Tracks key metrics and detects anomalies using statistical analysis.
"""

import sqlite3
import json
import logging
import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from collections import deque
from pathlib import Path
import numpy as np


class PerformanceMonitor:
    """Monitors performance across Layers 5-10 and detects anomalies."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.monitoring_config = config.get('monitoring_config', {})
        self.monitored_layers = config.get('monitored_layers', [5, 6, 7, 8, 9, 10])
        
        # Performance tracking
        self.performance_window = self.monitoring_config.get('performance_window', 20)
        self.anomaly_threshold = self.monitoring_config.get('anomaly_detection_threshold', 2.5)
        self.plateau_window = self.monitoring_config.get('plateau_detection_window', 10)
        
        # Metrics storage
        self.metrics_history = {
            layer: deque(maxlen=self.performance_window) 
            for layer in self.monitored_layers
        }
        
        # Integration paths
        self.integration_paths = config.get('integration', {})
        
        self.logger.info(f"PerformanceMonitor initialized for layers {self.monitored_layers}")
    
    def collect_layer_metrics(self, layer: int) -> Dict[str, Any]:
        """Collect metrics from a specific layer."""
        try:
            if layer == 5:
                return self._collect_layer5_metrics()
            elif layer == 6:
                return self._collect_layer6_metrics()
            elif layer == 7:
                return self._collect_layer7_metrics()
            elif layer == 8:
                return self._collect_layer8_metrics()
            elif layer == 9:
                return self._collect_layer9_metrics()
            elif layer == 10:
                return self._collect_layer10_metrics()
            else:
                self.logger.warning(f"Unknown layer {layer}")
                return {}
        except Exception as e:
            self.logger.error(f"Error collecting metrics for layer {layer}: {e}")
            return {}
    
    def _collect_layer5_metrics(self) -> Dict[str, Any]:
        """Collect Layer 5 (Observation) metrics."""
        metrics = {}
        
        try:
            # Read from metrics database
            metrics_db = self.integration_paths.get('layer5_metrics_db', './metrics.db')
            if Path(metrics_db).exists():
                with sqlite3.connect(metrics_db) as conn:
                    cursor = conn.cursor()
                    
                    # Get recent metrics count
                    cursor.execute("SELECT COUNT(*) FROM metrics WHERE timestamp > datetime('now', '-1 hour')")
                    metrics['recent_metrics_count'] = cursor.fetchone()[0]
                    
                    # Get average processing time
                    cursor.execute("SELECT AVG(processing_time) FROM metrics WHERE timestamp > datetime('now', '-1 hour')")
                    avg_time = cursor.fetchone()[0]
                    metrics['avg_processing_time'] = avg_time if avg_time else 0.0
                    
                    # Get anomaly detection rate
                    cursor.execute("SELECT COUNT(*) FROM metrics WHERE anomaly_score > 0.5 AND timestamp > datetime('now', '-1 hour')")
                    anomaly_count = cursor.fetchone()[0]
                    metrics['anomaly_detection_rate'] = anomaly_count / max(metrics['recent_metrics_count'], 1)
                    
        except Exception as e:
            self.logger.error(f"Error collecting Layer 5 metrics: {e}")
            metrics['error'] = str(e)
        
        return metrics
    
    def _collect_layer6_metrics(self) -> Dict[str, Any]:
        """Collect Layer 6 (Experiment Generation) metrics."""
        metrics = {}
        
        try:
            # Simulate Layer 6 metrics collection
            # In a real implementation, this would read from Layer 6's internal metrics
            metrics['experiments_generated'] = np.random.poisson(10)
            metrics['avg_experiment_complexity'] = np.random.uniform(0.3, 0.8)
            metrics['success_rate'] = np.random.uniform(0.7, 0.95)
            metrics['processing_time'] = np.random.uniform(0.1, 2.0)
            
        except Exception as e:
            self.logger.error(f"Error collecting Layer 6 metrics: {e}")
            metrics['error'] = str(e)
        
        return metrics
    
    def _collect_layer7_metrics(self) -> Dict[str, Any]:
        """Collect Layer 7 (Insight) metrics."""
        metrics = {}
        
        try:
            # Read from knowledge graph
            kg_path = self.integration_paths.get('layer7_knowledge_graph', './insight_cache.db')
            if Path(kg_path).exists():
                with sqlite3.connect(kg_path) as conn:
                    cursor = conn.cursor()
                    
                    # Get insight generation rate
                    cursor.execute("SELECT COUNT(*) FROM insights WHERE timestamp > datetime('now', '-1 hour')")
                    metrics['insights_generated'] = cursor.fetchone()[0]
                    
                    # Get pattern mining effectiveness
                    cursor.execute("SELECT COUNT(*) FROM patterns WHERE confidence > 0.7")
                    high_conf_patterns = cursor.fetchone()[0]
                    cursor.execute("SELECT COUNT(*) FROM patterns")
                    total_patterns = cursor.fetchone()[0]
                    metrics['pattern_confidence_rate'] = high_conf_patterns / max(total_patterns, 1)
                    
        except Exception as e:
            self.logger.error(f"Error collecting Layer 7 metrics: {e}")
            metrics['error'] = str(e)
        
        return metrics
    
    def _collect_layer8_metrics(self) -> Dict[str, Any]:
        """Collect Layer 8 (Strategy) metrics."""
        metrics = {}
        
        try:
            # Read from strategy ledger
            strategy_db = self.integration_paths.get('layer8_strategy_ledger', './strategy_ledger.db')
            if Path(strategy_db).exists():
                with sqlite3.connect(strategy_db) as conn:
                    cursor = conn.cursor()
                    
                    # Get strategy generation rate
                    cursor.execute("SELECT COUNT(*) FROM strategies WHERE timestamp > datetime('now', '-1 hour')")
                    metrics['strategies_generated'] = cursor.fetchone()[0]
                    
                    # Get strategy effectiveness
                    cursor.execute("SELECT AVG(effectiveness_score) FROM strategies WHERE timestamp > datetime('now', '-1 hour')")
                    avg_effectiveness = cursor.fetchone()[0]
                    metrics['avg_strategy_effectiveness'] = avg_effectiveness if avg_effectiveness else 0.0
                    
        except Exception as e:
            self.logger.error(f"Error collecting Layer 8 metrics: {e}")
            metrics['error'] = str(e)
        
        return metrics
    
    def _collect_layer9_metrics(self) -> Dict[str, Any]:
        """Collect Layer 9 (Meta-Architecture) metrics."""
        metrics = {}
        
        try:
            # Read from evolution ledger
            evolution_db = self.integration_paths.get('layer9_evolution_ledger', './meta_evolution_ledger.db')
            if Path(evolution_db).exists():
                with sqlite3.connect(evolution_db) as conn:
                    cursor = conn.cursor()
                    
                    # Get evolution proposals
                    cursor.execute("SELECT COUNT(*) FROM evolution_proposals WHERE timestamp > datetime('now', '-1 hour')")
                    metrics['evolution_proposals'] = cursor.fetchone()[0]
                    
                    # Get architectural changes
                    cursor.execute("SELECT COUNT(*) FROM architectural_changes WHERE timestamp > datetime('now', '-1 hour')")
                    metrics['architectural_changes'] = cursor.fetchone()[0]
                    
        except Exception as e:
            self.logger.error(f"Error collecting Layer 9 metrics: {e}")
            metrics['error'] = str(e)
        
        return metrics
    
    def _collect_layer10_metrics(self) -> Dict[str, Any]:
        """Collect Layer 10 (Governance) metrics."""
        metrics = {}
        
        try:
            # Read from governance ledger
            governance_db = self.integration_paths.get('layer10_governance_ledger', './governance_ledger.db')
            if Path(governance_db).exists():
                with sqlite3.connect(governance_db) as conn:
                    cursor = conn.cursor()
                    
                    # Get audit violations
                    cursor.execute("SELECT COUNT(*) FROM audit_violations WHERE timestamp > datetime('now', '-1 hour')")
                    metrics['audit_violations'] = cursor.fetchone()[0]
                    
                    # Get coherence score
                    cursor.execute("SELECT AVG(coherence_score) FROM coherence_snapshots WHERE timestamp > datetime('now', '-1 hour')")
                    avg_coherence = cursor.fetchone()[0]
                    metrics['avg_coherence_score'] = avg_coherence if avg_coherence else 0.0
                    
                    # Get arbitration decisions
                    cursor.execute("SELECT COUNT(*) FROM arbitration_decisions WHERE timestamp > datetime('now', '-1 hour')")
                    metrics['arbitration_decisions'] = cursor.fetchone()[0]
                    
        except Exception as e:
            self.logger.error(f"Error collecting Layer 10 metrics: {e}")
            metrics['error'] = str(e)
        
        return metrics
    
    def collect_all_metrics(self) -> Dict[int, Dict[str, Any]]:
        """Collect metrics from all monitored layers."""
        all_metrics = {}
        
        for layer in self.monitored_layers:
            layer_metrics = self.collect_layer_metrics(layer)
            all_metrics[layer] = layer_metrics
            
            # Store in history for trend analysis
            self.metrics_history[layer].append({
                'timestamp': datetime.now().isoformat(),
                'metrics': layer_metrics
            })
        
        return all_metrics
    
    def detect_anomalies(self, layer: int) -> List[Dict[str, Any]]:
        """Detect performance anomalies for a specific layer."""
        anomalies = []
        
        if layer not in self.metrics_history or len(self.metrics_history[layer]) < 5:
            return anomalies
        
        try:
            # Get recent metrics
            recent_metrics = list(self.metrics_history[layer])[-10:]
            
            # Analyze key performance indicators
            kpis = ['processing_time', 'success_rate', 'avg_processing_time', 
                   'anomaly_detection_rate', 'avg_strategy_effectiveness', 
                   'avg_coherence_score']
            
            for kpi in kpis:
                values = []
                for entry in recent_metrics:
                    if kpi in entry['metrics'] and entry['metrics'][kpi] is not None:
                        values.append(entry['metrics'][kpi])
                
                if len(values) >= 5:
                    # Calculate z-score for anomaly detection
                    mean_val = statistics.mean(values)
                    stdev_val = statistics.stdev(values) if len(values) > 1 else 0
                    
                    if stdev_val > 0:
                        latest_value = values[-1]
                        z_score = abs((latest_value - mean_val) / stdev_val)
                        
                        if z_score > self.anomaly_threshold:
                            anomalies.append({
                                'layer': layer,
                                'metric': kpi,
                                'value': latest_value,
                                'mean': mean_val,
                                'z_score': z_score,
                                'severity': 'high' if z_score > 3.0 else 'medium',
                                'timestamp': datetime.now().isoformat()
                            })
        
        except Exception as e:
            self.logger.error(f"Error detecting anomalies for layer {layer}: {e}")
        
        return anomalies
    
    def detect_performance_plateaus(self, layer: int) -> List[Dict[str, Any]]:
        """Detect performance plateaus for a specific layer."""
        plateaus = []
        
        if layer not in self.metrics_history or len(self.metrics_history[layer]) < self.plateau_window:
            return plateaus
        
        try:
            # Get recent metrics
            recent_metrics = list(self.metrics_history[layer])[-self.plateau_window:]
            
            # Analyze key performance indicators for plateaus
            kpis = ['success_rate', 'avg_strategy_effectiveness', 'avg_coherence_score']
            
            for kpi in kpis:
                values = []
                for entry in recent_metrics:
                    if kpi in entry['metrics'] and entry['metrics'][kpi] is not None:
                        values.append(entry['metrics'][kpi])
                
                if len(values) >= self.plateau_window:
                    # Check for plateau (low variance over time)
                    variance = statistics.variance(values) if len(values) > 1 else 0
                    mean_val = statistics.mean(values)
                    
                    # Consider it a plateau if variance is very low relative to mean
                    if mean_val > 0 and variance / mean_val < 0.05:  # 5% threshold
                        plateaus.append({
                            'layer': layer,
                            'metric': kpi,
                            'mean_value': mean_val,
                            'variance': variance,
                            'plateau_duration': len(values),
                            'timestamp': datetime.now().isoformat()
                        })
        
        except Exception as e:
            self.logger.error(f"Error detecting plateaus for layer {layer}: {e}")
        
        return plateaus
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary."""
        summary = {
            'timestamp': datetime.now().isoformat(),
            'layers': {},
            'overall_health': 'unknown',
            'anomalies': [],
            'plateaus': []
        }
        
        # Collect current metrics
        current_metrics = self.collect_all_metrics()
        
        # Analyze each layer
        layer_health_scores = []
        
        for layer in self.monitored_layers:
            layer_summary = {
                'current_metrics': current_metrics.get(layer, {}),
                'health_score': 0.0,
                'anomalies': self.detect_anomalies(layer),
                'plateaus': self.detect_performance_plateaus(layer)
            }
            
            # Calculate layer health score
            layer_metrics = current_metrics.get(layer, {})
            health_factors = []
            
            # Success rate factor
            if 'success_rate' in layer_metrics:
                health_factors.append(layer_metrics['success_rate'])
            elif 'pattern_confidence_rate' in layer_metrics:
                health_factors.append(layer_metrics['pattern_confidence_rate'])
            elif 'avg_coherence_score' in layer_metrics:
                health_factors.append(layer_metrics['avg_coherence_score'])
            
            # Processing efficiency factor
            if 'avg_processing_time' in layer_metrics and layer_metrics['avg_processing_time'] > 0:
                # Lower processing time is better, normalize to 0-1
                efficiency = min(1.0, 1.0 / layer_metrics['avg_processing_time'])
                health_factors.append(efficiency)
            
            # Calculate overall health score
            if health_factors:
                layer_summary['health_score'] = statistics.mean(health_factors)
                layer_health_scores.append(layer_summary['health_score'])
            
            summary['layers'][f'layer_{layer}'] = layer_summary
            
            # Collect anomalies and plateaus
            summary['anomalies'].extend(layer_summary['anomalies'])
            summary['plateaus'].extend(layer_summary['plateaus'])
        
        # Calculate overall system health
        if layer_health_scores:
            avg_health = statistics.mean(layer_health_scores)
            if avg_health >= 0.8:
                summary['overall_health'] = 'excellent'
            elif avg_health >= 0.6:
                summary['overall_health'] = 'good'
            elif avg_health >= 0.4:
                summary['overall_health'] = 'fair'
            else:
                summary['overall_health'] = 'poor'
            
            summary['overall_health_score'] = avg_health
        
        return summary
    
    def get_trend_analysis(self, layer: int, metric: str, window: int = 10) -> Dict[str, Any]:
        """Analyze trends for a specific metric."""
        if layer not in self.metrics_history or len(self.metrics_history[layer]) < window:
            return {'trend': 'insufficient_data', 'slope': 0.0}
        
        try:
            # Get recent values
            recent_entries = list(self.metrics_history[layer])[-window:]
            values = []
            timestamps = []
            
            for entry in recent_entries:
                if metric in entry['metrics'] and entry['metrics'][metric] is not None:
                    values.append(entry['metrics'][metric])
                    timestamps.append(datetime.fromisoformat(entry['timestamp']))
            
            if len(values) < 3:
                return {'trend': 'insufficient_data', 'slope': 0.0}
            
            # Calculate linear trend
            x = np.arange(len(values))
            y = np.array(values)
            
            # Simple linear regression
            slope = np.polyfit(x, y, 1)[0]
            
            # Determine trend direction
            if abs(slope) < 0.01:
                trend = 'stable'
            elif slope > 0:
                trend = 'improving'
            else:
                trend = 'declining'
            
            return {
                'trend': trend,
                'slope': slope,
                'values': values,
                'timestamps': [t.isoformat() for t in timestamps],
                'window_size': len(values)
            }
        
        except Exception as e:
            self.logger.error(f"Error analyzing trend for layer {layer}, metric {metric}: {e}")
            return {'trend': 'error', 'slope': 0.0, 'error': str(e)}
    
    def export_metrics(self, format: str = 'json') -> str:
        """Export collected metrics."""
        summary = self.get_performance_summary()
        
        if format == 'json':
            return json.dumps(summary, indent=2, default=str)
        else:
            return str(summary)
