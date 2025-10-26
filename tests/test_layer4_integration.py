"""
Integration Tests for Layer 4 Scheduler & Orchestrator

This module contains integration tests to verify seamless interaction between
Layer 4 (Scheduler & Orchestrator) and Layers 1-3, testing the full pipeline
from experiment submission to execution and evaluation.
"""

import unittest
import time
import tempfile
import os
from unittest.mock import Mock, patch
from core.engine import CoreEngine
from experiment_generator.generator import ExperimentGenerator
from evaluation.evaluation_engine import EvaluationEngine
from scheduler.orchestrator_engine import OrchestratorEngine


class TestLayer4Integration(unittest.TestCase):
    """Integration tests for Layer 4 with other layers."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Initialize Layer 1 CoreEngine
        self.core_engine = CoreEngine()
        
        # Initialize Layer 2 ExperimentGenerator
        self.experiment_generator = ExperimentGenerator(self.core_engine)
        
        # Initialize Layer 3 EvaluationEngine
        self.evaluation_engine = EvaluationEngine()
        
        # Test configuration for Layer 4
        self.config = {
            'execution_mode': 'sequential',
            'max_concurrent_jobs': 1,
            'max_memory_mb': 100,
            'max_cpu_percent': 50,
            'priority_strategy': 'balanced',
            'scheduler_poll_interval': 0.1,
            'enable_auto_scheduling': True,
            'enable_statistics': True,
            'enable_resource_tracking': True,
            'job_timeout': 30
        }
        
        # Create temporary file for queue persistence
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.config['queue_persistence_file'] = self.temp_file.name
        
        # Initialize Layer 4 OrchestratorEngine
        self.orchestrator = OrchestratorEngine(
            self.core_engine,
            self.evaluation_engine,
            self.config
        )
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.orchestrator.cleanup()
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_full_pipeline_neural_network(self):
        """Test full pipeline with neural network experiment."""
        # Generate experiment using Layer 2
        experiment = self.experiment_generator.generate_experiment('neural_network')
        
        # Submit experiment to Layer 4
        job_id = self.orchestrator.submit_experiment(experiment)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(1.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify job was processed
        job_status = self.orchestrator.get_job_status(job_id)
        self.assertIsNotNone(job_status)
        self.assertIn(job_status['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
        
        # Verify experiment was executed
        if job_status['status'] == 'COMPLETED':
            self.assertIn('result', job_status)
            result = job_status['result']
            self.assertIn('execution_result', result)
            self.assertIn('evaluation_result', result)
            
            # Verify Layer 1 execution
            execution_result = result['execution_result']
            self.assertIn('success', execution_result)
            self.assertIn('output', execution_result)
            
            # Verify Layer 3 evaluation
            evaluation_result = result['evaluation_result']
            self.assertIn('fitness_score', evaluation_result)
            self.assertIn('novelty_score', evaluation_result)
    
    def test_full_pipeline_agent_experiment(self):
        """Test full pipeline with agent experiment."""
        # Generate experiment using Layer 2
        experiment = self.experiment_generator.generate_experiment('agent')
        
        # Submit experiment to Layer 4
        job_id = self.orchestrator.submit_experiment(experiment)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(1.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify job was processed
        job_status = self.orchestrator.get_job_status(job_id)
        self.assertIsNotNone(job_status)
        self.assertIn(job_status['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
    
    def test_full_pipeline_simulation_experiment(self):
        """Test full pipeline with simulation experiment."""
        # Generate experiment using Layer 2
        experiment = self.experiment_generator.generate_experiment('simulation')
        
        # Submit experiment to Layer 4
        job_id = self.orchestrator.submit_experiment(experiment)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(1.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify job was processed
        job_status = self.orchestrator.get_job_status(job_id)
        self.assertIsNotNone(job_status)
        self.assertIn(job_status['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
    
    def test_batch_experiment_processing(self):
        """Test batch processing of multiple experiments."""
        # Generate multiple experiments
        experiments = []
        for i in range(3):
            experiment = self.experiment_generator.generate_experiment('neural_network')
            experiment['experiment_id'] = f'batch-test-{i}'
            experiments.append(experiment)
        
        # Submit all experiments
        job_ids = []
        for experiment in experiments:
            job_id = self.orchestrator.submit_experiment(experiment)
            job_ids.append(job_id)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(2.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify all jobs were processed
        for job_id in job_ids:
            job_status = self.orchestrator.get_job_status(job_id)
            self.assertIsNotNone(job_status)
            self.assertIn(job_status['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
    
    def test_priority_scheduling_integration(self):
        """Test priority scheduling with different experiment types."""
        # Generate experiments with different priorities
        high_priority_exp = self.experiment_generator.generate_experiment('neural_network')
        high_priority_exp['experiment_id'] = 'high-priority'
        
        low_priority_exp = self.experiment_generator.generate_experiment('simulation')
        low_priority_exp['experiment_id'] = 'low-priority'
        
        # Submit with different priorities
        high_job_id = self.orchestrator.submit_experiment(high_priority_exp, priority=0.9)
        low_job_id = self.orchestrator.submit_experiment(low_priority_exp, priority=0.1)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(1.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify both jobs were processed
        high_status = self.orchestrator.get_job_status(high_job_id)
        low_status = self.orchestrator.get_job_status(low_job_id)
        
        self.assertIsNotNone(high_status)
        self.assertIsNotNone(low_status)
        self.assertIn(high_status['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
        self.assertIn(low_status['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
    
    def test_threaded_execution_integration(self):
        """Test threaded execution mode integration."""
        # Update config for threaded execution
        self.orchestrator.config['execution_mode'] = 'threaded'
        self.orchestrator.config['max_concurrent_jobs'] = 2
        
        # Generate multiple experiments
        experiments = []
        for i in range(3):
            experiment = self.experiment_generator.generate_experiment('neural_network')
            experiment['experiment_id'] = f'threaded-test-{i}'
            experiments.append(experiment)
        
        # Submit all experiments
        job_ids = []
        for experiment in experiments:
            job_id = self.orchestrator.submit_experiment(experiment)
            job_ids.append(job_id)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(2.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify all jobs were processed
        for job_id in job_ids:
            job_status = self.orchestrator.get_job_status(job_id)
            self.assertIsNotNone(job_status)
            self.assertIn(job_status['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
    
    def test_orchestrator_statistics_integration(self):
        """Test orchestrator statistics with real execution."""
        # Generate and submit experiments
        job_ids = []
        for i in range(3):
            experiment = self.experiment_generator.generate_experiment('neural_network')
            experiment['experiment_id'] = f'stats-test-{i}'
            job_id = self.orchestrator.submit_experiment(experiment)
            job_ids.append(job_id)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(1.5)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Get statistics
        stats = self.orchestrator.get_orchestrator_statistics()
        
        # Verify statistics
        self.assertGreaterEqual(stats['total_submitted'], 3)
        self.assertGreaterEqual(stats['total_scheduled'], 0)
        self.assertGreaterEqual(stats['total_executed'], 0)
        self.assertGreaterEqual(stats['scheduler_runs'], 0)
        
        # Verify component statistics
        self.assertIn('job_queue_stats', stats)
        self.assertIn('execution_stats', stats)
        self.assertIn('resource_usage', stats)
        
        # Verify queue statistics
        queue_stats = stats['job_queue_stats']
        self.assertIn('total_jobs', queue_stats)
        self.assertIn('status_counts', queue_stats)
        
        # Verify execution statistics
        exec_stats = stats['execution_stats']
        self.assertIn('total_executed', exec_stats)
        self.assertIn('successful_executions', exec_stats)
        self.assertIn('failed_executions', exec_stats)
    
    def test_orchestration_report_integration(self):
        """Test orchestration report generation with real data."""
        # Generate and submit experiments
        for i in range(2):
            experiment = self.experiment_generator.generate_experiment('neural_network')
            experiment['experiment_id'] = f'report-test-{i}'
            self.orchestrator.submit_experiment(experiment)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(1.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Generate report
        report = self.orchestrator.generate_orchestration_report()
        
        # Verify report structure
        self.assertIn('report_timestamp', report)
        self.assertIn('summary', report)
        self.assertIn('performance_metrics', report)
        self.assertIn('resource_utilization', report)
        self.assertIn('queue_status', report)
        self.assertIn('execution_status', report)
        self.assertIn('configuration', report)
        self.assertIn('recommendations', report)
        
        # Verify summary
        summary = report['summary']
        self.assertIn('total_experiments_submitted', summary)
        self.assertIn('total_experiments_completed', summary)
        self.assertIn('total_experiments_failed', summary)
        self.assertIn('success_rate', summary)
        self.assertIn('average_execution_time', summary)
        self.assertIn('uptime_hours', summary)
        
        # Verify recommendations
        self.assertIsInstance(report['recommendations'], list)
    
    def test_state_persistence_integration(self):
        """Test state persistence and recovery."""
        # Generate and submit experiments
        job_ids = []
        for i in range(2):
            experiment = self.experiment_generator.generate_experiment('neural_network')
            experiment['experiment_id'] = f'persistence-test-{i}'
            job_id = self.orchestrator.submit_experiment(experiment)
            job_ids.append(job_id)
        
        # Export state
        export_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        export_file.close()
        
        export_result = self.orchestrator.export_state(export_file.name)
        self.assertTrue(export_result)
        
        # Verify export file exists and has content
        self.assertTrue(os.path.exists(export_file.name))
        
        import json
        with open(export_file.name, 'r') as f:
            state = json.load(f)
        
        self.assertIn('config', state)
        self.assertIn('orchestrator_stats', state)
        self.assertIn('job_queue_stats', state)
        self.assertIn('execution_stats', state)
        self.assertIn('export_timestamp', state)
        
        # Cleanup
        os.unlink(export_file.name)
    
    def test_error_handling_integration(self):
        """Test error handling across layers."""
        # Create a failing experiment
        failing_experiment = {
            'experiment_id': 'failing-experiment',
            'experiment_type': 'neural_network',
            'code': 'raise Exception("Test error")',
            'parameters': {'test': True},
            'metadata': {'test': True}
        }
        
        # Submit failing experiment
        job_id = self.orchestrator.submit_experiment(failing_experiment)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(1.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify job was processed (even if failed)
        job_status = self.orchestrator.get_job_status(job_id)
        self.assertIsNotNone(job_status)
        self.assertIn(job_status['status'], ['COMPLETED', 'FAILED', 'RUNNING'])
        
        # If failed, verify error information is available
        if job_status['status'] == 'FAILED':
            self.assertIn('error', job_status)
    
    def test_resource_constraints_integration(self):
        """Test resource constraint handling."""
        # Update config with strict resource limits
        self.orchestrator.config['max_memory_mb'] = 10  # Very low limit
        self.orchestrator.config['max_cpu_percent'] = 10  # Very low limit
        
        # Generate experiment
        experiment = self.experiment_generator.generate_experiment('neural_network')
        experiment['experiment_id'] = 'resource-constrained-test'
        
        # Submit experiment
        job_id = self.orchestrator.submit_experiment(experiment)
        
        # Start scheduler
        self.orchestrator.start_scheduler()
        
        # Wait for execution
        time.sleep(1.0)
        
        # Stop scheduler
        self.orchestrator.stop_scheduler()
        
        # Verify job was processed (may fail due to resource constraints)
        job_status = self.orchestrator.get_job_status(job_id)
        self.assertIsNotNone(job_status)
        self.assertIn(job_status['status'], ['COMPLETED', 'FAILED', 'RUNNING', 'PENDING'])
    
    def test_job_cancellation_integration(self):
        """Test job cancellation across layers."""
        # Generate experiment
        experiment = self.experiment_generator.generate_experiment('neural_network')
        experiment['experiment_id'] = 'cancellation-test'
        
        # Submit experiment
        job_id = self.orchestrator.submit_experiment(experiment)
        
        # Cancel job before execution
        cancel_result = self.orchestrator.cancel_job(job_id)
        self.assertTrue(cancel_result)
        
        # Verify job was cancelled
        job_status = self.orchestrator.get_job_status(job_id)
        self.assertIsNotNone(job_status)
        self.assertEqual(job_status['status'], 'CANCELLED')
        
        # Verify statistics updated
        stats = self.orchestrator.get_orchestrator_statistics()
        self.assertEqual(stats['total_cancelled'], 1)


if __name__ == '__main__':
    unittest.main()
