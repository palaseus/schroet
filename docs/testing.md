# Testing Guide

## Overview

The Autonomous Experimentation Framework includes comprehensive testing infrastructure to ensure reliability and correctness. This guide covers testing methodologies, test execution, and best practices.

## Test Structure

### Test Organization
```
tests/
├── core/                    # Core engine tests
├── experiment_generator/    # Experiment management tests
├── evaluation/             # Performance evaluation tests
├── observation/           # Observation engine tests
├── insight/               # Insight generation tests
├── strategy/              # Strategic synthesis tests
├── meta_arch/             # Architectural evolution tests
├── governance/            # Governance framework tests
├── self_improvement/      # Self-improvement engine tests
└── integration/           # Cross-component integration tests
```

### Test Categories

#### Unit Tests
- **Purpose**: Test individual components in isolation
- **Scope**: Single classes or functions
- **Dependencies**: Mocked external dependencies
- **Execution**: Fast, parallel execution

#### Integration Tests
- **Purpose**: Test component interactions
- **Scope**: Multiple components working together
- **Dependencies**: Real component interactions
- **Execution**: Moderate speed, sequential execution

#### System Tests
- **Purpose**: Test complete system workflows
- **Scope**: End-to-end system behavior
- **Dependencies**: Full system environment
- **Execution**: Slower, comprehensive testing

## Running Tests

### Basic Test Execution

#### Run All Tests
```bash
# Run all tests with verbose output
python -m unittest discover tests/ -v

# Run tests with coverage reporting
python -m pytest tests/ --cov=. --cov-report=html
```

#### Run Specific Test Suites
```bash
# Run core engine tests
python -m unittest tests.core.test_core_engine -v

# Run experiment generator tests
python -m unittest tests.experiment_generator.test_generator -v

# Run evaluation tests
python -m unittest tests.evaluation.test_fitness_calculator -v
```

#### Run Individual Test Files
```bash
# Run specific test file
python -m unittest tests.core.test_core_engine.TestCoreEngine -v

# Run specific test method
python -m unittest tests.core.test_core_engine.TestCoreEngine.test_successful_execution -v
```

### Test Configuration

#### Test Environment Setup
```python
# tests/conftest.py
import pytest
import tempfile
import os
from unittest.mock import Mock

@pytest.fixture
def temp_config():
    """Provide temporary configuration for tests."""
    return {
        'timeout': 5,
        'memory_limit_mb': 50,
        'cpu_limit_sec': 10,
        'log_file': '/tmp/test.log',
        'log_level': 'INFO'
    }

@pytest.fixture
def temp_database():
    """Provide temporary database for tests."""
    db_path = tempfile.mktemp(suffix='.db')
    yield db_path
    if os.path.exists(db_path):
        os.remove(db_path)

@pytest.fixture
def mock_logger():
    """Provide mock logger for tests."""
    return Mock()
```

## Test Development

### Writing Unit Tests

#### Test Structure
```python
import unittest
from unittest.mock import Mock, patch
from core.engine import CoreEngine

class TestCoreEngine(unittest.TestCase):
    """Test cases for CoreEngine."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'timeout': 5,
            'memory_limit_mb': 50,
            'cpu_limit_sec': 10
        }
        self.engine = CoreEngine(self.config)
    
    def test_successful_execution(self):
        """Test successful code execution."""
        result = self.engine.execute_code("print('Hello, World!')")
        
        self.assertTrue(result.success)
        self.assertEqual(result.output.strip(), "Hello, World!")
        self.assertIsNone(result.error)
        self.assertGreater(result.execution_time, 0)
    
    def test_execution_timeout(self):
        """Test execution timeout handling."""
        result = self.engine.execute_code("import time; time.sleep(10)")
        
        self.assertFalse(result.success)
        self.assertIn("timeout", result.error.lower())
    
    def test_memory_limit(self):
        """Test memory limit enforcement."""
        # Code that allocates large amounts of memory
        code = """
import sys
data = []
for i in range(1000000):
    data.append('x' * 1000)
"""
        result = self.engine.execute_code(code)
        
        self.assertFalse(result.success)
        self.assertIn("memory", result.error.lower())
    
    @patch('core.engine.subprocess.run')
    def test_subprocess_error_handling(self, mock_run):
        """Test subprocess error handling."""
        mock_run.side_effect = Exception("Subprocess error")
        
        result = self.engine.execute_code("print('test')")
        
        self.assertFalse(result.success)
        self.assertIn("subprocess error", result.error.lower())
```

