"""
Unit tests for Layer 11 StressTestSuite
"""

import unittest
from unittest.mock import Mock, patch
from self_improvement.stress_test_suite import StressTestSuite, StressTestType, StressTestResult


class TestStressTestSuite(unittest.TestCase):
    """Test cases for StressTestSuite."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'stress_test_config': {
                'high_volume_multiplier': 10,
                'conflict_injection_count': 3,
                'violation_test_severity': ['warning', 'critical'],
                'cascade_failure_layers': [6, 7],
                'enable_rollback_snapshots': True
            },
            'sandbox_config': {
                'sandbox_timeout_seconds': 300,
                'max_parallel_sandboxes': 2
            }
        }
        self.stress_suite = StressTestSuite(self.config)
    
    def test_initialization(self):
        """Test StressTestSuite initialization."""
        self.assertEqual(self.stress_suite.high_volume_multiplier, 10)
        self.assertEqual(self.stress_suite.conflict_injection_count, 3)
        self.assertEqual(self.stress_suite.violation_severities, ['warning', 'critical'])
        self.assertEqual(self.stress_suite.cascade_failure_layers, [6, 7])
        self.assertTrue(self.stress_suite.enable_rollback_snapshots)
    
    def test_run_stress_tests_all_types(self):
        """Test running all stress test types."""
        results = self.stress_suite.run_stress_tests()
        
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        
        # Check that all test types were executed
        test_types = [result.test_type for result in results]
        expected_types = list(StressTestType)
        for expected_type in expected_types:
            self.assertIn(expected_type, test_types)
    
    def test_run_stress_tests_specific_types(self):
        """Test running specific stress test types."""
        test_types = [StressTestType.HIGH_VOLUME_LOAD, StressTestType.CONFLICT_INJECTION]
        results = self.stress_suite.run_stress_tests(test_types)
        
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0].test_type, StressTestType.HIGH_VOLUME_LOAD)
        self.assertEqual(results[1].test_type, StressTestType.CONFLICT_INJECTION)
    
    def test_run_high_volume_load_test(self):
        """Test high volume load test execution."""
        with patch('time.sleep'):  # Mock sleep to speed up test
            outcome = self.stress_suite._run_high_volume_load_test()
        
        self.assertIn(outcome, ['passed', 'passed_with_degradation', 'failed', 'error'])
    
    def test_run_conflict_injection_test(self):
        """Test conflict injection test execution."""
        with patch('time.sleep'):  # Mock sleep to speed up test
            outcome = self.stress_suite._run_conflict_injection_test()
        
        self.assertIn(outcome, ['passed', 'passed_with_degradation', 'failed', 'error'])
    
    def test_run_constitutional_violation_test(self):
        """Test constitutional violation test execution."""
        with patch('time.sleep'):  # Mock sleep to speed up test
            outcome = self.stress_suite._run_constitutional_violation_test()
        
        self.assertIn(outcome, ['passed', 'passed_with_degradation', 'failed', 'error'])
    
    def test_run_coherence_degradation_test(self):
        """Test coherence degradation test execution."""
        with patch('time.sleep'):  # Mock sleep to speed up test
            outcome = self.stress_suite._run_coherence_degradation_test()
        
        self.assertIn(outcome, ['passed', 'passed_with_degradation', 'failed', 'error'])
    
    def test_run_cascade_failure_test(self):
        """Test cascade failure test execution."""
        with patch('time.sleep'):  # Mock sleep to speed up test
            outcome = self.stress_suite._run_cascade_failure_test()
        
        self.assertIn(outcome, ['passed', 'passed_with_degradation', 'failed', 'error'])
    
    def test_get_test_parameters(self):
        """Test getting test parameters for different test types."""
        # Test high volume load parameters
        params = self.stress_suite._get_test_parameters(StressTestType.HIGH_VOLUME_LOAD)
        self.assertIn('multiplier', params)
        self.assertEqual(params['multiplier'], 10)
        
        # Test conflict injection parameters
        params = self.stress_suite._get_test_parameters(StressTestType.CONFLICT_INJECTION)
        self.assertIn('conflict_count', params)
        self.assertEqual(params['conflict_count'], 3)
        
        # Test constitutional violation parameters
        params = self.stress_suite._get_test_parameters(StressTestType.CONSTITUTIONAL_VIOLATION)
        self.assertIn('severities', params)
        self.assertEqual(params['severities'], ['warning', 'critical'])
        
        # Test coherence degradation parameters
        params = self.stress_suite._get_test_parameters(StressTestType.COHERENCE_DEGRADATION)
        self.assertIn('belief_conflicts', params)
        
        # Test cascade failure parameters
        params = self.stress_suite._get_test_parameters(StressTestType.CASCADE_FAILURE)
        self.assertIn('failure_layers', params)
        self.assertEqual(params['failure_layers'], [6, 7])
    
    def test_collect_system_metrics(self):
        """Test system metrics collection."""
        metrics = self.stress_suite._collect_system_metrics()
        
        self.assertIsInstance(metrics, dict)
        self.assertIn('timestamp', metrics)
        self.assertIn('cpu_usage', metrics)
        self.assertIn('memory_usage', metrics)
        self.assertIn('active_processes', metrics)
        self.assertIn('response_time', metrics)
        self.assertIn('error_rate', metrics)
        self.assertIn('throughput', metrics)
    
    def test_create_rollback_snapshot(self):
        """Test rollback snapshot creation."""
        snapshot_id = self.stress_suite._create_rollback_snapshot()
        
        self.assertIsInstance(snapshot_id, str)
        self.assertTrue(snapshot_id.startswith('snapshot_'))
    
    def test_restore_from_snapshot(self):
        """Test restoration from rollback snapshot."""
        snapshot_id = "test_snapshot_123"
        
        # Should not raise exception
        with patch('time.sleep'):  # Mock sleep
            self.stress_suite._restore_from_snapshot(snapshot_id)
    
    def test_get_test_statistics_empty(self):
        """Test getting test statistics with no results."""
        stats = self.stress_suite.get_test_statistics()
        
        self.assertEqual(stats['total_tests'], 0)
        self.assertEqual(stats['passed_tests'], 0)
        self.assertEqual(stats['failed_tests'], 0)
    
    def test_get_test_statistics_with_results(self):
        """Test getting test statistics with results."""
        # Add some test results
        self.stress_suite.results = [
            StressTestResult(
                test_type=StressTestType.HIGH_VOLUME_LOAD,
                parameters={},
                outcome='passed',
                metrics_before={},
                metrics_after={},
                duration_seconds=1.0,
                rollback_snapshot=None,
                error_message=None,
                success=True
            ),
            StressTestResult(
                test_type=StressTestType.CONFLICT_INJECTION,
                parameters={},
                outcome='failed',
                metrics_before={},
                metrics_after={},
                duration_seconds=2.0,
                rollback_snapshot=None,
                error_message=None,
                success=False
            )
        ]
        
        stats = self.stress_suite.get_test_statistics()
        
        self.assertEqual(stats['total_tests'], 2)
        self.assertEqual(stats['passed_tests'], 1)
        self.assertEqual(stats['failed_tests'], 1)
        self.assertEqual(stats['success_rate'], 0.5)
        self.assertEqual(stats['average_duration'], 1.5)
    
    def test_export_test_results(self):
        """Test exporting test results."""
        # Add a test result
        self.stress_suite.results = [
            StressTestResult(
                test_type=StressTestType.HIGH_VOLUME_LOAD,
                parameters={'multiplier': 10},
                outcome='passed',
                metrics_before={'cpu_usage': 0.5},
                metrics_after={'cpu_usage': 0.7},
                duration_seconds=1.0,
                rollback_snapshot='snapshot_123',
                error_message=None,
                success=True
            )
        ]
        
        json_export = self.stress_suite.export_test_results(format='json')
        str_export = self.stress_suite.export_test_results(format='text')
        
        self.assertIsInstance(json_export, str)
        self.assertIsInstance(str_export, str)
        
        # Test JSON parsing
        import json
        parsed_json = json.loads(json_export)
        self.assertEqual(len(parsed_json), 1)
        self.assertEqual(parsed_json[0]['test_type'], 'high_volume_load')
    
    def test_error_handling_in_stress_test(self):
        """Test error handling in stress test execution."""
        # Test with invalid test type
        with self.assertRaises(ValueError):
            self.stress_suite._execute_stress_test("invalid_test_type")
    
    def test_error_handling_in_test_execution(self):
        """Test error handling during test execution."""
        # Mock a test execution that raises an exception
        with patch.object(self.stress_suite, '_run_high_volume_load_test', side_effect=Exception("Test error")):
            result = self.stress_suite._execute_stress_test(StressTestType.HIGH_VOLUME_LOAD)
        
        self.assertFalse(result.success)
        self.assertEqual(result.outcome, 'error')
        self.assertIn('Test error', result.error_message)


if __name__ == '__main__':
    unittest.main()
