"""
Integration tests for Layer 5: Observation & Meta-Metrics with Layers 1-4

This module tests the integration of Layer 5 observation capabilities
with the complete Meta Automation AI system (Layers 1-4).
"""

import unittest
import tempfile
import os
import time
import json
from unittest.mock import Mock, patch

# Import all layers
from core.engine import CoreEngine
from experiment_generator.generator import ExperimentGenerator
from evaluation.evaluation_engine import EvaluationEngine
from scheduler.orchestrator_engine import OrchestratorEngine
from observation.observation_engine import ObservationEngine


class TestLayer5Integration(unittest.TestCase):
    """Test Layer 5 integration with Layers 1-4."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        # Initialize Layer 1: Core Engine
        self.core_engine = CoreEngine({
            'log_file': 'logs/test_core.log',
            'enable_console_logging': False
        })
        
        # Initialize Layer 2: Experiment Generator
        self.experiment_generator = ExperimentGenerator(
            self.core_engine,
            config={
                'templates_dir': 'experiment_generator/templates',
                'enable_mutation': True,
                'mutation_rate': 0.3
            }
        )
        
        # Initialize Layer 3: Evaluation Engine
        self.evaluation_engine = EvaluationEngine({
            'enable_novelty_tracking': True,
            'novelty_threshold': 0.7,
            'fitness_function': 'balanced'
        })
        
        # Initialize Layer 5: Observation Engine
        self.observation_engine = ObservationEngine({
            'database_path': self.temp_db.name,
            'enable_real_time': True,
            'enable_periodic': True,
            'enable_resource_monitoring': True,
            'enable_experiment_tracking': True,
            'enable_scheduler_monitoring': True,
            'periodic_interval': 0.1,
            'resource_monitoring_interval': 0.1,
            'max_queue_size': 100,
            'error_handling': 'log',
            'feedback_mode': 'passive'
        })
        
        # Initialize Layer 4: Orchestrator Engine with observation callbacks
        self.orchestrator_engine = OrchestratorEngine(
            self.core_engine,
            self.evaluation_engine,
            config={
                'execution_mode': 'sequential',
                'max_concurrent_jobs': 1,
                'max_memory_mb': 500,
                'max_cpu_percent': 80,
                'priority_strategy': 'balanced',
                'enable_auto_scheduling': True,
                'scheduler_poll_interval': 0.1,
                'job_timeout': 30,
                'max_queue_size': 100
            },
            observation_engine=self.observation_engine
        )
        
        # Start observation engine
        self.observation_engine.start_observation()
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Stop observation engine
        self.observation_engine.stop_observation()
        
        # Cleanup orchestrator
        self.orchestrator_engine.cleanup()
        
        # Remove temporary database
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
    
    def test_full_experiment_lifecycle_observation(self):
        """Test observation of complete experiment lifecycle."""
        # Generate experiment
        experiment = self.experiment_generator.generate_experiment(
            experiment_type='neural_network',
            constraints={'iterations': 5, 'population_size': 10}
        )
        
        # Submit experiment to orchestrator
        job_id = self.orchestrator_engine.submit_experiment(experiment)
        self.assertIsNotNone(job_id)
        
        # Start scheduler
        self.orchestrator_engine.start_scheduler()
        
        # Wait for execution
        time.sleep(2.0)
        
        # Stop scheduler
        self.orchestrator_engine.stop_scheduler()
        
        # Check observation data
        experiments = self.observation_engine.database.query_experiments()
        self.assertGreater(len(experiments), 0)
        
        # Verify experiment was observed
        observed_experiment = None
        for exp in experiments:
            if exp['experiment_id'] == experiment['experiment_id']:
                observed_experiment = exp
                break
        
        self.assertIsNotNone(observed_experiment)
        self.assertEqual(observed_experiment['experiment_type'], 'neural_network')
        # Check that we have timestamp data
        self.assertIn('timestamp', observed_experiment)
        self.assertIn('status', observed_experiment)
    
    def test_scheduler_monitoring(self):
        """Test scheduler monitoring and statistics."""
        # Start scheduler
        self.orchestrator_engine.start_scheduler()
        
        # Generate and submit multiple experiments
        job_ids = []
        for i in range(3):
            experiment = self.experiment_generator.generate_experiment(
                experiment_type='neural_network',
                constraints={'iterations': 3, 'population_size': 5}
            )
            job_id = self.orchestrator_engine.submit_experiment(experiment)
            job_ids.append(job_id)
        
        # Wait for processing
        time.sleep(3.0)
        
        # Stop scheduler
        self.orchestrator_engine.stop_scheduler()
        
        # Check scheduler statistics
        scheduler_stats = self.observation_engine.database.query_time_series(
            'scheduler_stats'
        )
        self.assertGreater(len(scheduler_stats), 0)
        
        # Check system metrics
        system_metrics = self.observation_engine.database.query_time_series(
            'system_metrics'
        )
        self.assertGreater(len(system_metrics), 0)
    
    def test_resource_monitoring(self):
        """Test resource usage monitoring."""
        # Start scheduler
        self.orchestrator_engine.start_scheduler()
        
        # Generate and submit experiment
        experiment = self.experiment_generator.generate_experiment(
            experiment_type='neural_network',
            constraints={'iterations': 10, 'population_size': 20}
        )
        job_id = self.orchestrator_engine.submit_experiment(experiment)
        
        # Wait for execution
        time.sleep(2.0)
        
        # Stop scheduler
        self.orchestrator_engine.stop_scheduler()
        
        # Check resource usage data
        resource_usage = self.observation_engine.database.query_time_series(
            'resource_usage'
        )
        self.assertGreater(len(resource_usage), 0)
        
        # Verify resource metrics are recorded
        for usage in resource_usage:
            self.assertIn('cpu_percent', usage)
            self.assertIn('memory_mb', usage)
            self.assertIn('active_jobs', usage)
    
    def test_meta_metrics_generation(self):
        """Test meta-metrics generation from observed data."""
        # Generate and execute multiple experiments
        experiments = []
        for i in range(5):
            experiment = self.experiment_generator.generate_experiment(
                experiment_type='neural_network',
                constraints={'iterations': 5, 'population_size': 10}
            )
            experiments.append(experiment)
            self.orchestrator_engine.submit_experiment(experiment)
        
        # Start scheduler and wait for execution
        self.orchestrator_engine.start_scheduler()
        time.sleep(3.0)
        self.orchestrator_engine.stop_scheduler()
        
        # Generate meta-metrics
        meta_metrics = self.observation_engine.get_meta_metrics()
        
        # Verify meta-metrics structure
        self.assertIn('report_timestamp', meta_metrics)
        self.assertIn('success_rates', meta_metrics)
        self.assertIn('mutation_effectiveness', meta_metrics)
        self.assertIn('resource_efficiency', meta_metrics)
        self.assertIn('scheduler_performance', meta_metrics)
        
        # Check success rates
        success_rates = meta_metrics['success_rates']
        self.assertIn('overall_success_rate', success_rates)
        self.assertIn('rolling_success_rates', success_rates)
        self.assertIn('trend', success_rates)
    
    def test_anomaly_detection(self):
        """Test anomaly detection on system metrics."""
        # Generate normal experiments
        for i in range(3):
            experiment = self.experiment_generator.generate_experiment(
                experiment_type='neural_network',
                constraints={'iterations': 3, 'population_size': 5}
            )
            self.orchestrator_engine.submit_experiment(experiment)
        
        # Start scheduler and execute
        self.orchestrator_engine.start_scheduler()
        time.sleep(2.0)
        self.orchestrator_engine.stop_scheduler()
        
        # Check for anomalies
        anomalies = self.observation_engine.get_anomalies()
        
        # Verify anomaly detection structure
        self.assertIn('detection_timestamp', anomalies)
        self.assertIn('anomalies_detected', anomalies)
        self.assertIn('summary', anomalies)
        
        # Anomalies list should be present
        self.assertIsInstance(anomalies['anomalies_detected'], list)
    
    def test_system_health_monitoring(self):
        """Test system health monitoring."""
        # Start scheduler
        self.orchestrator_engine.start_scheduler()
        
        # Generate and execute experiments
        for i in range(2):
            experiment = self.experiment_generator.generate_experiment(
                experiment_type='neural_network',
                constraints={'iterations': 3, 'population_size': 5}
            )
            self.orchestrator_engine.submit_experiment(experiment)
        
        time.sleep(2.0)
        self.orchestrator_engine.stop_scheduler()
        
        # Get system health
        health = self.observation_engine.get_system_health()
        
        # Verify health structure
        self.assertIn('timestamp', health)
        self.assertIn('running', health)
        self.assertIn('components_status', health)
        
        # Check component health
        components_status = health['components_status']
        self.assertIn('database', components_status)
        self.assertIn('system_observer', components_status)
    
    def test_report_generation(self):
        """Test comprehensive report generation."""
        # Generate and execute experiments
        for i in range(3):
            experiment = self.experiment_generator.generate_experiment(
                experiment_type='neural_network',
                constraints={'iterations': 3, 'population_size': 5}
            )
            self.orchestrator_engine.submit_experiment(experiment)
        
        # Start scheduler and execute
        self.orchestrator_engine.start_scheduler()
        time.sleep(2.0)
        self.orchestrator_engine.stop_scheduler()
        
        # Generate comprehensive report
        report = self.observation_engine.generate_report()
        
        # Verify report structure
        self.assertIn('report_timestamp', report)
        self.assertIn('system_health', report)
        self.assertIn('meta_metrics', report)
    
    def test_metrics_export(self):
        """Test metrics export functionality."""
        # Generate and execute experiments
        for i in range(2):
            experiment = self.experiment_generator.generate_experiment(
                experiment_type='neural_network',
                constraints={'iterations': 3, 'population_size': 5}
            )
            self.orchestrator_engine.submit_experiment(experiment)
        
        # Start scheduler and execute
        self.orchestrator_engine.start_scheduler()
        time.sleep(2.0)
        self.orchestrator_engine.stop_scheduler()
        
        # Export metrics
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_file = f.name
        
        try:
            success = self.observation_engine.export_metrics(temp_file)
            self.assertTrue(success)
            
            # Verify file was created
            self.assertTrue(os.path.exists(temp_file))
            
            # Verify file content
            with open(temp_file, 'r') as f:
                file_data = json.load(f)
                self.assertIn('export_timestamp', file_data)
                self.assertIn('meta_metrics', file_data)
                self.assertIn('anomalies', file_data)
                self.assertIn('system_health', file_data)
                
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_error_handling_integration(self):
        """Test error handling in integrated system."""
        # Create experiment that will fail
        failing_experiment = {
            'experiment_id': 'failing_test',
            'experiment_type': 'test',
            'code': 'raise Exception("Test error")',
            'parameters': {}
        }
        
        # Submit failing experiment
        job_id = self.orchestrator_engine.submit_experiment(failing_experiment)
        
        # Start scheduler and execute
        self.orchestrator_engine.start_scheduler()
        time.sleep(1.0)
        self.orchestrator_engine.stop_scheduler()
        
        # Check that failure was observed
        experiments = self.observation_engine.database.query_experiments()
        failing_observed = None
        for exp in experiments:
            if exp['experiment_id'] == 'failing_test':
                failing_observed = exp
                break
        
        self.assertIsNotNone(failing_observed)
        # Check that failure was recorded (may be in status or other fields)
        self.assertIn('status', failing_observed)
    
    def test_performance_under_load(self):
        """Test observation performance under load."""
        # Generate many experiments
        job_ids = []
        for i in range(10):
            experiment = self.experiment_generator.generate_experiment(
                experiment_type='neural_network',
                constraints={'iterations': 2, 'population_size': 3}
            )
            job_id = self.orchestrator_engine.submit_experiment(experiment)
            job_ids.append(job_id)
        
        # Start scheduler
        self.orchestrator_engine.start_scheduler()
        
        # Wait for processing
        time.sleep(5.0)
        
        # Stop scheduler
        self.orchestrator_engine.stop_scheduler()
        
        # Verify all experiments were observed
        experiments = self.observation_engine.database.query_experiments()
        self.assertGreaterEqual(len(experiments), 10)
        
        # Check system metrics were recorded
        system_metrics = self.observation_engine.database.query_time_series(
            'system_metrics'
        )
        self.assertGreater(len(system_metrics), 0)


if __name__ == '__main__':
    unittest.main()
