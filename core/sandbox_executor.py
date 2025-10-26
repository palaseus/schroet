"""
SandboxExecutor Module for Layer 1 Core Engine

This module provides safe code execution using subprocess isolation.
It executes Python code in a separate process with resource limits,
timeouts, and comprehensive error handling to prevent child code
from affecting the main system.

Key Features:
- Subprocess-based code execution with isolation
- Resource limit enforcement (memory, CPU)
- Timeout handling to prevent infinite loops
- Comprehensive error capture and reporting
- Structured result format for Layer 2 integration
"""

import subprocess
import tempfile
import os
import sys
import time
import signal
from typing import Dict, Any, Optional

from .resource_manager import ResourceManager


class SandboxExecutor:
    """
    Executes Python code safely in a subprocess with resource limits.
    
    This class provides a sandboxed environment for running arbitrary Python code
    without risk to the main system. It enforces memory and CPU limits, handles
    timeouts, and captures all output and errors.
    """
    
    def __init__(self, timeout: int = 30, memory_limit_mb: int = 100, cpu_limit_sec: int = 60):
        """
        Initialize the SandboxExecutor with safety limits.
        
        Args:
            timeout (int): Maximum execution time in seconds (default: 30)
            memory_limit_mb (int): Maximum memory usage in MB (default: 100)
            cpu_limit_sec (int): Maximum CPU time in seconds (default: 60)
        """
        self.timeout = timeout
        self.memory_limit_mb = memory_limit_mb
        self.cpu_limit_sec = cpu_limit_sec
        
        # Initialize resource manager for limit enforcement
        self.resource_manager = ResourceManager()
        self.resource_manager.set_memory_limit(memory_limit_mb)
        self.resource_manager.set_cpu_limit(cpu_limit_sec)
    
    def run_code(self, code_string: str) -> Dict[str, Any]:
        """
        Execute Python code safely in a subprocess.
        
        Args:
            code_string (str): Python code to execute
            
        Returns:
            Dict[str, Any]: Execution result with keys:
                - success (bool): Whether execution completed successfully
                - output (str): Standard output from the code
                - error (str): Error output or exception message
                - execution_time (float): Time taken to execute in seconds
                - exit_code (int): Process exit code
                - timeout_occurred (bool): Whether execution timed out
        """
        start_time = time.time()
        
        # Create a temporary file for the code
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code_string)
            temp_file = f.name
        
        try:
            # Prepare subprocess arguments
            cmd = [sys.executable, temp_file]
            
            # Get preexec function for resource limits
            preexec_fn = self.resource_manager.create_preexec_fn()
            
            # Execute the code in a subprocess
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=preexec_fn,
                text=True
            )
            
            # Wait for completion with timeout
            try:
                stdout, stderr = process.communicate(timeout=self.timeout)
                execution_time = time.time() - start_time
                timeout_occurred = False
                
            except subprocess.TimeoutExpired:
                # Kill the process if it times out
                process.kill()
                stdout, stderr = process.communicate()
                execution_time = time.time() - start_time
                timeout_occurred = True
                
                # Add timeout message to stderr
                if stderr:
                    stderr += f"\nProcess timed out after {self.timeout} seconds"
                else:
                    stderr = f"Process timed out after {self.timeout} seconds"
            
            # Determine success based on exit code and error content
            success = process.returncode == 0 and not timeout_occurred
            
            # Clean up error output
            error_output = stderr.strip() if stderr else ""
            
            return {
                'success': success,
                'output': stdout.strip() if stdout else "",
                'error': error_output,
                'execution_time': execution_time,
                'exit_code': process.returncode,
                'timeout_occurred': timeout_occurred
            }
            
        except Exception as e:
            # Handle any unexpected errors in the execution process
            execution_time = time.time() - start_time
            return {
                'success': False,
                'output': "",
                'error': f"Sandbox execution error: {str(e)}",
                'execution_time': execution_time,
                'exit_code': -1,
                'timeout_occurred': False
            }
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_file)
            except OSError:
                pass  # File might already be deleted
    
    def run_simple_expression(self, expression: str) -> Dict[str, Any]:
        """
        Execute a simple Python expression and return its result.
        
        This is a convenience method for executing simple expressions
        that should return a value.
        
        Args:
            expression (str): Python expression to evaluate
            
        Returns:
            Dict[str, Any]: Same format as run_code, but with 'result' key added
                containing the evaluated expression result if successful
        """
        # Wrap the expression in a print statement to capture the result
        wrapped_code = f"""
import sys
try:
    result = {expression}
    print(result)
except Exception as e:
    print(f"Expression error: {{e}}", file=sys.stderr)
    sys.exit(1)
"""
        
        result = self.run_code(wrapped_code)
        
        # Try to extract the result from output
        if result['success'] and result['output']:
            try:
                # Try to evaluate the output as a Python literal
                import ast
                result['result'] = ast.literal_eval(result['output'])
            except (ValueError, SyntaxError):
                # If not a literal, store as string
                result['result'] = result['output']
        else:
            result['result'] = None
            
        return result
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get current configuration of the sandbox executor.
        
        Returns:
            Dict[str, Any]: Configuration parameters
        """
        return {
            'timeout': self.timeout,
            'memory_limit_mb': self.memory_limit_mb,
            'cpu_limit_sec': self.cpu_limit_sec,
            'resource_limits': self.resource_manager.get_limits_info()
        }
    
    def update_limits(self, timeout: Optional[int] = None, 
                     memory_limit_mb: Optional[int] = None, 
                     cpu_limit_sec: Optional[int] = None):
        """
        Update sandbox limits without recreating the executor.
        
        Args:
            timeout (int, optional): New timeout value
            memory_limit_mb (int, optional): New memory limit
            cpu_limit_sec (int, optional): New CPU limit
        """
        if timeout is not None:
            self.timeout = timeout
            
        if memory_limit_mb is not None:
            self.memory_limit_mb = memory_limit_mb
            self.resource_manager.set_memory_limit(memory_limit_mb)
            
        if cpu_limit_sec is not None:
            self.cpu_limit_sec = cpu_limit_sec
            self.resource_manager.set_cpu_limit(cpu_limit_sec)
