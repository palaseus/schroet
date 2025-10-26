"""
ParallelExecutor Module for Layer 4 Scheduler & Orchestrator

This module provides experiment execution capabilities with support for:
- Sequential execution (one experiment at a time)
- Threaded execution (multiple experiments in parallel using threads)
- Multiprocess execution (multiple experiments in parallel using processes)
- Resource tracking and management
- Callback support for status updates
- Error handling and recovery

Key Features:
- Integration with Layer 1 CoreEngine for safe execution
- Integration with Layer 3 EvaluationEngine for evaluation
- Resource usage tracking and limits
- Job cancellation support
- Comprehensive error handling
- Performance monitoring
"""

import time
import threading
import multiprocessing
from typing import Dict, Any, List, Optional, Callable, Union
from datetime import datetime
from enum import Enum
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, Future
import queue
import psutil


class ExecutionMode(Enum):
    """Execution modes for parallel processing."""
    SEQUENTIAL = "sequential"
    THREADED = "threaded"
    MULTIPROCESS = "multiprocess"


class ParallelExecutor:
    """
    Parallel executor for experiment execution.
    
    This class provides flexible execution capabilities for experiments,
    supporting sequential, threaded, and multiprocess execution modes.
    """
    
    def __init__(self, core_engine, evaluation_engine, config: Optional[Dict[str, Any]] = None, observation_engine=None):
        """
        Initialize the ParallelExecutor.
        
        Args:
            core_engine: Layer 1 CoreEngine instance
            evaluation_engine: Layer 3 EvaluationEngine instance
            config (Dict[str, Any], optional): Configuration parameters
            observation_engine: Layer 5 ObservationEngine instance (optional)
        """
        self.core_engine = core_engine
        self.evaluation_engine = evaluation_engine
        self.observation_engine = observation_engine
        self.config = config or {}
        
        # Default configuration
        self.default_config = {
            'default_mode': ExecutionMode.SEQUENTIAL.value,
            'max_concurrent_jobs': 1,
            'max_memory_mb': 500,
            'max_cpu_percent': 80,
            'job_timeout': 300,  # 5 minutes
            'enable_resource_tracking': True,
            'enable_performance_monitoring': True,
            'thread_pool_size': 4,
            'process_pool_size': 2,
            'callback_timeout': 30,
            'retry_failed_jobs': True,
            'max_retries': 3
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Execution state
        self.running_jobs: Dict[str, Dict[str, Any]] = {}
        self.execution_stats = {
            'total_executed': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'cancelled_executions': 0,
            'average_execution_time': 0.0,
            'total_execution_time': 0.0,
            'start_time': datetime.now().isoformat()
        }
        
        # Resource tracking
        self.resource_usage = {
            'cpu_usage': 0.0,
            'memory_usage': 0.0,
            'active_jobs': 0
        }
        
        # Thread pools
        self.thread_pool = None
        self.process_pool = None
        
        # Synchronization
        self.lock = threading.Lock()
    
    def execute_experiment(self, experiment: Dict[str, Any], job_id: str,
                         callback: Optional[Callable] = None) -> Dict[str, Any]:
        """
        Execute a single experiment.
        
        Args:
            experiment (Dict[str, Any]): Experiment object
            job_id (str): Job ID for tracking
            callback (Callable, optional): Callback function for status updates
            
        Returns:
            Dict[str, Any]: Execution result
        """
        start_time = time.time()
        
        try:
            # Add to running jobs
            with self.lock:
                self.running_jobs[job_id] = {
                    'experiment': experiment,
                    'start_time': start_time,
                    'status': 'RUNNING',
                    'thread_id': threading.current_thread().ident
                }
                self.resource_usage['active_jobs'] = len(self.running_jobs)
            
            # Callback for start
            if callback:
                try:
                    callback(job_id, 'STARTED', {'job_id': job_id, 'status': 'RUNNING'})
                except Exception as e:
                    print(f"Callback error (STARTED): {e}")
            
            # Note: Execution-specific observation callbacks can be added here
            # when corresponding methods are implemented in SystemObserver
            
            # Execute experiment using Layer 1
            code = experiment.get('code', '') if experiment else ''
            execution_result = self.core_engine.execute_code(
                code,
                config={
                    'timeout': self.config['job_timeout'],
                    'memory_limit_mb': self.config['max_memory_mb'] // max(1, self.config['max_concurrent_jobs'])
                }
            )
            
            # Update experiment with execution result
            if experiment:
                experiment['execution_result'] = execution_result
            
            # Evaluate experiment using Layer 3
            evaluation_result = self.evaluation_engine.evaluate(experiment)
            
            # Calculate execution time
            execution_time = time.time() - start_time
            
            # Prepare result
            experiment_id = experiment.get('experiment_id', 'unknown') if experiment else 'unknown'
            result = {
                'job_id': job_id,
                'experiment_id': experiment_id,
                'execution_result': execution_result,
                'evaluation_result': evaluation_result,
                'execution_time': execution_time,
                'status': 'COMPLETED',
                'timestamp': datetime.now().isoformat()
            }
            
            # Update statistics
            self._update_execution_stats(result, True)
            
            # Note: Execution-specific observation callbacks can be added here
            # when corresponding methods are implemented in SystemObserver
            
            # Callback for completion
            if callback:
                try:
                    callback(job_id, 'COMPLETED', result)
                except Exception as e:
                    print(f"Callback error (COMPLETED): {e}")
            
            return result
            
        except Exception as e:
            # Handle execution error
            execution_time = time.time() - start_time
            experiment_id = experiment.get('experiment_id', 'unknown') if experiment else 'unknown'
            error_result = {
                'job_id': job_id,
                'experiment_id': experiment_id,
                'execution_result': None,
                'evaluation_result': None,
                'execution_time': execution_time,
                'status': 'FAILED',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
            
            # Update statistics
            self._update_execution_stats(error_result, False)
            
            # Note: Execution-specific observation callbacks can be added here
            # when corresponding methods are implemented in SystemObserver
            
            # Callback for failure
            if callback:
                try:
                    callback(job_id, 'FAILED', error_result)
                except Exception as e:
                    print(f"Callback error (FAILED): {e}")
            
            return error_result
            
        finally:
            # Remove from running jobs
            with self.lock:
                if job_id in self.running_jobs:
                    del self.running_jobs[job_id]
                    self.resource_usage['active_jobs'] = len(self.running_jobs)
    
    def execute_batch(self, experiments: List[Dict[str, Any]], 
                     mode: Optional[Union[str, ExecutionMode]] = None,
                     max_concurrent: Optional[int] = None,
                     callback: Optional[Callable] = None) -> List[Dict[str, Any]]:
        """
        Execute a batch of experiments.
        
        Args:
            experiments (List[Dict[str, Any]]): List of experiment objects
            mode (Union[str, ExecutionMode], optional): Execution mode
            max_concurrent (int, optional): Maximum concurrent executions
            callback (Callable, optional): Callback function for status updates
            
        Returns:
            List[Dict[str, Any]]: List of execution results
        """
        if not experiments:
            return []
        
        # Use default mode if not specified
        if mode is None:
            mode = self.config['default_mode']
        
        if isinstance(mode, str):
            try:
                mode = ExecutionMode(mode.lower())
            except ValueError:
                mode = ExecutionMode.SEQUENTIAL
        
        # Use default max_concurrent if not specified
        if max_concurrent is None:
            max_concurrent = self.config['max_concurrent_jobs']
        
        # Limit concurrent executions
        max_concurrent = min(max_concurrent, len(experiments))
        
        # Generate job IDs
        job_ids = [f"batch_job_{i}_{int(time.time())}" for i in range(len(experiments))]
        
        if mode == ExecutionMode.SEQUENTIAL:
            return self._execute_sequential(experiments, job_ids, callback)
        elif mode == ExecutionMode.THREADED:
            return self._execute_threaded(experiments, job_ids, max_concurrent, callback)
        elif mode == ExecutionMode.MULTIPROCESS:
            return self._execute_multiprocess(experiments, job_ids, max_concurrent, callback)
        else:
            raise ValueError(f"Unsupported execution mode: {mode}")
    
    def get_running_jobs(self) -> List[str]:
        """
        Get list of currently running job IDs.
        
        Returns:
            List[str]: List of running job IDs
        """
        with self.lock:
            return list(self.running_jobs.keys())
    
    def cancel_job(self, job_id: str) -> bool:
        """
        Cancel a running job.
        
        Args:
            job_id (str): Job ID to cancel
            
        Returns:
            bool: True if cancellation successful, False otherwise
        """
        with self.lock:
            if job_id not in self.running_jobs:
                return False
            
            # Mark job as cancelled
            self.running_jobs[job_id]['status'] = 'CANCELLED'
            
            # Remove from running jobs
            del self.running_jobs[job_id]
            self.resource_usage['active_jobs'] = len(self.running_jobs)
        
        # Update statistics
        self.execution_stats['cancelled_executions'] += 1
        
        return True
    
    def get_resource_usage(self) -> Dict[str, Any]:
        """
        Get current resource usage.
        
        Returns:
            Dict[str, Any]: Resource usage information
        """
        if not self.config['enable_resource_tracking']:
            return self.resource_usage.copy()
        
        # Get system resource usage
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        
        with self.lock:
            self.resource_usage['cpu_usage'] = cpu_percent
            self.resource_usage['memory_usage'] = memory.percent
            self.resource_usage['active_jobs'] = len(self.running_jobs)
        
        return self.resource_usage.copy()
    
    def get_execution_statistics(self) -> Dict[str, Any]:
        """
        Get execution statistics.
        
        Returns:
            Dict[str, Any]: Execution statistics
        """
        stats = self.execution_stats.copy()
        
        # Calculate additional metrics
        if stats['total_executed'] > 0:
            stats['success_rate'] = stats['successful_executions'] / stats['total_executed']
            stats['failure_rate'] = stats['failed_executions'] / stats['total_executed']
            stats['cancellation_rate'] = stats['cancelled_executions'] / stats['total_executed']
        else:
            stats['success_rate'] = 0.0
            stats['failure_rate'] = 0.0
            stats['cancellation_rate'] = 0.0
        
        # Calculate uptime
        start_dt = datetime.fromisoformat(stats['start_time'])
        uptime = (datetime.now() - start_dt).total_seconds()
        stats['uptime_seconds'] = uptime
        
        return stats
    
    def cleanup(self) -> None:
        """Clean up resources and stop execution pools."""
        # Cancel all running jobs
        with self.lock:
            running_job_ids = list(self.running_jobs.keys())
        
        for job_id in running_job_ids:
            self.cancel_job(job_id)
        
        # Shutdown thread pools
        if self.thread_pool:
            self.thread_pool.shutdown(wait=True)
            self.thread_pool = None
        
        if self.process_pool:
            self.process_pool.shutdown(wait=True)
            self.process_pool = None
    
    def _execute_sequential(self, experiments: List[Dict[str, Any]], 
                          job_ids: List[str], callback: Optional[Callable]) -> List[Dict[str, Any]]:
        """Execute experiments sequentially."""
        results = []
        
        for experiment, job_id in zip(experiments, job_ids):
            result = self.execute_experiment(experiment, job_id, callback)
            results.append(result)
        
        return results
    
    def _execute_threaded(self, experiments: List[Dict[str, Any]], 
                         job_ids: List[str], max_concurrent: int,
                         callback: Optional[Callable]) -> List[Dict[str, Any]]:
        """Execute experiments using threads."""
        # Create thread pool if needed
        if not self.thread_pool:
            self.thread_pool = ThreadPoolExecutor(
                max_workers=max_concurrent,
                thread_name_prefix="ExperimentExecutor"
            )
        
        # Submit jobs
        futures = []
        for experiment, job_id in zip(experiments, job_ids):
            future = self.thread_pool.submit(
                self.execute_experiment, experiment, job_id, callback
            )
            futures.append(future)
        
        # Collect results
        results = []
        for future in futures:
            try:
                result = future.result(timeout=self.config['job_timeout'] + 30)
                results.append(result)
            except Exception as e:
                error_result = {
                    'job_id': 'unknown',
                    'experiment_id': 'unknown',
                    'execution_result': None,
                    'evaluation_result': None,
                    'execution_time': 0.0,
                    'status': 'FAILED',
                    'error': f"Thread execution error: {str(e)}",
                    'timestamp': datetime.now().isoformat()
                }
                results.append(error_result)
        
        return results
    
    def _execute_multiprocess(self, experiments: List[Dict[str, Any]], 
                             job_ids: List[str], max_concurrent: int,
                             callback: Optional[Callable]) -> List[Dict[str, Any]]:
        """Execute experiments using multiple processes."""
        # Note: Multiprocess execution is complex due to serialization requirements
        # For now, we'll fall back to threaded execution
        # In a full implementation, you'd need to handle:
        # - Serialization of core_engine and evaluation_engine
        # - Process-safe communication
        # - Resource isolation
        
        print("Warning: Multiprocess execution not fully implemented, falling back to threaded execution")
        return self._execute_threaded(experiments, job_ids, max_concurrent, callback)
    
    def _update_execution_stats(self, result: Dict[str, Any], success: bool) -> None:
        """Update execution statistics."""
        self.execution_stats['total_executed'] += 1
        
        if success:
            self.execution_stats['successful_executions'] += 1
        else:
            self.execution_stats['failed_executions'] += 1
        
        # Update execution time statistics
        execution_time = result.get('execution_time', 0.0)
        self.execution_stats['total_execution_time'] += execution_time
        
        # Update average execution time
        total_executed = self.execution_stats['total_executed']
        if total_executed > 0:
            self.execution_stats['average_execution_time'] = (
                self.execution_stats['total_execution_time'] / total_executed
            )
    
    def _check_resource_limits(self) -> bool:
        """Check if resource limits are exceeded."""
        if not self.config['enable_resource_tracking']:
            return True
        
        resource_usage = self.get_resource_usage()
        
        # Check CPU usage
        if resource_usage['cpu_usage'] > self.config['max_cpu_percent']:
            return False
        
        # Check memory usage
        if resource_usage['memory_usage'] > self.config['max_memory_mb']:
            return False
        
        # Check concurrent jobs
        if resource_usage['active_jobs'] >= self.config['max_concurrent_jobs']:
            return False
        
        return True
