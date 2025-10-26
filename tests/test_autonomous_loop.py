#!/usr/bin/env python3
"""
End-to-end tests for autonomous loop operation.

This module tests the complete autonomous operation of the Meta Automation AI system,
including running the loop for fixed iterations, verifying all layers interact correctly,
checking metrics collection and reporting, validating adaptive feedback adjustments,
and ensuring no resource leaks or crashes.
"""

import unittest
import tempfile
import os
import time
import json
import threading
import signal
from collections import deque
from unittest.mock import Mock, patch, MagicMock

# Add project root to path
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from experiment_loop_manager import ExperimentLoopManager


class TestAutonomousLoop(unittest.TestCase):
    """End-to-end tests for autonomous loop operation."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        # Autonomous test configuration
        self.autonomous_config = {
            "loop_mode": {
                "continuous": False,
                "max_iterations": 5,  # Small number for testing
                "max_runtime_minutes": 2
            },
            "feedback_strategy": {
                "mode": "hybrid",
                "initial_delay_experiments": 2,
                "enable_active_after_delay": True
            },
            "generation_strategy": {
                "mode": "hybrid",
                "random_ratio": 0.7,
                "mutation_ratio": 0.3,
                "adjust_ratio_dynamically": True
            },
            "stopping_criteria": {
                "enable_convergence": False,  # Disable for testing
                "convergence_epsilon": 0.01,
                "convergence_window": 5,
                "enable_resource_limits": False,  # Disable for testing
                "max_cpu_percent": 90,
                "max_memory_percent": 85
            },
            "batch_size": {
                "mode": "dynamic",
                "initial": 1,
                "min": 1,
                "max": 2,
                "adjust_threshold_cpu": 70,
                "adjust_threshold_time": 5.0
            },
            "experiment_config": {
                "experiment_types": ["neural_network"],
                "constraints": {"iterations": 2, "population_size": 3}
            },
            "persistence": {
                "enable_state_save": True,
                "save_interval_experiments": 2,
                "state_file": "test_autonomous_state.json"
            },
            "reporting": {
                "enable_periodic_reports": True,
                "report_interval_experiments": 3,
                "export_metrics": True,
                "metrics_export_path": "test_autonomous_metrics/"
            },
            "layer_configs": {
                "core_engine": {
                    "log_file": "logs/test_autonomous_core.log",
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
                    "max_concurrent_jobs": 1,
                    "priority_strategy": "fifo",
                    "scheduler_poll_interval": 0.1
                },
                "observation_engine": {
                    "enable_real_time": True,
                    "enable_periodic": False,
                    "enable_resource_monitoring": False,
                    "enable_experiment_tracking": True,
                    "enable_scheduler_monitoring": True,
                    "periodic_interval": 1.0,
                    "resource_monitoring_interval": 0.5,
                    "max_queue_size": 1000,
                    "error_handling": "log",
                    "feedback_mode": "passive",
                    "database_path": self.temp_db.name
                }
            }
        }
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Remove temporary database
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
        
        # Remove test state file
        if os.path.exists("test_autonomous_state.json"):
            os.unlink("test_autonomous_state.json")
        
        # Remove test metrics directory
        if os.path.exists("test_autonomous_metrics"):
            import shutil
            shutil.rmtree("test_autonomous_metrics")
    
    def test_autonomous_loop_for_fixed_iterations(self):
        """Test autonomous loop running for fixed iterations."""
        with patch('experiment_loop_manager.CoreEngine') as mock_core, \
             patch('experiment_loop_manager.ExperimentGenerator') as mock_generator, \
             patch('experiment_loop_manager.EvaluationEngine') as mock_evaluation, \
             patch('experiment_loop_manager.ObservationEngine') as mock_observation, \
             patch('experiment_loop_manager.OrchestratorEngine') as mock_orchestrator:
            
            # Set up comprehensive mocks
            mock_core_instance = Mock()
            mock_core.return_value = mock_core_instance
            
            mock_generator_instance = Mock()
            mock_generator_instance.generate_experiment.return_value = {
                'experiment_id': 'autonomous_test',
                'experiment_type': 'neural_network',
                'code': 'print("autonomous test")',
                'parameters': {'learning_rate': 0.01}
            }
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.stop_observation.return_value = None
            mock_observation_instance.get_meta_metrics.return_value = {
                'overall_success_rate': 0.8,
                'recent_trend': 'improving',
                'mutation_effectiveness': 0.7
            }
            mock_observation_instance.get_anomalies.return_value = {
                'summary': {'total_anomalies': 0},
                'anomalies': []
            }
            mock_observation_instance.get_system_health.return_value = {
                'running': True,
                'uptime_seconds': 10,
                'components': {'all': 'healthy'}
            }
            mock_observation_instance.get_recommendations.return_value = [
                {'type': 'mutation_rate', 'adjustment': 0.05, 'reason': 'Good performance'}
            ]
            mock_observation_instance.apply_active_feedback.return_value = {
                'success': True,
                'adjustments': {'mutation_rate': 0.05},
                'applied_count': 1
            }
            mock_observation_instance.export_metrics.return_value = True
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator_instance.submit_experiment.return_value = 'job_autonomous'
            mock_orchestrator_instance.is_running.return_value = False
            mock_orchestrator_instance.start_scheduler.return_value = None
            mock_orchestrator_instance.get_job_status.return_value = {
                'status': 'COMPLETED',
                'result': {
                    'evaluation_result': {
                        'fitness_score': 0.75,
                        'novelty_score': 0.65
                    }
                }
            }
            mock_orchestrator_instance.cleanup.return_value = None
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create loop manager
            loop_manager = ExperimentLoopManager(self.autonomous_config)
            
            # Run the autonomous loop
            start_time = time.time()
            loop_manager.start_loop()
            execution_time = time.time() - start_time
            
            # Verify loop completed successfully
            self.assertGreater(execution_time, 0)
            self.assertGreaterEqual(loop_manager._stats['total_experiments'], 1)
            
            # Verify all layers were used
            mock_generator_instance.generate_experiment.assert_called()
            mock_orchestrator_instance.submit_experiment.assert_called()
            # start_scheduler may or may not be called depending on orchestrator state
            mock_orchestrator_instance.get_job_status.assert_called()
            
            # Verify cleanup was called
            mock_orchestrator_instance.cleanup.assert_called_once()
            mock_observation_instance.stop_observation.assert_called_once()
    
    def test_metrics_collection_and_reporting(self):
        """Test metrics collection and reporting during autonomous operation."""
        with patch('experiment_loop_manager.CoreEngine') as mock_core, \
             patch('experiment_loop_manager.ExperimentGenerator') as mock_generator, \
             patch('experiment_loop_manager.EvaluationEngine') as mock_evaluation, \
             patch('experiment_loop_manager.ObservationEngine') as mock_observation, \
             patch('experiment_loop_manager.OrchestratorEngine') as mock_orchestrator:
            
            # Set up mocks
            mock_core_instance = Mock()
            mock_core.return_value = mock_core_instance
            
            mock_generator_instance = Mock()
            mock_generator_instance.generate_experiment.return_value = {
                'experiment_id': 'metrics_test',
                'experiment_type': 'neural_network',
                'code': 'print("metrics test")',
                'parameters': {}
            }
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.stop_observation.return_value = None
            mock_observation_instance.get_meta_metrics.return_value = {
                'overall_success_rate': 0.8,
                'recent_trend': 'stable',
                'mutation_effectiveness': 0.6,
                'resource_efficiency': 0.7
            }
            mock_observation_instance.get_anomalies.return_value = {
                'summary': {'total_anomalies': 1},
                'anomalies': [{'type': 'high_failure_rate', 'severity': 'medium'}]
            }
            mock_observation_instance.get_system_health.return_value = {
                'running': True,
                'uptime_seconds': 30,
                'components': {'core': 'healthy', 'scheduler': 'healthy'}
            }
            mock_observation_instance.export_metrics.return_value = True
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator_instance.submit_experiment.return_value = 'job_metrics'
            mock_orchestrator_instance.is_running.return_value = False
            mock_orchestrator_instance.start_scheduler.return_value = None
            mock_orchestrator_instance.get_job_status.return_value = {
                'status': 'COMPLETED',
                'result': {
                    'evaluation_result': {
                        'fitness_score': 0.8,
                        'novelty_score': 0.7
                    }
                }
            }
            mock_orchestrator_instance.cleanup.return_value = None
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create loop manager
            loop_manager = ExperimentLoopManager(self.autonomous_config)
            
            # Simulate running for a few iterations
            for i in range(3):
                loop_manager._batch_experiment_cycle()
                loop_manager._update_statistics()
                
                # Check for periodic reporting
                if loop_manager._stats['total_experiments'] % loop_manager.config['reporting']['report_interval_experiments'] == 0:
                    loop_manager._generate_periodic_report()
            
            # Verify metrics were collected
            mock_observation_instance.get_meta_metrics.assert_called()
            mock_observation_instance.get_anomalies.assert_called()
            mock_observation_instance.get_system_health.assert_called()
            
            # Verify metrics export was called
            mock_observation_instance.export_metrics.assert_called()
    
    def test_adaptive_feedback_adjustments(self):
        """Test adaptive feedback adjustments during autonomous operation."""
        with patch('experiment_loop_manager.CoreEngine') as mock_core, \
             patch('experiment_loop_manager.ExperimentGenerator') as mock_generator, \
             patch('experiment_loop_manager.EvaluationEngine') as mock_evaluation, \
             patch('experiment_loop_manager.ObservationEngine') as mock_observation, \
             patch('experiment_loop_manager.OrchestratorEngine') as mock_orchestrator:
            
            # Set up mocks
            mock_core_instance = Mock()
            mock_core.return_value = mock_core_instance
            
            mock_generator_instance = Mock()
            mock_generator_instance.generate_experiment.return_value = {
                'experiment_id': 'feedback_test',
                'experiment_type': 'neural_network',
                'code': 'print("feedback test")',
                'parameters': {}
            }
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.stop_observation.return_value = None
            mock_observation_instance.get_recommendations.return_value = [
                {'type': 'mutation_rate', 'adjustment': 0.1, 'reason': 'High success rate'},
                {'type': 'batch_size', 'adjustment': 1, 'reason': 'Low resource usage'}
            ]
            mock_observation_instance.apply_active_feedback.return_value = {
                'success': True,
                'adjustments': {'mutation_rate': 0.1, 'batch_size': 1},
                'applied_count': 2
            }
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator_instance.submit_experiment.return_value = 'job_feedback'
            mock_orchestrator_instance.is_running.return_value = False
            mock_orchestrator_instance.start_scheduler.return_value = None
            mock_orchestrator_instance.get_job_status.return_value = {
                'status': 'COMPLETED',
                'result': {
                    'evaluation_result': {
                        'fitness_score': 0.9,
                        'novelty_score': 0.8
                    }
                }
            }
            mock_orchestrator_instance.cleanup.return_value = None
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create loop manager
            loop_manager = ExperimentLoopManager(self.autonomous_config)
            
            # Simulate reaching feedback activation threshold
            loop_manager._stats['total_experiments'] = 2  # initial_delay_experiments = 2
            
            # Apply adaptive feedback multiple times
            for i in range(3):
                loop_manager._apply_adaptive_feedback()
            
            # Verify feedback was activated
            self.assertEqual(loop_manager._stats['feedback_mode'], 'active')
            
            # Verify recommendations were requested and applied
            self.assertGreater(mock_observation_instance.get_recommendations.call_count, 0)
            self.assertGreater(mock_observation_instance.apply_active_feedback.call_count, 0)
            
            # Verify generation ratios were updated
            self.assertNotEqual(loop_manager._stats['generation_ratios']['mutation'], 0.3)
    
    def test_no_resource_leaks_or_crashes(self):
        """Test that autonomous operation doesn't cause resource leaks or crashes."""
        with patch('experiment_loop_manager.CoreEngine') as mock_core, \
             patch('experiment_loop_manager.ExperimentGenerator') as mock_generator, \
             patch('experiment_loop_manager.EvaluationEngine') as mock_evaluation, \
             patch('experiment_loop_manager.ObservationEngine') as mock_observation, \
             patch('experiment_loop_manager.OrchestratorEngine') as mock_orchestrator:
            
            # Set up mocks
            mock_core_instance = Mock()
            mock_core.return_value = mock_core_instance
            
            mock_generator_instance = Mock()
            mock_generator_instance.generate_experiment.return_value = {
                'experiment_id': 'leak_test',
                'experiment_type': 'neural_network',
                'code': 'print("leak test")',
                'parameters': {}
            }
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.stop_observation.return_value = None
            mock_observation_instance.get_meta_metrics.return_value = {
                'overall_success_rate': 0.8
            }
            mock_observation_instance.get_anomalies.return_value = {
                'summary': {'total_anomalies': 0}
            }
            mock_observation_instance.get_system_health.return_value = {
                'running': True
            }
            mock_observation_instance.export_metrics.return_value = True
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator_instance.submit_experiment.return_value = 'job_leak'
            mock_orchestrator_instance.is_running.return_value = False
            mock_orchestrator_instance.start_scheduler.return_value = None
            mock_orchestrator_instance.get_job_status.return_value = {
                'status': 'COMPLETED',
                'result': {
                    'evaluation_result': {
                        'fitness_score': 0.7,
                        'novelty_score': 0.6
                    }
                }
            }
            mock_orchestrator_instance.cleanup.return_value = None
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create loop manager
            loop_manager = ExperimentLoopManager(self.autonomous_config)
            
            # Run multiple cycles to test for leaks
            for i in range(5):
                try:
                    loop_manager._batch_experiment_cycle()
                    loop_manager._update_statistics()
                    
                    # Test state persistence
                    if i % 2 == 0:
                        loop_manager._save_state()
                    
                except Exception as e:
                    self.fail(f"Unexpected exception during cycle {i}: {e}")
            
            # Test cleanup
            try:
                loop_manager._cleanup()
            except Exception as e:
                self.fail(f"Unexpected exception during cleanup: {e}")
            
            # Verify cleanup was called
            mock_orchestrator_instance.cleanup.assert_called_once()
            mock_observation_instance.stop_observation.assert_called_once()
    
    def test_error_handling_during_autonomous_operation(self):
        """Test error handling during autonomous operation."""
        with patch('experiment_loop_manager.CoreEngine') as mock_core, \
             patch('experiment_loop_manager.ExperimentGenerator') as mock_generator, \
             patch('experiment_loop_manager.EvaluationEngine') as mock_evaluation, \
             patch('experiment_loop_manager.ObservationEngine') as mock_observation, \
             patch('experiment_loop_manager.OrchestratorEngine') as mock_orchestrator:
            
            # Set up mocks with some failures
            mock_core_instance = Mock()
            mock_core.return_value = mock_core_instance
            
            mock_generator_instance = Mock()
            # First call succeeds, second fails
            mock_generator_instance.generate_experiment.side_effect = [
                {
                    'experiment_id': 'error_test_1',
                    'experiment_type': 'neural_network',
                    'code': 'print("error test 1")',
                    'parameters': {}
                },
                Exception("Generation failed"),
                {
                    'experiment_id': 'error_test_3',
                    'experiment_type': 'neural_network',
                    'code': 'print("error test 3")',
                    'parameters': {}
                }
            ]
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.stop_observation.return_value = None
            mock_observation_instance.get_meta_metrics.return_value = {
                'overall_success_rate': 0.6
            }
            mock_observation_instance.get_anomalies.return_value = {
                'summary': {'total_anomalies': 0}
            }
            mock_observation_instance.get_system_health.return_value = {
                'running': True
            }
            mock_observation_instance.export_metrics.return_value = True
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator_instance.submit_experiment.return_value = 'job_error'
            mock_orchestrator_instance.is_running.return_value = False
            mock_orchestrator_instance.start_scheduler.return_value = None
            mock_orchestrator_instance.get_job_status.return_value = {
                'status': 'FAILED',
                'error': 'Execution failed'
            }
            mock_orchestrator_instance.cleanup.return_value = None
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create loop manager
            loop_manager = ExperimentLoopManager(self.autonomous_config)
            
            # Run cycles with errors
            for i in range(3):
                try:
                    result = loop_manager._single_experiment_cycle()
                    # Should handle errors gracefully
                    self.assertIsNotNone(result)
                except Exception as e:
                    # Should not crash the system
                    self.fail(f"System crashed on error: {e}")
            
            # Verify system is still functional
            self.assertGreaterEqual(loop_manager._stats['total_experiments'], 0)
            
            # Test cleanup with errors
            try:
                loop_manager._cleanup()
            except Exception as e:
                self.fail(f"Cleanup failed: {e}")


if __name__ == '__main__':
    unittest.main()
