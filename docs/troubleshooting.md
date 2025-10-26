# Troubleshooting Guide

## Common Issues and Solutions

### Installation and Setup Issues

#### Python Version Compatibility
**Problem**: Framework fails to start with Python version errors.

**Symptoms**:
- `SyntaxError` during import
- `ModuleNotFoundError` for standard library modules
- Version-specific feature errors

**Solution**:
```bash
# Check Python version
python --version

# Install compatible Python version (3.8+)
sudo apt update
sudo apt install python3.8 python3.8-pip python3.8-venv

# Create virtual environment
python3.8 -m venv framework_env
source framework_env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### Dependency Installation Issues
**Problem**: Package installation failures.

**Symptoms**:
- `pip install` errors
- Missing system dependencies
- Compilation errors for native packages

**Solution**:
```bash
# Update pip and setuptools
pip install --upgrade pip setuptools wheel

# Install system dependencies (Ubuntu/Debian)
sudo apt install build-essential python3-dev libffi-dev libssl-dev

# Install dependencies with verbose output
pip install -r requirements.txt -v

# For specific problematic packages
pip install --no-cache-dir package_name
```

#### Configuration File Issues
**Problem**: Configuration loading errors.

**Symptoms**:
- `FileNotFoundError` for config files
- `JSONDecodeError` during config parsing
- Missing configuration keys

**Solution**:
```bash
# Check configuration file exists
ls -la meta_automation_config.json

# Validate JSON syntax
python -c "import json; json.load(open('meta_automation_config.json'))"

# Create default configuration
python -c "
from core.config_manager import ConfigManager
config_manager = ConfigManager()
config_manager.create_default_config('meta_automation_config.json')
"
```

### Runtime Issues

#### Memory Issues
**Problem**: System running out of memory.

**Symptoms**:
- `MemoryError` exceptions
- Slow performance
- System becomes unresponsive

**Solution**:
```python
# Check memory usage
import psutil
print(f"Memory usage: {psutil.virtual_memory().percent}%")

# Reduce memory limits in configuration
config = {
    'memory_limit_mb': 50,  # Reduce from default
    'batch_size': 5,        # Reduce batch processing
    'cache_size': 100       # Reduce cache size
}

# Monitor memory usage
from core.monitoring import MemoryMonitor
monitor = MemoryMonitor()
monitor.start_monitoring()
```

#### Database Connection Issues
**Problem**: Database connection failures.

**Symptoms**:
- `sqlite3.OperationalError`
- Database locked errors
- Connection timeout errors

**Solution**:
```python
# Check database file permissions
import os
db_path = "./strategy_ledger.db"
print(f"Database exists: {os.path.exists(db_path)}")
print(f"Database readable: {os.access(db_path, os.R_OK)}")
print(f"Database writable: {os.access(db_path, os.W_OK)}")

# Fix permissions
os.chmod(db_path, 0o664)

# Check for database locks
import sqlite3
try:
    conn = sqlite3.connect(db_path, timeout=30)
    conn.execute("SELECT 1")
    conn.close()
    print("Database accessible")
except sqlite3.OperationalError as e:
    print(f"Database error: {e}")

# Recreate database if corrupted
import shutil
backup_path = f"{db_path}.backup"
shutil.copy2(db_path, backup_path)
os.remove(db_path)
# Database will be recreated on next run
```

#### Execution Timeout Issues
**Problem**: Code execution timing out.

**Symptoms**:
- `TimeoutError` exceptions
- Processes hanging indefinitely
- Resource exhaustion

**Solution**:
```python
# Increase timeout in configuration
config = {
    'timeout': 60,          # Increase from default 30
    'cpu_limit_sec': 120,  # Increase CPU limit
    'memory_limit_mb': 200 # Increase memory limit
}

# Check for infinite loops in code
def validate_code(code):
    """Validate code for potential infinite loops."""
    dangerous_patterns = [
        'while True:',
        'for i in range(1000000):',
        'time.sleep(3600)',
        'input()'
    ]
    
    for pattern in dangerous_patterns:
        if pattern in code:
            print(f"Warning: Potentially dangerous pattern found: {pattern}")
            return False
    return True