### Writing Integration Tests

#### Component Integration Testing
```python
import unittest
from unittest.mock import Mock, patch
from experiment_generator import ExperimentGenerator
from evaluation import FitnessCalculator
from core.engine import CoreEngine

class TestExperimentEvaluationIntegration(unittest.TestCase):
    """Test integration between experiment generation and evaluation."""
    
    def setUp(self):
        """Set up integration test fixtures."""
        self.generator = ExperimentGenerator({
            'template_path': './templates/',
            'parameter_ranges': {
                'learning_rate': [0.001, 0.1],
                'batch_size': [16, 128]
            }
        })
        
        self.calculator = FitnessCalculator({
            'fitness_weights': {
                'accuracy': 0.4,
                'efficiency': 0.3,
                'robustness': 0.2,
                'novelty': 0.1
            }
        })
        
        self.engine = CoreEngine({'timeout': 30})
    
    def test_experiment_generation_to_evaluation(self):
        """Test complete experiment generation to evaluation workflow."""
        # Generate experiments
        experiments = self.generator.generate_experiments(count=5)
        self.assertEqual(len(experiments), 5)
        
        # Execute experiments
        results = []
        for experiment in experiments:
            result = self.engine.execute_code(experiment['code'])
            results.append({
                'experiment': experiment,
                'result': result
            })
        
        # Evaluate results
        fitness_scores = []
        for result_data in results:
            fitness = self.calculator.calculate_fitness(result_data['result'])
            fitness_scores.append(fitness)
        
        # Verify evaluation results
        self.assertEqual(len(fitness_scores), 5)
        for fitness in fitness_scores:
            self.assertGreaterEqual(fitness.overall_fitness, 0.0)
            self.assertLessEqual(fitness.overall_fitness, 1.0)
```

### Writing System Tests

#### End-to-End System Testing
```python
import unittest
import tempfile
import os
from meta_automation_runner import MetaAutomationRunner

class TestSystemIntegration(unittest.TestCase):
    """Test complete system integration."""
    
    def setUp(self):
        """Set up system test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.temp_dir, 'test_config.json')
        
        # Create test configuration
        test_config = {
            "system_name": "Test System",
            "global_settings": {
                "log_level": "INFO",
                "data_retention_days": 1
            },
            "component_configs": {
                "experiment_management": {
                    "generation_mode": "manual",
                    "simulation_mode": "heuristic"
                }
            }
        }
        
        import json
        with open(self.config_path, 'w') as f:
            json.dump(test_config, f)
    
    def tearDown(self):
        """Clean up system test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_complete_system_workflow(self):
        """Test complete system workflow from start to finish."""
        runner = MetaAutomationRunner()
        
        # Test system initialization
        status = runner.get_system_status()
        self.assertIn('components', status)
        
        # Test experiment management
        result = runner.run_component('experiment_management', dry_run=True)
        self.assertTrue(result.get('success', False))
        
        # Test performance evaluation
        result = runner.run_component('performance_evaluation', dry_run=True)
        self.assertTrue(result.get('success', False))
        
        # Test insight generation
        result = runner.run_component('insight_generation', dry_run=True)
        self.assertTrue(result.get('success', False))
```

## Test Utilities

### Mock Objects and Fixtures

#### Database Mocking
```python
from unittest.mock import Mock, patch
import sqlite3

class DatabaseMock:
    """Mock database for testing."""
    
    def __init__(self):
        self.data = {}
        self.queries = []
    
    def execute(self, query, params=None):
        """Mock database execute."""
        self.queries.append((query, params))
        return Mock()
    
    def fetchall(self):
        """Mock fetchall."""
        return []
    
    def commit(self):
        """Mock commit."""
        pass

@pytest.fixture
def mock_database():
    """Provide mock database for tests."""
    return DatabaseMock()
```

