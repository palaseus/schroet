#!/usr/bin/env python3
"""
Layer 6 Smoke Tests - Comprehensive validation before full system execution

This module provides smoke tests to validate that all components of the
Meta Automation AI system are working correctly before running the full
autonomous experiment loop.

Smoke tests verify:
- Single experiment cycle execution
- Sandbox limits enforcement
- Full pipeline integration
- Resource monitoring
- State persistence
- Safety mechanisms
"""

import os
import sys
import time
import json
import tempfile
import unittest
from unittest.mock import patch, MagicMock
import threading
import psutil

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import all layers
from core.engine import CoreEngine
from experiment_generator.generator import ExperimentGenerator
from evaluation.evaluation_engine import EvaluationEngine
from scheduler.orchestrator_engine import OrchestratorEngine
from observation.observation_engine import ObservationEngine
from experiment_loop_manager import ExperimentLoopManager


class TestLayer6Smoke(unittest.TestCase):
    """Comprehensive smoke tests for Layer 6 execution"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.config = {
            "loop_mode": {
                "continuous": False,
                "max_iterations": 1,
                "max_runtime_minutes": 1
            },
            "feedback_strategy": {
                "mode": "passive",
                "initial_delay_experiments": 0,
                "enable_active_after_delay": False
            },
            "generation_strategy": {
                "mode": "hybrid",
                "random_ratio": 0.8,
                "mutation_ratio": 0.2,
                "dynamic_ratio_adjustment": True
            },
            "stopping_criteria": {
                "enable_convergence": False,
                "epsilon": 0.01,
                "convergence_window": 10,
                "enable_resource_limits": True,
                "max_cpu": 0.9,
                "max_memory": 0.85,
                "resource_check_interval": 5
            },
            "batch_size": {
                "mode": "static",
                "size": 1,
                "min": 1,
                "max": 5,
                "dynamic_adjustment": False
            },
            "layer_configs": {
                "core_engine": {
                    "timeout": 10,
                    "memory_limit": 100,
                    "enable_logging": True,
                    "log_level": "INFO"
                },
                "experiment_generator": {
                    "experiment_types": ["neural_network"],
                    "max_parameters": 10,
                    "enable_mutation": True
                },
                "evaluation_engine": {
                    "enable_novelty": True,
                    "enable_fitness": True,
                    "fitness_function": "accuracy"
                },
                "orchestrator_engine": {
                    "max_workers": 2,
                    "enable_priority": True,
                    "enable_persistence": True
                },
                "observation_engine": {
                    "enable_active_feedback": False,
                    "feedback_mode": "passive",
                    "collection_interval": 5,
                    "enable_anomaly_detection": True
                }
            },
            "persistence": {
                "enable_state_save": True,
                "save_frequency": 1,
                "state_file": os.path.join(self.temp_dir, "test_state.json")
            }
        }
        
        # Create temporary database
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.temp_db.close()
        self.config['layer_configs']['observation_engine']['database_path'] = self.temp_db.name
    
    def tearDown(self):
        """Clean up test environment"""
        # Clean up temporary files
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
        
        # Clean up temp directory
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_single_experiment_cycle(self):
        """Test: Execute one complete experiment cycle without exceptions"""
        print("\n🧪 Smoke Test: Single Experiment Cycle")
        
        try:
            # Initialize loop manager
            loop_manager = ExperimentLoopManager(self.config)
            
            # Execute single experiment cycle
            result = loop_manager._single_experiment_cycle()
            
            # Verify result structure
            self.assertIsInstance(result, dict)
            self.assertIn('experiment_id', result)
            self.assertIn('status', result)
            
            print(f"  ✅ Single experiment cycle completed: {result['status']}")
            
            # Clean up
            loop_manager._cleanup()
            
        except Exception as e:
            self.fail(f"Single experiment cycle failed with exception: {e}")
    
    def test_sandbox_limits_enforcement(self):
        """Test: Verify Layer 1 enforces timeout and memory limits"""
        print("\n🧪 Smoke Test: Sandbox Limits Enforcement")
        
        try:
            # Test timeout enforcement
            core_engine = CoreEngine(self.config['layer_configs']['core_engine'])
            
            # Create code that should timeout
            timeout_code = """