# Use safer execution environment
from core.engine import CoreEngine
engine = CoreEngine({
    'timeout': 30,
    'memory_limit_mb': 100,
    'cpu_limit_sec': 60,
    'sandbox_mode': True
})
```

### Component-Specific Issues

#### Experiment Generation Issues
**Problem**: Experiment generation failures.

**Symptoms**:
- Empty experiment lists
- Invalid parameter ranges
- Template loading errors

**Solution**:
```python
# Check template files
import os
template_dir = "./templates/"
if not os.path.exists(template_dir):
    os.makedirs(template_dir)
    print(f"Created template directory: {template_dir}")

# Validate parameter ranges
from experiment_generator import ParameterRandomizer
randomizer = ParameterRandomizer({
    'parameter_ranges': {
        'learning_rate': [0.001, 0.1],
        'batch_size': [16, 128]
    }
})

# Test parameter generation
params = randomizer.generate_parameters()
print(f"Generated parameters: {params}")

# Check template loading
from experiment_generator import TemplateGenerator
template_gen = TemplateGenerator(template_dir)
templates = template_gen.load_templates()
print(f"Loaded templates: {len(templates)}")
```

#### Performance Evaluation Issues
**Problem**: Fitness calculation errors.

**Symptoms**:
- `ZeroDivisionError` in fitness calculations
- Invalid fitness scores
- Evaluation timeouts

**Solution**:
```python
# Validate experiment results
def validate_experiment_result(result):
    """Validate experiment result for fitness calculation."""
    required_fields = ['success', 'execution_time', 'output']
    for field in required_fields:
        if field not in result:
            print(f"Missing required field: {field}")
            return False
    
    if result['execution_time'] <= 0:
        print("Invalid execution time")
        return False
    
    return True

# Safe fitness calculation
from evaluation import FitnessCalculator
calculator = FitnessCalculator({
    'fitness_weights': {
        'accuracy': 0.4,
        'efficiency': 0.3,
        'robustness': 0.2,
        'novelty': 0.1
    },
    'min_execution_time': 0.001,  # Prevent division by zero
    'max_execution_time': 3600    # Prevent overflow
})

# Test fitness calculation
test_result = {
    'success': True,
    'execution_time': 1.0,
    'output': 'test output',
    'accuracy': 0.8,
    'efficiency': 0.7
}

fitness = calculator.calculate_fitness(test_result)
print(f"Calculated fitness: {fitness.overall_fitness}")
```

#### Observation Engine Issues
**Problem**: Metrics collection failures.

**Symptoms**:
- Missing metrics data
- Anomaly detection errors
- Performance monitoring failures

**Solution**:
```python
# Check system monitoring capabilities
import psutil
try:
    cpu_percent = psutil.cpu_percent()
    memory = psutil.virtual_memory()
    print(f"CPU: {cpu_percent}%, Memory: {memory.percent}%")
except Exception as e:
    print(f"System monitoring error: {e}")

# Initialize observation engine with fallbacks
from observation import SystemObserver
observer = SystemObserver({
    'monitoring_config': {
        'collection_interval': 30,
        'fallback_mode': True,  # Enable fallback for missing metrics
        'error_tolerance': 0.1   # Allow 10% error rate
    }
})

# Test metrics collection
try:
    metrics = observer.collect_metrics()
    print(f"Collected metrics: {len(metrics)} items")
except Exception as e:
    print(f"Metrics collection error: {e}")
    # Use default metrics
    metrics = {'timestamp': '2023-01-01T00:00:00Z', 'status': 'error'}
```

### Integration Issues

#### Cross-Component Communication
**Problem**: Components failing to communicate.

**Symptoms**:
- `ConnectionError` between components
- Data format mismatches
- API version conflicts

**Solution**:
```python
# Check component interfaces
def test_component_interface(component):
    """Test component interface compatibility."""
    try:
        # Test basic functionality
        status = component.get_status()
        print(f"Component status: {status}")
        
        # Test data exchange
        test_data = {'test': 'data'}
        result = component.process_data(test_data)
        print(f"Processing result: {result}")
        
        return True
    except Exception as e:
        print(f"Component interface error: {e}")
        return False

# Validate all components
from core.component_registry import ComponentRegistry
registry = ComponentRegistry()

for component_name in registry.list_components():
    component = registry.get_component(component_name)
    if not test_component_interface(component):
        print(f"Component {component_name} has interface issues")
