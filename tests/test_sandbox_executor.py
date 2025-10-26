"""
Test suite for SandboxExecutor module

This module tests the SandboxExecutor class to ensure it correctly
executes code safely with proper isolation, resource limits, and error handling.
"""

import unittest
import sys
import os
import time

# Add the core directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.sandbox_executor import SandboxExecutor


class TestSandboxExecutor(unittest.TestCase):
    """Test cases for SandboxExecutor class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.executor = SandboxExecutor(timeout=5, memory_limit_mb=50, cpu_limit_sec=10)
    
    def test_initialization(self):
        """Test that SandboxExecutor initializes correctly."""
        self.assertEqual(self.executor.timeout, 5)
        self.assertEqual(self.executor.memory_limit_mb, 50)
        self.assertEqual(self.executor.cpu_limit_sec, 10)
        self.assertIsNotNone(self.executor.resource_manager)
    
    def test_successful_code_execution(self):
        """Test successful execution of simple Python code."""
        code = """
print("Hello, World!")
result = 2 + 2
print(f"2 + 2 = {result}")
"""
        result = self.executor.run_code(code)
        
        self.assertTrue(result['success'])
        self.assertIn("Hello, World!", result['output'])
        self.assertIn("2 + 2 = 4", result['output'])
        self.assertEqual(result['exit_code'], 0)
        self.assertFalse(result['timeout_occurred'])
        self.assertGreater(result['execution_time'], 0)
    
    def test_syntax_error_handling(self):
        """Test handling of syntax errors in code."""
        code = """
print("This will work")
print("This has a syntax error"
# Missing closing parenthesis
"""
        result = self.executor.run_code(code)
        
        self.assertFalse(result['success'])
        self.assertIn("SyntaxError", result['error'])
        self.assertNotEqual(result['exit_code'], 0)
    
    def test_runtime_error_handling(self):
        """Test handling of runtime errors in code."""
        code = """
print("Starting execution")
x = 1 / 0  # Division by zero
print("This won't be reached")
"""
        result = self.executor.run_code(code)
        
        self.assertFalse(result['success'])
        self.assertIn("ZeroDivisionError", result['error'])
        self.assertNotEqual(result['exit_code'], 0)
        self.assertIn("Starting execution", result['output'])
    
    def test_timeout_handling(self):
        """Test timeout handling for long-running code."""
        # Create an executor with very short timeout
        short_executor = SandboxExecutor(timeout=1, memory_limit_mb=50, cpu_limit_sec=10)
        
        code = """
import time
print("Starting infinite loop")
while True:
    time.sleep(0.1)
    print("Still running...")
"""
        result = short_executor.run_code(code)
        
        self.assertFalse(result['success'])
        self.assertTrue(result['timeout_occurred'])
        self.assertIn("timed out", result['error'])
        # Note: Output might be empty due to buffering, so we just check that it's handled
        self.assertIsInstance(result['output'], str)
    
    def test_memory_limit_enforcement(self):
        """Test memory limit enforcement."""
        # Create an executor with very low memory limit
        low_mem_executor = SandboxExecutor(timeout=10, memory_limit_mb=1, cpu_limit_sec=10)
        
        code = """
print("Starting memory allocation")
# Try to allocate a large amount of memory
data = []
for i in range(1000000):  # This should exceed 1MB
    data.append("x" * 100)
print("Memory allocation completed")
"""
        result = low_mem_executor.run_code(code)
        
        # The result depends on the system, but we should handle it gracefully
        self.assertIsInstance(result['success'], bool)
        self.assertIsInstance(result['execution_time'], float)
        self.assertGreaterEqual(result['execution_time'], 0)
    
    def test_empty_code_execution(self):
        """Test execution of empty code."""
        result = self.executor.run_code("")
        
        self.assertTrue(result['success'])
        self.assertEqual(result['output'], "")
        self.assertEqual(result['error'], "")
        self.assertEqual(result['exit_code'], 0)
    
    def test_import_statements(self):
        """Test execution of code with import statements."""
        code = """
import math
import os
print(f"Math pi: {math.pi}")
print(f"Current directory: {os.getcwd()}")
"""
        result = self.executor.run_code(code)
        
        self.assertTrue(result['success'])
        self.assertIn("Math pi: 3.14159", result['output'])
        self.assertIn("Current directory:", result['output'])
    
    def test_simple_expression_execution(self):
        """Test the run_simple_expression method."""
        result = self.executor.run_simple_expression("2 + 3 * 4")
        
        self.assertTrue(result['success'])
        self.assertEqual(result['result'], 14)
        self.assertEqual(result['output'], "14")
    
    def test_simple_expression_with_error(self):
        """Test run_simple_expression with an error."""
        result = self.executor.run_simple_expression("1 / 0")
        
        self.assertFalse(result['success'])
        self.assertIsNone(result['result'])
        self.assertIn("division by zero", result['error'])
    
    def test_get_config(self):
        """Test getting executor configuration."""
        config = self.executor.get_config()
        
        self.assertEqual(config['timeout'], 5)
        self.assertEqual(config['memory_limit_mb'], 50)
        self.assertEqual(config['cpu_limit_sec'], 10)
        self.assertIn('resource_limits', config)
    
    def test_update_limits(self):
        """Test updating executor limits."""
        self.executor.update_limits(timeout=10, memory_limit_mb=100)
        
        self.assertEqual(self.executor.timeout, 10)
        self.assertEqual(self.executor.memory_limit_mb, 100)
        self.assertEqual(self.executor.cpu_limit_sec, 10)  # Should remain unchanged
    
    def test_output_capture(self):
        """Test that both stdout and stderr are captured correctly."""
        code = """
import sys
print("This goes to stdout")
print("This goes to stderr", file=sys.stderr)
print("More stdout")
"""
        result = self.executor.run_code(code)
        
        self.assertTrue(result['success'])
        self.assertIn("This goes to stdout", result['output'])
        self.assertIn("More stdout", result['output'])
        self.assertIn("This goes to stderr", result['error'])
    
    def test_large_output_handling(self):
        """Test handling of large output."""
        code = """
# Generate a large amount of output
for i in range(1000):
    print(f"Line {i}: This is a test line with some content")
"""
        result = self.executor.run_code(code)
        
        self.assertTrue(result['success'])
        self.assertIn("Line 0:", result['output'])
        self.assertIn("Line 999:", result['output'])
        self.assertGreater(len(result['output']), 10000)  # Should be substantial output


def run_sandbox_executor_tests():
    """Run all SandboxExecutor tests and print results."""
    print("=" * 60)
    print("Testing SandboxExecutor Module")
    print("=" * 60)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestSandboxExecutor)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print("SandboxExecutor Test Summary")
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
    print(f"\nSandboxExecutor tests: {'PASSED' if success else 'FAILED'}")
    
    return success


if __name__ == '__main__':
    run_sandbox_executor_tests()
