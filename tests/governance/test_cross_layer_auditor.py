"""
Unit tests for Layer 10 CrossLayerAuditor
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
from governance.cross_layer_auditor import CrossLayerAuditor


class TestCrossLayerAuditor(unittest.TestCase):
    """Test cases for CrossLayerAuditor."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'monitoring_config': {
                'audit_interval_seconds': 300,
                'monitored_layers': [5, 6, 7, 8, 9],
                'enable_real_time_auditing': True
            }
        }
        # Mock constitutional framework
        self.constitutional_framework = Mock()
        self.auditor = CrossLayerAuditor(self.constitutional_framework, self.config)
    
    def test_initialization(self):
        """Test CrossLayerAuditor initialization."""
        self.assertEqual(self.auditor.audit_interval, 300)
        self.assertEqual(self.auditor.monitored_layers, [5, 6, 7, 8, 9])
        self.assertTrue(self.auditor.real_time_auditing)
    
    def test_audit_layer_output(self):
        """Test auditing layer output."""
        layer_output = {
            'layer_id': 6,
            'output_type': 'experiment_result',
            'data': {'success_rate': 0.8, 'novelty_score': 0.6},
            'timestamp': '2025-10-25T20:00:00Z'
        }
        
        audit_result = self.auditor.audit_layer_output(layer_output)
        
        self.assertIsInstance(audit_result, dict)
        self.assertIn('audit_id', audit_result)
        self.assertIn('layer_id', audit_result)
        self.assertIn('violations', audit_result)
        self.assertIn('coherence_score', audit_result)
    
    def test_detect_cross_layer_inconsistencies(self):
        """Test cross-layer inconsistency detection."""
        layer_outputs = [
            {'layer_id': 6, 'data': {'strategy': 'aggressive'}},
            {'layer_id': 8, 'data': {'strategy': 'conservative'}},
            {'layer_id': 9, 'data': {'architecture': 'stable'}}
        ]
        
        inconsistencies = self.auditor.detect_cross_layer_inconsistencies(layer_outputs)
        
        self.assertIsInstance(inconsistencies, list)
        for inconsistency in inconsistencies:
            self.assertIn('type', inconsistency)
            self.assertIn('severity', inconsistency)
            self.assertIn('affected_layers', inconsistency)
    
    def test_detect_objective_drift(self):
        """Test objective drift detection."""
        historical_outputs = [
            {'timestamp': '2025-10-25T19:00:00Z', 'data': {'objective': 'performance'}},
            {'timestamp': '2025-10-25T19:30:00Z', 'data': {'objective': 'performance'}},
            {'timestamp': '2025-10-25T20:00:00Z', 'data': {'objective': 'stability'}}
        ]
        
        drift_result = self.auditor.detect_objective_drift(historical_outputs)
        
        self.assertIsInstance(drift_result, dict)
        self.assertIn('drift_detected', drift_result)
        self.assertIn('drift_magnitude', drift_result)
        self.assertIn('affected_objectives', drift_result)
    
    def test_check_emergent_bias(self):
        """Test emergent bias detection."""
        layer_outputs = [
            {'layer_id': 6, 'data': {'bias_score': 0.1}},
            {'layer_id': 7, 'data': {'bias_score': 0.3}},
            {'layer_id': 8, 'data': {'bias_score': 0.5}}
        ]
        
        bias_result = self.auditor.check_emergent_bias(layer_outputs)
        
        self.assertIsInstance(bias_result, dict)
        self.assertIn('bias_detected', bias_result)
        self.assertIn('bias_type', bias_result)
        self.assertIn('severity', bias_result)
        self.assertIn('recommendations', bias_result)
    
    def test_generate_audit_report(self):
        """Test audit report generation."""
        audit_results = [
            {'layer_id': 6, 'violations': [], 'coherence_score': 0.9},
            {'layer_id': 8, 'violations': [{'type': 'minor'}], 'coherence_score': 0.7}
        ]
        
        report = self.auditor.generate_audit_report(audit_results)
        
        self.assertIsInstance(report, dict)
        self.assertIn('summary', report)
        self.assertIn('violations_by_layer', report)
        self.assertIn('overall_coherence', report)
        self.assertIn('recommendations', report)
    
    def test_error_handling_in_audit(self):
        """Test error handling in audit operations."""
        invalid_output = None
        
        with self.assertRaises(ValueError):
            self.auditor.audit_layer_output(invalid_output)
    
    def test_real_time_auditing_toggle(self):
        """Test real-time auditing toggle."""
        self.auditor.enable_real_time_auditing()
        self.assertTrue(self.auditor.real_time_auditing)
        
        self.auditor.disable_real_time_auditing()
        self.assertFalse(self.auditor.real_time_auditing)


if __name__ == '__main__':
    unittest.main()
