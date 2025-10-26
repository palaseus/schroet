"""
ExperimentGenerator API for Layer 2 Experiment Generator

This module provides the main API for Layer 2, integrating all components:
- TemplateGenerator for experiment skeletons
- ParameterRandomizer for randomized parameters
- MutationEngine for experiment mutations
- Integration with Layer 1 CoreEngine for execution

Key Features:
- Unified API for experiment generation
- Integration with Layer 1 sandbox execution
- Structured experiment objects for Layer 3 consumption
- Comprehensive logging and metadata tracking
- Batch experiment generation and execution
"""

import os
import sys
import uuid
import json
import time
from typing import Dict, List, Any, Optional, Union
from datetime import datetime

# Add the project root to the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from experiment_generator.template_generator import TemplateGenerator
from experiment_generator.parameter_randomizer import ParameterRandomizer
from experiment_generator.mutation_engine import MutationEngine
from core.engine import CoreEngine


class ExperimentGenerator:
    """
    Main API for Layer 2 Experiment Generator.
    
    This class integrates all Layer 2 components to provide a unified interface
    for generating, mutating, and executing AI experiments. It serves as the
    bridge between Layer 1 (Core Engine) and Layer 3 (Evaluation & Feedback).
    """
    
    def __init__(self, core_engine: CoreEngine, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the ExperimentGenerator.
        
        Args:
            core_engine (CoreEngine): Reference to Layer 1 CoreEngine
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.core_engine = core_engine
        self.config = config or {}
        
        # Initialize components
        self.template_generator = TemplateGenerator()
        self.parameter_randomizer = ParameterRandomizer()
        self.mutation_engine = MutationEngine()
        
        # Generation statistics
        self.generation_stats = {
            'total_generated': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'mutations_performed': 0,
            'start_time': datetime.now().isoformat()
        }
        
        # Experiment registry
        self.experiment_registry = {}
        
        # Default configuration
        self.default_config = {
            'max_experiments_per_batch': 10,
            'default_timeout': 30,
            'default_memory_limit_mb': 100,
            'enable_execution': True,
            'enable_validation': True,
            'log_generation': True
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Initialize logger
        self.logger = self.core_engine.logger
    
    def generate_experiment(self, experiment_type: str, constraints: Optional[Dict[str, Any]] = None,
                          experiment_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate a complete experiment with code, parameters, and metadata.
        
        Args:
            experiment_type (str): Type of experiment ('neural_network', 'agent', 'simulation')
            constraints (Dict[str, Any], optional): Parameter constraints
            experiment_id (str, optional): Custom experiment ID
            
        Returns:
            Dict[str, Any]: Structured experiment object
        """
        if experiment_id is None:
            experiment_id = str(uuid.uuid4())
        
        start_time = time.time()
        
        try:
            # Generate parameters
            parameters = self.parameter_randomizer.generate_parameter_set(experiment_type, constraints)
            
            # Generate template based on experiment type
            if experiment_type.lower() in ['neural_network', 'neural_networks']:
                code = self._generate_neural_network_code(parameters)
            elif experiment_type.lower() in ['agent', 'agents']:
                code = self._generate_agent_code(parameters)
            elif experiment_type.lower() in ['simulation', 'simulations']:
                code = self._generate_simulation_code(parameters)
            else:
                raise ValueError(f"Unsupported experiment type: {experiment_type}")
            
            # Create experiment object
            experiment = {
                'experiment_id': experiment_id,
                'experiment_type': experiment_type,
                'code': code,
                'parameters': parameters,
                'metadata': {
                    'framework': parameters.get('framework', 'unknown'),
                    'template_version': '1.0',
                    'generation_timestamp': datetime.now().isoformat(),
                    'generation_time': time.time() - start_time,
                    'constraints_used': constraints or {}
                },
                'execution_result': None
            }
            
            # Execute experiment if enabled
            if self.config['enable_execution']:
                execution_result = self._execute_experiment(experiment)
                experiment['execution_result'] = execution_result
                
                if execution_result['success']:
                    self.generation_stats['successful_executions'] += 1
                else:
                    self.generation_stats['failed_executions'] += 1
            
            # Register experiment
            self.experiment_registry[experiment_id] = experiment
            self.generation_stats['total_generated'] += 1
            
            # Log generation
            if self.config['log_generation']:
                self.logger.log_system_event('EXPERIMENT_GENERATED', f"Generated experiment {experiment_id} of type {experiment_type}")
            
            return experiment
            
        except Exception as e:
            error_msg = f"Failed to generate experiment {experiment_id}: {str(e)}"
            self.logger.log_error('EXPERIMENT_GENERATION_ERROR', error_msg)
            
            return {
                'experiment_id': experiment_id,
                'experiment_type': experiment_type,
                'code': '',
                'parameters': {},
                'metadata': {
                    'framework': 'unknown',
                    'template_version': '1.0',
                    'generation_timestamp': datetime.now().isoformat(),
                    'generation_time': time.time() - start_time,
                    'error': str(e)
                },
                'execution_result': {
                    'success': False,
                    'error': str(e),
                    'output': '',
                    'metrics': {},
                    'execution_time': 0
                }
            }
    
    def _generate_neural_network_code(self, parameters: Dict[str, Any]) -> str:
        """Generate neural network experiment code."""
        framework = parameters.get('framework', 'pytorch')
        layers = parameters.get('layers', [10, 5, 2])
        activation = parameters.get('activation', 'relu')
        
        return self.template_generator.generate_neural_network_template(framework, layers, activation)
    
    def _generate_agent_code(self, parameters: Dict[str, Any]) -> str:
        """Generate agent experiment code."""
        decision_strategy = parameters.get('decision_strategy', 'if_then')
        
        if decision_strategy == 'if_then':
            return self.template_generator.generate_rule_based_agent_template('if_then', parameters)
        elif decision_strategy == 'threshold':
            return self.template_generator.generate_rule_based_agent_template('threshold', parameters)
        elif decision_strategy == 'decision_tree':
            return self.template_generator.generate_rule_based_agent_template('decision_tree', parameters)
        else:
            return self.template_generator.generate_rule_based_agent_template('if_then', parameters)
    
    def _generate_simulation_code(self, parameters: Dict[str, Any]) -> str:
        """Generate simulation experiment code."""
        simulation_type = parameters.get('simulation_type', 'cellular_automata')
        
        if simulation_type == 'cellular_automata':
            return self.template_generator.generate_simulation_template('cellular_automata', parameters)
        elif simulation_type == 'predator_prey':
            return self.template_generator.generate_simulation_template('predator_prey', parameters)
        elif simulation_type == 'game_of_life':
            return self.template_generator.generate_simulation_template('game_of_life', parameters)
        else:
            return self.template_generator.generate_simulation_template('cellular_automata', parameters)
    
    def mutate_experiment(self, experiment: Dict[str, Any], mutation_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Mutate an existing experiment.
        
        Args:
            experiment (Dict[str, Any]): Original experiment object
            mutation_config (Dict[str, Any], optional): Mutation configuration
            
        Returns:
            Dict[str, Any]: Mutated experiment object
        """
        experiment_id = experiment['experiment_id']
        mutated_id = f"{experiment_id}_mutated_{int(time.time())}"
        
        try:
            # Generate mutation configuration if not provided
            if mutation_config is None:
                mutation_config = self.mutation_engine.generate_mutation_config(
                    experiment['experiment_type'], 
                    mutation_intensity=0.1
                )
            
            # Mutate parameters
            mutated_parameters = self.mutation_engine.mutate_parameters(
                experiment['parameters'],
                mutation_rate=0.1,
                mutation_scale=0.1
            )
            
            # Mutate code
            mutated_code = self.mutation_engine.mutate_experiment_code(
                experiment['code'],
                mutation_config
            )
            
            # Create mutated experiment
            mutated_experiment = {
                'experiment_id': mutated_id,
                'experiment_type': experiment['experiment_type'],
                'code': mutated_code,
                'parameters': mutated_parameters,
                'metadata': {
                    'framework': mutated_parameters.get('framework', 'unknown'),
                    'template_version': '1.0',
                    'generation_timestamp': datetime.now().isoformat(),
                    'generation_time': 0,
                    'parent_experiment_id': experiment_id,
                    'mutation_config': mutation_config
                },
                'execution_result': None
            }
            
            # Execute mutated experiment if enabled
            if self.config['enable_execution']:
                execution_result = self._execute_experiment(mutated_experiment)
                mutated_experiment['execution_result'] = execution_result
                
                if execution_result['success']:
                    self.generation_stats['successful_executions'] += 1
                else:
                    self.generation_stats['failed_executions'] += 1
            
            # Register mutated experiment
            self.experiment_registry[mutated_id] = mutated_experiment
            self.generation_stats['mutations_performed'] += 1
            
            # Log mutation
            if self.config['log_generation']:
                self.logger.log_system_event('EXPERIMENT_MUTATED', f"Mutated experiment {experiment_id} -> {mutated_id}")
            
            return mutated_experiment
            
        except Exception as e:
            error_msg = f"Failed to mutate experiment {experiment_id}: {str(e)}"
            self.logger.log_error('EXPERIMENT_GENERATION_ERROR', error_msg)
            
            return {
                'experiment_id': mutated_id,
                'experiment_type': experiment['experiment_type'],
                'code': '',
                'parameters': {},
                'metadata': {
                    'framework': 'unknown',
                    'template_version': '1.0',
                    'generation_timestamp': datetime.now().isoformat(),
                    'generation_time': 0,
                    'parent_experiment_id': experiment_id,
                    'error': str(e)
                },
                'execution_result': {
                    'success': False,
                    'error': str(e),
                    'output': '',
                    'metrics': {},
                    'execution_time': 0
                }
            }
    
    def validate_experiment(self, experiment: Dict[str, Any]) -> bool:
        """
        Validate that an experiment can execute successfully.
        
        Args:
            experiment (Dict[str, Any]): Experiment object to validate
            
        Returns:
            bool: True if experiment is valid and executable
        """
        try:
            # Check if experiment has code
            if not experiment.get('code'):
                return False
            
            # Validate mutation if it's a mutated experiment
            if 'parent_experiment_id' in experiment.get('metadata', {}):
                original_code = self.experiment_registry.get(
                    experiment['metadata']['parent_experiment_id'], {}
                ).get('code', '')
                
                if original_code and not self.mutation_engine.validate_mutation(original_code, experiment['code']):
                    return False
            
            # Execute experiment to validate
            if self.config['enable_validation']:
                execution_result = self._execute_experiment(experiment)
                return execution_result['success']
            
            return True
            
        except Exception as e:
            self.logger.log_error('VALIDATION_ERROR', f"Validation failed for experiment {experiment.get('experiment_id', 'unknown')}: {str(e)}")
            return False
    
    def _execute_experiment(self, experiment: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute an experiment in Layer 1 sandbox.
        
        Args:
            experiment (Dict[str, Any]): Experiment object to execute
            
        Returns:
            Dict[str, Any]: Execution result
        """
        start_time = time.time()
        
        try:
            # Execute experiment code
            result = self.core_engine.execute(experiment['code'])
            
            execution_time = time.time() - start_time
            
            # Extract metrics from output
            metrics = self._extract_metrics(result['output'])
            
            return {
                'success': result['success'],
                'output': result['output'],
                'metrics': metrics,
                'execution_time': execution_time,
                'error': result.get('error', '')
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Execution failed for experiment {experiment['experiment_id']}: {str(e)}"
            self.logger.log_error('EXPERIMENT_GENERATION_ERROR', error_msg)
            
            return {
                'success': False,
                'output': '',
                'metrics': {},
                'execution_time': execution_time,
                'error': str(e)
            }
    
    def _extract_metrics(self, output: str) -> Dict[str, Any]:
        """
        Extract metrics from experiment output.
        
        Args:
            output (str): Experiment output string
            
        Returns:
            Dict[str, Any]: Extracted metrics
        """
        metrics = {}
        
        try:
            # Look for Metrics dictionary in output
            if 'Metrics:' in output:
                metrics_start = output.find('Metrics:') + len('Metrics:')
                metrics_end = output.find('\n', metrics_start)
                if metrics_end == -1:
                    metrics_end = len(output)
                
                metrics_str = output[metrics_start:metrics_end].strip()
                
                # Try to parse as JSON
                try:
                    metrics = json.loads(metrics_str)
                except json.JSONDecodeError:
                    # Fallback: try to extract key-value pairs
                    metrics = self._parse_metrics_string(metrics_str)
            
            # Extract common metrics from output
            if 'Final Training Accuracy:' in output:
                try:
                    acc_line = [line for line in output.split('\n') if 'Final Training Accuracy:' in line][0]
                    accuracy = float(acc_line.split(':')[1].strip().replace('%', ''))
                    metrics['final_train_accuracy'] = accuracy
                except (IndexError, ValueError):
                    pass
            
            if 'Test Accuracy:' in output:
                try:
                    acc_line = [line for line in output.split('\n') if 'Test Accuracy:' in line][0]
                    accuracy = float(acc_line.split(':')[1].strip().replace('%', ''))
                    metrics['test_accuracy'] = accuracy
                except (IndexError, ValueError):
                    pass
            
            if 'Training Time:' in output:
                try:
                    time_line = [line for line in output.split('\n') if 'Training Time:' in line][0]
                    time_val = float(time_line.split(':')[1].strip().replace('seconds', ''))
                    metrics['training_time'] = time_val
                except (IndexError, ValueError):
                    pass
            
        except Exception as e:
            self.logger.log_error('METRICS_EXTRACTION_ERROR', f"Failed to extract metrics: {str(e)}")
        
        return metrics
    
    def _parse_metrics_string(self, metrics_str: str) -> Dict[str, Any]:
        """Parse metrics string into dictionary."""
        metrics = {}
        
        try:
            # Remove curly braces and split by commas
            clean_str = metrics_str.strip('{}')
            pairs = clean_str.split(',')
            
            for pair in pairs:
                if ':' in pair:
                    key, value = pair.split(':', 1)
                    key = key.strip().strip("'\"")
                    value = value.strip().strip("'\"")
                    
                    # Try to convert to appropriate type
                    try:
                        if value.lower() in ['true', 'false']:
                            metrics[key] = value.lower() == 'true'
                        elif '.' in value:
                            metrics[key] = float(value)
                        else:
                            metrics[key] = int(value)
                    except ValueError:
                        metrics[key] = value
        
        except Exception as e:
            self.logger.log_error('METRICS_PARSING_ERROR', f"Failed to parse metrics string: {str(e)}")
        
        return metrics
    
    def batch_generate(self, experiment_configs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate multiple experiments in batch.
        
        Args:
            experiment_configs (List[Dict[str, Any]]): List of experiment configurations
            
        Returns:
            List[Dict[str, Any]]: List of generated experiments
        """
        experiments = []
        
        for config in experiment_configs:
            experiment_type = config.get('experiment_type', 'neural_network')
            constraints = config.get('constraints', {})
            experiment_id = config.get('experiment_id')
            
            experiment = self.generate_experiment(experiment_type, constraints, experiment_id)
            experiments.append(experiment)
        
        return experiments
    
    def get_experiment_metadata(self, experiment: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract metadata from an experiment for Layer 3 consumption.
        
        Args:
            experiment (Dict[str, Any]): Experiment object
            
        Returns:
            Dict[str, Any]: Metadata dictionary
        """
        metadata = {
            'experiment_id': experiment['experiment_id'],
            'experiment_type': experiment['experiment_type'],
            'framework': experiment['metadata'].get('framework', 'unknown'),
            'generation_timestamp': experiment['metadata'].get('generation_timestamp'),
            'generation_time': experiment['metadata'].get('generation_time', 0),
            'parameters': experiment['parameters'],
            'execution_success': False,
            'metrics': {}
        }
        
        # Add execution results if available
        if experiment.get('execution_result'):
            execution_result = experiment['execution_result']
            metadata['execution_success'] = execution_result['success']
            metadata['execution_time'] = execution_result.get('execution_time', 0)
            metadata['metrics'] = execution_result.get('metrics', {})
            
            if not execution_result['success']:
                metadata['error'] = execution_result.get('error', 'Unknown error')
        
        return metadata
    
    def get_generation_statistics(self) -> Dict[str, Any]:
        """
        Get generation statistics.
        
        Returns:
            Dict[str, Any]: Statistics dictionary
        """
        current_time = datetime.now().isoformat()
        uptime = (datetime.fromisoformat(current_time) - 
                 datetime.fromisoformat(self.generation_stats['start_time'])).total_seconds()
        
        stats = self.generation_stats.copy()
        stats['uptime_seconds'] = uptime
        stats['success_rate'] = (stats['successful_executions'] / 
                               max(1, stats['successful_executions'] + stats['failed_executions'])) * 100
        stats['experiments_in_registry'] = len(self.experiment_registry)
        
        return stats
    
    def get_experiment(self, experiment_id: str) -> Optional[Dict[str, Any]]:
        """
        Get an experiment by ID.
        
        Args:
            experiment_id (str): Experiment ID
            
        Returns:
            Optional[Dict[str, Any]]: Experiment object or None
        """
        return self.experiment_registry.get(experiment_id)
    
    def list_experiments(self, experiment_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List all experiments, optionally filtered by type.
        
        Args:
            experiment_type (str, optional): Filter by experiment type
            
        Returns:
            List[Dict[str, Any]]: List of experiment metadata
        """
        experiments = []
        
        for experiment in self.experiment_registry.values():
            if experiment_type is None or experiment['experiment_type'] == experiment_type:
                metadata = self.get_experiment_metadata(experiment)
                experiments.append(metadata)
        
        return experiments
    
    def clear_registry(self):
        """Clear the experiment registry."""
        self.experiment_registry.clear()
        self.logger.log_system_event('REGISTRY_CLEARED', "Experiment registry cleared")
    
    def export_experiment(self, experiment_id: str, filepath: str) -> bool:
        """
        Export an experiment to a file.
        
        Args:
            experiment_id (str): Experiment ID
            filepath (str): Output file path
            
        Returns:
            bool: True if export successful
        """
        try:
            experiment = self.get_experiment(experiment_id)
            if not experiment:
                return False
            
            with open(filepath, 'w') as f:
                json.dump(experiment, f, indent=2)
            
            self.logger.log_system_event('EXPERIMENT_EXPORTED', f"Exported experiment {experiment_id} to {filepath}")
            return True
            
        except Exception as e:
            self.logger.log_error('EXPORT_ERROR', f"Failed to export experiment {experiment_id}: {str(e)}")
            return False
    
    def import_experiment(self, filepath: str) -> Optional[str]:
        """
        Import an experiment from a file.
        
        Args:
            filepath (str): Input file path
            
        Returns:
            Optional[str]: Experiment ID if import successful
        """
        try:
            with open(filepath, 'r') as f:
                experiment = json.load(f)
            
            experiment_id = experiment['experiment_id']
            self.experiment_registry[experiment_id] = experiment
            
            self.logger.log_system_event('EXPERIMENT_IMPORTED', f"Imported experiment {experiment_id} from {filepath}")
            return experiment_id
            
        except Exception as e:
            self.logger.log_error('IMPORT_ERROR', f"Failed to import experiment from {filepath}: {str(e)}")
            return None
