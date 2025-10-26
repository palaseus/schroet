"""
Unit tests for Layer 11 ImprovementLedger
"""

import unittest
import tempfile
import os
from unittest.mock import Mock, patch
from self_improvement.improvement_ledger import ImprovementLedger


class TestImprovementLedger(unittest.TestCase):
    """Test cases for ImprovementLedger."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Use temporary database for testing
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.ledger = ImprovementLedger(self.temp_db.name)
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Remove temporary database
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
    
    def test_initialization(self):
        """Test ImprovementLedger initialization."""
        self.assertIsNotNone(self.ledger.db_path)
        self.assertTrue(os.path.exists(self.temp_db.name))
    
    def test_log_proposal(self):
        """Test logging improvement proposal."""
        proposal_data = {
            'parameter': 'timeout',
            'current_value': 5.0,
            'proposed_value': 4.0
        }
        
        proposal_id = self.ledger.log_proposal(
            proposal_type='parameter_tuning',
            target_layer=6,
            proposal_data=proposal_data,
            risk_score=0.2,
            confidence=0.9,
            rationale='Timeout optimization',
            expected_outcome='Improved responsiveness'
        )
        
        self.assertIsInstance(proposal_id, int)
        self.assertGreater(proposal_id, 0)
    
    def test_log_stress_test(self):
        """Test logging stress test."""
        parameters = {
            'multiplier': 10,
            'target_layer': 6
        }
        
        metrics_before = {
            'cpu_usage': 0.5,
            'memory_usage': 0.6
        }
        
        metrics_after = {
            'cpu_usage': 0.8,
            'memory_usage': 0.9
        }
        
        test_id = self.ledger.log_stress_test(
            test_type='high_volume_load',
            parameters=parameters,
            outcome='passed',
            metrics_before=metrics_before,
            metrics_after=metrics_after,
            rollback_snapshot='snapshot_123',
            duration_seconds=5.5
        )
        
        self.assertIsInstance(test_id, int)
        self.assertGreater(test_id, 0)
    
    def test_log_applied_improvement(self):
        """Test logging applied improvement."""
        # First log a proposal
        proposal_id = self.ledger.log_proposal(
            proposal_type='parameter_tuning',
            target_layer=6,
            proposal_data={},
            risk_score=0.2,
            confidence=0.9
        )
        
        # Then log the applied improvement
        improvement_id = self.ledger.log_applied_improvement(
            proposal_id=proposal_id,
            outcome='success',
            rollback_snapshot='snapshot_456',
            metrics_before={'performance': 0.7},
            metrics_after={'performance': 0.8},
            governance_approval='approved'
        )
        
        self.assertIsInstance(improvement_id, int)
        self.assertGreater(improvement_id, 0)
    
    def test_log_health_snapshot(self):
        """Test logging health snapshot."""
        performance_metrics = {
            'cpu_usage': 0.6,
            'memory_usage': 0.7,
            'response_time': 1.2
        }
        
        layer_health = {
            'layer_5': 0.8,
            'layer_6': 0.7,
            'layer_7': 0.9
        }
        
        snapshot_id = self.ledger.log_health_snapshot(
            coherence_score=0.85,
            performance_metrics=performance_metrics,
            violation_count=2,
            layer_health=layer_health,
            overall_health_score=0.8
        )
        
        self.assertIsInstance(snapshot_id, int)
        self.assertGreater(snapshot_id, 0)
    
    def test_log_activity(self):
        """Test logging general activity."""
        activity_data = {
            'action': 'improvement_cycle',
            'proposals_generated': 3,
            'proposals_applied': 1
        }
        
        log_id = self.ledger.log_activity(
            activity_type='improvement_cycle',
            activity_data=activity_data,
            outcome='completed'
        )
        
        self.assertIsInstance(log_id, int)
        self.assertGreater(log_id, 0)
    
    def test_get_proposals(self):
        """Test retrieving proposals."""
        # Log some test proposals
        self.ledger.log_proposal('parameter_tuning', 6, {}, 0.2, 0.9)
        self.ledger.log_proposal('strategy_refinement', 8, {}, 0.4, 0.8)
        
        # Get all proposals
        proposals = self.ledger.get_proposals()
        self.assertEqual(len(proposals), 2)
        
        # Get proposals by status
        proposals_pending = self.ledger.get_proposals(status='pending')
        self.assertEqual(len(proposals_pending), 2)
        
        # Get proposals by target layer
        proposals_layer6 = self.ledger.get_proposals(target_layer=6)
        self.assertEqual(len(proposals_layer6), 1)
        self.assertEqual(proposals_layer6[0]['target_layer'], 6)
    
    def test_get_stress_tests(self):
        """Test retrieving stress tests."""
        # Log some test stress tests
        self.ledger.log_stress_test('high_volume_load', {}, 'passed')
        self.ledger.log_stress_test('conflict_injection', {}, 'failed')
        
        # Get all stress tests
        tests = self.ledger.get_stress_tests()
        self.assertEqual(len(tests), 2)
        
        # Get tests by type
        load_tests = self.ledger.get_stress_tests(test_type='high_volume_load')
        self.assertEqual(len(load_tests), 1)
        self.assertEqual(load_tests[0]['test_type'], 'high_volume_load')
    
    def test_get_health_snapshots(self):
        """Test retrieving health snapshots."""
        # Log some test snapshots
        self.ledger.log_health_snapshot(0.8, {}, 0)
        self.ledger.log_health_snapshot(0.9, {}, 1)
        
        # Get snapshots
        snapshots = self.ledger.get_health_snapshots()
        self.assertEqual(len(snapshots), 2)
        
        # Check snapshot data (order may vary due to timing)
        coherence_scores = [s['coherence_score'] for s in snapshots]
        self.assertIn(0.8, coherence_scores)
        self.assertIn(0.9, coherence_scores)
    
    def test_update_proposal_status(self):
        """Test updating proposal status."""
        # Log a proposal
        proposal_id = self.ledger.log_proposal('parameter_tuning', 6, {}, 0.2, 0.9)
        
        # Update status
        self.ledger.update_proposal_status(proposal_id, 'applied')
        
        # Verify update
        proposals = self.ledger.get_proposals()
        applied_proposals = [p for p in proposals if p['status'] == 'applied']
        self.assertEqual(len(applied_proposals), 1)
        self.assertEqual(applied_proposals[0]['id'], proposal_id)
    
    def test_get_statistics(self):
        """Test getting ledger statistics."""
        # Log some test data
        self.ledger.log_proposal('parameter_tuning', 6, {}, 0.2, 0.9)
        self.ledger.log_proposal('strategy_refinement', 8, {}, 0.4, 0.8)
        self.ledger.log_stress_test('high_volume_load', {}, 'passed')
        self.ledger.log_health_snapshot(0.8, {}, 0)
        
        # Update one proposal status
        proposals = self.ledger.get_proposals()
        self.ledger.update_proposal_status(proposals[0]['id'], 'applied')
        
        # Get statistics
        stats = self.ledger.get_statistics()
        
        self.assertEqual(stats['total_proposals'], 2)
        self.assertEqual(stats['applied_proposals'], 1)
        self.assertEqual(stats['rejected_proposals'], 0)
        self.assertEqual(stats['total_stress_tests'], 1)
        self.assertEqual(stats['passed_stress_tests'], 1)
        self.assertEqual(stats['total_health_snapshots'], 1)
        self.assertIsInstance(stats['avg_coherence_score'], float)
    
    def test_export_data(self):
        """Test exporting ledger data."""
        # Log some test data
        self.ledger.log_proposal('parameter_tuning', 6, {}, 0.2, 0.9)
        self.ledger.log_stress_test('high_volume_load', {}, 'passed')
        
        # Export all data
        json_export = self.ledger.export_data(format='json')
        str_export = self.ledger.export_data(format='text')
        
        self.assertIsInstance(json_export, str)
        self.assertIsInstance(str_export, str)
        
        # Test JSON parsing
        import json
        parsed_json = json.loads(json_export)
        self.assertIn('improvement_proposals', parsed_json)
        self.assertIn('stress_tests', parsed_json)
        self.assertEqual(len(parsed_json['improvement_proposals']), 1)
        self.assertEqual(len(parsed_json['stress_tests']), 1)
        
        # Export specific table
        proposals_export = self.ledger.export_data(table_name='improvement_proposals')
        parsed_proposals = json.loads(proposals_export)
        self.assertIn('improvement_proposals', parsed_proposals)
        self.assertNotIn('stress_tests', parsed_proposals)
    
    def test_database_error_handling(self):
        """Test error handling with database issues."""
        # Test with invalid database path
        with self.assertRaises(Exception):
            invalid_ledger = ImprovementLedger('/invalid/path/database.db')
    
    def test_json_serialization(self):
        """Test JSON serialization of complex data."""
        complex_data = {
            'nested': {
                'value': 123,
                'list': [1, 2, 3],
                'dict': {'key': 'value'}
            },
            'timestamp': '2024-01-01T00:00:00'
        }
        
        proposal_id = self.ledger.log_proposal(
            proposal_type='test',
            target_layer=5,
            proposal_data=complex_data,
            risk_score=0.1,
            confidence=0.9
        )
        
        proposals = self.ledger.get_proposals()
        retrieved_data = proposals[0]['proposal_data']
        
        self.assertEqual(retrieved_data['nested']['value'], 123)
        self.assertEqual(retrieved_data['nested']['list'], [1, 2, 3])
        self.assertEqual(retrieved_data['nested']['dict']['key'], 'value')


if __name__ == '__main__':
    unittest.main()
