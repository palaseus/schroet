"""
MutationEngine Module for Layer 2 Experiment Generator

This module provides functionality to mutate existing experiments for iterative
improvement and exploration. It supports parameter mutations, code structure
modifications, and crossover operations between experiments.

Key Features:
- Parameter mutation with different strategies (gaussian, uniform, discrete)
- Code structure mutations (add/remove layers, modify hyperparameters)
- Crossover operations to combine two experiments
- Safety validation to ensure mutated experiments still work in Layer 1 sandbox
- Support for different experiment types (neural networks, agents, simulations)
"""

import random
import re
import ast
import math
from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime


class MutationEngine:
    """
    Handles mutation operations on existing experiments.
    
    This class provides methods to modify experiment parameters, code structure,
    and combine experiments through crossover operations. All mutations are
    validated to ensure they produce executable code.
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize the MutationEngine.
        
        Args:
            seed (int, optional): Random seed for reproducible mutations
        """
        if seed is not None:
            random.seed(seed)
        
        self.mutation_timestamp = datetime.now().isoformat()
        
        # Mutation strategies
        self.mutation_strategies = {
            'gaussian': self._gaussian_mutation,
            'uniform': self._uniform_mutation,
            'discrete': self._discrete_mutation,
            'adaptive': self._adaptive_mutation
        }
        
        # Default mutation parameters
        self.default_mutation_params = {
            'neural_networks': {
                'learning_rate': {'min': 0.001, 'max': 0.1, 'strategy': 'gaussian'},
                'batch_size': {'choices': [8, 16, 32, 64], 'strategy': 'discrete'},
                'epochs': {'min': 5, 'max': 100, 'strategy': 'uniform'},
                'layer_sizes': {'min': 2, 'max': 50, 'strategy': 'uniform'},
                'activation': {'choices': ['relu', 'sigmoid', 'tanh'], 'strategy': 'discrete'}
            },
            'agents': {
                'thresholds': {'min': 0.1, 'max': 0.9, 'strategy': 'gaussian'},
                'num_rules': {'min': 1, 'max': 10, 'strategy': 'uniform'},
                'max_steps': {'min': 10, 'max': 200, 'strategy': 'uniform'},
                'exploration_rate': {'min': 0.01, 'max': 0.5, 'strategy': 'gaussian'}
            },
            'simulations': {
                'grid_size': {'min': 5, 'max': 50, 'strategy': 'uniform'},
                'generations': {'min': 10, 'max': 200, 'strategy': 'uniform'},
                'steps': {'min': 20, 'max': 500, 'strategy': 'uniform'},
                'population_density': {'min': 0.1, 'max': 0.9, 'strategy': 'gaussian'}
            }
        }
    
    def mutate_parameters(self, params: Dict[str, Any], mutation_rate: float = 0.1, 
                         mutation_scale: float = 0.1, strategy: str = 'gaussian') -> Dict[str, Any]:
        """
        Mutate parameters using specified strategy.
        
        Args:
            params (Dict[str, Any]): Original parameters
            mutation_rate (float): Probability of mutating each parameter
            mutation_scale (float): Scale of mutation (0.0 to 1.0)
            strategy (str): Mutation strategy ('gaussian', 'uniform', 'discrete', 'adaptive')
            
        Returns:
            Dict[str, Any]: Mutated parameters
        """
        mutated_params = params.copy()
        
        if strategy not in self.mutation_strategies:
            strategy = 'gaussian'
        
        mutation_func = self.mutation_strategies[strategy]
        
        for key, value in params.items():
            if random.random() < mutation_rate:
                mutated_params[key] = mutation_func(value, mutation_scale, key)
        
        return mutated_params
    
    def _gaussian_mutation(self, value: Any, scale: float, param_name: str) -> Any:
        """Apply Gaussian mutation to a parameter."""
        if isinstance(value, (int, float)):
            # Add Gaussian noise
            noise = random.gauss(0, scale * abs(value))
            if isinstance(value, int):
                return max(1, int(value + noise))
            else:
                return max(0.001, value + noise)
        elif isinstance(value, list) and len(value) > 0:
            # Mutate list elements
            mutated_list = []
            for item in value:
                if isinstance(item, (int, float)):
                    noise = random.gauss(0, scale * abs(item))
                    if isinstance(item, int):
                        mutated_list.append(max(1, int(item + noise)))
                    else:
                        mutated_list.append(max(0.001, item + noise))
                else:
                    mutated_list.append(item)
            return mutated_list
        else:
            return value
    
    def _uniform_mutation(self, value: Any, scale: float, param_name: str) -> Any:
        """Apply uniform mutation to a parameter."""
        if isinstance(value, (int, float)):
            # Uniform random change
            change = random.uniform(-scale * abs(value), scale * abs(value))
            if isinstance(value, int):
                return max(1, int(value + change))
            else:
                return max(0.001, value + change)
        elif isinstance(value, list) and len(value) > 0:
            # Mutate list elements uniformly
            mutated_list = []
            for item in value:
                if isinstance(item, (int, float)):
                    change = random.uniform(-scale * abs(item), scale * abs(item))
                    if isinstance(item, int):
                        mutated_list.append(max(1, int(item + change)))
                    else:
                        mutated_list.append(max(0.001, item + change))
                else:
                    mutated_list.append(item)
            return mutated_list
        else:
            return value
    
    def _discrete_mutation(self, value: Any, scale: float, param_name: str) -> Any:
        """Apply discrete mutation to a parameter."""
        # Get parameter constraints
        constraints = self._get_parameter_constraints(param_name)
        
        if constraints and 'choices' in constraints:
            # Choose from discrete options
            choices = constraints['choices']
            if value in choices:
                # Choose a different value
                other_choices = [c for c in choices if c != value]
                if other_choices:
                    return random.choice(other_choices)
            return random.choice(choices)
        else:
            # Fall back to uniform mutation for continuous parameters
            return self._uniform_mutation(value, scale, param_name)
    
    def _adaptive_mutation(self, value: Any, scale: float, param_name: str) -> Any:
        """Apply adaptive mutation based on parameter type."""
        constraints = self._get_parameter_constraints(param_name)
        
        if constraints and 'choices' in constraints:
            return self._discrete_mutation(value, scale, param_name)
        elif isinstance(value, (int, float)):
            return self._gaussian_mutation(value, scale, param_name)
        else:
            return value
    
    def _get_parameter_constraints(self, param_name: str) -> Optional[Dict[str, Any]]:
        """Get constraints for a specific parameter."""
        for exp_type, constraints in self.default_mutation_params.items():
            if param_name in constraints:
                return constraints[param_name]
        return None
    
    def crossover_parameters(self, params1: Dict[str, Any], params2: Dict[str, Any], 
                           crossover_rate: float = 0.5) -> Dict[str, Any]:
        """
        Combine two parameter sets through crossover.
        
        Args:
            params1 (Dict[str, Any]): First parameter set
            params2 (Dict[str, Any]): Second parameter set
            crossover_rate (float): Probability of taking from params2
            
        Returns:
            Dict[str, Any]: Combined parameter set
        """
        combined_params = {}
        
        # Get all unique keys
        all_keys = set(params1.keys()) | set(params2.keys())
        
        for key in all_keys:
            if random.random() < crossover_rate:
                # Take from params2 if available
                combined_params[key] = params2.get(key, params1.get(key))
            else:
                # Take from params1 if available
                combined_params[key] = params1.get(key, params2.get(key))
        
        return combined_params
    
    def add_layer(self, experiment_code: str, layer_size: Optional[int] = None) -> str:
        """
        Add a layer to a neural network experiment.
        
        Args:
            experiment_code (str): Original experiment code
            layer_size (int, optional): Size of the new layer
            
        Returns:
            str: Modified experiment code
        """
        # Find layer definition in the code - look for SimpleNeuralNetwork([...])
        layer_pattern = r'SimpleNeuralNetwork\(\[([^\]]+)\]\)'
        match = re.search(layer_pattern, experiment_code)
        
        if not match:
            return experiment_code
        
        layers_str = match.group(1)
        layers = [int(x.strip()) for x in layers_str.split(',')]
        
        # Add new layer
        if layer_size is None:
            # Random size between existing layers
            if len(layers) > 1:
                layer_size = random.randint(min(layers[:-1]), max(layers[:-1]))
            else:
                layer_size = random.randint(2, 20)
        
        # Insert before the last layer (output layer)
        layers.insert(-1, layer_size)
        
        # Replace in code
        new_layers_str = ', '.join(map(str, layers))
        modified_code = re.sub(layer_pattern, f'SimpleNeuralNetwork([{new_layers_str}])', experiment_code)
        
        # Also update the architecture print statement
        arch_pattern = r'Architecture: ([^\n"]+)'
        arch_match = re.search(arch_pattern, modified_code)
        if arch_match:
            new_arch = ', '.join(map(str, layers))
            modified_code = re.sub(arch_pattern, f'Architecture: {new_arch}', modified_code)
        
        return modified_code
    
    def remove_layer(self, experiment_code: str) -> str:
        """
        Remove a layer from a neural network experiment.
        
        Args:
            experiment_code (str): Original experiment code
            
        Returns:
            str: Modified experiment code
        """
        # Find layer definition in the code - look for SimpleNeuralNetwork([...])
        layer_pattern = r'SimpleNeuralNetwork\(\[([^\]]+)\]\)'
        match = re.search(layer_pattern, experiment_code)
        
        if not match:
            return experiment_code
        
        layers_str = match.group(1)
        layers = [int(x.strip()) for x in layers_str.split(',')]
        
        # Don't remove if only 2 layers (input and output)
        if len(layers) <= 2:
            return experiment_code
        
        # Remove a random hidden layer (not input or output)
        if len(layers) > 2:
            remove_idx = random.randint(1, len(layers) - 2)
            layers.pop(remove_idx)
        
        # Replace in code
        new_layers_str = ', '.join(map(str, layers))
        modified_code = re.sub(layer_pattern, f'SimpleNeuralNetwork([{new_layers_str}])', experiment_code)
        
        # Also update the architecture print statement
        arch_pattern = r'Architecture: ([^\n"]+)'
        arch_match = re.search(arch_pattern, modified_code)
        if arch_match:
            new_arch = ', '.join(map(str, layers))
            modified_code = re.sub(arch_pattern, f'Architecture: {new_arch}', modified_code)
        
        return modified_code
    
    def modify_hyperparameter(self, experiment_code: str, param_name: str, 
                              new_value: Any) -> str:
        """
        Modify a specific hyperparameter in experiment code.
        
        Args:
            experiment_code (str): Original experiment code
            param_name (str): Name of parameter to modify
            new_value (Any): New value for the parameter
            
        Returns:
            str: Modified experiment code
        """
        # Pattern to match parameter assignments
        if isinstance(new_value, str):
            pattern = rf'{param_name}\s*=\s*["\']?[^"\']*["\']?'
            replacement = f'{param_name} = "{new_value}"'
        else:
            # More specific pattern to avoid breaking function signatures
            pattern = rf'{param_name}\s*=\s*[^\n,)]+'
            replacement = f'{param_name} = {new_value}'
        
        modified_code = re.sub(pattern, replacement, experiment_code)
        
        return modified_code
    
    def mutate_experiment_code(self, experiment_code: str, mutation_config: Dict[str, Any]) -> str:
        """
        Apply multiple mutations to experiment code.
        
        Args:
            experiment_code (str): Original experiment code
            mutation_config (Dict[str, Any]): Configuration for mutations
            
        Returns:
            str: Modified experiment code
        """
        modified_code = experiment_code
        
        # Apply parameter mutations
        if 'parameter_mutations' in mutation_config:
            for param_name, new_value in mutation_config['parameter_mutations'].items():
                modified_code = self.modify_hyperparameter(modified_code, param_name, new_value)
        
        # Apply structural mutations
        if 'add_layer' in mutation_config and mutation_config['add_layer']:
            modified_code = self.add_layer(modified_code)
        
        if 'remove_layer' in mutation_config and mutation_config['remove_layer']:
            modified_code = self.remove_layer(modified_code)
        
        return modified_code
    
    def generate_mutation_config(self, experiment_type: str, 
                                mutation_intensity: float = 0.1) -> Dict[str, Any]:
        """
        Generate a random mutation configuration.
        
        Args:
            experiment_type (str): Type of experiment ('neural_network', 'agent', 'simulation')
            mutation_intensity (float): Intensity of mutations (0.0 to 1.0)
            
        Returns:
            Dict[str, Any]: Mutation configuration
        """
        config = {
            'parameter_mutations': {},
            'add_layer': False,
            'remove_layer': False
        }
        
        if experiment_type.lower() in ['neural_network', 'neural_networks']:
            # Neural network mutations
            if random.random() < mutation_intensity:
                config['add_layer'] = True
            
            if random.random() < mutation_intensity:
                config['remove_layer'] = True
            
            # Parameter mutations
            if random.random() < mutation_intensity:
                config['parameter_mutations']['learning_rate'] = random.uniform(0.001, 0.1)
            
            if random.random() < mutation_intensity:
                config['parameter_mutations']['batch_size'] = random.choice([8, 16, 32, 64])
            
            if random.random() < mutation_intensity:
                config['parameter_mutations']['epochs'] = random.randint(5, 100)
        
        elif experiment_type.lower() in ['agent', 'agents']:
            # Agent mutations
            if random.random() < mutation_intensity:
                config['parameter_mutations']['max_steps'] = random.randint(10, 200)
            
            if random.random() < mutation_intensity:
                config['parameter_mutations']['exploration_rate'] = random.uniform(0.01, 0.5)
        
        elif experiment_type.lower() in ['simulation', 'simulations']:
            # Simulation mutations
            if random.random() < mutation_intensity:
                config['parameter_mutations']['grid_size'] = random.randint(5, 50)
            
            if random.random() < mutation_intensity:
                config['parameter_mutations']['generations'] = random.randint(10, 200)
        
        return config
    
    def validate_mutation(self, original_code: str, mutated_code: str) -> bool:
        """
        Validate that a mutation produces valid code.
        
        Args:
            original_code (str): Original experiment code
            mutated_code (str): Mutated experiment code
            
        Returns:
            bool: True if mutation is valid
        """
        try:
            # Try to parse the mutated code
            ast.parse(mutated_code)
            
            # Check that essential components are still present
            essential_patterns = [
                r'import\s+',
                r'class\s+\w+',
                r'def\s+\w+',
                r'print\s*\(',
                r'Metrics\s*='
            ]
            
            for pattern in essential_patterns:
                if not re.search(pattern, mutated_code):
                    return False
            
            return True
            
        except SyntaxError:
            return False
    
    def get_mutation_statistics(self, original_params: Dict[str, Any], 
                               mutated_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get statistics about the mutation performed.
        
        Args:
            original_params (Dict[str, Any]): Original parameters
            mutated_params (Dict[str, Any]): Mutated parameters
            
        Returns:
            Dict[str, Any]: Mutation statistics
        """
        stats = {
            'parameters_changed': 0,
            'total_parameters': len(original_params),
            'change_percentage': 0.0,
            'changes': {}
        }
        
        for key in original_params:
            if key in mutated_params:
                if original_params[key] != mutated_params[key]:
                    stats['parameters_changed'] += 1
                    stats['changes'][key] = {
                        'original': original_params[key],
                        'mutated': mutated_params[key]
                    }
        
        if stats['total_parameters'] > 0:
            stats['change_percentage'] = (stats['parameters_changed'] / stats['total_parameters']) * 100
        
        return stats
    
    def set_seed(self, seed: int):
        """
        Set the random seed for reproducible mutations.
        
        Args:
            seed (int): Random seed value
        """
        random.seed(seed)
    
    def get_available_strategies(self) -> List[str]:
        """
        Get list of available mutation strategies.
        
        Returns:
            List[str]: Available mutation strategies
        """
        return list(self.mutation_strategies.keys())
    
    def get_mutation_params(self, experiment_type: str) -> Dict[str, Any]:
        """
        Get mutation parameters for a specific experiment type.
        
        Args:
            experiment_type (str): Type of experiment
            
        Returns:
            Dict[str, Any]: Mutation parameters
        """
        # Handle different naming conventions
        type_mapping = {
            'neural_network': 'neural_networks',
            'neural_networks': 'neural_networks',
            'agent': 'agents',
            'agents': 'agents',
            'simulation': 'simulations',
            'simulations': 'simulations'
        }
        
        mapped_type = type_mapping.get(experiment_type.lower(), experiment_type.lower())
        return self.default_mutation_params.get(mapped_type, {})
