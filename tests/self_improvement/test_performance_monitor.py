"""
Unit tests for Layer 11 PerformanceMonitor
"""

import unittest
import tempfile
import json
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

from self_improvement.performance_monitor import PerformanceMonitor


class TestPerformanceMonitor(unittest.TestCase):
    """Test cases for PerformanceMonitor."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'monitoring_config': {
                'performance_window': 10,
                'anomaly_detection_threshold': 2.0,
                'plateau_detection_window': 5,
                'metrics_collection_interval': 60
            },
            'monitored_layers': [5, 6, 7, 8, 9, 10],
            'integration': {
                'layer5_metrics_db': ':memory:',
                'layer7_knowledge_graph': ':memory:',
                'layer8_strategy_ledger': ':memory:',
                'layer9_evolution_ledger': ':memory:',
                'layer10_governance_ledger': ':memory:'
            }
        }
        self.monitor = PerformanceMonitor(self.config)
    
    def test_initialization(self):
        """Test PerformanceMonitor initialization."""
        self.assertEqual(self.monitor.performance_window, 10)
        self.assertEqual(self.monitor.anomaly_threshold, 2.0)
        self.assertEqual(self.monitor.plateau_window, 5)
        self.assertEqual(self.monitor.monitored_layers, [5, 6, 7, 8, 9, 10])
    
    @patch('sqlite3.connect')
    def test_collect_layer5_metrics(self, mock_connect):
        """Test Layer 5 metrics collection."""
        # Mock database connection
        mock_cursor = Mock()
        mock_cursor.fetchone.side_effect = [(10,), (0.5,), (2,)]
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor
        
        # Mock Path.exists to return True
        with patch('pathlib.Path.exists', return_value=True):
            metrics = self.monitor._collect_layer5_metrics()
        
        self.assertIn('recent_metrics_count', metrics)
        self.assertIn('avg_processing_time', metrics)
        self.assertIn('anomaly_detection_rate', metrics)
        self.assertEqual(metrics['recent_metrics_count'], 10)
        self.assertEqual(metrics['avg_processing_time'], 0.5)
    
    def test_collect_layer6_metrics(self):
        """Test Layer 6 metrics collection."""
        metrics = self.monitor._collect_layer6_metrics()
        
        self.assertIn('experiments_generated', metrics)
        self.assertIn('avg_experiment_complexity', metrics)
        self.assertIn('success_rate', metrics)
        self.assertIn('processing_time', metrics)
        self.assertIsInstance(metrics['experiments_generated'], int)
        self.assertIsInstance(metrics['success_rate'], float)
    
    @patch('sqlite3.connect')
    def test_collect_layer7_metrics(self, mock_connect):
        """Test Layer 7 metrics collection."""
        # Mock database connection
        mock_cursor = Mock()
        mock_cursor.fetchone.side_effect = [(5,), (3,), (10,)]
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor
        
        # Mock Path.exists to return True
        with patch('pathlib.Path.exists', return_value=True):
            metrics = self.monitor._collect_layer7_metrics()
        
        self.assertIn('insights_generated', metrics)
        self.assertIn('pattern_confidence_rate', metrics)
        self.assertEqual(metrics['insights_generated'], 5)
        self.assertEqual(metrics['pattern_confidence_rate'], 0.3)
    
    @patch('sqlite3.connect')
    def test_collect_layer8_metrics(self, mock_connect):
        """Test Layer 8 metrics collection."""
        # Mock database connection
        mock_cursor = Mock()
        mock_cursor.fetchone.side_effect = [(3,), (0.8,)]
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor
        
        # Mock Path.exists to return True
        with patch('pathlib.Path.exists', return_value=True):
            metrics = self.monitor._collect_layer8_metrics()
        
        self.assertIn('strategies_generated', metrics)
        self.assertIn('avg_strategy_effectiveness', metrics)
        self.assertEqual(metrics['strategies_generated'], 3)
        self.assertEqual(metrics['avg_strategy_effectiveness'], 0.8)
    
    @patch('sqlite3.connect')
    def test_collect_layer9_metrics(self, mock_connect):
        """Test Layer 9 metrics collection."""
        # Mock database connection
        mock_cursor = Mock()
        mock_cursor.fetchone.side_effect = [(2,), (1,)]
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor
        
        # Mock Path.exists to return True
        with patch('pathlib.Path.exists', return_value=True):
            metrics = self.monitor._collect_layer9_metrics()
        
        self.assertIn('evolution_proposals', metrics)
        self.assertIn('architectural_changes', metrics)
        self.assertEqual(metrics['evolution_proposals'], 2)
        self.assertEqual(metrics['architectural_changes'], 1)
    
    @patch('sqlite3.connect')
    def test_collect_layer10_metrics(self, mock_connect):
        """Test Layer 10 metrics collection."""
        # Mock database connection
        mock_cursor = Mock()
        mock_cursor.fetchone.side_effect = [(1,), (0.85,), (2,)]
        mock_connect.return_value.__enter__.return_value.cursor.return_value = mock_cursor
        
        # Mock Path.exists to return True
        with patch('pathlib.Path.exists', return_value=True):
            metrics = self.monitor._collect_layer10_metrics()
        
        self.assertIn('audit_violations', metrics)
        self.assertIn('avg_coherence_score', metrics)
        self.assertIn('arbitration_decisions', metrics)
        self.assertEqual(metrics['audit_violations'], 1)
        self.assertEqual(metrics['avg_coherence_score'], 0.85)
    
    def test_collect_all_metrics(self):
        """Test collection of metrics from all layers."""
        with patch.object(self.monitor, '_collect_layer5_metrics', return_value={'test': 1}):
            with patch.object(self.monitor, '_collect_layer6_metrics', return_value={'test': 2}):
                with patch.object(self.monitor, '_collect_layer7_metrics', return_value={'test': 3}):
                    with patch.object(self.monitor, '_collect_layer8_metrics', return_value={'test': 4}):
                        with patch.object(self.monitor, '_collect_layer9_metrics', return_value={'test': 5}):
                            with patch.object(self.monitor, '_collect_layer10_metrics', return_value={'test': 6}):
                                all_metrics = self.monitor.collect_all_metrics()
        
        self.assertEqual(len(all_metrics), 6)
        self.assertEqual(all_metrics[5]['test'], 1)
        self.assertEqual(all_metrics[6]['test'], 2)
        self.assertEqual(all_metrics[7]['test'], 3)
        self.assertEqual(all_metrics[8]['test'], 4)
        self.assertEqual(all_metrics[9]['test'], 5)
        self.assertEqual(all_metrics[10]['test'], 6)
    
    def test_detect_anomalies_insufficient_data(self):
        """Test anomaly detection with insufficient data."""
        anomalies = self.monitor.detect_anomalies(5)
        self.assertEqual(len(anomalies), 0)
    
    def test_detect_anomalies_with_data(self):
        """Test anomaly detection with sufficient data."""
        # Add test data to metrics history
        for i in range(10):
            self.monitor.metrics_history[5].append({
                'timestamp': f'2024-01-01T{i:02d}:00:00',
                'metrics': {
                    'processing_time': 1.0 + (i * 0.1),
                    'success_rate': 0.8 + (i * 0.01)
                }
            })
        
        # Add an anomaly (high processing time)
        self.monitor.metrics_history[5].append({
            'timestamp': '2024-01-01T10:00:00',
            'metrics': {
                'processing_time': 5.0,  # This should be detected as anomaly
                'success_rate': 0.8
            }
        })
        
        anomalies = self.monitor.detect_anomalies(5)
        self.assertGreater(len(anomalies), 0)
        
        # Check anomaly properties
        anomaly = anomalies[0]
        self.assertEqual(anomaly['layer'], 5)
        self.assertEqual(anomaly['metric'], 'processing_time')
        self.assertGreater(anomaly['z_score'], self.monitor.anomaly_threshold)
    
    def test_detect_performance_plateaus_insufficient_data(self):
        """Test plateau detection with insufficient data."""
        plateaus = self.monitor.detect_performance_plateaus(5)
        self.assertEqual(len(plateaus), 0)
    
    def test_detect_performance_plateaus_with_data(self):
        """Test plateau detection with sufficient data."""
        # Add plateau data (low variance)
        for i in range(10):
            self.monitor.metrics_history[5].append({
                'timestamp': f'2024-01-01T{i:02d}:00:00',
                'metrics': {
                    'success_rate': 0.75,  # Constant value (plateau)
                    'avg_coherence_score': 0.8
                }
            })
        
        plateaus = self.monitor.detect_performance_plateaus(5)
        self.assertGreater(len(plateaus), 0)
        
        # Check plateau properties
        plateau = plateaus[0]
        self.assertEqual(plateau['layer'], 5)
        self.assertEqual(plateau['metric'], 'success_rate')
        self.assertEqual(plateau['plateau_duration'], 5)  # Should be 5, not 10
    
    def test_get_performance_summary(self):
        """Test performance summary generation."""
        with patch.object(self.monitor, 'collect_all_metrics', return_value={5: {'success_rate': 0.8}}):
            with patch.object(self.monitor, 'detect_anomalies', return_value=[]):
                with patch.object(self.monitor, 'detect_performance_plateaus', return_value=[]):
                    summary = self.monitor.get_performance_summary()
        
        self.assertIn('timestamp', summary)
        self.assertIn('layers', summary)
        self.assertIn('overall_health', summary)
        self.assertIn('anomalies', summary)
        self.assertIn('plateaus', summary)
    
    def test_get_trend_analysis_insufficient_data(self):
        """Test trend analysis with insufficient data."""
        trend = self.monitor.get_trend_analysis(5, 'success_rate', window=10)
        self.assertEqual(trend['trend'], 'insufficient_data')
        self.assertEqual(trend['slope'], 0.0)
    
    def test_get_trend_analysis_with_data(self):
        """Test trend analysis with sufficient data."""
        # Add trend data
        for i in range(10):
            self.monitor.metrics_history[5].append({
                'timestamp': f'2024-01-01T{i:02d}:00:00',
                'metrics': {
                    'success_rate': 0.5 + (i * 0.05)  # Increasing trend
                }
            })
        
        trend = self.monitor.get_trend_analysis(5, 'success_rate', window=10)
        self.assertIn('trend', trend)
        self.assertIn('slope', trend)
        self.assertIn('values', trend)
        self.assertIn('timestamps', trend)
        self.assertGreater(trend['slope'], 0)  # Positive slope (improving)
    
    def test_export_metrics(self):
        """Test metrics export functionality."""
        with patch.object(self.monitor, 'get_performance_summary', return_value={'test': 'data'}):
            json_export = self.monitor.export_metrics(format='json')
            str_export = self.monitor.export_metrics(format='text')
        
        self.assertIsInstance(json_export, str)
        self.assertIsInstance(str_export, str)
        
        # Test JSON parsing
        parsed_json = json.loads(json_export)
        self.assertEqual(parsed_json['test'], 'data')
    
    def test_error_handling_in_collect_metrics(self):
        """Test error handling in metrics collection."""
        # Test Layer 5 with database error
        with patch('sqlite3.connect', side_effect=Exception("Database error")):
            metrics = self.monitor._collect_layer5_metrics()
        
        self.assertIn('error', metrics)
        self.assertEqual(metrics['error'], "Database error")
    
    def test_error_handling_in_anomaly_detection(self):
        """Test error handling in anomaly detection."""
        # Add invalid data to trigger error
        self.monitor.metrics_history[5].append({
            'timestamp': '2024-01-01T00:00:00',
            'metrics': {
                'invalid_metric': 'not_a_number'
            }
        })
        
        # Should not raise exception
        anomalies = self.monitor.detect_anomalies(5)
        self.assertIsInstance(anomalies, list)


if __name__ == '__main__':
    unittest.main()
