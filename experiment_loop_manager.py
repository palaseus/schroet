#!/usr/bin/env python3
"""
Experiment Loop Manager - Master Controller for Meta Automation AI System

This module provides the master controller that integrates all 5 layers of the
Meta Automation AI system into a self-contained, evolving experiment ecosystem.

Key Features:
- Autonomous experiment execution with full Layer 1-5 integration
- Hybrid operation modes (continuous, time-bounded, iteration-limited)
- Adaptive feedback with intelligent parameter adjustment
- Dynamic batch sizing based on system load
- Convergence detection and intelligent stopping criteria
- State persistence and recovery
- Real-time monitoring and comprehensive reporting
- Graceful shutdown with signal handling

Usage:
    from experiment_loop_manager import ExperimentLoopManager
    
    config = {
        "loop_mode": {"continuous": True, "max_iterations": 100},
        "feedback_strategy": {"mode": "hybrid", "initial_delay_experiments": 50},
        # ... other configuration options
    }
    
    loop_manager = ExperimentLoopManager(config)
    loop_manager.start_loop()
"""

import os
import sys
import time
import json
import signal
import threading
import tempfile
import random
from typing import Dict, Any, List, Optional, Tuple, Union
from datetime import datetime, timedelta
from collections import deque
import psutil

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import all layers
from core.engine import CoreEngine
from experiment_generator.generator import ExperimentGenerator
from evaluation.evaluation_engine import EvaluationEngine
from scheduler.orchestrator_engine import OrchestratorEngine
from observation.observation_engine import ObservationEngine


