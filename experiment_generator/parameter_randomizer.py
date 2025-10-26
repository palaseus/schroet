"""
ParameterRandomizer Module for Layer 2 Experiment Generator

This module provides functionality to generate randomized parameters for
different types of AI experiments. It supports constraints, reproducibility
with seeds, and ensures parameters are within valid ranges for safe execution
in Layer 1's sandbox environment.

Key Features:
- Neural network parameter randomization (layer sizes, learning rates, activations)
- Agent parameter randomization (thresholds, rules, actions)
- Simulation parameter randomization (initial conditions, parameters)
- Constraint support (min/max values, valid choices)
- Reproducibility with seed support
- Safety validation for sandbox execution
"""

import random
import math
from typing import Dict, List, Any, Optional, Union
from datetime import datetime


class ParameterRandomizer:
    """
    Generates randomized parameters for different types of AI experiments.
    
    This class provides methods to create parameter sets that can be used
    with TemplateGenerator to create varied experiments. All parameters
    are validated to ensure they work safely in Layer 1's sandbox.
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize the ParameterRandomizer.
        
        Args:
            seed (int, optional): Random seed for reproducible parameter generation
        """
        if seed is not None:
            random.seed(seed)
        
        self.generation_timestamp = datetime.now().isoformat()
        
        # Default parameter ranges for safety
        self.default_constraints = {
            'neural_networks': {
                'layer_sizes': {'min': 2, 'max': 20},
                'num_layers': {'min': 2, 'max': 5},
                'learning_rate': {'min': 0.001, 'max': 0.1},
                'batch_size': {'min': 8, 'max': 64},
                'epochs': {'min': 5, 'max': 50},
                'activations': ['relu', 'sigmoid', 'tanh']
            },
            'agents': {
                'thresholds': {'min': 0.1, 'max': 0.9},
                'num_rules': {'min': 1, 'max': 5},
                'confidence_range': {'min': 0.3, 'max': 0.9},
                'action_types': ['move', 'stop', 'turn', 'collect', 'avoid']
            },
            'simulations': {
                'grid_size': {'min': 5, 'max': 25},
                'generations': {'min': 10, 'max': 100},
                'steps': {'min': 20, 'max': 200},
                'population_density': {'min': 0.1, 'max': 0.8}
            }
        }
    
    def randomize_neural_network_params(self, constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate randomized parameters for neural network experiments.
        
        Args:
            constraints (Dict[str, Any], optional): Custom constraints for parameter generation
            
        Returns:
            Dict[str, Any]: Dictionary containing randomized neural network parameters
        """
        if constraints is None:
            constraints = self.default_constraints['neural_networks']
        
        # Generate layer architecture
        num_layers = random.randint(
            constraints.get('num_layers', {}).get('min', 2),
            constraints.get('num_layers', {}).get('max', 5)
        )
        
        layers = []
        for i in range(num_layers):
            min_size = constraints.get('layer_sizes', {}).get('min', 2)
            max_size = constraints.get('layer_sizes', {}).get('max', 20)
            
            # Ensure valid range
            if min_size > max_size:
                min_size, max_size = max_size, min_size
            
            layer_size = random.randint(min_size, max_size)
            layers.append(layer_size)
        
        # Ensure output layer is appropriate for binary classification
        layers[-1] = random.choice([1, 2])  # Binary or 2-class classification
        
        # Ensure all layers meet minimum size requirements
        min_layer_size = constraints.get('layer_sizes', {}).get('min', 2)
        for i in range(len(layers)):
            if layers[i] < min_layer_size:
                layers[i] = min_layer_size
        
        # Generate hyperparameters
        learning_rate = random.uniform(
            constraints.get('learning_rate', {}).get('min', 0.001),
            constraints.get('learning_rate', {}).get('max', 0.1)
        )
        
        batch_size = random.choice([8, 16, 32, 64])
        batch_size = min(batch_size, constraints.get('batch_size', {}).get('max', 64))
        batch_size = max(batch_size, constraints.get('batch_size', {}).get('min', 8))
        
        epochs = random.randint(
            constraints.get('epochs', {}).get('min', 5),
            constraints.get('epochs', {}).get('max', 50)
        )
        
        activation = random.choice(constraints.get('activations', ['relu', 'sigmoid', 'tanh']))
        
        # Generate dataset parameters
        dataset_size = random.randint(100, 500)  # Small datasets for sandbox safety
        num_features = layers[0]
        
        return {
            'layers': layers,
            'learning_rate': round(learning_rate, 4),
            'batch_size': batch_size,
            'epochs': epochs,
            'activation': activation,
            'dataset_size': dataset_size,
            'num_features': num_features,
            'framework': random.choice(['pytorch', 'tensorflow', 'keras']),
            'optimizer': random.choice(['adam', 'sgd', 'rmsprop']),
            'loss_function': random.choice(['mse', 'crossentropy', 'binary_crossentropy'])
        }
    
    def randomize_agent_params(self, constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate randomized parameters for rule-based agent experiments.
        
        Args:
            constraints (Dict[str, Any], optional): Custom constraints for parameter generation
            
        Returns:
            Dict[str, Any]: Dictionary containing randomized agent parameters
        """
        if constraints is None:
            constraints = self.default_constraints['agents']
        
        # Generate rule-based parameters
        num_rules = random.randint(
            constraints.get('num_rules', {}).get('min', 1),
            constraints.get('num_rules', {}).get('max', 5)
        )
        
        # Generate thresholds
        thresholds = []
        for _ in range(num_rules):
            threshold = random.uniform(
                constraints.get('thresholds', {}).get('min', 0.1),
                constraints.get('thresholds', {}).get('max', 0.9)
            )
            thresholds.append(round(threshold, 3))
        
        # Generate confidence parameters
        confidence_range = (
            constraints.get('confidence_range', {}).get('min', 0.3),
            constraints.get('confidence_range', {}).get('max', 0.9)
        )
        
        # Generate action types
        action_types = constraints.get('action_types', ['move', 'stop', 'turn', 'collect', 'avoid'])
        selected_actions = random.sample(action_types, min(num_rules, len(action_types)))
        
        # Generate sensor parameters
        num_sensors = random.randint(2, 6)
        sensor_ranges = [(0, 1) for _ in range(num_sensors)]
        
        # Generate decision parameters
        decision_strategy = random.choice(['if_then', 'threshold', 'decision_tree'])
        
        return {
            'num_rules': num_rules,
            'thresholds': thresholds,
            'confidence_range': confidence_range,
            'actions': selected_actions,
            'num_sensors': num_sensors,
            'sensor_ranges': sensor_ranges,
            'decision_strategy': decision_strategy,
            'max_steps': random.randint(20, 100),
            'exploration_rate': round(random.uniform(0.1, 0.5), 3),
            'learning_rate': round(random.uniform(0.01, 0.1), 3)
        }
    
    def randomize_simulation_params(self, constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate randomized parameters for simulation experiments.
        
        Args:
            constraints (Dict[str, Any], optional): Custom constraints for parameter generation
            
        Returns:
            Dict[str, Any]: Dictionary containing randomized simulation parameters
        """
        if constraints is None:
            constraints = self.default_constraints['simulations']
        
        # Generate grid parameters
        grid_size = random.randint(
            constraints.get('grid_size', {}).get('min', 5),
            constraints.get('grid_size', {}).get('max', 25)
        )
        
        # Generate simulation parameters
        generations = random.randint(
            constraints.get('generations', {}).get('min', 10),
            constraints.get('generations', {}).get('max', 100)
        )
        
        steps = random.randint(
            constraints.get('steps', {}).get('min', 20),
            constraints.get('steps', {}).get('max', 200)
        )
        
        population_density = random.uniform(
            constraints.get('population_density', {}).get('min', 0.1),
            constraints.get('population_density', {}).get('max', 0.8)
        )
        
        # Generate simulation-specific parameters
        simulation_type = random.choice(['cellular_automata', 'predator_prey', 'game_of_life'])
        
        if simulation_type == 'cellular_automata':
            rule_type = random.choice(['conway', 'brians_brain', 'wireworld'])
            initial_pattern = random.choice(['random', 'glider', 'oscillator'])
            
            sim_params = {
                'rule_type': rule_type,
                'initial_pattern': initial_pattern,
                'neighborhood': random.choice(['moore', 'von_neumann']),
                'boundary': random.choice(['periodic', 'fixed'])
            }
        elif simulation_type == 'predator_prey':
            reproduction_rate = random.uniform(0.05, 0.2)
            predation_rate = random.uniform(0.1, 0.3)
            death_rate = random.uniform(0.02, 0.1)
            
            sim_params = {
                'reproduction_rate': round(reproduction_rate, 3),
                'predation_rate': round(predation_rate, 3),
                'death_rate': round(death_rate, 3),
                'initial_prey': random.randint(10, 50),
                'initial_predators': random.randint(5, 25)
            }
        else:  # game_of_life
            birth_threshold = random.randint(2, 4)
            survival_min = random.randint(1, 3)
            survival_max = random.randint(3, 5)
            
            sim_params = {
                'birth_threshold': birth_threshold,
                'survival_min': survival_min,
                'survival_max': survival_max,
                'initial_density': round(population_density, 2)
            }
        
        return {
            'simulation_type': simulation_type,
            'grid_size': grid_size,
            'generations': generations,
            'steps': steps,
            'population_density': round(population_density, 2),
            **sim_params
        }
    
    def generate_parameter_set(self, template_type: str, constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate a complete parameter set for a specific template type.
        
        Args:
            template_type (str): Type of template ('neural_network', 'agent', 'simulation')
            constraints (Dict[str, Any], optional): Custom constraints for parameter generation
            
        Returns:
            Dict[str, Any]: Dictionary containing all parameters for the template type
        """
        if template_type.lower() in ['neural_network', 'neural_networks']:
            return self.randomize_neural_network_params(constraints)
        elif template_type.lower() in ['agent', 'agents']:
            return self.randomize_agent_params(constraints)
        elif template_type.lower() in ['simulation', 'simulations']:
            return self.randomize_simulation_params(constraints)
        else:
            raise ValueError(f"Unsupported template type: {template_type}")
    
    def validate_parameters(self, parameters: Dict[str, Any], template_type: str) -> bool:
        """
        Validate that parameters are safe for sandbox execution.
        
        Args:
            parameters (Dict[str, Any]): Parameters to validate
            template_type (str): Type of template the parameters are for
            
        Returns:
            bool: True if parameters are valid and safe
        """
        try:
            if template_type.lower() in ['neural_network', 'neural_networks']:
                return self._validate_neural_network_params(parameters)
            elif template_type.lower() in ['agent', 'agents']:
                return self._validate_agent_params(parameters)
            elif template_type.lower() in ['simulation', 'simulations']:
                return self._validate_simulation_params(parameters)
            else:
                return False
        except Exception:
            return False
    
    def _validate_neural_network_params(self, params: Dict[str, Any]) -> bool:
        """Validate neural network parameters."""
        # Check layer sizes
        if 'layers' not in params:
            return False
        
        layers = params['layers']
        if not isinstance(layers, list) or len(layers) < 2:
            return False
        
        for layer_size in layers:
            if not isinstance(layer_size, int) or layer_size < 1 or layer_size > 50:
                return False
        
        # Check epochs (safety constraint)
        if 'epochs' in params:
            epochs = params['epochs']
            if not isinstance(epochs, int) or epochs < 1 or epochs > 100:
                return False
        
        # Check learning rate
        if 'learning_rate' in params:
            lr = params['learning_rate']
            if not isinstance(lr, (int, float)) or lr <= 0 or lr > 1:
                return False
        
        return True
    
    def _validate_agent_params(self, params: Dict[str, Any]) -> bool:
        """Validate agent parameters."""
        # Check thresholds
        if 'thresholds' in params:
            thresholds = params['thresholds']
            if not isinstance(thresholds, list):
                return False
            
            for threshold in thresholds:
                if not isinstance(threshold, (int, float)) or threshold < 0 or threshold > 1:
                    return False
        
        # Check max steps (safety constraint)
        if 'max_steps' in params:
            max_steps = params['max_steps']
            if not isinstance(max_steps, int) or max_steps < 1 or max_steps > 500:
                return False
        
        return True
    
    def _validate_simulation_params(self, params: Dict[str, Any]) -> bool:
        """Validate simulation parameters."""
        # Check grid size (safety constraint)
        if 'grid_size' in params:
            grid_size = params['grid_size']
            if not isinstance(grid_size, int) or grid_size < 1 or grid_size > 50:
                return False
        
        # Check generations/steps (safety constraint)
        if 'generations' in params:
            generations = params['generations']
            if not isinstance(generations, int) or generations < 1 or generations > 200:
                return False
        
        if 'steps' in params:
            steps = params['steps']
            if not isinstance(steps, int) or steps < 1 or steps > 500:
                return False
        
        return True
    
    def get_available_constraints(self) -> Dict[str, Dict[str, Any]]:
        """
        Get the default constraints for all parameter types.
        
        Returns:
            Dict[str, Dict[str, Any]]: Dictionary containing default constraints
        """
        return self.default_constraints.copy()
    
    def set_seed(self, seed: int):
        """
        Set the random seed for reproducible parameter generation.
        
        Args:
            seed (int): Random seed value
        """
        random.seed(seed)
    
    def generate_multiple_parameter_sets(self, template_type: str, count: int, 
                                       constraints: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Generate multiple parameter sets for batch experiment generation.
        
        Args:
            template_type (str): Type of template ('neural_network', 'agent', 'simulation')
            count (int): Number of parameter sets to generate
            constraints (Dict[str, Any], optional): Custom constraints for parameter generation
            
        Returns:
            List[Dict[str, Any]]: List of parameter dictionaries
        """
        parameter_sets = []
        
        for i in range(count):
            # Use different seeds for each set to ensure variety
            seed = random.randint(1, 1000000)
            random.seed(seed)  # Set seed directly
            params = self.generate_parameter_set(template_type, constraints)
            parameter_sets.append(params)
        
        return parameter_sets
    
    def mutate_parameters(self, base_params: Dict[str, Any], mutation_rate: float = 0.1) -> Dict[str, Any]:
        """
        Create a mutated version of existing parameters.
        
        Args:
            base_params (Dict[str, Any]): Base parameters to mutate
            mutation_rate (float): Rate of mutation (0.0 to 1.0)
            
        Returns:
            Dict[str, Any]: Mutated parameter dictionary
        """
        mutated_params = base_params.copy()
        
        for key, value in base_params.items():
            if random.random() < mutation_rate:
                if isinstance(value, int):
                    # Mutate integer values
                    if key in ['layers'] and isinstance(value, list):
                        # Special handling for layer lists
                        mutated_layers = []
                        for layer_size in value:
                            if random.random() < mutation_rate:
                                mutation = random.randint(-2, 2)
                                new_size = max(1, min(50, layer_size + mutation))
                                mutated_layers.append(new_size)
                            else:
                                mutated_layers.append(layer_size)
                        mutated_params[key] = mutated_layers
                    else:
                        # General integer mutation
                        mutation = random.randint(-2, 2)
                        mutated_params[key] = max(1, value + mutation)
                
                elif isinstance(value, float):
                    # Mutate float values
                    mutation_factor = random.uniform(0.8, 1.2)
                    mutated_params[key] = round(value * mutation_factor, 4)
                
                elif isinstance(value, list) and len(value) > 0:
                    # Mutate list values
                    if random.random() < 0.5:
                        # Add or remove element
                        if random.random() < 0.5 and len(value) > 1:
                            mutated_params[key] = value[:-1]  # Remove last element
                        else:
                            mutated_params[key] = value + [random.choice(['new_item'])]
                    else:
                        # Modify existing element
                        if len(value) > 0:
                            idx = random.randint(0, len(value) - 1)
                            if isinstance(value[idx], (int, float)):
                                mutation = random.uniform(0.9, 1.1)
                                mutated_params[key][idx] = round(value[idx] * mutation, 3)
        
        return mutated_params
