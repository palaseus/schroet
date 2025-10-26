"""
CoreEngine Module for Layer 1 Core Engine

This module provides the main API for Layer 1 of the Meta Automation AI system.
It integrates all core components (SandboxExecutor, ResourceManager, Logger)
into a unified interface for safe code execution with comprehensive logging
and monitoring.

Key Features:
- Unified API for Layer 2 integration
- Integrated sandbox execution with resource limits
- Comprehensive logging of all operations
- Performance monitoring and metrics
- Error handling and graceful degradation
- Clean configuration management
"""

import time
from typing import Dict, Any, Optional
from datetime import datetime

from .sandbox_executor import SandboxExecutor
from .logger import SystemLogger


class CoreEngine:
    """
    Main engine for Layer 1 of the Meta Automation AI system.
    
    This class provides a unified interface for executing code safely
    with comprehensive logging, resource management, and monitoring.
    It serves as the foundation for Layer 2 automation components.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the CoreEngine with configuration.
        
        Args:
            config (Dict[str, Any], optional): Configuration dictionary with keys:
                - timeout (int): Execution timeout in seconds (default: 30)
                - memory_limit_mb (int): Memory limit in MB (default: 100)
                - cpu_limit_sec (int): CPU limit in seconds (default: 60)
                - log_file (str): Log file path (default: "logs/layer1_core.log")
                - log_level (str): Log level (default: "INFO")
        """
        # Set default configuration
        default_config = {
            'timeout': 30,
            'memory_limit_mb': 100,
            'cpu_limit_sec': 60,
            'log_file': 'logs/layer1_core.log',
            'log_level': 'INFO'
        }
        
        # Merge with provided config
        self.config = {**default_config, **(config or {})}
        
        # Initialize components
        self._initialize_logger()
        self._initialize_executor()
        
        # Performance tracking
        self.execution_count = 0
        self.total_execution_time = 0.0
        self.successful_executions = 0
        self.failed_executions = 0
        
        # Log initialization
        self.logger.log_system_event("INIT", "CoreEngine initialized", {
            'config': self.config,
            'timestamp': datetime.now().isoformat()
        })
    
    def _initialize_logger(self):
        """Initialize the system logger."""
        import logging
        
        log_level = getattr(logging, self.config['log_level'].upper(), logging.INFO)
        self.logger = SystemLogger(self.config['log_file'], log_level)
    
    def _initialize_executor(self):
        """Initialize the sandbox executor."""
        self.executor = SandboxExecutor(
            timeout=self.config['timeout'],
            memory_limit_mb=self.config['memory_limit_mb'],
            cpu_limit_sec=self.config['cpu_limit_sec']
        )
    
    def execute(self, code_string: str) -> Dict[str, Any]:
        """
        Execute Python code safely with comprehensive logging and monitoring.
        
        This is the main API method for Layer 2 integration.
        
        Args:
            code_string (str): Python code to execute
            
        Returns:
            Dict[str, Any]: Execution result with additional metadata:
                - success (bool): Whether execution completed successfully
                - output (str): Standard output from the code
                - error (str): Error output or exception message
                - execution_time (float): Time taken to execute in seconds
                - exit_code (int): Process exit code
                - timeout_occurred (bool): Whether execution timed out
                - execution_id (str): Unique identifier for this execution
                - timestamp (str): ISO timestamp of execution start
                - resource_usage (Dict): Resource usage information
        """
        execution_start = time.time()
        execution_id = f"exec_{self.execution_count}_{int(execution_start)}"
        
        # Log execution start
        self.logger.log_execution_start(code_string, {
            'execution_id': execution_id,
            'config': self.config
        })
        
        # Execute code in sandbox
        result = self.executor.run_code(code_string)
        
        # Add metadata
        result['execution_id'] = execution_id
        result['timestamp'] = datetime.fromtimestamp(execution_start).isoformat()
        result['resource_usage'] = self._get_resource_usage_info()
        
        # Update performance metrics
        self._update_performance_metrics(result)
        
        # Log execution result
        self.logger.log_execution_result(result)
        
        return result
    
    def execute_expression(self, expression: str) -> Dict[str, Any]:
        """
        Execute a simple Python expression and return its result.
        
        Convenience method for executing expressions that should return values.
        
        Args:
            expression (str): Python expression to evaluate
            
        Returns:
            Dict[str, Any]: Same format as execute(), but with 'result' key added
        """
        execution_start = time.time()
        execution_id = f"expr_{self.execution_count}_{int(execution_start)}"
        
        # Log execution start
        self.logger.log_execution_start(f"Expression: {expression}", {
            'execution_id': execution_id,
            'type': 'expression'
        })
        
        # Execute expression in sandbox
        result = self.executor.run_simple_expression(expression)
        
        # Add metadata
        result['execution_id'] = execution_id
        result['timestamp'] = datetime.fromtimestamp(execution_start).isoformat()
        result['resource_usage'] = self._get_resource_usage_info()
        
        # Update performance metrics
        self._update_performance_metrics(result)
        
        # Log execution result
        self.logger.log_execution_result(result)
        
        return result
    
    def _get_resource_usage_info(self) -> Dict[str, Any]:
        """Get current resource usage information."""
        return {
            'memory_limit_mb': self.config['memory_limit_mb'],
            'cpu_limit_sec': self.config['cpu_limit_sec'],
            'timeout': self.config['timeout']
        }
    
    def _update_performance_metrics(self, result: Dict[str, Any]):
        """Update internal performance metrics."""
        self.execution_count += 1
        self.total_execution_time += result['execution_time']
        
        if result['success']:
            self.successful_executions += 1
        else:
            self.failed_executions += 1
        
        # Log performance metrics periodically
        if self.execution_count % 10 == 0:
            self.logger.log_performance_metrics(self.get_performance_metrics())
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Get current performance metrics.
        
        Returns:
            Dict[str, Any]: Performance metrics including:
                - execution_count: Total number of executions
                - successful_executions: Number of successful executions
                - failed_executions: Number of failed executions
                - success_rate: Success rate as percentage
                - average_execution_time: Average execution time in seconds
                - total_execution_time: Total execution time in seconds
        """
        success_rate = (self.successful_executions / self.execution_count * 100) if self.execution_count > 0 else 0
        avg_execution_time = (self.total_execution_time / self.execution_count) if self.execution_count > 0 else 0
        
        return {
            'execution_count': self.execution_count,
            'successful_executions': self.successful_executions,
            'failed_executions': self.failed_executions,
            'success_rate': round(success_rate, 2),
            'average_execution_time': round(avg_execution_time, 3),
            'total_execution_time': round(self.total_execution_time, 3)
        }
    
    def update_config(self, new_config: Dict[str, Any]):
        """
        Update engine configuration dynamically.
        
        Args:
            new_config (Dict[str, Any]): New configuration values
        """
        old_config = self.config.copy()
        self.config.update(new_config)
        
        # Reinitialize components if relevant config changed
        if any(key in new_config for key in ['timeout', 'memory_limit_mb', 'cpu_limit_sec']):
            self.executor.update_limits(
                timeout=new_config.get('timeout'),
                memory_limit_mb=new_config.get('memory_limit_mb'),
                cpu_limit_sec=new_config.get('cpu_limit_sec')
            )
        
        if 'log_level' in new_config:
            import logging
            log_level = getattr(logging, new_config['log_level'].upper(), logging.INFO)
            self.logger.set_level(log_level)
        
        # Log configuration change
        self.logger.log_system_event("CONFIG_CHANGE", "Configuration updated", {
            'old_config': old_config,
            'new_config': self.config,
            'changed_keys': list(new_config.keys())
        })
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current engine status and configuration.
        
        Returns:
            Dict[str, Any]: Status information including:
                - config: Current configuration
                - performance: Performance metrics
                - logger_info: Logger configuration
                - executor_config: Executor configuration
        """
        return {
            'config': self.config,
            'performance': self.get_performance_metrics(),
            'logger_info': self.logger.get_log_info(),
            'executor_config': self.executor.get_config()
        }
    
    def reset_metrics(self):
        """Reset performance metrics to zero."""
        self.execution_count = 0
        self.total_execution_time = 0.0
        self.successful_executions = 0
        self.failed_executions = 0
        
        self.logger.log_system_event("METRICS_RESET", "Performance metrics reset")
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform a health check of the engine components.
        
        Returns:
            Dict[str, Any]: Health check results
        """
        health_status = {
            'timestamp': datetime.now().isoformat(),
            'overall_status': 'healthy',
            'components': {}
        }
        
        # Check logger
        try:
            self.logger.log_system_event("HEALTH_CHECK", "Logger health check")
            health_status['components']['logger'] = 'healthy'
        except Exception as e:
            health_status['components']['logger'] = f'unhealthy: {str(e)}'
            health_status['overall_status'] = 'degraded'
        
        # Check executor
        try:
            test_result = self.executor.run_code("print('health_check')")
            if test_result['success']:
                health_status['components']['executor'] = 'healthy'
            else:
                health_status['components']['executor'] = f'unhealthy: {test_result["error"]}'
                health_status['overall_status'] = 'degraded'
        except Exception as e:
            health_status['components']['executor'] = f'unhealthy: {str(e)}'
            health_status['overall_status'] = 'degraded'
        
        return health_status
