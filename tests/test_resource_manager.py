"""
Test suite for ResourceManager module

This module tests the ResourceManager class to ensure it correctly
sets and applies resource limits for child processes.
"""

import unittest
import sys
import os

# Add the core directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.resource_manager import ResourceManager


class TestResourceManager(unittest.TestCase):
    """Test cases for ResourceManager class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.rm = ResourceManager()
    
    def test_initialization(self):
        """Test that ResourceManager initializes correctly."""
        self.assertIsNone(self.rm.memory_limit_mb)
        self.assertIsNone(self.rm.cpu_limit_seconds)
        self.assertIsInstance(self.rm.is_unix_system, bool)
    
    def test_set_memory_limit_valid(self):
        """Test setting valid memory limits."""
        result = self.rm.set_memory_limit(100)
        self.assertTrue(result)
        self.assertEqual(self.rm.memory_limit_mb, 100)
    
    def test_set_memory_limit_invalid(self):
        """Test setting invalid memory limits."""
        with self.assertRaises(ValueError):
            self.rm.set_memory_limit(0)
        
        with self.assertRaises(ValueError):
            self.rm.set_memory_limit(-10)
    
    def test_set_cpu_limit_valid(self):
        """Test setting valid CPU limits."""
        result = self.rm.set_cpu_limit(30)
        self.assertTrue(result)
        self.assertEqual(self.rm.cpu_limit_seconds, 30)
    
    def test_set_cpu_limit_invalid(self):
        """Test setting invalid CPU limits."""
        with self.assertRaises(ValueError):
            self.rm.set_cpu_limit(0)
        
        with self.assertRaises(ValueError):
            self.rm.set_cpu_limit(-5)
    
    def test_get_limits_info(self):
        """Test getting limits information."""
        self.rm.set_memory_limit(50)
        self.rm.set_cpu_limit(20)
        
        info = self.rm.get_limits_info()
        self.assertEqual(info['memory_limit_mb'], 50)
        self.assertEqual(info['cpu_limit_seconds'], 20)
        self.assertIsInstance(info['is_unix_system'], bool)
        self.assertIsInstance(info['limits_supported'], bool)
    
    def test_create_preexec_fn(self):
        """Test creating preexec_fn function."""
        preexec_fn = self.rm.create_preexec_fn()
        
        if self.rm.is_unix_system:
            self.assertIsNotNone(preexec_fn)
            self.assertTrue(callable(preexec_fn))
        else:
            self.assertIsNone(preexec_fn)
    
    def test_apply_limits_no_limits_set(self):
        """Test applying limits when no limits are configured."""
        result = self.rm.apply_limits()
        
        if self.rm.is_unix_system:
            self.assertTrue(result)
        else:
            self.assertFalse(result)
    
    def test_apply_limits_with_limits(self):
        """Test applying limits when limits are configured."""
        self.rm.set_memory_limit(10)
        self.rm.set_cpu_limit(5)
        
        result = self.rm.apply_limits()
        
        if self.rm.is_unix_system:
            self.assertTrue(result)
        else:
            self.assertFalse(result)


def run_resource_manager_tests():
    """Run all ResourceManager tests and print results."""
    print("=" * 60)
    print("Testing ResourceManager Module")
    print("=" * 60)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestResourceManager)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print("ResourceManager Test Summary")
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
    print(f"\nResourceManager tests: {'PASSED' if success else 'FAILED'}")
    
    return success


if __name__ == '__main__':
    run_resource_manager_tests()