#### File System Mocking
```python
from unittest.mock import patch, mock_open

@pytest.fixture
def mock_file_system():
    """Provide mock file system for tests."""
    with patch('builtins.open', mock_open(read_data='test data')):
        with patch('os.path.exists', return_value=True):
            yield
```

### Test Data Generation

#### Synthetic Test Data
```python
import random
import string
from datetime import datetime, timedelta

class TestDataGenerator:
    """Generate synthetic test data."""
    
    @staticmethod
    def generate_experiment_result():
        """Generate synthetic experiment result."""
        return {
            'experiment_id': f"exp_{random.randint(1000, 9999)}",
            'timestamp': datetime.now().isoformat(),
            'success': random.choice([True, False]),
            'execution_time': random.uniform(0.1, 10.0),
            'accuracy': random.uniform(0.5, 1.0),
            'efficiency': random.uniform(0.3, 1.0),
            'resource_usage': {
                'cpu_percent': random.uniform(10, 100),
                'memory_mb': random.uniform(50, 500)
            }
        }
    
    @staticmethod
    def generate_performance_metrics():
        """Generate synthetic performance metrics."""
        return {
            'timestamp': datetime.now().isoformat(),
            'cpu_usage': random.uniform(0, 100),
            'memory_usage': random.uniform(0, 100),
            'execution_time': random.uniform(0.1, 5.0),
            'success_rate': random.uniform(0.7, 1.0),
            'error_rate': random.uniform(0, 0.3)
        }
    
    @staticmethod
    def generate_insight():
        """Generate synthetic insight."""
        return {
            'insight_id': f"insight_{random.randint(1000, 9999)}",
            'type': random.choice(['pattern', 'anomaly', 'trend', 'correlation']),
            'description': f"Generated insight {random.randint(1, 100)}",
            'confidence': random.uniform(0.5, 1.0),
            'evidence': [f"evidence_{i}" for i in range(random.randint(1, 5))],
            'recommendations': [f"recommendation_{i}" for i in range(random.randint(1, 3))],
            'timestamp': datetime.now().isoformat()
        }
```

## Performance Testing

### Load Testing

#### Component Load Testing
```python
import time
import threading
from concurrent.futures import ThreadPoolExecutor

class LoadTester:
    """Load testing utilities."""
    
    def __init__(self, component):
        self.component = component
        self.results = []
    
    def run_load_test(self, concurrent_users=10, duration=60):
        """Run load test with specified parameters."""
        start_time = time.time()
        end_time = start_time + duration
        
        with ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            futures = []
            while time.time() < end_time:
                future = executor.submit(self._single_request)
                futures.append(future)
                time.sleep(0.1)  # Small delay between requests
            
            # Collect results
            for future in futures:
                try:
                    result = future.result(timeout=30)
                    self.results.append(result)
                except Exception as e:
                    self.results.append({'error': str(e), 'success': False})
        
        return self._analyze_results()
    
    def _single_request(self):
        """Execute single request."""
        start_time = time.time()
        try:
            result = self.component.process_request()
            execution_time = time.time() - start_time
            return {
                'success': True,
                'execution_time': execution_time,
                'result': result
            }
        except Exception as e:
            execution_time = time.time() - start_time
            return {
                'success': False,
                'execution_time': execution_time,
                'error': str(e)
            }
    
    def _analyze_results(self):
        """Analyze load test results."""
        total_requests = len(self.results)
        successful_requests = sum(1 for r in self.results if r.get('success', False))
        failed_requests = total_requests - successful_requests
        
        execution_times = [r['execution_time'] for r in self.results if 'execution_time' in r]
        
        return {
            'total_requests': total_requests,
            'successful_requests': successful_requests,
            'failed_requests': failed_requests,
            'success_rate': successful_requests / total_requests if total_requests > 0 else 0,
            'avg_execution_time': sum(execution_times) / len(execution_times) if execution_times else 0,
            'max_execution_time': max(execution_times) if execution_times else 0,
            'min_execution_time': min(execution_times) if execution_times else 0
        }
```

### Stress Testing