```

#### Data Format Issues
**Problem**: Data format incompatibilities.

**Symptoms**:
- `TypeError` during data processing
- Missing required fields
- Data validation failures

**Solution**:
```python
# Data validation utility
def validate_data_format(data, schema):
    """Validate data against schema."""
    errors = []
    
    for field, field_type in schema.items():
        if field not in data:
            errors.append(f"Missing field: {field}")
        elif not isinstance(data[field], field_type):
            errors.append(f"Invalid type for {field}: expected {field_type}, got {type(data[field])}")
    
    return errors

# Example schema validation
experiment_schema = {
    'experiment_id': str,
    'parameters': dict,
    'timestamp': str,
    'success': bool
}

# Validate experiment data
experiment_data = {
    'experiment_id': 'exp_001',
    'parameters': {'learning_rate': 0.01},
    'timestamp': '2023-01-01T00:00:00Z',
    'success': True
}

errors = validate_data_format(experiment_data, experiment_schema)
if errors:
    print(f"Data validation errors: {errors}")
else:
    print("Data format is valid")
```

### Performance Issues

#### Slow Execution
**Problem**: System running slowly.

**Symptoms**:
- Long execution times
- High CPU usage
- Memory leaks

**Solution**:
```python
# Performance profiling
import cProfile
import pstats
from io import StringIO

def profile_function(func, *args, **kwargs):
    """Profile function execution."""
    profiler = cProfile.Profile()
    profiler.enable()
    
    result = func(*args, **kwargs)
    
    profiler.disable()
    
    # Generate report
    s = StringIO()
    ps = pstats.Stats(profiler, stream=s).sort_stats('cumulative')
    ps.print_stats(10)  # Top 10 functions
    
    print(s.getvalue())
    return result

# Memory usage monitoring
import tracemalloc

def monitor_memory():
    """Monitor memory usage."""
    tracemalloc.start()
    
    # Your code here
    result = some_function()
    
    current, peak = tracemalloc.get_traced_memory()
    print(f"Current memory usage: {current / 1024 / 1024:.1f} MB")
    print(f"Peak memory usage: {peak / 1024 / 1024:.1f} MB")
    
    tracemalloc.stop()
    return result

# Optimize configuration
optimized_config = {
    'batch_size': 10,        # Smaller batches
    'cache_size': 50,        # Smaller cache
    'parallel_workers': 2,   # Fewer workers
    'timeout': 30,           # Shorter timeout
    'memory_limit_mb': 100   # Lower memory limit
}
```

#### Resource Exhaustion
**Problem**: System running out of resources.

**Symptoms**:
- `ResourceWarning` messages
- System slowdown
- Out of memory errors

**Solution**:
```python
# Resource monitoring
import resource
import psutil

def check_resource_limits():
    """Check current resource usage."""
    # Memory usage
    memory = psutil.virtual_memory()
    print(f"Memory usage: {memory.percent}%")
    
    # CPU usage
    cpu_percent = psutil.cpu_percent(interval=1)
    print(f"CPU usage: {cpu_percent}%")
    
    # File descriptors
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    print(f"File descriptor limit: {soft}/{hard}")
    
    # Process limits
    process = psutil.Process()
    print(f"Process memory: {process.memory_info().rss / 1024 / 1024:.1f} MB")
    print(f"Process CPU: {process.cpu_percent()}%")

# Resource cleanup
def cleanup_resources():
    """Clean up system resources."""
    import gc
    
    # Force garbage collection
    gc.collect()
    
    # Close file handles
    import sys
    for file_handle in sys.stdout, sys.stderr:
        if hasattr(file_handle, 'close'):
            file_handle.close()
    
    # Clear caches
    from core.cache_manager import CacheManager
    cache_manager = CacheManager()
    cache_manager.clear_all_caches()

# Set resource limits
def set_resource_limits():
    """Set appropriate resource limits."""
    import resource
    
    # Set memory limit (in MB)
    memory_limit_mb = 500
    memory_limit_bytes = memory_limit_mb * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (memory_limit_bytes, memory_limit_bytes))
    
    # Set CPU time limit (in seconds)
    cpu_limit_seconds = 3600
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_limit_seconds, cpu_limit_seconds))
```

## Debugging Tools

### Logging Configuration

#### Enable Debug Logging
```python
import logging

