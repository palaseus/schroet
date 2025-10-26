"""
Integration test suite for CoreEngine module

This module tests the CoreEngine class to ensure it correctly integrates
all components and provides a clean API for Layer 2 integration.
"""

import unittest
import sys
import os
import tempfile
import time

# Add the core directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.engine import CoreEngine


class TestCoreEngine(unittest.TestCase):
    """Integration test cases for CoreEngine class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Create a temporary log file for testing
        self.temp_log_file = tempfile.mktemp(suffix='.log')
        
        # Create engine with test configuration
        self.config = {
            'timeout': 5,
            'memory_limit_mb': 50,
            'cpu_limit_sec': 10,
            'log_file': self.temp_log_file,
            'log_level': 'INFO'
        }
        self.engine = CoreEngine(self.config)
    
    def tearDown(self):
        """Clean up after each test method."""
        # Remove temporary log file if it exists
        if os.path.exists(self.temp_log_file):
            os.unlink(self.temp_log_file)
    
    def test_initialization(self):
        """Test CoreEngine initialization."""
        self.assertIsNotNone(self.engine.logger)
        self.assertIsNotNone(self.engine.executor)
        self.assertEqual(self.engine.config['timeout'], 5)
        self.assertEqual(self.engine.config['memory_limit_mb'], 50)
        self.assertEqual(self.engine.execution_count, 0)
    
    def test_successful_code_execution(self):
        """Test successful code execution through CoreEngine."""
        code = """
print("Hello from CoreEngine!")
result = 10 * 5
print(f"10 * 5 = {result}")
"""
        result = self.engine.execute(code)
        
        self.assertTrue(result['success'])
        self.assertIn("Hello from CoreEngine!", result['output'])
        self.assertIn("10 * 5 = 50", result['output'])
        self.assertEqual(result['exit_code'], 0)
        self.assertFalse(result['timeout_occurred'])
        self.assertGreater(result['execution_time'], 0)
        self.assertIn('execution_id', result)
        self.assertIn('timestamp', result)
        self.assertIn('resource_usage', result)
    
    def test_failed_code_execution(self):
        """Test failed code execution through CoreEngine."""
        code = """
print("Starting execution")
x = 1 / 0  # Division by zero
print("This won't be reached")
"""
        result = self.engine.execute(code)
        
        self.assertFalse(result['success'])
        self.assertIn("division by zero", result['error'])
        self.assertNotEqual(result['exit_code'], 0)
        self.assertIn("Starting execution", result['output'])
        self.assertIn('execution_id', result)
        self.assertIn('timestamp', result)
    
    def test_expression_execution(self):
        """Test expression execution through CoreEngine."""
        result = self.engine.execute_expression("2 + 3 * 4")
        
        self.assertTrue(result['success'])
        self.assertEqual(result['result'], 14)
        self.assertEqual(result['output'], "14")
        self.assertIn('execution_id', result)
        self.assertIn('timestamp', result)
    
    def test_performance_metrics_tracking(self):
        """Test that performance metrics are tracked correctly."""
        # Execute some code
        self.engine.execute("print('test1')")
        self.engine.execute("print('test2')")
        self.engine.execute("1 / 0")  # This will fail
        
        metrics = self.engine.get_performance_metrics()
        
        self.assertEqual(metrics['execution_count'], 3)
        self.assertEqual(metrics['successful_executions'], 2)
        self.assertEqual(metrics['failed_executions'], 1)
        self.assertEqual(metrics['success_rate'], 66.67)
        self.assertGreater(metrics['total_execution_time'], 0)
        self.assertGreater(metrics['average_execution_time'], 0)
    
    def test_configuration_update(self):
        """Test dynamic configuration updates."""
        # Update configuration
        new_config = {
            'timeout': 10,
            'memory_limit_mb': 75,
            'log_level': 'DEBUG'
        }
        self.engine.update_config(new_config)
        
        # Check that config was updated
        self.assertEqual(self.engine.config['timeout'], 10)
        self.assertEqual(self.engine.config['memory_limit_mb'], 75)
        self.assertEqual(self.engine.config['log_level'], 'DEBUG')
        
        # Check that executor limits were updated
        executor_config = self.engine.executor.get_config()
        self.assertEqual(executor_config['timeout'], 10)
        self.assertEqual(executor_config['memory_limit_mb'], 75)
    
    def test_status_information(self):
        """Test getting engine status information."""
        status = self.engine.get_status()
        
        self.assertIn('config', status)
        self.assertIn('performance', status)
        self.assertIn('logger_info', status)
        self.assertIn('executor_config', status)
        
        # Check that all expected keys are present
        self.assertEqual(status['config'], self.engine.config)
        self.assertIsInstance(status['performance'], dict)
        self.assertIsInstance(status['logger_info'], dict)
        self.assertIsInstance(status['executor_config'], dict)
    
    def test_metrics_reset(self):
        """Test resetting performance metrics."""
        # Execute some code to generate metrics
        self.engine.execute("print('test')")
        self.engine.execute("print('test2')")
        
        # Verify metrics exist
        metrics_before = self.engine.get_performance_metrics()
        self.assertGreater(metrics_before['execution_count'], 0)
        
        # Reset metrics
        self.engine.reset_metrics()
        
        # Verify metrics are reset
        metrics_after = self.engine.get_performance_metrics()
        self.assertEqual(metrics_after['execution_count'], 0)
        self.assertEqual(metrics_after['successful_executions'], 0)
        self.assertEqual(metrics_after['failed_executions'], 0)
        self.assertEqual(metrics_after['success_rate'], 0)
    
    def test_health_check(self):
        """Test health check functionality."""
        health = self.engine.health_check()
        
        self.assertIn('timestamp', health)
        self.assertIn('overall_status', health)
        self.assertIn('components', health)
        
        # Check that components are healthy
        self.assertEqual(health['overall_status'], 'healthy')
        self.assertEqual(health['components']['logger'], 'healthy')
        self.assertEqual(health['components']['executor'], 'healthy')
    
    def test_logging_integration(self):
        """Test that logging is properly integrated."""
        # Execute code
        result = self.engine.execute("print('logging test')")
        
        # Check that execution was successful and logged
        self.assertTrue(result['success'])
        self.assertIn("logging test", result['output'])
        
        # Check that the logger is properly initialized
        self.assertIsNotNone(self.engine.logger)
        self.assertIsNotNone(self.engine.logger.logger)
        self.assertGreater(len(self.engine.logger.logger.handlers), 0)
    
    def test_timeout_handling(self):
        """Test timeout handling through CoreEngine."""
        # Create engine with very short timeout
        short_config = {
            'timeout': 1,
            'memory_limit_mb': 50,
            'cpu_limit_sec': 10,
            'log_file': self.temp_log_file,
            'log_level': 'INFO'
        }
        short_engine = CoreEngine(short_config)
        
        # Execute code that will timeout
        code = """