class ExperimentLoopManager:
    """
    Master controller for the Meta Automation AI system.
    
    This class orchestrates all 5 layers to create a self-contained,
    evolving experiment ecosystem with adaptive feedback and intelligent
    resource management.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Experiment Loop Manager.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = self._validate_and_set_defaults(config or {})
        self._stop_flag = threading.Event()
        self._state_lock = threading.Lock()
        
        # Initialize statistics tracking
        self._stats = {
            'start_time': None,
            'total_experiments': 0,
            'successful_experiments': 0,
            'failed_experiments': 0,
            'current_batch_size': self.config['batch_size']['initial'],
            'feedback_mode': 'passive',
            'last_success_rate': 0.0,
            'convergence_window': deque(maxlen=self.config['stopping_criteria']['convergence_window']),
            'best_experiments': [],
            'generation_ratios': {
                'random': self.config['generation_strategy']['random_ratio'],
                'mutation': self.config['generation_strategy']['mutation_ratio']
            }
        }
        
        # Initialize all layers
        self._initialize_layers()
        
        # Set up signal handlers for graceful shutdown
        self._setup_signal_handlers()
        
        # Try to load previous state
        if self.config['persistence']['enable_state_save']:
            self._load_state()
        
        print("✓ Experiment Loop Manager initialized")
        print(f"  Configuration: {self._get_config_summary()}")
    
    def _validate_and_set_defaults(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate configuration and set defaults for missing values.
        
        Args:
            config (Dict[str, Any]): User-provided configuration
            
        Returns:
            Dict[str, Any]: Validated configuration with defaults
        """
        default_config = {
            "loop_mode": {
                "continuous": True,
                "max_iterations": None,
                "max_runtime_minutes": None
            },
            "feedback_strategy": {
                "mode": "hybrid",
                "initial_delay_experiments": 50,
                "enable_active_after_delay": True
            },
            "generation_strategy": {
                "mode": "hybrid",
                "random_ratio": 0.7,
                "mutation_ratio": 0.3,
                "adjust_ratio_dynamically": True
            },
            "stopping_criteria": {
                "enable_convergence": True,
                "convergence_epsilon": 0.01,
                "convergence_window": 20,
                "enable_resource_limits": True,
                "max_cpu_percent": 90,
                "max_memory_percent": 85
            },
            "batch_size": {
                "mode": "dynamic",
                "initial": 3,
                "min": 1,
                "max": 15,
                "adjust_threshold_cpu": 70,
                "adjust_threshold_time": 5.0
            },
            "experiment_config": {
                "experiment_types": ["neural_network", "optimization"],
                "constraints": {"iterations": 10, "population_size": 20}
            },
            "persistence": {
                "enable_state_save": True,
                "save_interval_experiments": 10,
                "state_file": "loop_state.json"
            },
            "reporting": {
                "enable_periodic_reports": True,
                "report_interval_experiments": 25,
                "export_metrics": True,
                "metrics_export_path": "metrics_export/"
            },
            "layer_configs": {
                "core_engine": {
                    "log_file": "logs/loop_core.log",
                    "enable_console_logging": False
                },
                "experiment_generator": {
                    "templates_dir": "experiment_generator/templates",
                    "enable_mutation": True,
                    "mutation_rate": 0.3
                },
                "evaluation_engine": {
                    "enable_novelty_tracking": True,
                    "novelty_threshold": 0.7,
                    "fitness_function": "balanced"
                },
                "orchestrator_engine": {
                    "execution_mode": "threaded",
                    "max_concurrent_jobs": 3,
                    "priority_strategy": "fifo",
                    "scheduler_poll_interval": 0.1
                },
                "observation_engine": {
                    "enable_real_time": True,
                    "enable_periodic": True,
                    "enable_resource_monitoring": True,
                    "enable_experiment_tracking": True,
                    "enable_scheduler_monitoring": True,
                    "periodic_interval": 1.0,
                    "resource_monitoring_interval": 0.5,
                    "max_queue_size": 1000,
                    "error_handling": "log",
                    "feedback_mode": "passive"
                }
            }
        }
        
        # Merge user config with defaults
        merged_config = self._deep_merge(default_config, config)
        
        # Validate critical configuration values
        self._validate_config(merged_config)
        
        return merged_config
    
    def _deep_merge(self, default: Dict[str, Any], user: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge user configuration with defaults."""
        result = default.copy()
        
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def _validate_config(self, config: Dict[str, Any]) -> None:
        """Validate configuration parameters."""
        # Validate loop mode
        loop_mode = config['loop_mode']
        if not isinstance(loop_mode['continuous'], bool):
            raise ValueError("loop_mode.continuous must be a boolean")
        
        if loop_mode['max_iterations'] is not None and loop_mode['max_iterations'] <= 0:
            raise ValueError("max_iterations must be positive or None")
        
        if loop_mode['max_runtime_minutes'] is not None and loop_mode['max_runtime_minutes'] <= 0:
            raise ValueError("max_runtime_minutes must be positive or None")
        
        # Validate generation strategy
        gen_strategy = config['generation_strategy']
        if gen_strategy['random_ratio'] + gen_strategy['mutation_ratio'] != 1.0:
            raise ValueError("random_ratio + mutation_ratio must equal 1.0")
        
        # Validate batch size
        batch_size = config['batch_size']
        if batch_size['min'] > batch_size['max']:
            raise ValueError("batch_size.min cannot be greater than batch_size.max")
        
        if batch_size['initial'] < batch_size['min'] or batch_size['initial'] > batch_size['max']:
            raise ValueError("batch_size.initial must be between min and max")
        
        # Validate stopping criteria
        stopping = config['stopping_criteria']
        if stopping['convergence_epsilon'] <= 0:
            raise ValueError("convergence_epsilon must be positive")
        
        if stopping['convergence_window'] <= 0:
            raise ValueError("convergence_window must be positive")
    
    def _initialize_layers(self) -> None:
        """Initialize all 5 layers of the system."""
        print("Initializing system layers...")
        
        # Create temporary database for observation
        self._temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self._temp_db.close()
        
        try:
            # Layer 1: Core Engine
            self.core_engine = CoreEngine(self.config['layer_configs']['core_engine'])
            print("  ✓ Layer 1: Core Engine initialized")
            
            # Layer 2: Experiment Generator
            self.experiment_generator = ExperimentGenerator(
                self.core_engine,
                config=self.config['layer_configs']['experiment_generator']
            )
            print("  ✓ Layer 2: Experiment Generator initialized")
            
            # Layer 3: Evaluation Engine
            self.evaluation_engine = EvaluationEngine(
                self.config['layer_configs']['evaluation_engine']
            )
            print("  ✓ Layer 3: Evaluation Engine initialized")
            
            # Layer 5: Observation Engine
            obs_config = self.config['layer_configs']['observation_engine'].copy()
            obs_config['database_path'] = self._temp_db.name
            
            # Set feedback mode based on strategy
            if self.config['feedback_strategy']['mode'] == 'hybrid':
                obs_config['feedback_mode'] = 'passive'  # Will be activated later
            else:
                obs_config['feedback_mode'] = self.config['feedback_strategy']['mode']
            
            self.observation_engine = ObservationEngine(obs_config)
            self.observation_engine.start_observation()
            print("  ✓ Layer 5: Observation Engine initialized")
            
            # Layer 4: Orchestrator Engine (with observation integration)
            self.orchestrator_engine = OrchestratorEngine(
                self.core_engine,
                self.evaluation_engine,
                config=self.config['layer_configs']['orchestrator_engine'],
                observation_engine=self.observation_engine
            )
            print("  ✓ Layer 4: Orchestrator Engine initialized")
            
            print("✓ All layers initialized successfully")
            
        except Exception as e:
            print(f"✗ Failed to initialize layers: {e}")
            raise
    
    def _setup_signal_handlers(self) -> None:
        """Set up signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            print(f"\nReceived signal {signum}, initiating graceful shutdown...")
            self.stop_loop()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def _get_config_summary(self) -> str:
        """Get a summary of the current configuration."""
        loop_mode = self.config['loop_mode']
        if loop_mode['continuous']:
            mode_str = "Continuous"
        else:
            mode_str = f"Limited ({loop_mode['max_iterations']} iterations)"
        
        return f"{mode_str}, Batch: {self.config['batch_size']['initial']}, Feedback: {self.config['feedback_strategy']['mode']}"
    
    def start_loop(self) -> None:
        """
        Begin autonomous experiment execution.
        
        This method runs the main experiment loop until stopping criteria are met.
        """
        print("\n" + "="*60)
        print(" STARTING AUTONOMOUS EXPERIMENT LOOP")
        print("="*60)
        
        self._stats['start_time'] = time.time()
        self._stop_flag.clear()
        
        try:
            # Create metrics export directory if needed
            if self.config['reporting']['export_metrics']:
                os.makedirs(self.config['reporting']['metrics_export_path'], exist_ok=True)
            
            # Main experiment loop
            while not self._stop_flag.is_set():
                # Check stopping criteria
                should_stop, reason = self._check_stopping_criteria()
                if should_stop:
                    print(f"\nStopping criteria met: {reason}")
                    break
                
                # Execute batch of experiments
                self._batch_experiment_cycle()
                
                # Update statistics
                self._update_statistics()
                
                # Check for state save
                if self.config['persistence']['enable_state_save']:
                    if self._stats['total_experiments'] % self.config['persistence']['save_interval_experiments'] == 0:
                        self._save_state()
                
                # Check for periodic reporting
                if self.config['reporting']['enable_periodic_reports']:
                    if self._stats['total_experiments'] % self.config['reporting']['report_interval_experiments'] == 0:
                        self._generate_periodic_report()
                
                # Small delay to prevent overwhelming the system
                time.sleep(0.1)
            
        except KeyboardInterrupt:
            print("\nReceived keyboard interrupt, stopping...")
        except Exception as e:
            print(f"\nUnexpected error in main loop: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self._cleanup()
    
    def stop_loop(self) -> None:
        """Graceful shutdown with cleanup."""
        print("\nInitiating graceful shutdown...")
        self._stop_flag.set()
    
    def _single_experiment_cycle(self) -> Dict[str, Any]:
        """
        Execute one experiment with full Layer 1-5 pipeline.
        
        Returns:
            Dict[str, Any]: Experiment result with metadata
        """
        experiment_result = {
            'experiment_id': None,
            'generation_method': None,
            'status': 'UNKNOWN',
            'execution_time': 0.0,
            'fitness_score': None,
            'novelty_score': None,
            'error': None,
            'timestamp': time.time()
        }
        
        try:
            # Step 1: Generate experiment (Layer 2)
            experiment = self._generate_experiment()
            experiment_result['experiment_id'] = experiment['experiment_id']
            experiment_result['generation_method'] = experiment.get('generation_method', 'random')
            
            # Step 2: Submit to orchestrator (Layer 4)
            job_id = self.orchestrator_engine.submit_experiment(experiment)
            
            # Step 3: Wait for completion with timeout
            start_time = time.time()
            timeout = 30  # 30 second timeout per experiment
            
            # Start scheduler if not already running
            if not self.orchestrator_engine.is_running:
                self.orchestrator_engine.start_scheduler()
            
            # Wait for job completion
            while time.time() - start_time < timeout:
                job_status = self.orchestrator_engine.get_job_status(job_id)
                
                if job_status['status'] in ['COMPLETED', 'FAILED', 'CANCELLED']:
                    break
                
                time.sleep(0.1)
            
            execution_time = time.time() - start_time
            experiment_result['execution_time'] = execution_time
            
            # Step 4: Retrieve evaluation results (Layer 3)
            if job_status['status'] == 'COMPLETED':
                experiment_result['status'] = 'COMPLETED'
                
                # Get evaluation results from orchestrator
                result_data = job_status.get('result', {})
                evaluation_result = result_data.get('evaluation_result')
                
                if evaluation_result:
                    experiment_result['fitness_score'] = evaluation_result.get('fitness_score', 0.0)
                    experiment_result['novelty_score'] = evaluation_result.get('novelty_score', 0.0)
                
                # Update statistics
                with self._state_lock:
                    self._stats['successful_experiments'] += 1
                    
                    # Track best experiments
                    if experiment_result['fitness_score'] and experiment_result['fitness_score'] > 0.5:
                        self._stats['best_experiments'].append({
                            'experiment_id': experiment_result['experiment_id'],
                            'fitness_score': experiment_result['fitness_score'],
                            'novelty_score': experiment_result['novelty_score'],
                            'generation_method': experiment_result['generation_method'],
                            'timestamp': experiment_result['timestamp']
                        })
                        
                        # Keep only top 10 best experiments
                        self._stats['best_experiments'].sort(
                            key=lambda x: x['fitness_score'], reverse=True
                        )
                        self._stats['best_experiments'] = self._stats['best_experiments'][:10]
            
            else:
                experiment_result['status'] = 'FAILED'
                experiment_result['error'] = job_status.get('error', 'Unknown error')
                
                with self._state_lock:
                    self._stats['failed_experiments'] += 1
            
            # Step 5: Record in observation system (Layer 5)
            # This is handled automatically by the orchestrator's observation callbacks
            
            # Step 6: Update convergence window
            with self._state_lock:
                self._stats['total_experiments'] += 1
                
                # Calculate current success rate
                if self._stats['total_experiments'] > 0:
                    success_rate = self._stats['successful_experiments'] / self._stats['total_experiments']
                    self._stats['last_success_rate'] = success_rate
                    self._stats['convergence_window'].append(success_rate)
            
            return experiment_result
            
        except Exception as e:
            experiment_result['status'] = 'ERROR'
            experiment_result['error'] = str(e)
            
            with self._state_lock:
                self._stats['failed_experiments'] += 1
                self._stats['total_experiments'] += 1
            
            print(f"Error in single experiment cycle: {e}")
            return experiment_result
    
    def _generate_experiment(self) -> Dict[str, Any]:
        """
        Generate experiment using hybrid strategy.
        
        Returns:
            Dict[str, Any]: Generated experiment with metadata
        """
        with self._state_lock:
            # Determine generation method based on current ratios
            random_ratio = self._stats['generation_ratios']['random']
            mutation_ratio = self._stats['generation_ratios']['mutation']
            
            # Adjust ratios dynamically if enabled
            if self.config['generation_strategy']['adjust_ratio_dynamically']:
                random_ratio, mutation_ratio = self._adjust_generation_ratios()
            
            # Choose generation method
            if random.random() < random_ratio:
                generation_method = 'random'
            else:
                generation_method = 'mutation'
        
        # Generate experiment based on method
        if generation_method == 'random':
            experiment = self._generate_random_experiment()
        else:
            experiment = self._generate_mutation_experiment()
        
        # Add generation metadata
        experiment['generation_method'] = generation_method
        experiment['generation_timestamp'] = time.time()
        
        return experiment
    
    def _generate_random_experiment(self) -> Dict[str, Any]:
        """Generate a random experiment."""
        experiment_types = self.config['experiment_config']['experiment_types']
        constraints = self.config['experiment_config']['constraints']
        
        # Choose random experiment type
        experiment_type = random.choice(experiment_types)
        
        # Generate experiment
        experiment = self.experiment_generator.generate_experiment(
            experiment_type=experiment_type,
            constraints=constraints
        )
        
        return experiment
    
    def _generate_mutation_experiment(self) -> Dict[str, Any]:
        """Generate experiment by mutating a successful parent."""
        with self._state_lock:
            best_experiments = self._stats['best_experiments']
        
        if not best_experiments:
            # No successful experiments to mutate, fall back to random
            return self._generate_random_experiment()
        
        # Select parent experiment (prefer higher fitness)
        parent = random.choice(best_experiments[:5])  # Top 5 experiments
        
        # Get original experiment data (this would need to be stored)
        # For now, generate a new experiment and mark it as mutation
        experiment = self._generate_random_experiment()
        experiment['parent_experiment_id'] = parent['experiment_id']
        experiment['parent_fitness'] = parent['fitness_score']
        
        return experiment
    
    def _adjust_generation_ratios(self) -> Tuple[float, float]:
        """
        Dynamically adjust random/mutation ratios based on success rate.
        
        Returns:
            Tuple[float, float]: (random_ratio, mutation_ratio)
        """
        current_success_rate = self._stats['last_success_rate']
        
        # If success rate is high, increase mutation ratio (exploit)
        # If success rate is low, increase random ratio (explore)
        base_random = self.config['generation_strategy']['random_ratio']
        base_mutation = self.config['generation_strategy']['mutation_ratio']
        
        # Adjust based on success rate (0.0 to 1.0)
        # High success rate -> more mutation (exploit)
        # Low success rate -> more random (explore)
        adjustment_factor = (current_success_rate - 0.5) * 0.2  # ±10% adjustment
        
        new_random = max(0.1, min(0.9, base_random - adjustment_factor))
        new_mutation = 1.0 - new_random
        
        return new_random, new_mutation
    
    def _batch_experiment_cycle(self) -> None:
        """
        Execute batch of experiments with dynamic sizing.
        """
        # Determine current batch size
        current_batch_size = self._adjust_batch_size()
        
        print(f"Executing batch of {current_batch_size} experiments...")
        
        # Generate batch of experiments
        experiments = []
        for i in range(current_batch_size):
            experiment = self._generate_experiment()
            experiments.append(experiment)
        
        # Submit all experiments to orchestrator
        job_ids = []
        for experiment in experiments:
            job_id = self.orchestrator_engine.submit_experiment(experiment)
            job_ids.append(job_id)
        
        # Start scheduler if not already running
        if not self.orchestrator_engine.is_running:
            self.orchestrator_engine.start_scheduler()
        
        # Monitor execution progress
        completed_jobs = set()
        batch_start_time = time.time()
        timeout = 60  # 60 second timeout for entire batch
        
        while len(completed_jobs) < len(job_ids) and time.time() - batch_start_time < timeout:
            for job_id in job_ids:
                if job_id in completed_jobs:
                    continue
                
                job_status = self.orchestrator_engine.get_job_status(job_id)
                
                if job_status['status'] in ['COMPLETED', 'FAILED', 'CANCELLED']:
                    completed_jobs.add(job_id)
                    
                    # Process completed job
                    self._process_completed_job(job_id, job_status)
            
            time.sleep(0.1)
        
        # Handle any remaining incomplete jobs
        for job_id in job_ids:
            if job_id not in completed_jobs:
                print(f"Warning: Job {job_id} did not complete within timeout")
                # Cancel the job
                try:
                    self.orchestrator_engine.cancel_job(job_id)
                except:
                    pass
        
        batch_time = time.time() - batch_start_time
        print(f"Batch completed in {batch_time:.2f}s ({len(completed_jobs)}/{len(job_ids)} jobs)")
    
    def _process_completed_job(self, job_id: str, job_status: Dict[str, Any]) -> None:
        """Process a completed job and update statistics."""
        try:
            if job_status['status'] == 'COMPLETED':
                # Get evaluation results
                result_data = job_status.get('result', {})
                evaluation_result = result_data.get('evaluation_result')
                
                fitness_score = 0.0
                novelty_score = 0.0
                
                if evaluation_result:
                    fitness_score = evaluation_result.get('fitness_score', 0.0)
                    novelty_score = evaluation_result.get('novelty_score', 0.0)
                
                # Update statistics
                with self._state_lock:
                    self._stats['successful_experiments'] += 1
                    
                    # Track best experiments
                    if fitness_score > 0.5:
                        self._stats['best_experiments'].append({
                            'experiment_id': job_id,
                            'fitness_score': fitness_score,
                            'novelty_score': novelty_score,
                            'generation_method': 'batch',
                            'timestamp': time.time()
                        })
                        
                        # Keep only top 10 best experiments
                        self._stats['best_experiments'].sort(
                            key=lambda x: x['fitness_score'], reverse=True
                        )
                        self._stats['best_experiments'] = self._stats['best_experiments'][:10]
            
            else:
                with self._state_lock:
                    self._stats['failed_experiments'] += 1
            
            # Update total count and success rate
            with self._state_lock:
                self._stats['total_experiments'] += 1
                
                if self._stats['total_experiments'] > 0:
                    success_rate = self._stats['successful_experiments'] / self._stats['total_experiments']
                    self._stats['last_success_rate'] = success_rate
                    self._stats['convergence_window'].append(success_rate)
        
        except Exception as e:
            print(f"Error processing completed job {job_id}: {e}")
    
    def _adjust_batch_size(self) -> int:
        """
        Dynamically adjust batch size based on system load and performance.
        
        Returns:
            int: Adjusted batch size
        """
        with self._state_lock:
            current_batch_size = self._stats['current_batch_size']
        
        # Get system resource usage
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory_percent = psutil.virtual_memory().percent
        
        # Get average experiment execution time from recent experiments
        avg_execution_time = self._get_average_execution_time()
        
        # Determine if we should increase or decrease batch size
        should_increase = (
            cpu_percent < self.config['batch_size']['adjust_threshold_cpu'] and
            memory_percent < 70 and
            avg_execution_time < self.config['batch_size']['adjust_threshold_time']
        )
        
        should_decrease = (
            cpu_percent > 80 or
            memory_percent > 85 or
            avg_execution_time > self.config['batch_size']['adjust_threshold_time'] * 2
        )
        
        # Adjust batch size
        if should_increase and current_batch_size < self.config['batch_size']['max']:
            new_batch_size = min(
                self.config['batch_size']['max'],
                current_batch_size + 1
            )
        elif should_decrease and current_batch_size > self.config['batch_size']['min']:
            new_batch_size = max(
                self.config['batch_size']['min'],
                current_batch_size - 1
            )
        else:
            new_batch_size = current_batch_size
        
        # Update statistics
        with self._state_lock:
            self._stats['current_batch_size'] = new_batch_size
        
        if new_batch_size != current_batch_size:
            print(f"Batch size adjusted: {current_batch_size} -> {new_batch_size} "
                  f"(CPU: {cpu_percent:.1f}%, Memory: {memory_percent:.1f}%, "
                  f"Avg Time: {avg_execution_time:.2f}s)")
        
        return new_batch_size
    
    def _get_average_execution_time(self) -> float:
        """Get average execution time of recent experiments."""
        # This is a simplified implementation
        # In a real system, you'd track execution times more precisely
        return 2.0  # Default 2 seconds
    
    def _check_stopping_criteria(self) -> Tuple[bool, str]:
        """
        Evaluate all stopping conditions.
        
        Returns:
            Tuple[bool, str]: (should_stop, reason)
        """
        # Check iteration limit
        if not self.config['loop_mode']['continuous']:
            max_iterations = self.config['loop_mode']['max_iterations']
            if max_iterations and self._stats['total_experiments'] >= max_iterations:
                return True, f"Reached maximum iterations ({max_iterations})"
        
        # Check time limit
        if not self.config['loop_mode']['continuous']:
            max_runtime_minutes = self.config['loop_mode']['max_runtime_minutes']
            if max_runtime_minutes and self._stats['start_time']:
                elapsed_minutes = (time.time() - self._stats['start_time']) / 60
                if elapsed_minutes >= max_runtime_minutes:
                    return True, f"Reached maximum runtime ({max_runtime_minutes} minutes)"
        
        # Check convergence
        if self.config['stopping_criteria']['enable_convergence']:
            if self._check_convergence():
                return True, "Convergence detected"
        
        # Check resource limits
        if self.config['stopping_criteria']['enable_resource_limits']:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory_percent = psutil.virtual_memory().percent
            
            max_cpu = self.config['stopping_criteria']['max_cpu_percent']
            max_memory = self.config['stopping_criteria']['max_memory_percent']
            
            if cpu_percent > max_cpu:
                return True, f"CPU usage too high ({cpu_percent:.1f}% > {max_cpu}%)"
            
            if memory_percent > max_memory:
                return True, f"Memory usage too high ({memory_percent:.1f}% > {max_memory}%)"
        
        # Check manual stop flag
        if self._stop_flag.is_set():
            return True, "Manual stop requested"
        
        return False, "Continue running"
    
    def _check_convergence(self) -> bool:
        """
        Check if the system has converged based on success rate stability.
        
        Returns:
            bool: True if convergence detected
        """
        convergence_window = self.config['stopping_criteria']['convergence_window']
        epsilon = self.config['stopping_criteria']['convergence_epsilon']
        
        with self._state_lock:
            window_data = list(self._stats['convergence_window'])
        
        # Need minimum data points for convergence check
        if len(window_data) < convergence_window:
            return False
        
        # Calculate moving average and variance
        recent_window = window_data[-convergence_window:]
        avg_success_rate = sum(recent_window) / len(recent_window)
        
        # Calculate variance
        variance = sum((x - avg_success_rate) ** 2 for x in recent_window) / len(recent_window)
        std_dev = variance ** 0.5
        
        # Check if success rate is stable (low variance)
        if std_dev < epsilon:
            print(f"Convergence detected: success rate = {avg_success_rate:.3f} ± {std_dev:.3f}")
            return True
        
        return False
    
    def _update_statistics(self) -> None:
        """Update internal statistics."""
        try:
            # Update generation ratios dynamically
            if self.config['generation_strategy']['adjust_ratio_dynamically']:
                with self._state_lock:
                    random_ratio, mutation_ratio = self._adjust_generation_ratios()
                    self._stats['generation_ratios']['random'] = random_ratio
                    self._stats['generation_ratios']['mutation'] = mutation_ratio
            
            # Apply adaptive feedback
            self._apply_adaptive_feedback()
            
            # Update uptime
            if self._stats['start_time']:
                self._stats['uptime_seconds'] = time.time() - self._stats['start_time']
        
        except Exception as e:
            print(f"Error updating statistics: {e}")
    
    def _save_state(self) -> None:
        """Save current loop state to file."""
        try:
            if not self.config['persistence']['enable_state_save']:
                return
            
            state_file = self.config['persistence']['state_file']
            
            # Prepare state data
            state_data = {
                'timestamp': time.time(),
                'stats': self._stats.copy(),
                'config': self.config,
                'version': '1.0'
            }
            
            # Convert deque to list for JSON serialization
            state_data['stats']['convergence_window'] = list(self._stats['convergence_window'])
            
            # Save to file
            with open(state_file, 'w') as f:
                json.dump(state_data, f, indent=2)
            
            print(f"State saved to {state_file}")
        
        except Exception as e:
            print(f"Error saving state: {e}")
    
    def _load_state(self) -> bool:
        """
        Load loop state from file.
        
        Returns:
            bool: True if state loaded successfully
        """
        try:
            state_file = self.config['persistence']['state_file']
            
            if not os.path.exists(state_file):
                return False
            
            with open(state_file, 'r') as f:
                state_data = json.load(f)
            
            # Validate state data
            if 'stats' not in state_data or 'config' not in state_data:
                print("Invalid state file format")
                return False
            
            # Restore statistics
            self._stats.update(state_data['stats'])
            
            # Convert convergence window back to deque
            self._stats['convergence_window'] = deque(
                self._stats['convergence_window'],
                maxlen=self.config['stopping_criteria']['convergence_window']
            )
            
            print(f"State loaded from {state_file}")
            print(f"Resuming from {self._stats['total_experiments']} experiments")
            
            return True
        
        except Exception as e:
            print(f"Error loading state: {e}")
            return False
    
    def _apply_adaptive_feedback(self) -> None:
        """Apply adaptive feedback based on Layer 5 recommendations."""
        try:
            # Check if we should activate feedback
            if self._stats['feedback_mode'] == 'passive':
                delay_experiments = self.config['feedback_strategy']['initial_delay_experiments']
                
                if (self._stats['total_experiments'] >= delay_experiments and
                    self.config['feedback_strategy']['enable_active_after_delay']):
                    
                    print(f"Activating adaptive feedback after {delay_experiments} experiments")
                    self._stats['feedback_mode'] = 'active'
                    
                    # Update observation engine feedback mode
                    if hasattr(self.observation_engine, 'config'):
                        self.observation_engine.config['feedback_mode'] = 'active'
                        self.observation_engine.config['enable_active_feedback'] = True
            
            # Apply feedback if in active mode
            if self._stats['feedback_mode'] == 'active':
                recommendations = self.observation_engine.get_recommendations()
                
                if recommendations:
                    feedback_result = self.observation_engine.apply_active_feedback(recommendations)
                    
                    if feedback_result.get('success'):
                        print(f"Applied {len(recommendations)} recommendations")
                        
                        # Update generation ratios based on feedback
                        self._update_generation_ratios_from_feedback(feedback_result)
                    else:
                        print(f"Failed to apply feedback: {feedback_result.get('error', 'Unknown error')}")
        
        except Exception as e:
            print(f"Error applying adaptive feedback: {e}")
    
    def _update_generation_ratios_from_feedback(self, feedback_result: Dict[str, Any]) -> None:
        """Update generation ratios based on feedback results."""
        try:
            # Get feedback adjustments
            adjustments = feedback_result.get('adjustments', {})
            
            # Adjust mutation rate if recommended
            if 'mutation_rate' in adjustments:
                mutation_adjustment = adjustments['mutation_rate']
                
                with self._state_lock:
                    current_mutation = self._stats['generation_ratios']['mutation']
                    new_mutation = max(0.1, min(0.9, current_mutation + mutation_adjustment))
                    new_random = 1.0 - new_mutation
                    
                    self._stats['generation_ratios']['mutation'] = new_mutation
                    self._stats['generation_ratios']['random'] = new_random
                    
                    print(f"Generation ratios updated: {new_random:.3f} random, {new_mutation:.3f} mutation")
        
        except Exception as e:
            print(f"Error updating generation ratios: {e}")
    
    def _generate_periodic_report(self) -> None:
        """Generate periodic system report."""
        try:
            print("\n" + "="*50)
            print(" PERIODIC SYSTEM REPORT")
            print("="*50)
            
            # Get system metrics
            meta_metrics = self.observation_engine.get_meta_metrics()
            anomalies = self.observation_engine.get_anomalies()
            system_health = self.observation_engine.get_system_health()
            
            # Display statistics
            print(f"Experiments: {self._stats['total_experiments']} total, "
                  f"{self._stats['successful_experiments']} successful, "
                  f"{self._stats['failed_experiments']} failed")
            print(f"Success Rate: {self._stats['last_success_rate']:.2%}")
            print(f"Current Batch Size: {self._stats['current_batch_size']}")
            print(f"Feedback Mode: {self._stats['feedback_mode']}")
            
            # Display generation ratios
            ratios = self._stats['generation_ratios']
            print(f"Generation Ratios: {ratios['random']:.3f} random, {ratios['mutation']:.3f} mutation")
            
            # Display best experiments
            if self._stats['best_experiments']:
                best = self._stats['best_experiments'][0]
                print(f"Best Experiment: {best['experiment_id']} (fitness: {best['fitness_score']:.3f})")
            
            # Display system health
            print(f"System Health: {'Running' if system_health['running'] else 'Stopped'}")
            print(f"Anomalies: {anomalies['summary']['total_anomalies']} detected")
            
            # Display resource usage
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory_percent = psutil.virtual_memory().percent
            print(f"Resources: CPU {cpu_percent:.1f}%, Memory {memory_percent:.1f}%")
            
            # Export metrics if enabled
            if self.config['reporting']['export_metrics']:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                export_file = os.path.join(
                    self.config['reporting']['metrics_export_path'],
                    f"periodic_metrics_{timestamp}.json"
                )
                
                success = self.observation_engine.export_metrics(export_file)
                if success:
                    print(f"Metrics exported to: {export_file}")
            
            print("="*50)
        
        except Exception as e:
            print(f"Error generating periodic report: {e}")
    
    def _cleanup(self) -> None:
        """Clean up resources and generate final report."""
        print("\nCleaning up resources...")
        
        try:
            # Stop orchestrator
            if hasattr(self, 'orchestrator_engine'):
                self.orchestrator_engine.cleanup()
            
            # Stop observation engine
            if hasattr(self, 'observation_engine'):
                self.observation_engine.stop_observation()
            
            # Generate final report
            self._generate_final_report()
            
            # Clean up temporary database
            if hasattr(self, '_temp_db') and os.path.exists(self._temp_db.name):
                os.unlink(self._temp_db.name)
            
            print("✓ Cleanup completed")
            
        except Exception as e:
            print(f"Error during cleanup: {e}")
    
    def _generate_final_report(self) -> None:
        """Generate final comprehensive report."""
        print("\n" + "="*60)
        print(" FINAL SYSTEM REPORT")
        print("="*60)
        
        if hasattr(self, 'observation_engine'):
            try:
                # Get final metrics
                meta_metrics = self.observation_engine.get_meta_metrics()
                anomalies = self.observation_engine.get_anomalies()
                system_health = self.observation_engine.get_system_health()
                
                print(f"Total Experiments: {self._stats['total_experiments']}")
                print(f"Success Rate: {self._stats['last_success_rate']:.2%}")
                print(f"System Health: {'Running' if system_health['running'] else 'Stopped'}")
                print(f"Anomalies Detected: {anomalies['summary']['total_anomalies']}")
                
                # Export final metrics
                if self.config['reporting']['export_metrics']:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    export_file = os.path.join(
                        self.config['reporting']['metrics_export_path'],
                        f"final_metrics_{timestamp}.json"
                    )
                    
                    success = self.observation_engine.export_metrics(export_file)
                    if success:
                        print(f"Final metrics exported to: {export_file}")
                
            except Exception as e:
                print(f"Error generating final report: {e}")
        
        print("="*60)


def main():
    """Main entry point for running the experiment loop."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Meta Automation AI System Loop Manager")
    parser.add_argument("--config", help="Path to configuration JSON file")
    parser.add_argument("--iterations", type=int, help="Maximum number of iterations")
    parser.add_argument("--runtime", type=int, help="Maximum runtime in minutes")
    parser.add_argument("--batch-size", type=int, help="Initial batch size")
    
    args = parser.parse_args()
    
    # Load configuration
    config = {}
    if args.config and os.path.exists(args.config):
        with open(args.config, 'r') as f:
            config = json.load(f)
    
    # Override with command line arguments
    if args.iterations:
        config.setdefault('loop_mode', {})['max_iterations'] = args.iterations
        config.setdefault('loop_mode', {})['continuous'] = False
    
    if args.runtime:
        config.setdefault('loop_mode', {})['max_runtime_minutes'] = args.runtime
        config.setdefault('loop_mode', {})['continuous'] = False
    
    if args.batch_size:
        config.setdefault('batch_size', {})['initial'] = args.batch_size
    
    # Create and run loop manager
    loop_manager = ExperimentLoopManager(config)
    
    try:
        loop_manager.start_loop()
    except KeyboardInterrupt:
        print("\nShutdown requested by user")
    except Exception as e:
        print(f"Fatal error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
