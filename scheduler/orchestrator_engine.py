"""
OrchestratorEngine Module for Layer 4 Scheduler & Orchestrator

This module provides the main API for Layer 4, integrating all scheduler components:
- JobQueueManager for job tracking and persistence
- PriorityScheduler for intelligent prioritization
- ParallelExecutor for experiment execution
- Comprehensive orchestration and monitoring

Key Features:
- Unified API for experiment submission and management
- Automatic scheduling and execution
- Real-time status monitoring
- Resource-aware scheduling
- Comprehensive reporting and statistics
- State persistence and recovery
- Integration with Layers 1-3
"""

import time
import threading
from typing import Dict, Any, List, Optional, Union, Callable
from datetime import datetime
from scheduler.job_queue_manager import JobQueueManager, JobStatus
from scheduler.priority_scheduler import PriorityScheduler, PriorityStrategy
from scheduler.parallel_executor import ParallelExecutor, ExecutionMode


class OrchestratorEngine:
    """
    Main orchestrator engine for Layer 4 Scheduler & Orchestrator.
    
    This class provides a unified API for managing experiment execution lifecycle,
    integrating job queuing, prioritization, and execution capabilities.
    """
    
    def __init__(self, core_engine, evaluation_engine, config: Optional[Dict[str, Any]] = None, observation_engine=None):
        """
        Initialize the OrchestratorEngine.
        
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
            'execution_mode': 'sequential',
            'max_concurrent_jobs': 1,
            'max_memory_mb': 500,
            'max_cpu_percent': 80,
            'priority_strategy': 'balanced',
            'queue_persistence_file': 'scheduler_queue.json',
            'enable_auto_scheduling': True,
            'scheduler_poll_interval': 1.0,
            'log_file': 'logs/scheduler.log',
            'enable_statistics': True,
            'enable_resource_tracking': True,
            'job_timeout': 300,
            'max_queue_size': 1000,
            'cleanup_completed_after': 86400,  # 24 hours
            'enable_priority_caching': True,
            'thread_pool_size': 4,
            'process_pool_size': 2
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Initialize components
        self.job_queue = JobQueueManager({
            'queue_file': self.config['queue_persistence_file'],
            'auto_save': True,
            'max_queue_size': self.config['max_queue_size'],
            'job_timeout': self.config['job_timeout'],
            'cleanup_completed_after': self.config['cleanup_completed_after'],
            'enable_statistics': self.config['enable_statistics']
        })
        
        self.priority_scheduler = PriorityScheduler({
            'default_strategy': self.config['priority_strategy'],
            'enable_priority_caching': self.config['enable_priority_caching']
        })
        
        self.parallel_executor = ParallelExecutor(
            self.core_engine,
            self.evaluation_engine,
            {
                'default_mode': self.config['execution_mode'],
                'max_concurrent_jobs': self.config['max_concurrent_jobs'],
                'max_memory_mb': self.config['max_memory_mb'],
                'max_cpu_percent': self.config['max_cpu_percent'],
                'job_timeout': self.config['job_timeout'],
                'enable_resource_tracking': self.config['enable_resource_tracking'],
                'thread_pool_size': self.config['thread_pool_size'],
                'process_pool_size': self.config['process_pool_size']
            },
            observation_engine=self.observation_engine
        )
        
        # Orchestrator state
        self.is_running = False
        self.scheduler_thread = None
        self.stop_event = threading.Event()
        
        # Statistics
        self.orchestrator_stats = {
            'total_submitted': 0,
            'total_scheduled': 0,
            'total_executed': 0,
            'total_completed': 0,
            'total_failed': 0,
            'total_cancelled': 0,
            'average_queue_time': 0.0,
            'average_execution_time': 0.0,
            'start_time': datetime.now().isoformat(),
            'last_scheduler_run': None,
            'scheduler_runs': 0
        }
        
        # Synchronization
        self.lock = threading.Lock()
    
    def submit_experiment(self, experiment: Dict[str, Any], 
                         priority: Optional[float] = None,
                         metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Submit an experiment to the scheduler.
        
        Args:
            experiment (Dict[str, Any]): Experiment object from Layer 2
            priority (float, optional): Custom priority score
            metadata (Dict[str, Any], optional): Additional metadata
            
        Returns:
            str: Job ID for tracking
        """
        # Compute priority if not provided
        if priority is None:
            priority = self.priority_scheduler.compute_priority(experiment)
        
        # Submit to job queue
        job_id = self.job_queue.submit_job(experiment, priority, metadata)
        
        # Update statistics
        with self.lock:
            self.orchestrator_stats['total_submitted'] += 1
        
        # Notify observation engine
        if self.observation_engine:
            try:
                self.observation_engine.system_observer.observe_experiment_start(experiment)
            except Exception as e:
                print(f"Observation callback error (experiment_start): {e}")
        
        return job_id
    
    def start_scheduler(self, mode: Optional[Union[str, ExecutionMode]] = None,
                       max_concurrent: Optional[int] = None) -> bool:
        """
        Start the automatic scheduler.
        
        Args:
            mode (Union[str, ExecutionMode], optional): Execution mode
            max_concurrent (int, optional): Maximum concurrent jobs
            
        Returns:
            bool: True if scheduler started successfully
        """
        if self.is_running:
            return False
        
        # Update configuration if provided
        if mode is not None:
            if isinstance(mode, str):
                try:
                    mode = ExecutionMode(mode.lower())
                except ValueError:
                    mode = ExecutionMode.SEQUENTIAL
            self.config['execution_mode'] = mode.value
        
        if max_concurrent is not None:
            self.config['max_concurrent_jobs'] = max_concurrent
        
        # Start scheduler thread
        self.stop_event.clear()
        self.scheduler_thread = threading.Thread(
            target=self._scheduler_loop,
            name="OrchestratorScheduler"
        )
        self.scheduler_thread.daemon = True
        self.scheduler_thread.start()
        
        self.is_running = True
        
        # Notify observation engine
        if self.observation_engine:
            try:
                stats = self.get_orchestrator_statistics()
                self.observation_engine.system_observer.observe_scheduler_state(stats)
            except Exception as e:
                print(f"Observation callback error (scheduler_start): {e}")
        
        return True
    
    def stop_scheduler(self) -> bool:
        """
        Stop the automatic scheduler.
        
        Returns:
            bool: True if scheduler stopped successfully
        """
        if not self.is_running:
            return False
        
        # Signal stop
        self.stop_event.set()
        
        # Wait for scheduler thread to finish
        if self.scheduler_thread and self.scheduler_thread.is_alive():
            self.scheduler_thread.join(timeout=5.0)
        
        self.is_running = False
        
        # Notify observation engine
        if self.observation_engine:
            try:
                stats = self.get_orchestrator_statistics()
                self.observation_engine.system_observer.observe_scheduler_state(stats)
            except Exception as e:
                print(f"Observation callback error (scheduler_stop): {e}")
        
        return True
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status of a specific job.
        
        Args:
            job_id (str): Job ID
            
        Returns:
            Dict[str, Any]: Job status information or None if not found
        """
        job = self.job_queue.get_job(job_id)
        if not job:
            return None
        
        # Add orchestrator-specific information
        status_info = {
            'job_id': job_id,
            'status': job['status'],
            'priority': job['priority'],
            'submission_time': job['submission_time'],
            'start_time': job['start_time'],
            'end_time': job['end_time'],
            'execution_time': job['execution_time'],
            'retry_count': job['retry_count'],
            'max_retries': job['max_retries'],
            'experiment_id': job['experiment'].get('experiment_id', 'unknown'),
            'experiment_type': job['experiment'].get('experiment_type', 'unknown')
        }
        
        # Add result information if available
        if job['result']:
            status_info['result'] = job['result']
        
        # Add error information if available
        if job['error']:
            status_info['error'] = job['error']
        
        return status_info
    
    def get_orchestrator_statistics(self) -> Dict[str, Any]:
        """
        Get comprehensive orchestrator statistics.
        
        Returns:
            Dict[str, Any]: Orchestrator statistics
        """
        with self.lock:
            stats = self.orchestrator_stats.copy()
        
        # Add component statistics
        stats['job_queue_stats'] = self.job_queue.get_queue_statistics()
        stats['execution_stats'] = self.parallel_executor.get_execution_statistics()
        stats['resource_usage'] = self.parallel_executor.get_resource_usage()
        
        # Add orchestrator-specific metrics
        stats['is_running'] = self.is_running
        stats['config'] = self.config.copy()
        
        # Calculate additional metrics
        if stats['total_submitted'] > 0:
            stats['scheduling_rate'] = stats['total_scheduled'] / stats['total_submitted']
            stats['execution_rate'] = stats['total_executed'] / stats['total_submitted']
            stats['completion_rate'] = stats['total_completed'] / stats['total_submitted']
        else:
            stats['scheduling_rate'] = 0.0
            stats['execution_rate'] = 0.0
            stats['completion_rate'] = 0.0
        
        # Calculate uptime
        start_dt = datetime.fromisoformat(stats['start_time'])
        uptime = (datetime.now() - start_dt).total_seconds()
        stats['uptime_seconds'] = uptime
        
        return stats
    
    def export_state(self, filepath: str) -> bool:
        """
        Export orchestrator state to file.
        
        Args:
            filepath (str): Path to export file
            
        Returns:
            bool: True if export successful
        """
        try:
            import json
            
            state = {
                'config': self.config,
                'orchestrator_stats': self.orchestrator_stats,
                'job_queue_stats': self.job_queue.get_queue_statistics(),
                'execution_stats': self.parallel_executor.get_execution_statistics(),
                'export_timestamp': datetime.now().isoformat()
            }
            
            with open(filepath, 'w') as f:
                json.dump(state, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error exporting state: {e}")
            return False
    
    def import_state(self, filepath: str) -> bool:
        """
        Import orchestrator state from file.
        
        Args:
            filepath (str): Path to import file
            
        Returns:
            bool: True if import successful
        """
        try:
            import json
            
            with open(filepath, 'r') as f:
                state = json.load(f)
            
            # Import statistics (config is not imported for safety)
            if 'orchestrator_stats' in state:
                with self.lock:
                    self.orchestrator_stats.update(state['orchestrator_stats'])
            
            return True
        except Exception as e:
            print(f"Error importing state: {e}")
            return False
    
    def generate_orchestration_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive orchestration report.
        
        Returns:
            Dict[str, Any]: Orchestration report
        """
        stats = self.get_orchestrator_statistics()
        
        # Generate report sections
        report = {
            'report_timestamp': datetime.now().isoformat(),
            'summary': {
                'total_experiments_submitted': stats['total_submitted'],
                'total_experiments_completed': stats['total_completed'],
                'total_experiments_failed': stats['total_failed'],
                'success_rate': stats['completion_rate'],
                'average_execution_time': stats['average_execution_time'],
                'uptime_hours': stats['uptime_seconds'] / 3600.0
            },
            'performance_metrics': {
                'scheduling_rate': stats['scheduling_rate'],
                'execution_rate': stats['execution_rate'],
                'completion_rate': stats['completion_rate'],
                'average_queue_time': stats['average_queue_time']
            },
            'resource_utilization': stats['resource_usage'],
            'queue_status': stats['job_queue_stats'],
            'execution_status': stats['execution_stats'],
            'configuration': {
                'execution_mode': self.config['execution_mode'],
                'max_concurrent_jobs': self.config['max_concurrent_jobs'],
                'priority_strategy': self.config['priority_strategy'],
                'auto_scheduling_enabled': self.config['enable_auto_scheduling']
            },
            'recommendations': self._generate_recommendations(stats)
        }
        
        return report
    
    def cancel_job(self, job_id: str) -> bool:
        """
        Cancel a job.
        
        Args:
            job_id (str): Job ID to cancel
            
        Returns:
            bool: True if cancellation successful
        """
        # Cancel in job queue
        queue_result = self.job_queue.cancel_job(job_id)
        
        # Cancel in executor if running
        executor_result = self.parallel_executor.cancel_job(job_id)
        
        # Update statistics
        if queue_result or executor_result:
            with self.lock:
                self.orchestrator_stats['total_cancelled'] += 1
        
        return queue_result or executor_result
    
    def retry_job(self, job_id: str) -> bool:
        """
        Retry a failed job.
        
        Args:
            job_id (str): Job ID to retry
            
        Returns:
            bool: True if retry successful
        """
        return self.job_queue.retry_job(job_id)
    
    def cleanup(self) -> None:
        """Clean up orchestrator resources."""
        # Stop scheduler
        self.stop_scheduler()
        
        # Cleanup components
        self.parallel_executor.cleanup()
        
        # Save queue state
        self.job_queue.save_queue()
    
    def _scheduler_loop(self) -> None:
        """Main scheduler loop."""
        while not self.stop_event.is_set():
            try:
                self._scheduler_iteration()
                
                # Update statistics
                with self.lock:
                    self.orchestrator_stats['scheduler_runs'] += 1
                    self.orchestrator_stats['last_scheduler_run'] = datetime.now().isoformat()
                
                # Notify observation engine
                if self.observation_engine:
                    try:
                        stats = self.get_orchestrator_statistics()
                        self.observation_engine.system_observer.observe_scheduler_state(stats)
                    except Exception as e:
                        print(f"Observation callback error (scheduler_iteration): {e}")
                
                # Sleep before next iteration
                self.stop_event.wait(self.config['scheduler_poll_interval'])
                
            except Exception as e:
                print(f"Scheduler loop error: {e}")
                time.sleep(1.0)  # Brief pause on error
    
    def _scheduler_iteration(self) -> None:
        """Single scheduler iteration."""
        # Get pending jobs
        pending_jobs = self.job_queue.get_pending_jobs()
        
        if not pending_jobs:
            return
        
        # Get available resources
        available_resources = self._get_available_resources()
        
        # Select jobs to run
        selected_job_ids = self.priority_scheduler.select_next_jobs(
            pending_jobs,
            available_resources,
            max_jobs=self.config['max_concurrent_jobs'],
            strategy=self.config['priority_strategy']
        )
        
        if not selected_job_ids:
            return
        
        # Update statistics
        with self.lock:
            self.orchestrator_stats['total_scheduled'] += len(selected_job_ids)
        
        # Execute selected jobs
        for job_id in selected_job_ids:
            job = self.job_queue.get_job(job_id)
            if job:
                # Update job status to running
                self.job_queue.update_job_status(job_id, JobStatus.RUNNING)
                
                # Execute job
                result = self.parallel_executor.execute_experiment(
                    job['experiment'],
                    job_id,
                    callback=self._job_callback
                )
                
                # Update job with result
                if result['status'] == 'COMPLETED':
                    self.job_queue.update_job_status(
                        job_id, JobStatus.COMPLETED, result=result
                    )
                    with self.lock:
                        self.orchestrator_stats['total_completed'] += 1
                    
                    # Notify observation engine
                    if self.observation_engine:
                        try:
                            experiment_data = job['experiment'].copy()
                            experiment_data['execution_result'] = result
                            self.observation_engine.system_observer.observe_experiment_complete(
                                experiment_data, result, result.get('evaluation_result')
                            )
                        except Exception as e:
                            print(f"Observation callback error (experiment_complete): {e}")
                else:
                    self.job_queue.update_job_status(
                        job_id, JobStatus.FAILED, error=result.get('error', 'Unknown error')
                    )
                    with self.lock:
                        self.orchestrator_stats['total_failed'] += 1
                    
                    # Notify observation engine
                    if self.observation_engine:
                        try:
                            experiment_data = job['experiment'].copy()
                            experiment_data['execution_result'] = result
                            self.observation_engine.system_observer.observe_experiment_failure(
                                experiment_data, result.get('error', 'Unknown error')
                            )
                        except Exception as e:
                            print(f"Observation callback error (experiment_failed): {e}")
                
                # Update execution statistics
                with self.lock:
                    self.orchestrator_stats['total_executed'] += 1
                    execution_time = result.get('execution_time', 0.0)
                    if execution_time > 0:
                        # Update average execution time
                        total_executed = self.orchestrator_stats['total_executed']
                        current_avg = self.orchestrator_stats['average_execution_time']
                        new_avg = ((current_avg * (total_executed - 1)) + execution_time) / total_executed
                        self.orchestrator_stats['average_execution_time'] = new_avg
    
    def _get_available_resources(self) -> Dict[str, float]:
        """Get available resources for job execution."""
        resource_usage = self.parallel_executor.get_resource_usage()
        
        return {
            'time_estimate': self.config['max_memory_mb'] - resource_usage['memory_usage'],
            'memory_estimate': self.config['max_memory_mb'] - resource_usage['memory_usage']
        }
    
    def _job_callback(self, job_id: str, status: str, data: Dict[str, Any]) -> None:
        """Callback for job status updates."""
        # This can be extended to provide real-time updates
        pass
    
    def _generate_recommendations(self, stats: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on statistics."""
        recommendations = []
        
        # Check success rate
        if stats['completion_rate'] < 0.8:
            recommendations.append("Consider reviewing experiment code quality - success rate is below 80%")
        
        # Check execution time
        if stats['average_execution_time'] > 60:
            recommendations.append("Average execution time is high - consider optimizing experiments or increasing timeout")
        
        # Check resource usage
        resource_usage = stats['resource_usage']
        if resource_usage['cpu_usage'] > 80:
            recommendations.append("High CPU usage detected - consider reducing concurrent jobs")
        
        if resource_usage['memory_usage'] > 80:
            recommendations.append("High memory usage detected - consider reducing memory limits or concurrent jobs")
        
        # Check queue size
        queue_stats = stats['job_queue_stats']
        if queue_stats['total_jobs'] > 100:
            recommendations.append("Large queue size detected - consider increasing execution capacity")
        
        return recommendations