#### System Stress Testing
```python
class StressTester:
    """Stress testing utilities."""
    
    def __init__(self, system):
        self.system = system
    
    def run_stress_test(self, test_type='high_volume'):
        """Run stress test of specified type."""
        if test_type == 'high_volume':
            return self._high_volume_test()
        elif test_type == 'resource_exhaustion':
            return self._resource_exhaustion_test()
        elif test_type == 'concurrent_access':
            return self._concurrent_access_test()
        else:
            raise ValueError(f"Unknown stress test type: {test_type}")
    
    def _high_volume_test(self):
        """Test system under high volume load."""
        # Generate large number of requests
        requests = [self._generate_request() for _ in range(1000)]
        
        start_time = time.time()
        results = []
        for request in requests:
            result = self.system.process_request(request)
            results.append(result)
        end_time = time.time()
        
        return {
            'test_type': 'high_volume',
            'total_requests': len(requests),
            'total_time': end_time - start_time,
            'requests_per_second': len(requests) / (end_time - start_time),
            'success_rate': sum(1 for r in results if r.get('success', False)) / len(results)
        }
    
    def _resource_exhaustion_test(self):
        """Test system behavior under resource exhaustion."""
        # Gradually increase load until system fails
        load_levels = [10, 50, 100, 200, 500, 1000]
        results = []
        
        for load in load_levels:
            result = self._test_load_level(load)
            results.append(result)
            
            if not result['success']:
                break
        
        return {
            'test_type': 'resource_exhaustion',
            'max_sustainable_load': max(r['load'] for r in results if r['success']),
            'failure_point': next((r['load'] for r in results if not r['success']), None),
            'results': results
        }
```

## Test Automation

### Continuous Integration

#### GitHub Actions Configuration
```yaml
# .github/workflows/test.yml
name: Test Suite

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.8, 3.9, 3.10, 3.11]

    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v3
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        python -m pytest tests/ --cov=. --cov-report=xml
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
```

### Test Reporting

#### Coverage Reporting
```bash
# Generate HTML coverage report
python -m pytest tests/ --cov=. --cov-report=html

# Generate XML coverage report
python -m pytest tests/ --cov=. --cov-report=xml

# Generate terminal coverage report
python -m pytest tests/ --cov=. --cov-report=term-missing
```

#### Test Result Analysis
```python
import json
from datetime import datetime

class TestReporter:
    """Generate test reports."""
    
    def generate_report(self, test_results):
        """Generate comprehensive test report."""
        report = {
            'timestamp': datetime.now().isoformat(),
            'summary': self._generate_summary(test_results),
            'details': test_results,
            'recommendations': self._generate_recommendations(test_results)
        }
        
        return report
    
    def _generate_summary(self, results):
        """Generate test summary."""
        total_tests = len(results)
        passed_tests = sum(1 for r in results if r.get('success', False))
        failed_tests = total_tests - passed_tests
        
        return {
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'success_rate': passed_tests / total_tests if total_tests > 0 else 0
        }
    
    def _generate_recommendations(self, results):
        """Generate test recommendations."""
        recommendations = []
        
        failed_tests = [r for r in results if not r.get('success', False)]
        if failed_tests:
            recommendations.append(f"Fix {len(failed_tests)} failing tests")
        
        slow_tests = [r for r in results if r.get('execution_time', 0) > 5.0]
        if slow_tests:
            recommendations.append(f"Optimize {len(slow_tests)} slow tests")
        
        return recommendations
```

## Best Practices

### Test Design Principles

1. **Test Isolation**: Each test should be independent
2. **Deterministic**: Tests should produce consistent results
3. **Fast Execution**: Unit tests should run quickly
4. **Clear Naming**: Test names should describe what they test
5. **Single Responsibility**: Each test should test one thing

### Test Maintenance

1. **Regular Updates**: Keep tests current with code changes
2. **Refactoring**: Improve test code quality over time
3. **Documentation**: Document complex test scenarios
4. **Review Process**: Include tests in code reviews
5. **Metrics Tracking**: Monitor test metrics and trends

### Debugging Tests

1. **Verbose Output**: Use verbose mode for detailed output
2. **Debug Logging**: Add debug logging to test code
3. **Isolation**: Run individual tests to isolate issues
4. **Mock Verification**: Verify mock object interactions
5. **State Inspection**: Check system state during tests
