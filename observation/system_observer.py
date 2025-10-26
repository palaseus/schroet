"""
SystemObserver Module for Layer 5 Observation & Meta-Metrics

This module provides real-time and periodic metrics collection from Layers 1-4,
including experiment lifecycle events, scheduler statistics, resource usage,
and system-wide metrics. Features callback-based integration and background
aggregation for comprehensive system monitoring.

Key Features:
- Real-time event collection via callbacks/hooks
- Periodic aggregation thread for system-wide statistics
- Integration points with Layer 4 OrchestratorEngine
- Resource usage monitoring
- Experiment lifecycle tracking
- Thread-safe operations with error handling
"""

import threading
import time
import psutil
from datetime import datetime
from typing import Any, Dict, List, Optional, Callable, Union
from queue import Queue, Empty

from .metrics_database import MetricsDatabase


class SystemObserver:
    """
    System observer for collecting metrics from Layers 1-4.
    
    Provides real-time event collection and periodic aggregation of system
    metrics, experiment data, scheduler statistics, and resource usage.
    """
    
    def __init__(self, database: MetricsDatabase, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the SystemObserver.
        
        Args:
            database (MetricsDatabase): Database instance for storing metrics
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.database = database
        self.config = config or {}
        
        # Default configuration
        self.default_config = {
            'enable_real_time': True,
            'enable_periodic': True,
            'periodic_interval': 5.0,  # seconds
            'max_queue_size': 1000,
            'enable_resource_monitoring': True,
            'enable_experiment_tracking': True,
            'enable_scheduler_monitoring': True,
            'resource_monitoring_interval': 1.0,  # seconds
            'error_handling': 'log',  # log, ignore, raise
            'enable_callbacks': True
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Thread safety and state
        self._lock = threading.RLock()
        self._running = False
        self._periodic_thread = None
        self._resource_thread = None
        
        # Event queues for real-time collection
        self._event_queue = Queue(maxsize=self.config['max_queue_size'])
        self._processing_thread = None
        
        # Callback registry
        self._callbacks = {
            'experiment_start': [],
            'experiment_complete': [],
            'experiment_failure': [],
            'scheduler_update': [],
            'resource_update': []
        }
        
        # Statistics tracking
        self._stats = {
            'events_processed': 0,
            'events_failed': 0,
            'last_update': None,
            'start_time': None
        }
    
    def start(self):
        """Start the system observer."""
        with self._lock:
            if self._running:
                return
            
            self._running = True
            self._stats['start_time'] = time.time()
            
            # Start processing thread for real-time events
            if self.config['enable_real_time']:
                self._processing_thread = threading.Thread(
                    target=self._process_events,
                    name='SystemObserver-EventProcessor',
                    daemon=True
                )
                self._processing_thread.start()
            
            # Start periodic aggregation thread
            if self.config['enable_periodic']:
                self._periodic_thread = threading.Thread(
                    target=self._periodic_aggregation,
                    name='SystemObserver-Periodic',
                    daemon=True
                )
                self._periodic_thread.start()
            
            # Start resource monitoring thread
            if self.config['enable_resource_monitoring']:
                self._resource_thread = threading.Thread(
                    target=self._resource_monitoring,
                    name='SystemObserver-Resource',
                    daemon=True
                )
                self._resource_thread.start()
    
    def stop(self):
        """Stop the system observer."""
        with self._lock:
            if not self._running:
                return
            
            self._running = False
            
            # Wait for threads to finish
            if self._processing_thread and self._processing_thread.is_alive():
                self._processing_thread.join(timeout=5.0)
            
            if self._periodic_thread and self._periodic_thread.is_alive():
                self._periodic_thread.join(timeout=5.0)
            
            if self._resource_thread and self._resource_thread.is_alive():
                self._resource_thread.join(timeout=5.0)
    
    def observe_experiment_start(self, experiment: Dict[str, Any]):
        """
        Observe experiment start event.
        
        Args:
            experiment (Dict[str, Any]): Experiment data
        """
        if not self.config['enable_experiment_tracking']:
            return
        
        try:
            timestamp = time.time()
            
            # Extract experiment data
            experiment_id = experiment.get('experiment_id', 'unknown')
            experiment_type = experiment.get('experiment_type', 'unknown')
            parameters = experiment.get('parameters', {})
            metadata = experiment.get('metadata', {})
            
            # Record experiment start
            self.database.insert_experiment(
                experiment_id=experiment_id,
                experiment_type=experiment_type,
                timestamp=timestamp,
                status='RUNNING',
                parameters=parameters,
                metadata=metadata
            )
            
            # Queue event for real-time processing
            if self.config['enable_real_time']:
                self._queue_event('experiment_start', {
                    'experiment_id': experiment_id,
                    'experiment_type': experiment_type,
                    'timestamp': timestamp,
                    'parameters': parameters,
                    'metadata': metadata
                })
            
            # Trigger callbacks
            self._trigger_callbacks('experiment_start', experiment)
            
        except Exception as e:
            self._handle_error(f"Failed to observe experiment start: {e}")
    
    def observe_experiment_complete(self, experiment: Dict[str, Any], 
                                  result: Dict[str, Any], 
                                  evaluation: Optional[Dict[str, Any]] = None):
        """
        Observe experiment completion event.
        
        Args:
            experiment (Dict[str, Any]): Experiment data
            result (Dict[str, Any]): Execution result
            evaluation (Dict[str, Any], optional): Evaluation result
        """
        if not self.config['enable_experiment_tracking']:
            return
        
        try:
            timestamp = time.time()
            
            # Extract experiment data
            experiment_id = experiment.get('experiment_id', 'unknown')
            experiment_type = experiment.get('experiment_type', 'unknown')
            
            # Extract execution metrics
            execution_time = result.get('execution_time', 0.0)
            execution_result = result.get('execution_result', {})
            
            # Extract evaluation metrics
            fitness_score = None
            novelty_score = None
            if evaluation:
                fitness_score = evaluation.get('fitness_score')
                novelty_score = evaluation.get('novelty_score')
            
            # Extract mutation information
            parent_experiment_id = experiment.get('parent_experiment_id')
            mutation_type = experiment.get('mutation_type')
            
            # Record experiment completion
            self.database.insert_experiment(
                experiment_id=experiment_id,
                experiment_type=experiment_type,
                timestamp=timestamp,
                status='COMPLETED',
                execution_time=execution_time,
                fitness_score=fitness_score,
                novelty_score=novelty_score,
                parent_experiment_id=parent_experiment_id,
                mutation_type=mutation_type,
                parameters=experiment.get('parameters', {}),
                metadata=experiment.get('metadata', {})
            )
            
            # Record mutation effectiveness if applicable
            if parent_experiment_id and mutation_type and evaluation:
                parent_fitness = experiment.get('parent_fitness')
                parent_novelty = experiment.get('parent_novelty')
                success = fitness_score is not None and fitness_score > 0
                
                self.database.insert_mutation_effectiveness(
                    timestamp=timestamp,
                    parent_experiment_id=parent_experiment_id,
                    child_experiment_id=experiment_id,
                    mutation_type=mutation_type,
                    parent_fitness=parent_fitness,
                    child_fitness=fitness_score,
                    parent_novelty=parent_novelty,
                    child_novelty=novelty_score,
                    success=success
                )
            
            # Queue event for real-time processing
            if self.config['enable_real_time']:
                self._queue_event('experiment_complete', {
                    'experiment_id': experiment_id,
                    'experiment_type': experiment_type,
                    'timestamp': timestamp,
                    'execution_time': execution_time,
                    'fitness_score': fitness_score,
                    'novelty_score': novelty_score,
                    'success': True
                })
            
            # Trigger callbacks
            self._trigger_callbacks('experiment_complete', {
                'experiment': experiment,
                'result': result,
                'evaluation': evaluation
            })
            
        except Exception as e:
            self._handle_error(f"Failed to observe experiment completion: {e}")
    
    def observe_experiment_failure(self, experiment: Dict[str, Any], error: str):
        """
        Observe experiment failure event.
        
        Args:
            experiment (Dict[str, Any]): Experiment data
            error (str): Error message
        """
        if not self.config['enable_experiment_tracking']:
            return
        
        try:
            timestamp = time.time()
            
            # Extract experiment data
            experiment_id = experiment.get('experiment_id', 'unknown')
            experiment_type = experiment.get('experiment_type', 'unknown')
            
            # Record experiment failure
            self.database.insert_experiment(
                experiment_id=experiment_id,
                experiment_type=experiment_type,
                timestamp=timestamp,
                status='FAILED',
                parameters=experiment.get('parameters', {}),
                metadata={
                    **experiment.get('metadata', {}),
                    'error': error
                }
            )
            
            # Queue event for real-time processing
            if self.config['enable_real_time']:
                self._queue_event('experiment_failure', {
                    'experiment_id': experiment_id,
                    'experiment_type': experiment_type,
                    'timestamp': timestamp,
                    'error': error,
                    'success': False
                })
            
            # Trigger callbacks
            self._trigger_callbacks('experiment_failure', {
                'experiment': experiment,
                'error': error
            })
            
        except Exception as e:
            self._handle_error(f"Failed to observe experiment failure: {e}")
    
    def observe_scheduler_state(self, orchestrator_stats: Dict[str, Any]):
        """
        Observe scheduler state update.
        
        Args:
            orchestrator_stats (Dict[str, Any]): Orchestrator statistics
        """
        if not self.config['enable_scheduler_monitoring']:
            return
        
        try:
            timestamp = time.time()
            
            # Extract scheduler metrics
            job_queue_stats = orchestrator_stats.get('job_queue_stats', {})
            status_counts = job_queue_stats.get('status_counts', {})
            execution_stats = orchestrator_stats.get('execution_stats', {})
            
            # Record scheduler statistics
            self.database.insert_scheduler_stats(
                timestamp=timestamp,
                pending_jobs=status_counts.get('pending', 0),
                running_jobs=status_counts.get('running', 0),
                completed_jobs=status_counts.get('completed', 0),
                failed_jobs=status_counts.get('failed', 0),
                cancelled_jobs=status_counts.get('cancelled', 0),
                avg_execution_time=execution_stats.get('average_execution_time'),
                avg_queue_time=job_queue_stats.get('average_execution_time'),
                scheduler_runs=orchestrator_stats.get('scheduler_runs'),
                execution_mode=orchestrator_stats.get('config', {}).get('execution_mode'),
                priority_strategy=orchestrator_stats.get('config', {}).get('priority_strategy'),
                context=orchestrator_stats
            )
            
            # Queue event for real-time processing
            if self.config['enable_real_time']:
                self._queue_event('scheduler_update', {
                    'timestamp': timestamp,
                    'pending_jobs': status_counts.get('pending', 0),
                    'running_jobs': status_counts.get('running', 0),
                    'completed_jobs': status_counts.get('completed', 0),
                    'failed_jobs': status_counts.get('failed', 0),
                    'scheduler_runs': orchestrator_stats.get('scheduler_runs', 0)
                })
            
            # Trigger callbacks
            self._trigger_callbacks('scheduler_update', orchestrator_stats)
            
        except Exception as e:
            self._handle_error(f"Failed to observe scheduler state: {e}")
    
    def observe_resource_usage(self, cpu_percent: float, memory_mb: float, 
                             active_jobs: int, max_memory_mb: Optional[float] = None,
                             max_cpu_percent: Optional[float] = None):
        """
        Observe resource usage update.
        
        Args:
            cpu_percent (float): CPU usage percentage
            memory_mb (float): Memory usage in MB
            active_jobs (int): Number of active jobs
            max_memory_mb (float, optional): Maximum memory limit
            max_cpu_percent (float, optional): Maximum CPU limit
        """
        if not self.config['enable_resource_monitoring']:
            return
        
        try:
            timestamp = time.time()
            
            # Record resource usage
            self.database.insert_resource_usage(
                timestamp=timestamp,
                cpu_percent=cpu_percent,
                memory_mb=memory_mb,
                active_jobs=active_jobs,
                max_memory_mb=max_memory_mb,
                max_cpu_percent=max_cpu_percent
            )
            
            # Queue event for real-time processing
            if self.config['enable_real_time']:
                self._queue_event('resource_update', {
                    'timestamp': timestamp,
                    'cpu_percent': cpu_percent,
                    'memory_mb': memory_mb,
                    'active_jobs': active_jobs
                })
            
            # Trigger callbacks
            self._trigger_callbacks('resource_update', {
                'cpu_percent': cpu_percent,
                'memory_mb': memory_mb,
                'active_jobs': active_jobs,
                'max_memory_mb': max_memory_mb,
                'max_cpu_percent': max_cpu_percent
            })
            
        except Exception as e:
            self._handle_error(f"Failed to observe resource usage: {e}")
    
    def register_callback(self, event_type: str, callback: Callable):
        """
        Register a callback for an event type.
        
        Args:
            event_type (str): Type of event (experiment_start, experiment_complete, etc.)
            callback (Callable): Callback function
        """
        with self._lock:
            if event_type in self._callbacks:
                self._callbacks[event_type].append(callback)
    
    def unregister_callback(self, event_type: str, callback: Callable):
        """
        Unregister a callback for an event type.
        
        Args:
            event_type (str): Type of event
            callback (Callable): Callback function to remove
        """
        with self._lock:
            if event_type in self._callbacks and callback in self._callbacks[event_type]:
                self._callbacks[event_type].remove(callback)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get observer statistics.
        
        Returns:
            Dict[str, Any]: Observer statistics
        """
        with self._lock:
            uptime = 0
            if self._stats['start_time']:
                uptime = time.time() - self._stats['start_time']
            
            return {
                'running': self._running,
                'events_processed': self._stats['events_processed'],
                'events_failed': self._stats['events_failed'],
                'queue_size': self._event_queue.qsize(),
                'uptime_seconds': uptime,
                'last_update': self._stats['last_update'],
                'config': self.config
            }
    
    def _queue_event(self, event_type: str, data: Dict[str, Any]):
        """Queue an event for processing."""
        try:
            event = {
                'type': event_type,
                'data': data,
                'timestamp': time.time()
            }
            self._event_queue.put_nowait(event)
        except:
            # Queue is full, skip this event
            pass
    
    def _process_events(self):
        """Process events from the queue."""
        while self._running:
            try:
                # Get event with timeout
                event = self._event_queue.get(timeout=1.0)
                
                try:
                    # Process the event
                    self._process_event(event)
                    self._stats['events_processed'] += 1
                    
                except Exception as e:
                    self._handle_error(f"Failed to process event: {e}")
                    self._stats['events_failed'] += 1
                
                finally:
                    self._event_queue.task_done()
                    
            except Empty:
                # Timeout, continue
                continue
            except Exception as e:
                self._handle_error(f"Event processing error: {e}")
    
    def _process_event(self, event: Dict[str, Any]):
        """Process a single event."""
        event_type = event['type']
        data = event['data']
        
        # Update system metrics based on event type
        if event_type == 'experiment_complete':
            self.database.insert_system_metric(
                timestamp=data['timestamp'],
                metric_name='experiment_success_rate',
                metric_value=1.0 if data['success'] else 0.0,
                metric_type='gauge',
                context={'experiment_type': data['experiment_type']}
            )
            
            if data['execution_time']:
                self.database.insert_system_metric(
                    timestamp=data['timestamp'],
                    metric_name='experiment_execution_time',
                    metric_value=data['execution_time'],
                    metric_type='gauge',
                    context={'experiment_type': data['experiment_type']}
                )
        
        elif event_type == 'experiment_failure':
            self.database.insert_system_metric(
                timestamp=data['timestamp'],
                metric_name='experiment_success_rate',
                metric_value=0.0,
                metric_type='gauge',
                context={'experiment_type': data['experiment_type']}
            )
        
        elif event_type == 'scheduler_update':
            self.database.insert_system_metric(
                timestamp=data['timestamp'],
                metric_name='scheduler_queue_size',
                metric_value=data['pending_jobs'],
                metric_type='gauge'
            )
            
            self.database.insert_system_metric(
                timestamp=data['timestamp'],
                metric_name='scheduler_throughput',
                metric_value=data['completed_jobs'],
                metric_type='counter'
            )
        
        elif event_type == 'resource_update':
            self.database.insert_system_metric(
                timestamp=data['timestamp'],
                metric_name='system_cpu_usage',
                metric_value=data['cpu_percent'],
                metric_type='gauge'
            )
            
            self.database.insert_system_metric(
                timestamp=data['timestamp'],
                metric_name='system_memory_usage',
                metric_value=data['memory_mb'],
                metric_type='gauge'
            )
    
    def _periodic_aggregation(self):
        """Periodic aggregation of system metrics."""
        while self._running:
            try:
                # Collect system-wide metrics
                self._collect_system_metrics()
                
                # Update statistics
                self._stats['last_update'] = time.time()
                
                # Sleep for interval
                time.sleep(self.config['periodic_interval'])
                
            except Exception as e:
                self._handle_error(f"Periodic aggregation error: {e}")
                # Don't sleep if we're shutting down
                if self._running:
                    time.sleep(self.config['periodic_interval'])
    
    def _resource_monitoring(self):
        """Monitor system resource usage."""
        while self._running:
            try:
                # Get system resource usage
                cpu_percent = psutil.cpu_percent(interval=0.1)
                memory = psutil.virtual_memory()
                memory_mb = memory.used / (1024 * 1024)  # Convert to MB
                
                # Record resource usage
                self.observe_resource_usage(
                    cpu_percent=cpu_percent,
                    memory_mb=memory_mb,
                    active_jobs=0  # Will be updated by scheduler
                )
                
                # Sleep for interval
                time.sleep(self.config['resource_monitoring_interval'])
                
            except Exception as e:
                self._handle_error(f"Resource monitoring error: {e}")
                time.sleep(self.config['resource_monitoring_interval'])
    
    def _collect_system_metrics(self):
        """Collect system-wide metrics."""
        try:
            timestamp = time.time()
            
            # Get database statistics
            db_stats = self.database.get_statistics()
            
            # Record database metrics
            self.database.insert_system_metric(
                timestamp=timestamp,
                metric_name='database_size_bytes',
                metric_value=db_stats.get('database_size_bytes', 0),
                metric_type='gauge'
            )
            
            # Record experiment counts
            for table in ['experiments', 'system_metrics', 'scheduler_stats', 'resource_usage', 'anomalies']:
                count_key = f'{table}_count'
                if count_key in db_stats:
                    self.database.insert_system_metric(
                        timestamp=timestamp,
                        metric_name=f'{table}_count',
                        metric_value=db_stats[count_key],
                        metric_type='gauge'
                    )
            
            # Record observer statistics
            observer_stats = self.get_statistics()
            self.database.insert_system_metric(
                timestamp=timestamp,
                metric_name='observer_events_processed',
                metric_value=observer_stats['events_processed'],
                metric_type='counter'
            )
            
            self.database.insert_system_metric(
                timestamp=timestamp,
                metric_name='observer_events_failed',
                metric_value=observer_stats['events_failed'],
                metric_type='counter'
            )
            
        except Exception as e:
            self._handle_error(f"Failed to collect system metrics: {e}")
    
    def _trigger_callbacks(self, event_type: str, data: Any):
        """Trigger callbacks for an event type."""
        if not self.config['enable_callbacks']:
            return
        
        callbacks = self._callbacks.get(event_type, [])
        for callback in callbacks:
            try:
                callback(event_type, data)
            except Exception as e:
                self._handle_error(f"Callback error for {event_type}: {e}")
    
    def _handle_error(self, message: str):
        """Handle errors based on configuration."""
        error_handling = self.config.get('error_handling', 'log')
        
        if error_handling == 'log':
            # Log error (could be enhanced with proper logging)
            print(f"SystemObserver Error: {message}")
        elif error_handling == 'raise':
            raise RuntimeError(message)
        # 'ignore' - do nothing
