#!/usr/bin/env python3
"""
Unit tests for ExperimentLoopManager.

This module tests the core functionality of the Experiment Loop Manager,
including configuration validation, single experiment cycles, batch execution,
stopping criteria, and state persistence.
"""

import unittest
import tempfile
import os
import time
import json
import threading
from unittest.mock import Mock, patch, MagicMock
from collections import deque

# Add project root to path
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from experiment_loop_manager import ExperimentLoopManager


class TestExperimentLoopManager(unittest.TestCase):
    """Test cases for ExperimentLoopManager."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        # Mock configuration
        self.test_config = {
            "loop_mode": {
                "continuous": False,
                "max_iterations": 5,
                "max_runtime_minutes": 2
            },
            "feedback_strategy": {
                "mode": "hybrid",
                "initial_delay_experiments": 3,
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
                "convergence_window": 5,
                "enable_resource_limits": True,
                "max_cpu_percent": 90,
                "max_memory_percent": 85
            },
            "batch_size": {
                "mode": "dynamic",
                "initial": 2,
                "min": 1,
                "max": 5,
                "adjust_threshold_cpu": 70,
                "adjust_threshold_time": 5.0
            },
            "experiment_config": {
                "experiment_types": ["neural_network"],  # Only use supported type
                "constraints": {"iterations": 5, "population_size": 10}
            },
            "persistence": {
                "enable_state_save": True,
                "save_interval_experiments": 2,
                "state_file": "test_loop_state.json"
            },
            "reporting": {
                "enable_periodic_reports": True,
                "report_interval_experiments": 3,
                "export_metrics": True,
                "metrics_export_path": "test_metrics/"
            },
            "layer_configs": {
                "core_engine": {
                    "log_file": "logs/test_core.log",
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
                    "max_concurrent_jobs": 2,
                    "priority_strategy": "fifo",
                    "scheduler_poll_interval": 0.1
                },
                "observation_engine": {
                    "enable_real_time": True,
                    "enable_periodic": False,  # Disable for testing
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
        if os.path.exists("test_loop_state.json"):
            os.unlink("test_loop_state.json")
        
        # Remove test metrics directory
        if os.path.exists("test_metrics"):
            import shutil
            shutil.rmtree("test_metrics")
    
    @patch('experiment_loop_manager.CoreEngine')
    @patch('experiment_loop_manager.ExperimentGenerator')
    @patch('experiment_loop_manager.EvaluationEngine')
    @patch('experiment_loop_manager.ObservationEngine')
    @patch('experiment_loop_manager.OrchestratorEngine')
    def test_initialization(self, mock_orchestrator, mock_observation, 
                           mock_evaluation, mock_generator, mock_core):
        """Test ExperimentLoopManager initialization."""
        # Mock the layer instances
        mock_core_instance = Mock()
        mock_core.return_value = mock_core_instance
        
        mock_generator_instance = Mock()
        mock_generator.return_value = mock_generator_instance
        
        mock_evaluation_instance = Mock()
        mock_evaluation.return_value = mock_evaluation_instance
        
        mock_observation_instance = Mock()
        mock_observation.return_value = mock_observation_instance
        
        mock_orchestrator_instance = Mock()
        mock_orchestrator.return_value = mock_orchestrator_instance
        
        # Create loop manager
        loop_manager = ExperimentLoopManager(self.test_config)
        
        # Verify initialization
        self.assertIsNotNone(loop_manager.config)
        self.assertIsNotNone(loop_manager._stats)
        self.assertFalse(loop_manager._stop_flag.is_set())
        
        # Verify layer initialization
        mock_core.assert_called_once()
        mock_generator.assert_called_once()
        mock_evaluation.assert_called_once()
        mock_observation.assert_called_once()
        mock_orchestrator.assert_called_once()
    
    def test_config_validation(self):
        """Test configuration validation."""
        # Test valid configuration
        valid_config = {
            "loop_mode": {"continuous": True},
            "generation_strategy": {"random_ratio": 0.7, "mutation_ratio": 0.3},
            "batch_size": {"initial": 3, "min": 1, "max": 10}
        }
        
        with patch('experiment_loop_manager.CoreEngine'), \
             patch('experiment_loop_manager.ExperimentGenerator'), \
             patch('experiment_loop_manager.EvaluationEngine'), \
             patch('experiment_loop_manager.ObservationEngine'), \
             patch('experiment_loop_manager.OrchestratorEngine'):
            
            loop_manager = ExperimentLoopManager(valid_config)
            self.assertIsNotNone(loop_manager.config)
        
        # Test invalid configuration
        invalid_config = {
            "generation_strategy": {"random_ratio": 0.7, "mutation_ratio": 0.2}  # Sum != 1.0
        }
        
        with self.assertRaises(ValueError):
            with patch('experiment_loop_manager.CoreEngine'), \
                 patch('experiment_loop_manager.ExperimentGenerator'), \
                 patch('experiment_loop_manager.EvaluationEngine'), \
                 patch('experiment_loop_manager.ObservationEngine'), \
                 patch('experiment_loop_manager.OrchestratorEngine'):
                
                ExperimentLoopManager(invalid_config)
    
    @patch('experiment_loop_manager.CoreEngine')
    @patch('experiment_loop_manager.ExperimentGenerator')
    @patch('experiment_loop_manager.EvaluationEngine')
    @patch('experiment_loop_manager.ObservationEngine')
    @patch('experiment_loop_manager.OrchestratorEngine')
    def test_single_experiment_cycle(self, mock_orchestrator, mock_observation,
                                    mock_evaluation, mock_generator, mock_core):
        """Test single experiment cycle execution."""
        # Mock layer instances
        mock_core_instance = Mock()
        mock_core.return_value = mock_core_instance
        
        mock_generator_instance = Mock()
        mock_generator_instance.generate_experiment.return_value = {
            'experiment_id': 'test_exp_1',
            'experiment_type': 'neural_network',
            'code': 'print("test")',
            'parameters': {}
        }
        mock_generator.return_value = mock_generator_instance
        
        mock_evaluation_instance = Mock()
        mock_evaluation.return_value = mock_evaluation_instance
        
        mock_observation_instance = Mock()
        mock_observation_instance.start_observation.return_value = None
        mock_observation.return_value = mock_observation_instance
        
        mock_orchestrator_instance = Mock()
        mock_orchestrator_instance.submit_experiment.return_value = 'job_1'
        mock_orchestrator_instance.is_running.return_value = False
        mock_orchestrator_instance.start_scheduler.return_value = None
        mock_orchestrator_instance.get_job_status.return_value = {
            'status': 'COMPLETED',
            'result': {
                'evaluation_result': {
                    'fitness_score': 0.8,
                    'novelty_score': 0.6
                }
            }
        }
        mock_orchestrator.return_value = mock_orchestrator_instance
        
        # Create loop manager
        loop_manager = ExperimentLoopManager(self.test_config)
        
        # Execute single experiment cycle
        result = loop_manager._single_experiment_cycle()
        
        # Verify result
        self.assertIsNotNone(result)
        self.assertEqual(result['status'], 'COMPLETED')
        self.assertEqual(result['fitness_score'], 0.8)
        self.assertEqual(result['novelty_score'], 0.6)
        
        # Verify statistics updated
        self.assertEqual(loop_manager._stats['total_experiments'], 1)
        self.assertEqual(loop_manager._stats['successful_experiments'], 1)
        self.assertEqual(loop_manager._stats['failed_experiments'], 0)
    
    @patch('experiment_loop_manager.CoreEngine')
    @patch('experiment_loop_manager.ExperimentGenerator')
    @patch('experiment_loop_manager.EvaluationEngine')
    @patch('experiment_loop_manager.ObservationEngine')
    @patch('experiment_loop_manager.OrchestratorEngine')
    def test_batch_experiment_cycle(self, mock_orchestrator, mock_observation,
                                   mock_evaluation, mock_generator, mock_core):
        """Test batch experiment cycle execution."""
        # Mock layer instances
        mock_core_instance = Mock()
        mock_core.return_value = mock_core_instance
        
        mock_generator_instance = Mock()
        mock_generator_instance.generate_experiment.return_value = {
            'experiment_id': 'test_exp_batch',
            'experiment_type': 'neural_network',
            'code': 'print("test")',
            'parameters': {}
        }
        mock_generator.return_value = mock_generator_instance
        
        mock_evaluation_instance = Mock()
        mock_evaluation.return_value = mock_evaluation_instance
        
        mock_observation_instance = Mock()
        mock_observation_instance.start_observation.return_value = None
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
                    'novelty_score': 0.5
                }
            }
        }
        mock_orchestrator.return_value = mock_orchestrator_instance
        
        # Create loop manager
        loop_manager = ExperimentLoopManager(self.test_config)
        
        # Execute batch experiment cycle
        loop_manager._batch_experiment_cycle()
        
        # Verify batch was submitted (should be at least the initial batch size)
        self.assertGreaterEqual(mock_orchestrator_instance.submit_experiment.call_count, 2)
    
    @patch('experiment_loop_manager.CoreEngine')
    @patch('experiment_loop_manager.ExperimentGenerator')
    @patch('experiment_loop_manager.EvaluationEngine')
    @patch('experiment_loop_manager.ObservationEngine')
    @patch('experiment_loop_manager.OrchestratorEngine')
    def test_stopping_criteria(self, mock_orchestrator, mock_observation,
                              mock_evaluation, mock_generator, mock_core):
        """Test stopping criteria evaluation."""
        # Mock layer instances
        mock_core_instance = Mock()
        mock_core.return_value = mock_core_instance
        
        mock_generator_instance = Mock()
        mock_generator.return_value = mock_generator_instance
        
        mock_evaluation_instance = Mock()
        mock_evaluation.return_value = mock_evaluation_instance
        
        mock_observation_instance = Mock()
        mock_observation_instance.start_observation.return_value = None
        mock_observation.return_value = mock_observation_instance
        
        mock_orchestrator_instance = Mock()
        mock_orchestrator.return_value = mock_orchestrator_instance
        
        # Create loop manager
        loop_manager = ExperimentLoopManager(self.test_config)
        
        # Test iteration limit
        loop_manager._stats['total_experiments'] = 5  # max_iterations = 5
        should_stop, reason = loop_manager._check_stopping_criteria()
        self.assertTrue(should_stop)
        self.assertIn("iterations", reason)
        
        # Test convergence detection
        loop_manager._stats['total_experiments'] = 0  # Reset
        loop_manager._stats['convergence_window'] = deque([0.8, 0.8, 0.8, 0.8, 0.8], maxlen=5)
        should_stop, reason = loop_manager._check_stopping_criteria()
        self.assertTrue(should_stop)
        self.assertIn("Convergence", reason)
        
        # Test manual stop
        loop_manager._stats['convergence_window'] = deque([0.5, 0.6, 0.7], maxlen=5)
        loop_manager._stop_flag.set()
        
        # Mock low resource usage to avoid resource limit triggers
        with patch('psutil.cpu_percent', return_value=50), \
             patch('psutil.virtual_memory') as mock_memory:
            mock_memory.return_value.percent = 50
            
            should_stop, reason = loop_manager._check_stopping_criteria()
            self.assertTrue(should_stop)
            self.assertIn("Manual stop", reason)
    
    @patch('experiment_loop_manager.CoreEngine')
    @patch('experiment_loop_manager.ExperimentGenerator')
    @patch('experiment_loop_manager.EvaluationEngine')
    @patch('experiment_loop_manager.ObservationEngine')
    @patch('experiment_loop_manager.OrchestratorEngine')
    def test_state_persistence(self, mock_orchestrator, mock_observation,
                              mock_evaluation, mock_generator, mock_core):
        """Test state save and load functionality."""
        # Mock layer instances
        mock_core_instance = Mock()
        mock_core.return_value = mock_core_instance
        
        mock_generator_instance = Mock()
        mock_generator.return_value = mock_generator_instance
        
        mock_evaluation_instance = Mock()
        mock_evaluation.return_value = mock_evaluation_instance
        
        mock_observation_instance = Mock()
        mock_observation_instance.start_observation.return_value = None
        mock_observation.return_value = mock_observation_instance
        
        mock_orchestrator_instance = Mock()
        mock_orchestrator.return_value = mock_orchestrator_instance
        
        # Create loop manager
        loop_manager = ExperimentLoopManager(self.test_config)
        
        # Modify statistics
        loop_manager._stats['total_experiments'] = 10
        loop_manager._stats['successful_experiments'] = 7
        loop_manager._stats['last_success_rate'] = 0.7
        
        # Save state
        loop_manager._save_state()
        
        # Verify state file was created
        self.assertTrue(os.path.exists("test_loop_state.json"))
        
        # Create new loop manager and load state
        loop_manager2 = ExperimentLoopManager(self.test_config)
        
        # Verify state was loaded
        self.assertEqual(loop_manager2._stats['total_experiments'], 10)
        self.assertEqual(loop_manager2._stats['successful_experiments'], 7)
        self.assertEqual(loop_manager2._stats['last_success_rate'], 0.7)
    
    @patch('experiment_loop_manager.CoreEngine')
    @patch('experiment_loop_manager.ExperimentGenerator')
    @patch('experiment_loop_manager.EvaluationEngine')
    @patch('experiment_loop_manager.ObservationEngine')
    @patch('experiment_loop_manager.OrchestratorEngine')
    def test_generation_ratio_adjustment(self, mock_orchestrator, mock_observation,
                                        mock_evaluation, mock_generator, mock_core):
        """Test dynamic generation ratio adjustment."""
        # Mock layer instances
        mock_core_instance = Mock()
        mock_core.return_value = mock_core_instance
        
        mock_generator_instance = Mock()
        mock_generator.return_value = mock_generator_instance
        
        mock_evaluation_instance = Mock()
        mock_evaluation.return_value = mock_evaluation_instance
        
        mock_observation_instance = Mock()
        mock_observation_instance.start_observation.return_value = None
        mock_observation.return_value = mock_observation_instance
        
        mock_orchestrator_instance = Mock()
        mock_orchestrator.return_value = mock_orchestrator_instance
        
        # Create loop manager
        loop_manager = ExperimentLoopManager(self.test_config)
        
        # Test high success rate -> more mutation
        loop_manager._stats['last_success_rate'] = 0.8
        random_ratio, mutation_ratio = loop_manager._adjust_generation_ratios()
        
        self.assertLess(random_ratio, 0.7)  # Should be less than base
        self.assertGreater(mutation_ratio, 0.3)  # Should be more than base
        
        # Test low success rate -> more random
        loop_manager._stats['last_success_rate'] = 0.2
        random_ratio, mutation_ratio = loop_manager._adjust_generation_ratios()
        
        self.assertGreater(random_ratio, 0.7)  # Should be more than base
        self.assertLess(mutation_ratio, 0.3)  # Should be less than base
    
    @patch('experiment_loop_manager.CoreEngine')
    @patch('experiment_loop_manager.ExperimentGenerator')
    @patch('experiment_loop_manager.EvaluationEngine')
    @patch('experiment_loop_manager.ObservationEngine')
    @patch('experiment_loop_manager.OrchestratorEngine')
    def test_batch_size_adjustment(self, mock_orchestrator, mock_observation,
                                  mock_evaluation, mock_generator, mock_core):
        """Test dynamic batch size adjustment."""
        # Mock layer instances
        mock_core_instance = Mock()
        mock_core.return_value = mock_core_instance
        
        mock_generator_instance = Mock()
        mock_generator.return_value = mock_generator_instance
        
        mock_evaluation_instance = Mock()
        mock_evaluation.return_value = mock_evaluation_instance
        
        mock_observation_instance = Mock()
        mock_observation_instance.start_observation.return_value = None
        mock_observation.return_value = mock_observation_instance
        
        mock_orchestrator_instance = Mock()
        mock_orchestrator.return_value = mock_orchestrator_instance
        
        # Create loop manager
        loop_manager = ExperimentLoopManager(self.test_config)
        
        # Mock psutil to simulate low resource usage
        with patch('psutil.cpu_percent', return_value=50), \
             patch('psutil.virtual_memory') as mock_memory:
            
            mock_memory.return_value.percent = 60
            
            # Test batch size increase
            new_batch_size = loop_manager._adjust_batch_size()
            self.assertGreaterEqual(new_batch_size, 2)  # Should be at least initial size
    
    @patch('experiment_loop_manager.CoreEngine')
    @patch('experiment_loop_manager.ExperimentGenerator')
    @patch('experiment_loop_manager.EvaluationEngine')
    @patch('experiment_loop_manager.ObservationEngine')
    @patch('experiment_loop_manager.OrchestratorEngine')
    def test_adaptive_feedback(self, mock_orchestrator, mock_observation,
                              mock_evaluation, mock_generator, mock_core):
        """Test adaptive feedback activation and application."""
        # Mock layer instances
        mock_core_instance = Mock()
        mock_core.return_value = mock_core_instance
        
        mock_generator_instance = Mock()
        mock_generator.return_value = mock_generator_instance
        
        mock_evaluation_instance = Mock()
        mock_evaluation.return_value = mock_evaluation_instance
        
        mock_observation_instance = Mock()
        mock_observation_instance.start_observation.return_value = None
        mock_observation_instance.get_recommendations.return_value = [
            {'type': 'mutation_rate', 'adjustment': 0.1}
        ]
        mock_observation_instance.apply_active_feedback.return_value = {
            'success': True,
            'adjustments': {'mutation_rate': 0.1}
        }
        mock_observation.return_value = mock_observation_instance
        
        mock_orchestrator_instance = Mock()
        mock_orchestrator.return_value = mock_orchestrator_instance
        
        # Create loop manager
        loop_manager = ExperimentLoopManager(self.test_config)
        
        # Test feedback activation after delay
        loop_manager._stats['total_experiments'] = 3  # initial_delay_experiments = 3
        loop_manager._apply_adaptive_feedback()
        
        # Should activate feedback
        self.assertEqual(loop_manager._stats['feedback_mode'], 'active')
        
        # Test feedback application
        loop_manager._apply_adaptive_feedback()
        
        # Verify recommendations were requested and applied
        mock_observation_instance.get_recommendations.assert_called()
        mock_observation_instance.apply_active_feedback.assert_called()


if __name__ == '__main__':
    unittest.main()