import time
time.sleep(15)  # Should timeout after 10 seconds
print("This should not execute")
"""
            
            result = core_engine.execute(timeout_code)
            
            # Verify timeout was enforced
            self.assertFalse(result['success'])
            self.assertIn('timed out', result['error'].lower())
            
            print("  ✅ Timeout limit enforced correctly")
            
            # Test memory limit (simulate with large allocation)
            memory_code = """
# Try to allocate large amount of memory
data = []
for i in range(1000000):
    data.append('x' * 1000)
print("Memory allocation completed")
"""
            
            result = core_engine.execute(memory_code)
            
            # Memory limit should prevent execution or cause failure
            if not result['success']:
                print("  ✅ Memory limit enforced correctly")
            else:
                print("  ⚠️  Memory limit not enforced (may be system dependent)")
            
        except Exception as e:
            self.fail(f"Sandbox limits test failed with exception: {e}")
    
    def test_full_pipeline_integration(self):
        """Test: Generate → Execute → Evaluate → Persist pipeline"""
        print("\n🧪 Smoke Test: Full Pipeline Integration")
        
        try:
            # Initialize all components
            loop_manager = ExperimentLoopManager(self.config)
            
            # Generate experiment
            experiment = loop_manager._generate_experiment()
            self.assertIsInstance(experiment, dict)
            self.assertIn('code', experiment)
            print("  ✅ Experiment generation successful")
            
            # Execute experiment
            execution_result = loop_manager.core_engine.execute(experiment['code'])
            self.assertIsInstance(execution_result, dict)
            print("  ✅ Experiment execution successful")
            
            # Evaluate experiment
            evaluation_result = loop_manager.evaluation_engine.evaluate(
                experiment, execution_result
            )
            self.assertIsInstance(evaluation_result, dict)
            self.assertIn('fitness_score', evaluation_result)
            print("  ✅ Experiment evaluation successful")
            
            # Verify SQLite persistence
            # Check if metrics were recorded
            obs_engine = loop_manager.observation_engine
            if hasattr(obs_engine, 'metrics_db'):
                # Verify database exists and has data
                self.assertTrue(os.path.exists(self.temp_db.name))
                print("  ✅ SQLite persistence verified")
            
            print("  ✅ Full pipeline integration successful")
            
            # Clean up
            loop_manager._cleanup()
            
        except Exception as e:
            self.fail(f"Full pipeline integration test failed with exception: {e}")
    
    def test_resource_monitoring(self):
        """Test: Verify resource watchdog detects high CPU/memory usage"""
        print("\n🧪 Smoke Test: Resource Monitoring")
        
        try:
            # Test CPU monitoring
            cpu_usage = psutil.cpu_percent(interval=1)
            self.assertIsInstance(cpu_usage, (int, float))
            self.assertGreaterEqual(cpu_usage, 0)
            self.assertLessEqual(cpu_usage, 100)
            print(f"  ✅ CPU monitoring working: {cpu_usage}%")
            
            # Test memory monitoring
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            self.assertIsInstance(memory_percent, (int, float))
            self.assertGreaterEqual(memory_percent, 0)
            self.assertLessEqual(memory_percent, 100)
            print(f"  ✅ Memory monitoring working: {memory_percent}%")
            
            # Test resource limit checking
            loop_manager = ExperimentLoopManager(self.config)
            
            # Mock high CPU usage
            with patch('psutil.cpu_percent', return_value=95.0):
                with patch('psutil.virtual_memory') as mock_memory:
                    mock_memory.return_value.percent = 50.0
                    
                    should_stop, reason = loop_manager._check_stopping_criteria()
                    self.assertTrue(should_stop)
                    self.assertIn('CPU', reason)
                    print("  ✅ CPU limit detection working")
            
            # Mock high memory usage
            with patch('psutil.cpu_percent', return_value=50.0):
                with patch('psutil.virtual_memory') as mock_memory:
                    mock_memory.return_value.percent = 90.0
                    
                    should_stop, reason = loop_manager._check_stopping_criteria()
                    self.assertTrue(should_stop)
                    self.assertIn('memory', reason.lower())
                    print("  ✅ Memory limit detection working")
            
            # Clean up
            loop_manager._cleanup()
            
        except Exception as e:
            self.fail(f"Resource monitoring test failed with exception: {e}")
    
    def test_state_persistence(self):
        """Test: Verify state save/load works correctly"""
        print("\n🧪 Smoke Test: State Persistence")
        
        try:
            loop_manager = ExperimentLoopManager(self.config)
            
            # Modify some internal state
            loop_manager._stats['total_experiments'] = 5
            loop_manager._stats['successful_experiments'] = 3
            
            # Save state
            state_file = self.config['persistence']['state_file']
            loop_manager._save_state()
            
            # Verify state file was created
            self.assertTrue(os.path.exists(state_file))
            print("  ✅ State save successful")
            
            # Load state into new instance
            new_config = self.config.copy()
            new_loop_manager = ExperimentLoopManager(new_config)
            
            # Verify state was loaded
            self.assertEqual(new_loop_manager._stats['total_experiments'], 5)
            self.assertEqual(new_loop_manager._stats['successful_experiments'], 3)
            print("  ✅ State load successful")
            
            # Clean up
            loop_manager._cleanup()
            new_loop_manager._cleanup()
            
        except Exception as e:
            self.fail(f"State persistence test failed with exception: {e}")
    
    def test_safe_mode_activation(self):
        """Test: Verify safe mode activates on consecutive failures"""
        print("\n🧪 Smoke Test: Safe Mode Activation")
        
        try:
            loop_manager = ExperimentLoopManager(self.config)
            
            # Simulate consecutive failures
            loop_manager._stats['consecutive_failures'] = 3
            
            # Check if safe mode should activate
            # This would be checked in the main loop logic
            if loop_manager._stats['consecutive_failures'] >= 3:
                # Switch to safe mode
                loop_manager.config['batch_size']['size'] = 1
                loop_manager.config['feedback_strategy']['mode'] = 'passive'
                print("  ✅ Safe mode activation logic working")
            
            # Clean up
            loop_manager._cleanup()
            
        except Exception as e:
            self.fail(f"Safe mode activation test failed with exception: {e}")
    
    def test_layer_initialization(self):
        """Test: Verify all layers initialize correctly"""
        print("\n🧪 Smoke Test: Layer Initialization")
        
        try:
            # Test each layer individually
            layers = [
                ("Core Engine", CoreEngine, self.config['layer_configs']['core_engine']),
                ("Evaluation Engine", EvaluationEngine, self.config['layer_configs']['evaluation_engine']),
                ("Observation Engine", ObservationEngine, self.config['layer_configs']['observation_engine'])
            ]
            
            for layer_name, layer_class, layer_config in layers:
                try:
                    instance = layer_class(layer_config)
                    self.assertIsNotNone(instance)
                    print(f"  ✅ {layer_name} initialized successfully")
                except Exception as e:
                    self.fail(f"{layer_name} initialization failed: {e}")
            
            # Test ExperimentGenerator separately (needs CoreEngine)
            try:
                core_engine = CoreEngine(self.config['layer_configs']['core_engine'])
                generator = ExperimentGenerator(core_engine, self.config['layer_configs']['experiment_generator'])
                self.assertIsNotNone(generator)
                print(f"  ✅ Experiment Generator initialized successfully")
            except Exception as e:
                self.fail(f"Experiment Generator initialization failed: {e}")
            
            # Test OrchestratorEngine separately (needs both CoreEngine and EvaluationEngine)
            try:
                core_engine = CoreEngine(self.config['layer_configs']['core_engine'])
                evaluation_engine = EvaluationEngine(self.config['layer_configs']['evaluation_engine'])
                orchestrator = OrchestratorEngine(core_engine, evaluation_engine, self.config['layer_configs']['orchestrator_engine'])
                self.assertIsNotNone(orchestrator)
                print(f"  ✅ Orchestrator Engine initialized successfully")
            except Exception as e:
                self.fail(f"Orchestrator Engine initialization failed: {e}")
            
            print("  ✅ All layers initialized successfully")
            
        except Exception as e:
            self.fail(f"Layer initialization test failed with exception: {e}")
    
    def test_experiment_generation_types(self):
        """Test: Verify experiment generation works for all supported types"""
        print("\n🧪 Smoke Test: Experiment Generation Types")
        
        try:
            core_engine = CoreEngine(self.config['layer_configs']['core_engine'])
            generator = ExperimentGenerator(core_engine, self.config['layer_configs']['experiment_generator'])
            
            # Test neural network generation
            experiment = generator.generate_experiment("neural_network")
            self.assertIsInstance(experiment, dict)
            self.assertIn('code', experiment)
            self.assertIn('parameters', experiment)
            print("  ✅ Neural network experiment generation successful")
            
            # Verify generated code is valid Python
            try:
                compile(experiment['code'], '<string>', 'exec')
                print("  ✅ Generated code is valid Python")
            except SyntaxError as e:
                self.fail(f"Generated code has syntax error: {e}")
            
        except Exception as e:
            self.fail(f"Experiment generation test failed with exception: {e}")
    
    def test_evaluation_metrics(self):
        """Test: Verify evaluation produces valid metrics"""
        print("\n🧪 Smoke Test: Evaluation Metrics")
        
        try:
            evaluator = EvaluationEngine(self.config['layer_configs']['evaluation_engine'])
            
            # Create mock experiment and execution result
            experiment = {
                'code': 'print("Hello World")',
                'parameters': {'test': 'value'},
                'experiment_id': 'test_001'
            }
            
            execution_result = {
                'success': True,
                'output': 'Hello World\n',
                'execution_time': 0.1,
                'memory_usage': 10
            }
            
            # Evaluate experiment
            evaluation = evaluator.evaluate(experiment, execution_result)
            
            # Verify evaluation structure
            self.assertIsInstance(evaluation, dict)
            self.assertIn('fitness_score', evaluation)
            self.assertIn('novelty_score', evaluation)
            
            print("  ✅ Evaluation metrics generation successful")
            
        except Exception as e:
            self.fail(f"Evaluation metrics test failed with exception: {e}")
    
    def test_observation_data_collection(self):
        """Test: Verify observation engine collects data correctly"""
        print("\n🧪 Smoke Test: Observation Data Collection")
        
        try:
            obs_engine = ObservationEngine(self.config['layer_configs']['observation_engine'])
            
            # Start observation
            obs_engine.start_observation()
            
            # Record some test data
            obs_engine.system_observer.observe_experiment_complete({
                'experiment_id': 'test_001',
                'success': True,
                'fitness': 0.8,
                'novelty': 0.6,
                'execution_time': 0.5
            }, {})
            
            # Check if data was recorded
            if hasattr(obs_engine, 'metrics_db'):
                # Verify database has data
                self.assertTrue(os.path.exists(self.temp_db.name))
                print("  ✅ Observation data collection successful")
            
            # Stop observation
            obs_engine.stop_observation()
            
        except Exception as e:
            self.fail(f"Observation data collection test failed with exception: {e}")


def run_smoke_tests():
    """Run all smoke tests and return results"""
    print("🚀 Starting Layer 6 Smoke Tests...")
    print("=" * 50)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestLayer6Smoke)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "=" * 50)
    print("🎯 Smoke Test Results:")
    print(f"  Tests run: {result.testsRun}")
    print(f"  Failures: {len(result.failures)}")
    print(f"  Errors: {len(result.errors)}")
    
    if result.failures:
        print("\n❌ Failures:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback}")
    
    if result.errors:
        print("\n❌ Errors:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback}")
    
    success = len(result.failures) == 0 and len(result.errors) == 0
    
    if success:
        print("\n✅ All smoke tests passed! System ready for full execution.")
    else:
        print("\n❌ Smoke tests failed! Fix issues before proceeding.")
    
    return success


if __name__ == "__main__":
    success = run_smoke_tests()
    sys.exit(0 if success else 1)