# Configure detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('debug.log'),
        logging.StreamHandler()
    ]
)

# Enable component-specific logging
component_loggers = [
    'core.engine',
    'experiment_generator',
    'evaluation',
    'observation',
    'insight',
    'strategy',
    'meta_arch',
    'governance',
    'self_improvement'
]

for logger_name in component_loggers:
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.DEBUG)
```

#### Log Analysis
```python
def analyze_logs(log_file):
    """Analyze log files for patterns."""
    import re
    from collections import Counter
    
    error_patterns = []
    warning_patterns = []
    
    with open(log_file, 'r') as f:
        for line in f:
            if 'ERROR' in line:
                # Extract error message
                match = re.search(r'ERROR - (.+)', line)
                if match:
                    error_patterns.append(match.group(1))
            elif 'WARNING' in line:
                # Extract warning message
                match = re.search(r'WARNING - (.+)', line)
                if match:
                    warning_patterns.append(match.group(1))
    
    # Count most common errors
    error_counts = Counter(error_patterns)
    print("Most common errors:")
    for error, count in error_counts.most_common(5):
        print(f"  {count}: {error}")
    
    # Count most common warnings
    warning_counts = Counter(warning_patterns)
    print("Most common warnings:")
    for warning, count in warning_counts.most_common(5):
        print(f"  {count}: {warning}")
```

### System Diagnostics

#### Health Check Script
```python
#!/usr/bin/env python3
"""System health check script."""

import sys
import os
import json
import sqlite3
import psutil
from datetime import datetime

def check_system_health():
    """Perform comprehensive system health check."""
    health_report = {
        'timestamp': datetime.now().isoformat(),
        'checks': {}
    }
    
    # Check Python environment
    health_report['checks']['python'] = {
        'version': sys.version,
        'executable': sys.executable,
        'path': sys.path[:5]  # First 5 paths
    }
    
    # Check file system
    health_report['checks']['filesystem'] = check_filesystem()
    
    # Check databases
    health_report['checks']['databases'] = check_databases()
    
    # Check system resources
    health_report['checks']['resources'] = check_system_resources()
    
    # Check configuration
    health_report['checks']['configuration'] = check_configuration()
    
    # Check components
    health_report['checks']['components'] = check_components()
    
    return health_report

def check_filesystem():
    """Check file system health."""
    checks = {}
    
    # Check required directories
    required_dirs = ['core', 'experiment_generator', 'evaluation', 'observation']
    for dir_name in required_dirs:
        checks[f'dir_{dir_name}'] = os.path.exists(dir_name)
    
    # Check required files
    required_files = ['meta_automation_config.json', 'requirements.txt']
    for file_name in required_files:
        checks[f'file_{file_name}'] = os.path.exists(file_name)
    
    # Check disk space
    disk_usage = psutil.disk_usage('.')
    checks['disk_space'] = {
        'total': disk_usage.total,
        'used': disk_usage.used,
        'free': disk_usage.free,
        'percent': disk_usage.percent
    }
    
    return checks

def check_databases():
    """Check database health."""
    checks = {}
    
    db_files = [
        'strategy_ledger.db',
        'meta_evolution_ledger.db',
        'governance_ledger.db',
        'improvement_ledger.db',
        'metrics.db',
        'insight_cache.db'
    ]
    
    for db_file in db_files:
        if os.path.exists(db_file):
            try:
                conn = sqlite3.connect(db_file)
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = cursor.fetchall()
                conn.close()
                
                checks[db_file] = {
                    'exists': True,
                    'accessible': True,
                    'tables': len(tables)
                }
            except Exception as e:
                checks[db_file] = {
                    'exists': True,
                    'accessible': False,
                    'error': str(e)
                }
        else:
            checks[db_file] = {'exists': False}
    
    return checks

def check_system_resources():
    """Check system resource usage."""
    checks = {}
    
    # Memory
    memory = psutil.virtual_memory()
    checks['memory'] = {
        'total': memory.total,
        'available': memory.available,
        'percent': memory.percent,
        'status': 'ok' if memory.percent < 80 else 'warning' if memory.percent < 90 else 'critical'
    }
    
    # CPU
    cpu_percent = psutil.cpu_percent(interval=1)
    checks['cpu'] = {
        'percent': cpu_percent,
        'count': psutil.cpu_count(),
        'status': 'ok' if cpu_percent < 70 else 'warning' if cpu_percent < 90 else 'critical'
    }
    
    # Disk I/O
    disk_io = psutil.disk_io_counters()
    if disk_io:
        checks['disk_io'] = {
            'read_bytes': disk_io.read_bytes,
            'write_bytes': disk_io.write_bytes,
            'read_count': disk_io.read_count,
            'write_count': disk_io.write_count
        }
    
    return checks

