#!/usr/bin/env python3
"""
Integration tests for the full Meta Automation AI system loop.

This module tests the integration of all 5 layers working together
in the ExperimentLoopManager, including single experiment execution,
batch execution, feedback activation, and graceful shutdown.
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


class TestFullSystemLoop(unittest.TestCase):
    """Integration tests for the full system loop."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        # Integration test configuration
        self.integration_config = {
            "loop_mode": {
                "continuous": False,
                "max_iterations": 3,
                "max_runtime_minutes": 1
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
                "constraints": {"iterations": 3, "population_size": 5}
            },
            "persistence": {
                "enable_state_save": True,
                "save_interval_experiments": 1,
                "state_file": "test_integration_state.json"
            },
            "reporting": {
                "enable_periodic_reports": False,  # Disable for testing
                "report_interval_experiments": 2,
                "export_metrics": True,
                "metrics_export_path": "test_integration_metrics/"
            },
            "layer_configs": {
                "core_engine": {
                    "log_file": "logs/test_integration_core.log",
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
        if os.path.exists("test_integration_state.json"):
            os.unlink("test_integration_state.json")
        
        # Remove test metrics directory
        if os.path.exists("test_integration_metrics"):
            import shutil
            shutil.rmtree("test_integration_metrics")
    
    def test_single_experiment_execution_with_all_layers(self):
        """Test single experiment execution with all layers integrated."""
        # Mock the actual layer implementations to avoid real execution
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
                'experiment_id': 'integration_test_1',
                'experiment_type': 'neural_network',
                'code': 'print("integration test")',
                'parameters': {'learning_rate': 0.01}
            }
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.get_meta_metrics.return_value = {
                'overall_success_rate': 0.8,
                'recent_trend': 'improving'
            }
            mock_observation_instance.get_anomalies.return_value = {
                'summary': {'total_anomalies': 0}
            }
            mock_observation_instance.get_system_health.return_value = {
                'running': True,
                'uptime_seconds': 10
            }
            mock_observation_instance.stop_observation.return_value = None
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator_instance.submit_experiment.return_value = 'job_integration_1'
            mock_orchestrator_instance.is_running.return_value = False
            mock_orchestrator_instance.start_scheduler.return_value = None
            mock_orchestrator_instance.get_job_status.return_value = {
                'status': 'COMPLETED',
                'result': {
                    'evaluation_result': {
                        'fitness_score': 0.85,
                        'novelty_score': 0.75
                    }
                }
            }
            mock_orchestrator_instance.cleanup.return_value = None
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create loop manager
            loop_manager = ExperimentLoopManager(self.integration_config)
            
            # Execute single experiment cycle
            result = loop_manager._single_experiment_cycle()
            
            # Verify result
            self.assertIsNotNone(result)
            self.assertEqual(result['status'], 'COMPLETED')
            self.assertEqual(result['fitness_score'], 0.85)
            self.assertEqual(result['novelty_score'], 0.75)
            
            # Verify all layers were called
            mock_generator_instance.generate_experiment.assert_called_once()
            mock_orchestrator_instance.submit_experiment.assert_called_once()
            # start_scheduler may or may not be called depending on orchestrator state
            mock_orchestrator_instance.get_job_status.assert_called()
            
            # Verify statistics updated
            self.assertEqual(loop_manager._stats['total_experiments'], 1)
            self.assertEqual(loop_manager._stats['successful_experiments'], 1)
            self.assertEqual(loop_manager._stats['failed_experiments'], 0)
    
    def test_small_batch_execution(self):
        """Test small batch execution with all layers."""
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
                'experiment_id': 'batch_test',
                'experiment_type': 'neural_network',
                'code': 'print("batch test")',
                'parameters': {}
            }
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.stop_observation.return_value = None
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator_instance.submit_experiment.return_value = 'job_batch'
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
            loop_manager = ExperimentLoopManager(self.integration_config)
            
            # Execute batch experiment cycle
            loop_manager._batch_experiment_cycle()
            
            # Verify batch was submitted
            self.assertGreaterEqual(mock_orchestrator_instance.submit_experiment.call_count, 1)
            
            # Verify statistics updated
            self.assertGreaterEqual(loop_manager._stats['total_experiments'], 1)
    
    def test_feedback_activation_and_application(self):
        """Test feedback activation and application."""
        with patch('experiment_loop_manager.CoreEngine') as mock_core, \
             patch('experiment_loop_manager.ExperimentGenerator') as mock_generator, \
             patch('experiment_loop_manager.EvaluationEngine') as mock_evaluation, \
             patch('experiment_loop_manager.ObservationEngine') as mock_observation, \
             patch('experiment_loop_manager.OrchestratorEngine') as mock_orchestrator:
            
            # Set up mocks
            mock_core_instance = Mock()
            mock_core.return_value = mock_core_instance
            
            mock_generator_instance = Mock()
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.get_recommendations.return_value = [
                {'type': 'mutation_rate', 'adjustment': 0.1, 'reason': 'High success rate'}
            ]
            mock_observation_instance.apply_active_feedback.return_value = {
                'success': True,
                'adjustments': {'mutation_rate': 0.1},
                'applied_count': 1
            }
            mock_observation_instance.stop_observation.return_value = None
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create loop manager
            loop_manager = ExperimentLoopManager(self.integration_config)
            
            # Simulate reaching feedback activation threshold
            loop_manager._stats['total_experiments'] = 2  # initial_delay_experiments = 2
            
            # Apply adaptive feedback
            loop_manager._apply_adaptive_feedback()
            
            # Verify feedback was activated
            self.assertEqual(loop_manager._stats['feedback_mode'], 'active')
            
            # Apply feedback again to test application
            loop_manager._apply_adaptive_feedback()
            
            # Verify recommendations were requested and applied
            mock_observation_instance.get_recommendations.assert_called()
            mock_observation_instance.apply_active_feedback.assert_called()
    
    def test_graceful_shutdown_on_signal(self):
        """Test graceful shutdown on signal."""
        with patch('experiment_loop_manager.CoreEngine') as mock_core, \
             patch('experiment_loop_manager.ExperimentGenerator') as mock_generator, \
             patch('experiment_loop_manager.EvaluationEngine') as mock_evaluation, \
             patch('experiment_loop_manager.ObservationEngine') as mock_observation, \
             patch('experiment_loop_manager.OrchestratorEngine') as mock_orchestrator:
            
            # Set up mocks
            mock_core_instance = Mock()
            mock_core.return_value = mock_core_instance
            
            mock_generator_instance = Mock()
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
            mock_orchestrator_instance.cleanup.return_value = None
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create loop manager
            loop_manager = ExperimentLoopManager(self.integration_config)
            
            # Test stop_loop method
            loop_manager.stop_loop()
            
            # Verify stop flag is set
            self.assertTrue(loop_manager._stop_flag.is_set())
            
            # Test cleanup
            loop_manager._cleanup()
            
            # Verify cleanup was called
            mock_orchestrator_instance.cleanup.assert_called_once()
            mock_observation_instance.stop_observation.assert_called_once()
    
    def test_state_recovery_after_interruption(self):
        """Test state recovery after interruption."""
        with patch('experiment_loop_manager.CoreEngine') as mock_core, \
             patch('experiment_loop_manager.ExperimentGenerator') as mock_generator, \
             patch('experiment_loop_manager.EvaluationEngine') as mock_evaluation, \
             patch('experiment_loop_manager.ObservationEngine') as mock_observation, \
             patch('experiment_loop_manager.OrchestratorEngine') as mock_orchestrator:
            
            # Set up mocks
            mock_core_instance = Mock()
            mock_core.return_value = mock_core_instance
            
            mock_generator_instance = Mock()
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.stop_observation.return_value = None
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create first loop manager and modify state
            loop_manager1 = ExperimentLoopManager(self.integration_config)
            loop_manager1._stats['total_experiments'] = 5
            loop_manager1._stats['successful_experiments'] = 4
            loop_manager1._stats['last_success_rate'] = 0.8
            
            # Save state
            loop_manager1._save_state()
            
            # Create second loop manager and load state
            loop_manager2 = ExperimentLoopManager(self.integration_config)
            
            # Verify state was recovered
            self.assertEqual(loop_manager2._stats['total_experiments'], 5)
            self.assertEqual(loop_manager2._stats['successful_experiments'], 4)
            self.assertEqual(loop_manager2._stats['last_success_rate'], 0.8)
    
    def test_resource_limit_enforcement(self):
        """Test resource limit enforcement."""
        with patch('experiment_loop_manager.CoreEngine') as mock_core, \
             patch('experiment_loop_manager.ExperimentGenerator') as mock_generator, \
             patch('experiment_loop_manager.EvaluationEngine') as mock_evaluation, \
             patch('experiment_loop_manager.ObservationEngine') as mock_observation, \
             patch('experiment_loop_manager.OrchestratorEngine') as mock_orchestrator:
            
            # Set up mocks
            mock_core_instance = Mock()
            mock_core.return_value = mock_core_instance
            
            mock_generator_instance = Mock()
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.stop_observation.return_value = None
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create loop manager with resource limits enabled
            config_with_limits = self.integration_config.copy()
            config_with_limits['stopping_criteria']['enable_resource_limits'] = True
            config_with_limits['stopping_criteria']['max_cpu_percent'] = 50
            config_with_limits['stopping_criteria']['max_memory_percent'] = 60
            
            loop_manager = ExperimentLoopManager(config_with_limits)
            
            # Mock high resource usage
            with patch('psutil.cpu_percent', return_value=95), \
                 patch('psutil.virtual_memory') as mock_memory:
                
                mock_memory.return_value.percent = 50
                
                # Check stopping criteria
                should_stop, reason = loop_manager._check_stopping_criteria()
                
                # Should stop due to high CPU usage
                self.assertTrue(should_stop)
                self.assertIn("CPU usage too high", reason)
    
    def test_convergence_detection(self):
        """Test convergence detection."""
        with patch('experiment_loop_manager.CoreEngine') as mock_core, \
             patch('experiment_loop_manager.ExperimentGenerator') as mock_generator, \
             patch('experiment_loop_manager.EvaluationEngine') as mock_evaluation, \
             patch('experiment_loop_manager.ObservationEngine') as mock_observation, \
             patch('experiment_loop_manager.OrchestratorEngine') as mock_orchestrator:
            
            # Set up mocks
            mock_core_instance = Mock()
            mock_core.return_value = mock_core_instance
            
            mock_generator_instance = Mock()
            mock_generator.return_value = mock_generator_instance
            
            mock_evaluation_instance = Mock()
            mock_evaluation.return_value = mock_evaluation_instance
            
            mock_observation_instance = Mock()
            mock_observation_instance.start_observation.return_value = None
            mock_observation_instance.stop_observation.return_value = None
            mock_observation.return_value = mock_observation_instance
            
            mock_orchestrator_instance = Mock()
            mock_orchestrator.return_value = mock_orchestrator_instance
            
            # Create loop manager with convergence enabled
            config_with_convergence = self.integration_config.copy()
            config_with_convergence['stopping_criteria']['enable_convergence'] = True
            
            loop_manager = ExperimentLoopManager(config_with_convergence)
            
            # Set up convergence window with stable success rates
            loop_manager._stats['convergence_window'] = deque([0.8, 0.8, 0.8, 0.8, 0.8], maxlen=5)
            
            # Check convergence
            is_converged = loop_manager._check_convergence()
            
            # Should detect convergence
            self.assertTrue(is_converged)
            
            # Test stopping criteria with convergence
            should_stop, reason = loop_manager._check_stopping_criteria()
            self.assertTrue(should_stop)
            self.assertIn("Convergence", reason)


if __name__ == '__main__':
    unittest.main()
