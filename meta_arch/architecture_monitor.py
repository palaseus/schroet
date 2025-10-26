"""
Architecture Monitor Module for Layer 9: Meta-Architectural Evolution Engine

This module provides comprehensive monitoring of cross-layer performance,
inter-layer dependencies, and evolution readiness indicators to detect
when architectural adjustments are beneficial or necessary.

Key Features:
- Cross-layer performance tracking and analysis
- Inter-layer dependency analysis and coupling detection
- Evolution readiness detection (plateaus, bottlenecks, decay)
- Trigger condition evaluation and scoring
- Integration with Layer 5, 7, and 8 data sources
"""

import os
import json
import sqlite3
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import deque
import numpy as np


class LayerPerformanceTracker:
    """Tracks individual layer performance metrics."""
    
    def __init__(self, layer_name: str):
        self.layer_name = layer_name
        self.metrics_history = deque(maxlen=50)  # Keep last 50 measurements
        self.performance_trends = {}
    
    def add_metrics(self, metrics: Dict[str, Any]):
        """Add new performance metrics for this layer."""
        timestamp = datetime.now().isoformat()
        self.metrics_history.append({
            'timestamp': timestamp,
            'metrics': metrics
        })
        self._update_trends()
    
    def _update_trends(self):
        """Calculate performance trends from recent history."""
        if len(self.metrics_history) < 3:
            return
        
        # Extract key metrics
        throughput_values = []
        latency_values = []
        success_rates = []
        
        for entry in self.metrics_history:
            metrics = entry['metrics']
            throughput_values.append(metrics.get('throughput', 0))
            latency_values.append(metrics.get('latency', 0))
            success_rates.append(metrics.get('success_rate', 0))
        
        # Calculate trends (simple linear regression slope)
        self.performance_trends = {
            'throughput_trend': self._calculate_trend(throughput_values),
            'latency_trend': self._calculate_trend(latency_values),
            'success_rate_trend': self._calculate_trend(success_rates),
            'volatility': self._calculate_volatility(success_rates)
        }
    
    def _calculate_trend(self, values: List[float]) -> float:
        """Calculate trend slope using linear regression."""
        if len(values) < 2:
            return 0.0
        
        x = np.arange(len(values))
        y = np.array(values)
        
        # Simple linear regression
        n = len(x)
        slope = (n * np.sum(x * y) - np.sum(x) * np.sum(y)) / (n * np.sum(x**2) - np.sum(x)**2)
        return float(slope)
    
    def _calculate_volatility(self, values: List[float]) -> float:
        """Calculate volatility (standard deviation) of values."""
        if len(values) < 2:
            return 0.0
        return float(np.std(values))
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary."""
        if not self.metrics_history:
            return {
                'layer_name': self.layer_name,
                'status': 'no_data',
                'current_metrics': {},
                'trends': {},
                'data_points': 0,
                'last_updated': None
            }
        
        latest = self.metrics_history[-1]['metrics']
        return {
            'layer_name': self.layer_name,
            'status': 'active',
            'current_metrics': latest,
            'trends': self.performance_trends,
            'data_points': len(self.metrics_history),
            'last_updated': self.metrics_history[-1]['timestamp']
        }


class InterLayerDependencyAnalyzer:
    """Analyzes dependencies and coupling between layers."""
    
    def __init__(self):
        self.dependency_graph = {}
        self.coupling_strength = {}
        self.data_flow_patterns = {}
    
    def analyze_dependencies(self, layer_interactions: List[Dict[str, Any]]):
        """Analyze layer dependencies from interaction data."""
        # Build dependency graph
        for interaction in layer_interactions:
            source = interaction.get('source_layer')
            target = interaction.get('target_layer')
            frequency = interaction.get('frequency', 1)
            
            if source not in self.dependency_graph:
                self.dependency_graph[source] = {}
            
            self.dependency_graph[source][target] = frequency
        
        # Calculate coupling strength
        self._calculate_coupling_strength()
        
        # Detect data flow patterns
        self._detect_data_flow_patterns()
    
    def _calculate_coupling_strength(self):
        """Calculate coupling strength between layers."""
        for source, targets in self.dependency_graph.items():
            total_interactions = sum(targets.values())
            for target, frequency in targets.items():
                coupling_key = f"{source}->{target}"
                self.coupling_strength[coupling_key] = frequency / total_interactions
    
    def _detect_data_flow_patterns(self):
        """Detect patterns in data flow between layers."""
        # Simple pattern detection - can be enhanced
        for source, targets in self.dependency_graph.items():
            if len(targets) > 3:
                self.data_flow_patterns[source] = 'fan_out'
            elif len(targets) == 1:
                self.data_flow_patterns[source] = 'single_target'
            else:
                self.data_flow_patterns[source] = 'moderate_fan_out'
    
    def get_dependency_summary(self) -> Dict[str, Any]:
        """Get comprehensive dependency analysis."""
        return {
            'dependency_graph': self.dependency_graph,
            'coupling_strength': self.coupling_strength,
            'data_flow_patterns': self.data_flow_patterns,
            'high_coupling_pairs': self._get_high_coupling_pairs(),
            'potential_bottlenecks': self._detect_bottlenecks()
        }
    
    def _get_high_coupling_pairs(self) -> List[Tuple[str, str, float]]:
        """Get layer pairs with high coupling strength."""
        high_coupling = []
        for coupling_key, strength in self.coupling_strength.items():
            if strength > 0.7:  # High coupling threshold
                source, target = coupling_key.split('->')
                high_coupling.append((source, target, strength))
        
        return sorted(high_coupling, key=lambda x: x[2], reverse=True)
    
    def _detect_bottlenecks(self) -> List[str]:
        """Detect potential bottleneck layers."""
        bottlenecks = []
        
        # Layers with high fan-in
        fan_in_counts = {}
        for source, targets in self.dependency_graph.items():
            for target in targets:
                fan_in_counts[target] = fan_in_counts.get(target, 0) + 1
        
        for layer, fan_in in fan_in_counts.items():
            if fan_in > 3:  # High fan-in threshold
                bottlenecks.append(f"{layer}_high_fan_in")
        
        return bottlenecks


class EvolutionReadinessDetector:
    """Detects when architectural evolution is warranted."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.trigger_thresholds = config.get('trigger_thresholds', {})
        self.plateau_window = self.trigger_thresholds.get('performance_plateau_window', 10)
        self.degradation_threshold = self.trigger_thresholds.get('performance_degradation_threshold', 0.10)
        self.bottleneck_threshold = self.trigger_thresholds.get('bottleneck_utilization_threshold', 0.85)
        self.feedback_decay_threshold = self.trigger_thresholds.get('feedback_decay_threshold', 0.20)
    
    def detect_performance_plateau(self, performance_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect performance plateaus using convergence window analysis."""
        if len(performance_data) < self.plateau_window:
            return {'detected': False, 'reason': 'insufficient_data'}
        
        # Extract performance metrics
        metrics = []
        for entry in performance_data[-self.plateau_window:]:
            metrics.append(entry.get('overall_score', 0))
        
        # Check for plateau (low variance, minimal improvement)
        variance = np.var(metrics)
        improvement = metrics[-1] - metrics[0]
        
        plateau_detected = variance < 0.01 and improvement < 0.02
        
        return {
            'detected': plateau_detected,
            'variance': variance,
            'improvement': improvement,
            'window_size': self.plateau_window,
            'metrics_analyzed': metrics
        }
    
    def detect_bottlenecks(self, layer_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Detect resource bottlenecks and utilization issues."""
        bottlenecks = []
        
        for layer_name, metrics in layer_metrics.items():
            utilization = metrics.get('utilization', 0)
            queue_depth = metrics.get('queue_depth', 0)
            processing_time = metrics.get('avg_processing_time', 0)
            
            if utilization > self.bottleneck_threshold:
                bottlenecks.append({
                    'layer': layer_name,
                    'type': 'high_utilization',
                    'value': utilization,
                    'threshold': self.bottleneck_threshold
                })
            
            if queue_depth > 10:  # Arbitrary threshold
                bottlenecks.append({
                    'layer': layer_name,
                    'type': 'queue_overflow',
                    'value': queue_depth,
                    'threshold': 10
                })
        
        return {
            'detected': len(bottlenecks) > 0,
            'bottlenecks': bottlenecks,
            'severity': 'high' if len(bottlenecks) > 2 else 'medium' if len(bottlenecks) > 0 else 'low'
        }
    
    def detect_feedback_decay(self, strategy_effectiveness: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect diminishing returns from Layer 8 strategies."""
        if len(strategy_effectiveness) < 5:
            return {'detected': False, 'reason': 'insufficient_data'}
        
        # Extract effectiveness scores
        effectiveness_scores = [entry.get('effectiveness', 0) for entry in strategy_effectiveness]
        
        # Calculate trend
        trend = self._calculate_trend(effectiveness_scores)
        
        # Check for decay (negative trend)
        decay_detected = trend < -self.feedback_decay_threshold
        
        return {
            'detected': decay_detected,
            'trend': trend,
            'threshold': -self.feedback_decay_threshold,
            'scores': effectiveness_scores,
            'severity': 'high' if trend < -0.3 else 'medium' if trend < -0.1 else 'low'
        }
    
    def detect_redundancy(self, layer_functionality: Dict[str, List[str]]) -> Dict[str, Any]:
        """Detect duplicate functionality across layers."""
        redundancy_pairs = []
        
        layers = list(layer_functionality.keys())
        for i, layer1 in enumerate(layers):
            for layer2 in layers[i+1:]:
                functions1 = set(layer_functionality[layer1])
                functions2 = set(layer_functionality[layer2])
                
                overlap = functions1.intersection(functions2)
                if len(overlap) > 0:
                    redundancy_pairs.append({
                        'layer1': layer1,
                        'layer2': layer2,
                        'overlapping_functions': list(overlap),
                        'overlap_percentage': len(overlap) / max(len(functions1), len(functions2))
                    })
        
        return {
            'detected': len(redundancy_pairs) > 0,
            'redundancy_pairs': redundancy_pairs,
            'severity': 'high' if len(redundancy_pairs) > 2 else 'medium' if len(redundancy_pairs) > 0 else 'low'
        }
    
    def _calculate_trend(self, values: List[float]) -> float:
        """Calculate trend slope."""
        if len(values) < 2:
            return 0.0
        
        x = np.arange(len(values))
        y = np.array(values)
        
        n = len(x)
        slope = (n * np.sum(x * y) - np.sum(x) * np.sum(y)) / (n * np.sum(x**2) - np.sum(x)**2)
        return float(slope)
    
    def calculate_readiness_score(self, trigger_results: Dict[str, Any]) -> float:
        """Calculate overall evolution readiness score."""
        score = 0.0
        weights = {
            'performance_plateau': 0.3,
            'bottlenecks': 0.25,
            'feedback_decay': 0.25,
            'redundancy': 0.2
        }
        
        for trigger_type, weight in weights.items():
            if trigger_type in trigger_results:
                result = trigger_results[trigger_type]
                if result.get('detected', False):
                    severity = result.get('severity', 'low')
                    severity_multiplier = {'low': 0.3, 'medium': 0.6, 'high': 1.0}.get(severity, 0.3)
                    score += weight * severity_multiplier
        
        return min(score, 1.0)  # Cap at 1.0


class ArchitectureMonitor:
    """
    Main architecture monitoring component for Layer 9.
    
    Observes cross-layer performance, analyzes dependencies, and detects
    evolution readiness indicators to determine when architectural
    adjustments are beneficial.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Architecture Monitor.
        
        Args:
            config (Dict[str, Any]): Configuration parameters
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.layer_trackers = {}
        self.dependency_analyzer = InterLayerDependencyAnalyzer()
        self.readiness_detector = EvolutionReadinessDetector(config)
        
        # Data sources configuration
        self.metrics_sources = config.get('monitoring_config', {}).get('metrics_sources', {})
        
        self.logger.info("ArchitectureMonitor initialized")
    
    def analyze_system_health(self) -> Dict[str, Any]:
        """Aggregate cross-layer metrics and analyze system health."""
        try:
            # Load metrics from various sources
            layer5_metrics = self._load_layer5_metrics()
            layer7_insights = self._load_layer7_insights()
            layer8_strategies = self._load_layer8_strategies()
            
            # Analyze each layer's performance
            layer_performance = {}
            for layer_name in ['layer1', 'layer2', 'layer3', 'layer4', 'layer5', 'layer6', 'layer7', 'layer8']:
                if layer_name in layer5_metrics:
                    tracker = self.layer_trackers.get(layer_name, LayerPerformanceTracker(layer_name))
                    tracker.add_metrics(layer5_metrics[layer_name])
                    self.layer_trackers[layer_name] = tracker
                    layer_performance[layer_name] = tracker.get_performance_summary()
            
            # Analyze inter-layer dependencies
            dependency_summary = self.dependency_analyzer.get_dependency_summary()
            
            # Calculate overall health score
            health_score = self._calculate_health_score(layer_performance, dependency_summary)
            
            return {
                'timestamp': datetime.now().isoformat(),
                'health_score': health_score,
                'layer_performance': layer_performance,
                'dependency_analysis': dependency_summary,
                'data_sources': {
                    'layer5_metrics': len(layer5_metrics),
                    'layer7_insights': len(layer7_insights),
                    'layer8_strategies': len(layer8_strategies)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing system health: {e}")
            return {
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'health_score': 0.0
            }
    
    def detect_inefficiencies(self) -> Dict[str, Any]:
        """Identify architectural problems and inefficiencies."""
        try:
            # Get current system health
            health_data = self.analyze_system_health()
            
            # Detect various types of inefficiencies
            inefficiencies = {
                'performance_plateau': self.readiness_detector.detect_performance_plateau(
                    health_data.get('layer_performance', {}).values()
                ),
                'bottlenecks': self.readiness_detector.detect_bottlenecks(
                    health_data.get('layer_performance', {})
                ),
                'feedback_decay': self.readiness_detector.detect_feedback_decay(
                    self._get_strategy_effectiveness_data()
                ),
                'redundancy': self.readiness_detector.detect_redundancy(
                    self._get_layer_functionality_data()
                )
            }
            
            # Calculate overall inefficiency score
            inefficiency_score = self._calculate_inefficiency_score(inefficiencies)
            
            return {
                'timestamp': datetime.now().isoformat(),
                'inefficiency_score': inefficiency_score,
                'inefficiencies': inefficiencies,
                'recommendations': self._generate_recommendations(inefficiencies)
            }
            
        except Exception as e:
            self.logger.error(f"Error detecting inefficiencies: {e}")
            return {
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'inefficiency_score': 0.0
            }
    
    def calculate_readiness_score(self) -> float:
        """Determine if evolution is warranted based on current conditions."""
        try:
            inefficiencies = self.detect_inefficiencies()
            return self.readiness_detector.calculate_readiness_score(
                inefficiencies.get('inefficiencies', {})
            )
        except Exception as e:
            self.logger.error(f"Error calculating readiness score: {e}")
            return 0.0
    
    def get_trigger_events(self) -> List[Dict[str, Any]]:
        """Return list of active trigger conditions."""
        try:
            inefficiencies = self.detect_inefficiencies()
            triggers = []
            
            for trigger_type, result in inefficiencies.get('inefficiencies', {}).items():
                if result.get('detected', False):
                    triggers.append({
                        'type': trigger_type,
                        'severity': result.get('severity', 'low'),
                        'details': result,
                        'timestamp': datetime.now().isoformat()
                    })
            
            return triggers
            
        except Exception as e:
            self.logger.error(f"Error getting trigger events: {e}")
            return []
    
    def _load_layer5_metrics(self) -> Dict[str, Any]:
        """Load metrics from Layer 5 ObservationEngine."""
        try:
            db_path = self.metrics_sources.get('layer5_db', './metrics.db')
            if not os.path.exists(db_path):
                return {}
            
            with sqlite3.connect(db_path) as conn:
                cursor = conn.cursor()
                
                # Get recent metrics (last 24 hours)
                cursor.execute("""
                    SELECT layer_name, metric_name, metric_value, timestamp
                    FROM metrics 
                    WHERE timestamp > datetime('now', '-1 day')
                    ORDER BY timestamp DESC
                """)
                
                metrics = {}
                for row in cursor.fetchall():
                    layer_name, metric_name, metric_value, timestamp = row
                    if layer_name not in metrics:
                        metrics[layer_name] = {}
                    metrics[layer_name][metric_name] = metric_value
                
                return metrics
                
        except Exception as e:
            self.logger.warning(f"Could not load Layer 5 metrics: {e}")
            return {}
    
    def _load_layer7_insights(self) -> List[Dict[str, Any]]:
        """Load insights from Layer 7 KnowledgeGraph."""
        try:
            kg_path = self.metrics_sources.get('layer7_kg', './insight_cache.db')
            if not os.path.exists(kg_path):
                return []
            
            with sqlite3.connect(kg_path) as conn:
                cursor = conn.cursor()
                
                # Get recent insights
                cursor.execute("""
                    SELECT insight_type, content, confidence, timestamp
                    FROM insights 
                    WHERE timestamp > datetime('now', '-7 days')
                    ORDER BY timestamp DESC
                """)
                
                insights = []
                for row in cursor.fetchall():
                    insight_type, content, confidence, timestamp = row
                    insights.append({
                        'type': insight_type,
                        'content': content,
                        'confidence': confidence,
                        'timestamp': timestamp
                    })
                
                return insights
                
        except Exception as e:
            self.logger.warning(f"Could not load Layer 7 insights: {e}")
            return []
    
    def _load_layer8_strategies(self) -> List[Dict[str, Any]]:
        """Load strategies from Layer 8 StrategyLedger."""
        try:
            ledger_path = self.metrics_sources.get('layer8_ledger', './strategy_ledger.db')
            if not os.path.exists(ledger_path):
                return []
            
            with sqlite3.connect(ledger_path) as conn:
                cursor = conn.cursor()
                
                # Get recent strategies
                cursor.execute("""
                    SELECT description, confidence, status, timestamp
                    FROM strategies 
                    WHERE timestamp > datetime('now', '-7 days')
                    ORDER BY timestamp DESC
                """)
                
                strategies = []
                for row in cursor.fetchall():
                    description, confidence, status, timestamp = row
                    strategies.append({
                        'description': description,
                        'confidence': confidence,
                        'status': status,
                        'timestamp': timestamp
                    })
                
                return strategies
                
        except Exception as e:
            self.logger.warning(f"Could not load Layer 8 strategies: {e}")
            return []
    
    def _get_strategy_effectiveness_data(self) -> List[Dict[str, Any]]:
        """Get strategy effectiveness data for feedback decay detection."""
        strategies = self._load_layer8_strategies()
        effectiveness_data = []
        
        for strategy in strategies:
            # Simple effectiveness calculation based on confidence and status
            effectiveness = strategy.get('confidence', 0)
            if strategy.get('status') == 'applied':
                effectiveness *= 1.2  # Boost for applied strategies
            
            effectiveness_data.append({
                'effectiveness': effectiveness,
                'timestamp': strategy.get('timestamp')
            })
        
        return effectiveness_data
    
    def _get_layer_functionality_data(self) -> Dict[str, List[str]]:
        """Get layer functionality data for redundancy detection."""
        # This is a simplified mapping - in practice, this would be more sophisticated
        return {
            'layer1': ['execution', 'resource_management', 'logging'],
            'layer2': ['generation', 'mutation', 'parameter_randomization'],
            'layer3': ['evaluation', 'fitness_calculation', 'novelty_tracking'],
            'layer4': ['scheduling', 'orchestration', 'parallel_execution'],
            'layer5': ['observation', 'monitoring', 'anomaly_detection'],
            'layer6': ['experiment_loop', 'artifact_generation', 'validation'],
            'layer7': ['insight_generation', 'pattern_mining', 'behavior_detection'],
            'layer8': ['strategy_synthesis', 'policy_management', 'outcome_simulation']
        }
    
    def _calculate_health_score(self, layer_performance: Dict[str, Any], 
                               dependency_summary: Dict[str, Any]) -> float:
        """Calculate overall system health score."""
        if not layer_performance:
            return 0.0
        
        # Calculate average layer performance
        layer_scores = []
        for layer_name, performance in layer_performance.items():
            if performance.get('status') != 'no_data':
                current_metrics = performance.get('current_metrics', {})
                success_rate = current_metrics.get('success_rate', 0)
                throughput = current_metrics.get('throughput', 0)
                latency = current_metrics.get('latency', 0)
                
                # Simple health score calculation
                layer_score = (success_rate + min(throughput, 1.0) + max(0, 1.0 - latency)) / 3
                layer_scores.append(layer_score)
        
        if not layer_scores:
            return 0.0
        
        avg_layer_score = sum(layer_scores) / len(layer_scores)
        
        # Adjust for dependency issues
        high_coupling_pairs = dependency_summary.get('high_coupling_pairs', [])
        coupling_penalty = min(len(high_coupling_pairs) * 0.1, 0.3)
        
        return max(0.0, avg_layer_score - coupling_penalty)
    
    def _calculate_inefficiency_score(self, inefficiencies: Dict[str, Any]) -> float:
        """Calculate overall inefficiency score."""
        score = 0.0
        weights = {
            'performance_plateau': 0.3,
            'bottlenecks': 0.25,
            'feedback_decay': 0.25,
            'redundancy': 0.2
        }
        
        for inefficiency_type, weight in weights.items():
            if inefficiency_type in inefficiencies:
                result = inefficiencies[inefficiency_type]
                if result.get('detected', False):
                    severity = result.get('severity', 'low')
                    severity_multiplier = {'low': 0.3, 'medium': 0.6, 'high': 1.0}.get(severity, 0.3)
                    score += weight * severity_multiplier
        
        return min(score, 1.0)
    
    def _generate_recommendations(self, inefficiencies: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on detected inefficiencies."""
        recommendations = []
        
        for inefficiency_type, result in inefficiencies.items():
            if result.get('detected', False):
                if inefficiency_type == 'performance_plateau':
                    recommendations.append("Consider parameter adjustment or architectural modification to break performance plateau")
                elif inefficiency_type == 'bottlenecks':
                    bottlenecks = result.get('bottlenecks', [])
                    for bottleneck in bottlenecks:
                        recommendations.append(f"Address {bottleneck['type']} in {bottleneck['layer']}")
                elif inefficiency_type == 'feedback_decay':
                    recommendations.append("Review and adjust Layer 8 strategy effectiveness or meta-policy configuration")
                elif inefficiency_type == 'redundancy':
                    recommendations.append("Consider consolidating overlapping functionality between layers")
        
        return recommendations


if __name__ == "__main__":
    # Test the ArchitectureMonitor
    config = {
        'monitoring_config': {
            'metrics_sources': {
                'layer5_db': './metrics.db',
                'layer7_kg': './insight_cache.db',
                'layer8_ledger': './strategy_ledger.db'
            }
        },
        'trigger_thresholds': {
            'performance_plateau_window': 10,
            'performance_degradation_threshold': 0.10,
            'bottleneck_utilization_threshold': 0.85,
            'feedback_decay_threshold': 0.20
        }
    }
    
    monitor = ArchitectureMonitor(config)
    
    # Test system health analysis
    health = monitor.analyze_system_health()
    print("System Health Analysis:")
    print(json.dumps(health, indent=2))
    
    # Test inefficiency detection
    inefficiencies = monitor.detect_inefficiencies()
    print("\nInefficiency Detection:")
    print(json.dumps(inefficiencies, indent=2))
    
    # Test readiness score
    readiness = monitor.calculate_readiness_score()
    print(f"\nEvolution Readiness Score: {readiness:.3f}")
    
    # Test trigger events
    triggers = monitor.get_trigger_events()
    print(f"\nActive Triggers: {len(triggers)}")
    for trigger in triggers:
        print(f"  - {trigger['type']}: {trigger['severity']}")
