"""
Unit tests for ArchitectureMonitor component of Layer 9.
"""

import unittest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
import json

from meta_arch.architecture_monitor import ArchitectureMonitor, LayerPerformanceTracker, InterLayerDependencyAnalyzer, EvolutionReadinessDetector


class TestLayerPerformanceTracker(unittest.TestCase):
    """Test LayerPerformanceTracker functionality."""
    
    def setUp(self):
        self.tracker = LayerPerformanceTracker("test_layer")
    
    def test_add_metrics(self):
        """Test adding performance metrics."""
        metrics = {
            'throughput': 0.8,
            'latency': 0.2,
            'success_rate': 0.9
        }
        
        self.tracker.add_metrics(metrics)
        
        self.assertEqual(len(self.tracker.metrics_history), 1)
        self.assertEqual(self.tracker.metrics_history[0]['metrics'], metrics)
    
    def test_performance_summary_no_data(self):
        """Test performance summary with no data."""
        summary = self.tracker.get_performance_summary()
        
        self.assertEqual(summary['status'], 'no_data')
        self.assertEqual(summary['layer_name'], 'test_layer')
    
    def test_performance_summary_with_data(self):
        """Test performance summary with data."""
        # Add some metrics
        for i in range(5):
            metrics = {
                'throughput': 0.7 + i * 0.05,
                'latency': 0.3 - i * 0.02,
                'success_rate': 0.8 + i * 0.02
            }
            self.tracker.add_metrics(metrics)
        
        summary = self.tracker.get_performance_summary()
        
        self.assertNotEqual(summary['status'], 'no_data')
        self.assertEqual(summary['layer_name'], 'test_layer')
        self.assertEqual(summary['data_points'], 5)
        self.assertIn('trends', summary)


class TestInterLayerDependencyAnalyzer(unittest.TestCase):
    """Test InterLayerDependencyAnalyzer functionality."""
    
    def setUp(self):
        self.analyzer = InterLayerDependencyAnalyzer()
    
    def test_analyze_dependencies(self):
        """Test dependency analysis."""
        interactions = [
            {'source_layer': 'layer1', 'target_layer': 'layer2', 'frequency': 10},
            {'source_layer': 'layer2', 'target_layer': 'layer4', 'frequency': 8},
            {'source_layer': 'layer3', 'target_layer': 'layer4', 'frequency': 6}
        ]
        
        self.analyzer.analyze_dependencies(interactions)
        
        self.assertIn('layer1', self.analyzer.dependency_graph)
        self.assertIn('layer2', self.analyzer.dependency_graph['layer1'])
        self.assertEqual(self.analyzer.dependency_graph['layer1']['layer2'], 10)
    
    def test_dependency_summary(self):
        """Test dependency summary generation."""
        interactions = [
            {'source_layer': 'layer1', 'target_layer': 'layer2', 'frequency': 10},
            {'source_layer': 'layer2', 'target_layer': 'layer4', 'frequency': 8}
        ]
        
        self.analyzer.analyze_dependencies(interactions)
        summary = self.analyzer.get_dependency_summary()
        
        self.assertIn('dependency_graph', summary)
        self.assertIn('coupling_strength', summary)
        self.assertIn('data_flow_patterns', summary)


class TestEvolutionReadinessDetector(unittest.TestCase):
    """Test EvolutionReadinessDetector functionality."""
    
    def setUp(self):
        self.config = {
            'trigger_thresholds': {
                'performance_plateau_window': 5,
                'performance_degradation_threshold': 0.10,
                'bottleneck_utilization_threshold': 0.85,
                'feedback_decay_threshold': 0.20
            }
        }
        self.detector = EvolutionReadinessDetector(self.config)
    
    def test_detect_performance_plateau(self):
        """Test performance plateau detection."""
        performance_data = [
            {'overall_score': 0.7},
            {'overall_score': 0.71},
            {'overall_score': 0.69},
            {'overall_score': 0.7},
            {'overall_score': 0.72}
        ]
        
        result = self.detector.detect_performance_plateau(performance_data)
        
        self.assertIn('detected', result)
        self.assertIn('variance', result)
        self.assertIn('improvement', result)
    
    def test_detect_bottlenecks(self):
        """Test bottleneck detection."""
        layer_metrics = {
            'layer4': {'utilization': 0.9, 'queue_depth': 5},
            'layer5': {'utilization': 0.6, 'queue_depth': 15}
        }
        
        result = self.detector.detect_bottlenecks(layer_metrics)
        
        self.assertIn('detected', result)
        self.assertIn('bottlenecks', result)
        self.assertIn('severity', result)
    
    def test_detect_feedback_decay(self):
        """Test feedback decay detection."""
        strategy_effectiveness = [
            {'effectiveness': 0.8},
            {'effectiveness': 0.75},
            {'effectiveness': 0.7},
            {'effectiveness': 0.65},
            {'effectiveness': 0.6}
        ]
        
        result = self.detector.detect_feedback_decay(strategy_effectiveness)
        
        self.assertIn('detected', result)
        self.assertIn('trend', result)
        self.assertIn('severity', result)
    
    def test_calculate_readiness_score(self):
        """Test readiness score calculation."""
        trigger_results = {
            'performance_plateau': {'detected': True, 'severity': 'medium'},
            'bottlenecks': {'detected': False},
            'feedback_decay': {'detected': True, 'severity': 'high'},
            'redundancy': {'detected': False}
        }
        
        score = self.detector.calculate_readiness_score(trigger_results)
        
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)


class TestArchitectureMonitor(unittest.TestCase):
    """Test ArchitectureMonitor functionality."""
    
    def setUp(self):
        self.config = {
            'monitoring_config': {
                'metrics_sources': {
                    'layer5_db': ':memory:',
                    'layer7_kg': ':memory:',
                    'layer8_ledger': ':memory:'
                }
            },
            'trigger_thresholds': {
                'performance_plateau_window': 10,
                'performance_degradation_threshold': 0.10,
                'bottleneck_utilization_threshold': 0.85,
                'feedback_decay_threshold': 0.20
            }
        }
        self.monitor = ArchitectureMonitor(self.config)
    
    @patch('sqlite3.connect')
    def test_analyze_system_health(self, mock_connect):
        """Test system health analysis."""
        # Mock database connection
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = []
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor
        
        result = self.monitor.analyze_system_health()
        
        self.assertIn('timestamp', result)
        self.assertIn('health_score', result)
        self.assertIn('layer_performance', result)
    
    def test_detect_inefficiencies(self):
        """Test inefficiency detection."""
        result = self.monitor.detect_inefficiencies()
        
        self.assertIn('timestamp', result)
        self.assertIn('inefficiency_score', result)
        self.assertIn('inefficiencies', result)
        self.assertIn('recommendations', result)
    
    def test_calculate_readiness_score(self):
        """Test readiness score calculation."""
        score = self.monitor.calculate_readiness_score()
        
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)
    
    def test_get_trigger_events(self):
        """Test trigger event detection."""
        events = self.monitor.get_trigger_events()
        
        self.assertIsInstance(events, list)
        for event in events:
            self.assertIn('type', event)
            self.assertIn('severity', event)
            self.assertIn('details', event)
            self.assertIn('timestamp', event)


if __name__ == '__main__':
    unittest.main()
