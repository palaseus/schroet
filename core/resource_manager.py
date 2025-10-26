"""
ResourceManager Module for Layer 1 Core Engine

This module provides resource limit enforcement using Linux's resource module.
It allows setting memory and CPU limits that will be applied to child processes
to prevent them from consuming excessive system resources.

Key Features:
- Memory limit enforcement using RLIMIT_AS
- CPU time limit enforcement using RLIMIT_CPU
- Safe application of limits with error handling
- Cross-platform compatibility checks
"""

import resource
import sys
import os


class ResourceManager:
    """
    Manages resource limits for child processes to ensure safe execution.
    
    This class provides methods to set and apply memory and CPU limits
    that will be enforced on child processes spawned by the sandbox executor.
    """
    
    def __init__(self):
        """
        Initialize the ResourceManager.
        
        Sets up default values and checks for platform compatibility.
        Resource limits are only supported on Unix-like systems (Linux, macOS).
        """
        self.memory_limit_mb = None
        self.cpu_limit_seconds = None
        self.is_unix_system = hasattr(resource, 'RLIMIT_AS')
        
        if not self.is_unix_system:
            print("Warning: Resource limits not supported on this platform")
    
    def set_memory_limit(self, mb):
        """
        Set the maximum memory limit in megabytes.
        
        Args:
            mb (int): Memory limit in megabytes
            
        Returns:
            bool: True if limit was set successfully, False otherwise
            
        Note:
            This limit will be applied to the virtual memory size (RLIMIT_AS)
            of child processes. On non-Unix systems, this method will return False.
        """
        if not self.is_unix_system:
            return False
            
        if mb <= 0:
            raise ValueError("Memory limit must be positive")
            
        self.memory_limit_mb = mb
        return True
    
    def set_cpu_limit(self, seconds):
        """
        Set the maximum CPU time limit in seconds.
        
        Args:
            seconds (int): CPU time limit in seconds
            
        Returns:
            bool: True if limit was set successfully, False otherwise
            
        Note:
            This limit will be applied to the CPU time (RLIMIT_CPU)
            of child processes. On non-Unix systems, this method will return False.
        """
        if not self.is_unix_system:
            return False
            
        if seconds <= 0:
            raise ValueError("CPU limit must be positive")
            
        self.cpu_limit_seconds = seconds
        return True
    
    def apply_limits(self):
        """
        Apply all configured resource limits to the current process.
        
        This method should be called from within a child process (via preexec_fn)
        to enforce the limits on that process.
        
        Returns:
            bool: True if limits were applied successfully, False otherwise
            
        Note:
            This method modifies the current process's resource limits.
            It should only be called from within a child process context.
        """
        if not self.is_unix_system:
            return False
            
        try:
            # Apply memory limit if set
            if self.memory_limit_mb is not None:
                # Convert MB to bytes for RLIMIT_AS
                memory_bytes = self.memory_limit_mb * 1024 * 1024
                resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))
            
            # Apply CPU limit if set
            if self.cpu_limit_seconds is not None:
                resource.setrlimit(resource.RLIMIT_CPU, (self.cpu_limit_seconds, self.cpu_limit_seconds))
            
            return True
            
        except (OSError, ValueError) as e:
            # Log the error but don't crash - limits are best effort
            print(f"Warning: Failed to apply resource limits: {e}")
            return False
    
    def get_limits_info(self):
        """
        Get information about currently configured limits.
        
        Returns:
            dict: Dictionary containing limit information
        """
        return {
            'memory_limit_mb': self.memory_limit_mb,
            'cpu_limit_seconds': self.cpu_limit_seconds,
            'is_unix_system': self.is_unix_system,
            'limits_supported': self.is_unix_system
        }
    
    def create_preexec_fn(self):
        """
        Create a preexec_fn function for subprocess.Popen.
        
        Returns:
            callable: Function that applies limits when called in child process
        """
        def preexec_fn():
            """Function to be called in child process before exec."""
            self.apply_limits()
        
        return preexec_fn if self.is_unix_system else None
