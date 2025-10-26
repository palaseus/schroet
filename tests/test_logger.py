"""
Test suite for Logger module

This module tests the Logger functionality to ensure it correctly
sets up logging, writes to files and console, and handles errors gracefully.
"""

import unittest
import sys
import os
import tempfile
import logging
from io import StringIO

# Add the core directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.logger import setup_logger, SystemLogger


class TestLogger(unittest.TestCase):
    """Test cases for Logger module."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Create a temporary log file for testing
        self.temp_log_file = tempfile.mktemp(suffix='.log')
        self.system_logger = None
    
    def tearDown(self):
        """Clean up after each test method."""
        # Remove temporary log file if it exists
        if os.path.exists(self.temp_log_file):
            os.unlink(self.temp_log_file)
        
        # Clean up system logger
        if self.system_logger:
            # Remove handlers to avoid interference between tests
            for handler in self.system_logger.logger.handlers[:]:
                self.system_logger.logger.removeHandler(handler)
                handler.close()
    
    def test_setup_logger_basic(self):
        """Test basic logger setup."""
        logger = setup_logger("TestLogger", self.temp_log_file, logging.INFO)
        
        self.assertIsInstance(logger, logging.Logger)
        self.assertEqual(logger.name, "TestLogger")
        self.assertEqual(logger.level, logging.INFO)
        self.assertGreater(len(logger.handlers), 0)
    
    def test_setup_logger_file_creation(self):
        """Test that log file is created."""
        # Use a unique logger name to avoid conflicts
        logger_name = f"TestLogger_{id(self)}"
        logger = setup_logger(logger_name, self.temp_log_file, logging.INFO)
        
        # Log a test message
        logger.info("Test log message")
        
        # Force flush to ensure message is written
        for handler in logger.handlers:
            handler.flush()
        
        # Check that file was created and contains the message
        self.assertTrue(os.path.exists(self.temp_log_file))
        
        with open(self.temp_log_file, 'r') as f:
            content = f.read()
            self.assertIn("Test log message", content)
            self.assertIn(logger_name, content)
    
    def test_setup_logger_console_output(self):
        """Test that logger outputs to console."""
        # Use a unique logger name to avoid conflicts
        logger_name = f"TestLogger_{id(self)}"
        
        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = captured_output = StringIO()
        
        try:
            logger = setup_logger(logger_name, self.temp_log_file, logging.INFO)
            logger.info("Console test message")
            
            # Force flush to ensure message is written
            for handler in logger.handlers:
                handler.flush()
            
            output = captured_output.getvalue()
            self.assertIn("Console test message", output)
            self.assertIn(logger_name, output)
            
        finally:
            sys.stdout = old_stdout
    
    def test_setup_logger_no_duplicate_handlers(self):
        """Test that setup_logger doesn't create duplicate handlers."""
        logger1 = setup_logger("TestLogger", self.temp_log_file, logging.INFO)
        handler_count_1 = len(logger1.handlers)
        
        logger2 = setup_logger("TestLogger", self.temp_log_file, logging.INFO)
        handler_count_2 = len(logger2.handlers)
        
        # Should be the same logger instance with same handler count
        self.assertIs(logger1, logger2)
        self.assertEqual(handler_count_1, handler_count_2)
    
    def test_system_logger_initialization(self):
        """Test SystemLogger initialization."""
        self.system_logger = SystemLogger(self.temp_log_file, logging.INFO)
        
        self.assertIsInstance(self.system_logger.logger, logging.Logger)
        self.assertEqual(self.system_logger.log_file, self.temp_log_file)
        self.assertEqual(self.system_logger.level, logging.INFO)
    
    def test_system_logger_execution_logging(self):
        """Test execution start and result logging."""
        self.system_logger = SystemLogger(self.temp_log_file, logging.INFO)
        
        # Test execution start logging
        code_snippet = "print('Hello World')"
        config = {"timeout": 30, "memory_limit": 100}
        self.system_logger.log_execution_start(code_snippet, config)
        
        # Test execution result logging
        result = {
            'success': True,
            'output': 'Hello World',
            'error': '',
            'execution_time': 0.123,
            'exit_code': 0,
            'timeout_occurred': False
        }
        self.system_logger.log_execution_result(result)
        
        # Check log file content
        with open(self.temp_log_file, 'r') as f:
            content = f.read()
            self.assertIn("EXECUTION START", content)
            self.assertIn("print('Hello World')", content)
            self.assertIn("EXECUTION SUCCESS", content)
            self.assertIn("Hello World", content)
    
    def test_system_logger_error_logging(self):
        """Test error logging functionality."""
        self.system_logger = SystemLogger(self.temp_log_file, logging.INFO)
        
        # Test error logging
        self.system_logger.log_error("TEST_ERROR", "Test error message")
        
        # Check log file content
        with open(self.temp_log_file, 'r') as f:
            content = f.read()
            self.assertIn("ERROR: TEST_ERROR", content)
            self.assertIn("Test error message", content)
    
    def test_system_logger_system_event_logging(self):
        """Test system event logging."""
        self.system_logger = SystemLogger(self.temp_log_file, logging.INFO)
        
        # Test system event logging
        details = {"component": "test", "status": "running"}
        self.system_logger.log_system_event("TEST_EVENT", "Test event message", details)
        
        # Check log file content
        with open(self.temp_log_file, 'r') as f:
            content = f.read()
            self.assertIn("SYSTEM_EVENT: TEST_EVENT", content)
            self.assertIn("Test event message", content)
            self.assertIn("Details: {'component': 'test', 'status': 'running'}", content)
    
    def test_system_logger_performance_metrics(self):
        """Test performance metrics logging."""
        self.system_logger = SystemLogger(self.temp_log_file, logging.INFO)
        
        # Test performance metrics logging
        metrics = {"cpu_usage": 45.2, "memory_usage": 123.4, "execution_count": 10}
        self.system_logger.log_performance_metrics(metrics)
        
        # Check log file content
        with open(self.temp_log_file, 'r') as f:
            content = f.read()
            self.assertIn("PERFORMANCE_METRICS", content)
            self.assertIn("cpu_usage: 45.2", content)
            self.assertIn("memory_usage: 123.4", content)
            self.assertIn("execution_count: 10", content)
    
    def test_system_logger_level_change(self):
        """Test dynamic log level changes."""
        self.system_logger = SystemLogger(self.temp_log_file, logging.INFO)
        
        # Change to DEBUG level
        self.system_logger.set_level(logging.DEBUG)
        self.assertEqual(self.system_logger.level, logging.DEBUG)
        
        # Change to WARNING level
        self.system_logger.set_level(logging.WARNING)
        self.assertEqual(self.system_logger.level, logging.WARNING)
    
    def test_system_logger_get_log_info(self):
        """Test getting log configuration information."""
        self.system_logger = SystemLogger(self.temp_log_file, logging.INFO)
        
        log_info = self.system_logger.get_log_info()
        
        self.assertEqual(log_info['log_file'], self.temp_log_file)
        self.assertEqual(log_info['log_level'], 'INFO')
        self.assertGreater(log_info['handlers_count'], 0)
        self.assertEqual(log_info['logger_name'], 'Layer1Core')
    
    def test_system_logger_long_code_truncation(self):
        """Test that long code snippets are truncated in logs."""
        self.system_logger = SystemLogger(self.temp_log_file, logging.INFO)
        
        # Create a very long code snippet
        long_code = "print('x')" * 50  # Much longer than 100 characters
        
        self.system_logger.log_execution_start(long_code, {})
        
        # Check that code was truncated
        with open(self.temp_log_file, 'r') as f:
            content = f.read()
            self.assertIn("...", content)  # Should contain truncation indicator
            self.assertNotIn(long_code, content)  # Should not contain full code
    
    def test_system_logger_failed_execution_logging(self):
        """Test logging of failed executions."""
        self.system_logger = SystemLogger(self.temp_log_file, logging.INFO)
        
        # Test failed execution result
        result = {
            'success': False,
            'output': '',
            'error': 'SyntaxError: invalid syntax',
            'execution_time': 0.045,
            'exit_code': 1,
            'timeout_occurred': False
        }
        self.system_logger.log_execution_result(result)
        
        # Check log file content
        with open(self.temp_log_file, 'r') as f:
            content = f.read()
            self.assertIn("EXECUTION FAILED", content)
            self.assertIn("Exit code: 1", content)
            self.assertIn("SyntaxError: invalid syntax", content)


def run_logger_tests():
    """Run all Logger tests and print results."""
    print("=" * 60)
    print("Testing Logger Module")
    print("=" * 60)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestLogger)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print("Logger Test Summary")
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
    print(f"\nLogger tests: {'PASSED' if success else 'FAILED'}")
    
    return success


if __name__ == '__main__':
    run_logger_tests()