import time
print("Starting infinite loop")
while True:
    time.sleep(0.1)
"""
        result = short_engine.execute(code)
        
        self.assertFalse(result['success'])
        self.assertTrue(result['timeout_occurred'])
        self.assertIn("timed out", result['error'])
    
    def test_resource_usage_info(self):
        """Test that resource usage information is included in results."""
        result = self.engine.execute("print('resource test')")
        
        self.assertIn('resource_usage', result)
        resource_info = result['resource_usage']
        
        self.assertEqual(resource_info['memory_limit_mb'], 50)
        self.assertEqual(resource_info['cpu_limit_sec'], 10)
        self.assertEqual(resource_info['timeout'], 5)
    
    def test_execution_id_uniqueness(self):
        """Test that execution IDs are unique."""
        result1 = self.engine.execute("print('test1')")
        time.sleep(0.01)  # Small delay to ensure different timestamps
        result2 = self.engine.execute("print('test2')")
        
        self.assertNotEqual(result1['execution_id'], result2['execution_id'])
        self.assertIn('exec_0_', result1['execution_id'])
        self.assertIn('exec_1_', result2['execution_id'])
    
    def test_expression_vs_code_execution(self):
        """Test difference between expression and code execution."""
        # Test expression execution
        expr_result = self.engine.execute_expression("2 + 3")
        
        # Test code execution
        code_result = self.engine.execute("result = 2 + 3\nprint(result)")
        
        # Both should succeed
        self.assertTrue(expr_result['success'])
        self.assertTrue(code_result['success'])
        
        # Expression should have result field
        self.assertEqual(expr_result['result'], 5)
        self.assertNotIn('result', code_result)
        
        # Code execution should have output
        self.assertEqual(code_result['output'], "5")
        self.assertEqual(expr_result['output'], "5")
        
        # Execution IDs should be different
        self.assertNotEqual(expr_result['execution_id'], code_result['execution_id'])


def run_core_engine_tests():
    """Run all CoreEngine integration tests and print results."""
    print("=" * 60)
    print("Testing CoreEngine Integration")
    print("=" * 60)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestCoreEngine)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print("CoreEngine Integration Test Summary")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback}")
    
    success = len(result.failures) == 0 and len(result.errors) == 0
    print(f"\nCoreEngine integration tests: {'PASSED' if success else 'FAILED'}")
    
    return success


if __name__ == '__main__':
    run_core_engine_tests()