def check_configuration():
    """Check configuration validity."""
    checks = {}
    
    config_file = 'meta_automation_config.json'
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            checks['config_file'] = {
                'exists': True,
                'valid_json': True,
                'has_global_settings': 'global_settings' in config,
                'has_component_configs': 'component_configs' in config
            }
        except json.JSONDecodeError as e:
            checks['config_file'] = {
                'exists': True,
                'valid_json': False,
                'error': str(e)
            }
        except Exception as e:
            checks['config_file'] = {
                'exists': True,
                'valid_json': False,
                'error': str(e)
            }
    else:
        checks['config_file'] = {'exists': False}
    
    return checks

def check_components():
    """Check component availability."""
    checks = {}
    
    components = [
        'core.engine.CoreEngine',
        'experiment_generator.generator.ExperimentGenerator',
        'evaluation.fitness_calculator.FitnessCalculator',
        'observation.system_observer.SystemObserver',
        'insight.insight_engine.InsightEngine',
        'strategy.strategy_interface.StrategyInterface',
        'meta_arch.architecture_monitor.ArchitectureMonitor',
        'governance.layer10_interface.Layer10Interface',
        'self_improvement.layer11_interface.Layer11Interface'
    ]
    
    for component in components:
        try:
            module_name, class_name = component.rsplit('.', 1)
            module = __import__(module_name, fromlist=[class_name])
            cls = getattr(module, class_name)
            checks[component] = {'available': True, 'importable': True}
        except ImportError as e:
            checks[component] = {'available': False, 'error': f'Import error: {e}'}
        except AttributeError as e:
            checks[component] = {'available': False, 'error': f'Attribute error: {e}'}
        except Exception as e:
            checks[component] = {'available': False, 'error': f'Other error: {e}'}
    
    return checks

if __name__ == '__main__':
    health_report = check_system_health()
    
    # Print summary
    print("=== System Health Check ===")
    print(f"Timestamp: {health_report['timestamp']}")
    print()
    
    # Check overall health
    all_checks = []
    for category, checks in health_report['checks'].items():
        if isinstance(checks, dict):
            for check_name, check_result in checks.items():
                if isinstance(check_result, dict) and 'status' in check_result:
                    all_checks.append(check_result['status'])
                elif isinstance(check_result, bool):
                    all_checks.append('ok' if check_result else 'error')
    
    if all_checks:
        critical_count = all_checks.count('critical')
        warning_count = all_checks.count('warning')
        ok_count = all_checks.count('ok')
        
        print(f"Overall Status:")
        print(f"  OK: {ok_count}")
        print(f"  Warnings: {warning_count}")
        print(f"  Critical: {critical_count}")
        print()
    
    # Save detailed report
    with open('health_report.json', 'w') as f:
        json.dump(health_report, f, indent=2)
    
    print("Detailed report saved to health_report.json")
```

## Getting Help

### Documentation Resources
- **Architecture Overview**: `docs/architecture.md`
- **Component Details**: `docs/components.md`
- **API Reference**: `docs/api.md`
- **Configuration Guide**: `docs/configuration.md`
- **Research Applications**: `docs/research.md`
- **Testing Guide**: `docs/testing.md`

### Debugging Checklist
1. Check system health with health check script
2. Review log files for error patterns
3. Validate configuration files
4. Test individual components
5. Check resource usage and limits
6. Verify database accessibility
7. Test with minimal configuration
8. Check Python environment and dependencies

### Common Error Messages
- **"Module not found"**: Check Python path and virtual environment
- **"Permission denied"**: Check file and directory permissions
- **"Database locked"**: Check for concurrent access or corrupted database
- **"Memory error"**: Reduce memory limits or increase system memory
- **"Timeout error"**: Increase timeout limits or optimize code
- **"Configuration error"**: Validate JSON syntax and required fields
