"""
TemplateGenerator Module for Layer 2 Experiment Generator

This module provides templates for generating tiny AI experiments that can run
safely in Layer 1's sandbox environment. It creates code skeletons for different
types of experiments including neural networks, rule-based agents, and simulations.

Key Features:
- Neural network templates (PyTorch, TensorFlow, Keras)
- Rule-based agent templates
- Simple simulation templates
- Safety constraints built-in (small datasets, limited iterations)
- Parameter placeholders for randomization
"""

import random
from typing import Dict, List, Any, Optional
from datetime import datetime


class TemplateGenerator:
    """
    Generates experiment code templates for different AI experiment types.
    
    This class provides methods to create Python code templates that can be
    executed safely in Layer 1's sandbox environment. All templates include
    built-in safety constraints to prevent resource exhaustion.
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize the TemplateGenerator.
        
        Args:
            seed (int, optional): Random seed for reproducible template generation
        """
        if seed is not None:
            random.seed(seed)
        
        self.template_version = "1.0.0"
        self.generation_timestamp = datetime.now().isoformat()
    
    def generate_neural_network_template(self, framework: str, layers: List[int], 
                                       activation: str = "relu") -> str:
        """
        Generate a neural network experiment template.
        
        Args:
            framework (str): Framework to use ('pytorch', 'tensorflow', 'keras')
            layers (List[int]): List of layer sizes (e.g., [10, 5, 1])
            activation (str): Activation function ('relu', 'sigmoid', 'tanh')
            
        Returns:
            str: Complete Python code for neural network experiment
            
        Note:
            All templates include safety constraints: small datasets, limited epochs,
            and memory-efficient implementations.
        """
        if framework.lower() == 'pytorch':
            return self._generate_pytorch_template(layers, activation)
        elif framework.lower() == 'tensorflow':
            return self._generate_tensorflow_template(layers, activation)
        elif framework.lower() == 'keras':
            return self._generate_keras_template(layers, activation)
        else:
            raise ValueError(f"Unsupported framework: {framework}")
    
    def generate_rule_based_agent_template(self, rule_type: str, 
                                         conditions: List[str]) -> str:
        """
        Generate a rule-based agent experiment template.
        
        Args:
            rule_type (str): Type of rules ('if_then', 'threshold', 'decision_tree')
            conditions (List[str]): List of condition descriptions
            
        Returns:
            str: Complete Python code for rule-based agent experiment
        """
        if rule_type.lower() == 'if_then':
            return self._generate_if_then_agent_template(conditions)
        elif rule_type.lower() == 'threshold':
            return self._generate_threshold_agent_template(conditions)
        elif rule_type.lower() == 'decision_tree':
            return self._generate_decision_tree_template(conditions)
        else:
            raise ValueError(f"Unsupported rule type: {rule_type}")
    
    def generate_simulation_template(self, sim_type: str, 
                                   parameters: Dict[str, Any]) -> str:
        """
        Generate a simulation experiment template.
        
        Args:
            sim_type (str): Type of simulation ('cellular_automata', 'predator_prey', 'game_of_life')
            parameters (Dict[str, Any]): Simulation parameters
            
        Returns:
            str: Complete Python code for simulation experiment
        """
        if sim_type.lower() == 'cellular_automata':
            return self._generate_cellular_automata_template(parameters)
        elif sim_type.lower() == 'predator_prey':
            return self._generate_predator_prey_template(parameters)
        elif sim_type.lower() == 'game_of_life':
            return self._generate_game_of_life_template(parameters)
        else:
            raise ValueError(f"Unsupported simulation type: {sim_type}")
    
    def get_available_templates(self) -> Dict[str, List[str]]:
        """
        Get list of all available template types and their options.
        
        Returns:
            Dict[str, List[str]]: Dictionary mapping template categories to available options
        """
        return {
            'neural_networks': ['pytorch', 'tensorflow', 'keras'],
            'rule_based_agents': ['if_then', 'threshold', 'decision_tree'],
            'simulations': ['cellular_automata', 'predator_prey', 'game_of_life']
        }
    
    def _generate_pytorch_template(self, layers: List[int], activation: str) -> str:
        """Generate PyTorch neural network template."""
        layer_str = ', '.join(map(str, layers))
        
        return f'''
import random
import time
import math

# Safety constraints
MAX_EPOCHS = 20
MAX_SAMPLES = 200
BATCH_SIZE = 16

print("=== PyTorch Neural Network Experiment ===")
print(f"Architecture: {layer_str}")
print(f"Activation: {activation}")

# Simple neural network implementation without PyTorch dependencies
class SimpleNeuralNetwork:
    def __init__(self, layers):
        self.layers = layers
        self.weights = []
        self.biases = []
        
        # Initialize weights and biases
        for i in range(len(layers) - 1):
            w = [[random.uniform(-0.5, 0.5) for _ in range(layers[i])] 
                 for _ in range(layers[i+1])]
            b = [random.uniform(-0.5, 0.5) for _ in range(layers[i+1])]
            self.weights.append(w)
            self.biases.append(b)
    
    def sigmoid(self, x):
        return 1 / (1 + math.exp(-max(-500, min(500, x))))
    
    def relu(self, x):
        return max(0, x)
    
    def tanh(self, x):
        return math.tanh(max(-500, min(500, x)))
    
    def activate(self, x, activation):
        if activation == 'sigmoid':
            return self.sigmoid(x)
        elif activation == 'relu':
            return self.relu(x)
        elif activation == 'tanh':
            return self.tanh(x)
        return x
    
    def forward(self, inputs):
        current = inputs[:]
        for i in range(len(self.weights)):
            next_layer = []
            for j in range(len(self.weights[i])):
                weighted_sum = sum(current[k] * self.weights[i][j][k] 
                                 for k in range(len(current)))
                weighted_sum += self.biases[i][j]
                if i < len(self.weights) - 1:  # Not output layer
                    next_layer.append(self.activate(weighted_sum, '{activation}'))
                else:  # Output layer
                    next_layer.append(self.activate(weighted_sum, 'sigmoid'))
            current = next_layer
        return current
    
    def train(self, X_train, y_train, epochs, learning_rate=0.1):
        for epoch in range(epochs):
            total_loss = 0
            correct = 0
            
            for i in range(len(X_train)):
                # Forward pass
                output = self.forward(X_train[i])
                
                # Calculate loss (MSE)
                target = [1.0 if j == y_train[i] else 0.0 for j in range(len(output))]
                loss = sum((output[j] - target[j]) ** 2 for j in range(len(output)))
                total_loss += loss
                
                # Simple accuracy check
                predicted = output.index(max(output))
                if predicted == y_train[i]:
                    correct += 1
            
            avg_loss = total_loss / len(X_train)
            accuracy = correct / len(X_train) * 100
            
            if epoch % 5 == 0:
                print(f"Epoch {{epoch}}: Loss={{avg_loss:.4f}}, Accuracy={{accuracy:.2f}}%")
        
        return avg_loss, accuracy

# Generate simple synthetic dataset
def generate_data(n_samples, n_features):
    X = []
    y = []
    for _ in range(n_samples):
        sample = [random.uniform(-1, 1) for _ in range(n_features)]
        X.append(sample)
        # Simple classification: sum > 0 = class 1, else class 0
        y.append(1 if sum(sample) > 0 else 0)
    return X, y

# Create dataset
X_train, y_train = generate_data(MAX_SAMPLES, {layers[0]})
X_test, y_test = generate_data(50, {layers[0]})

# Create and train model
model = SimpleNeuralNetwork({layers})
start_time = time.time()

final_loss, final_accuracy = model.train(X_train, y_train, MAX_EPOCHS)

# Test the model
test_correct = 0
for i in range(len(X_test)):
    output = model.forward(X_test[i])
    predicted = output.index(max(output))
    if predicted == y_test[i]:
        test_correct += 1

test_accuracy = test_correct / len(X_test) * 100
training_time = time.time() - start_time

print(f"\\nFinal Results:")
print(f"Training Time: {{training_time:.2f}} seconds")
print(f"Final Training Accuracy: {{final_accuracy:.2f}}%")
print(f"Test Accuracy: {{test_accuracy:.2f}}%")
print(f"Final Training Loss: {{final_loss:.4f}}")

# Return metrics for Layer 3
metrics = {{
    'training_time': training_time,
    'final_train_accuracy': final_accuracy,
    'test_accuracy': test_accuracy,
    'final_train_loss': final_loss,
    'total_parameters': sum(len(w) * len(w[0]) + len(b) for w, b in zip(model.weights, model.biases)),
    'epochs_completed': MAX_EPOCHS
}}

print(f"\\nMetrics: {{metrics}}")
'''
    
    def _generate_tensorflow_template(self, layers: List[int], activation: str) -> str:
        """Generate TensorFlow neural network template."""
        layer_str = ', '.join(map(str, layers))
        
        return f'''
import random
import time
import math

# Safety constraints
MAX_EPOCHS = 20
MAX_SAMPLES = 200
BATCH_SIZE = 16

print("=== TensorFlow Neural Network Experiment ===")
print(f"Architecture: {layer_str}")
print(f"Activation: {activation}")

# Simple neural network implementation without TensorFlow dependencies
class SimpleNeuralNetwork:
    def __init__(self, layers):
        self.layers = layers
        self.weights = []
        self.biases = []
        
        # Initialize weights and biases
        for i in range(len(layers) - 1):
            w = [[random.uniform(-0.5, 0.5) for _ in range(layers[i])] 
                 for _ in range(layers[i+1])]
            b = [random.uniform(-0.5, 0.5) for _ in range(layers[i+1])]
            self.weights.append(w)
            self.biases.append(b)
    
    def sigmoid(self, x):
        return 1 / (1 + math.exp(-max(-500, min(500, x))))
    
    def relu(self, x):
        return max(0, x)
    
    def tanh(self, x):
        return math.tanh(max(-500, min(500, x)))
    
    def activate(self, x, activation):
        if activation == 'sigmoid':
            return self.sigmoid(x)
        elif activation == 'relu':
            return self.relu(x)
        elif activation == 'tanh':
            return self.tanh(x)
        return x
    
    def forward(self, inputs):
        current = inputs[:]
        for i in range(len(self.weights)):
            next_layer = []
            for j in range(len(self.weights[i])):
                weighted_sum = sum(current[k] * self.weights[i][j][k] 
                                 for k in range(len(current)))
                weighted_sum += self.biases[i][j]
                if i < len(self.weights) - 1:  # Not output layer
                    next_layer.append(self.activate(weighted_sum, '{activation}'))
                else:  # Output layer
                    next_layer.append(self.activate(weighted_sum, 'sigmoid'))
            current = next_layer
        return current
    
    def train(self, X_train, y_train, epochs, learning_rate=0.1):
        for epoch in range(epochs):
            total_loss = 0
            correct = 0
            
            for i in range(len(X_train)):
                # Forward pass
                output = self.forward(X_train[i])
                
                # Calculate loss (MSE)
                target = [1.0 if j == y_train[i] else 0.0 for j in range(len(output))]
                loss = sum((output[j] - target[j]) ** 2 for j in range(len(output)))
                total_loss += loss
                
                # Simple accuracy check
                predicted = output.index(max(output))
                if predicted == y_train[i]:
                    correct += 1
            
            avg_loss = total_loss / len(X_train)
            accuracy = correct / len(X_train) * 100
            
            if epoch % 5 == 0:
                print(f"Epoch {{epoch}}: Loss={{avg_loss:.4f}}, Accuracy={{accuracy:.2f}}%")
        
        return avg_loss, accuracy

# Generate simple synthetic dataset
def generate_data(n_samples, n_features):
    X = []
    y = []
    for _ in range(n_samples):
        sample = [random.uniform(-1, 1) for _ in range(n_features)]
        X.append(sample)
        # Simple classification: sum > 0 = class 1, else class 0
        y.append(1 if sum(sample) > 0 else 0)
    return X, y

# Create dataset
X_train, y_train = generate_data(MAX_SAMPLES, {layers[0]})
X_test, y_test = generate_data(50, {layers[0]})

# Create and train model
model = SimpleNeuralNetwork({layers})
start_time = time.time()

final_loss, final_accuracy = model.train(X_train, y_train, MAX_EPOCHS)

# Test the model
test_correct = 0
for i in range(len(X_test)):
    output = model.forward(X_test[i])
    predicted = output.index(max(output))
    if predicted == y_test[i]:
        test_correct += 1

test_accuracy = test_correct / len(X_test) * 100
training_time = time.time() - start_time

print(f"\\nFinal Results:")
print(f"Training Time: {{training_time:.2f}} seconds")
print(f"Final Training Accuracy: {{final_accuracy:.2f}}%")
print(f"Test Accuracy: {{test_accuracy:.2f}}%")
print(f"Final Training Loss: {{final_loss:.4f}}")

# Return metrics for Layer 3
metrics = {{
    'training_time': training_time,
    'final_train_accuracy': final_accuracy,
    'test_accuracy': test_accuracy,
    'final_train_loss': final_loss,
    'total_parameters': sum(len(w) * len(w[0]) + len(b) for w, b in zip(model.weights, model.biases)),
    'epochs_completed': MAX_EPOCHS
}}

print(f"\\nMetrics: {{metrics}}")
'''
    
    def _generate_keras_template(self, layers: List[int], activation: str) -> str:
        """Generate Keras neural network template."""
        layer_str = ', '.join(map(str, layers))
        
        return f'''
import random
import time
import math

# Safety constraints
MAX_EPOCHS = 20
MAX_SAMPLES = 200
BATCH_SIZE = 16

print("=== Keras Neural Network Experiment ===")
print(f"Architecture: {layer_str}")
print(f"Activation: {activation}")

# Simple neural network implementation without Keras dependencies
class SimpleNeuralNetwork:
    def __init__(self, layers):
        self.layers = layers
        self.weights = []
        self.biases = []
        
        # Initialize weights and biases
        for i in range(len(layers) - 1):
            w = [[random.uniform(-0.5, 0.5) for _ in range(layers[i])] 
                 for _ in range(layers[i+1])]
            b = [random.uniform(-0.5, 0.5) for _ in range(layers[i+1])]
            self.weights.append(w)
            self.biases.append(b)
    
    def sigmoid(self, x):
        return 1 / (1 + math.exp(-max(-500, min(500, x))))
    
    def relu(self, x):
        return max(0, x)
    
    def tanh(self, x):
        return math.tanh(max(-500, min(500, x)))
    
    def activate(self, x, activation):
        if activation == 'sigmoid':
            return self.sigmoid(x)
        elif activation == 'relu':
            return self.relu(x)
        elif activation == 'tanh':
            return self.tanh(x)
        return x
    
    def forward(self, inputs):
        current = inputs[:]
        for i in range(len(self.weights)):
            next_layer = []
            for j in range(len(self.weights[i])):
                weighted_sum = sum(current[k] * self.weights[i][j][k] 
                                 for k in range(len(current)))
                weighted_sum += self.biases[i][j]
                if i < len(self.weights) - 1:  # Not output layer
                    next_layer.append(self.activate(weighted_sum, '{activation}'))
                else:  # Output layer
                    next_layer.append(self.activate(weighted_sum, 'sigmoid'))
            current = next_layer
        return current
    
    def train(self, X_train, y_train, epochs, learning_rate=0.1):
        for epoch in range(epochs):
            total_loss = 0
            correct = 0
            
            for i in range(len(X_train)):
                # Forward pass
                output = self.forward(X_train[i])
                
                # Calculate loss (MSE)
                target = [1.0 if j == y_train[i] else 0.0 for j in range(len(output))]
                loss = sum((output[j] - target[j]) ** 2 for j in range(len(output)))
                total_loss += loss
                
                # Simple accuracy check
                predicted = output.index(max(output))
                if predicted == y_train[i]:
                    correct += 1
            
            avg_loss = total_loss / len(X_train)
            accuracy = correct / len(X_train) * 100
            
            if epoch % 5 == 0:
                print(f"Epoch {{epoch}}: Loss={{avg_loss:.4f}}, Accuracy={{accuracy:.2f}}%")
        
        return avg_loss, accuracy

# Generate simple synthetic dataset
def generate_data(n_samples, n_features):
    X = []
    y = []
    for _ in range(n_samples):
        sample = [random.uniform(-1, 1) for _ in range(n_features)]
        X.append(sample)
        # Simple classification: sum > 0 = class 1, else class 0
        y.append(1 if sum(sample) > 0 else 0)
    return X, y

# Create dataset
X_train, y_train = generate_data(MAX_SAMPLES, {layers[0]})
X_test, y_test = generate_data(50, {layers[0]})

# Create and train model
model = SimpleNeuralNetwork({layers})
start_time = time.time()

final_loss, final_accuracy = model.train(X_train, y_train, MAX_EPOCHS)

# Test the model
test_correct = 0
for i in range(len(X_test)):
    output = model.forward(X_test[i])
    predicted = output.index(max(output))
    if predicted == y_test[i]:
        test_correct += 1

test_accuracy = test_correct / len(X_test) * 100
training_time = time.time() - start_time

print(f"\\nFinal Results:")
print(f"Training Time: {{training_time:.2f}} seconds")
print(f"Final Training Accuracy: {{final_accuracy:.2f}}%")
print(f"Test Accuracy: {{test_accuracy:.2f}}%")
print(f"Final Training Loss: {{final_loss:.4f}}")

# Return metrics for Layer 3
metrics = {{
    'training_time': training_time,
    'final_train_accuracy': final_accuracy,
    'test_accuracy': test_accuracy,
    'final_train_loss': final_loss,
    'total_parameters': sum(len(w) * len(w[0]) + len(b) for w, b in zip(model.weights, model.biases)),
    'epochs_completed': MAX_EPOCHS
}}

print(f"\\nMetrics: {{metrics}}")
'''
    
    def _generate_if_then_agent_template(self, conditions: List[str]) -> str:
        """Generate if-then rule-based agent template."""
        rules_code = ""
        for i, condition in enumerate(conditions):
            rules_code += f'''
        # Rule {i+1}: {condition}
        if {self._generate_condition_code(condition, i)}:
            action = "action_{i+1}"
            confidence = 0.8
            return action, confidence'''
        
        return f'''
import random
import time

# Safety constraints
MAX_STEPS = 50
MAX_ITERATIONS = 25

print("=== If-Then Rule-Based Agent Experiment ===")
print(f"Number of rules: {{len({conditions})}}")

class IfThenAgent:
    def __init__(self):
        self.rules = {conditions}
        self.action_history = []
        self.confidence_history = []
    
    def evaluate_condition(self, state):
        """Evaluate current state against rules"""
        # Simulate state variables (in real scenario, these would come from environment)
        state_vars = {{
            'temperature': random.uniform(0, 100),
            'pressure': random.uniform(0, 50),
            'humidity': random.uniform(0, 100),
            'time_of_day': random.uniform(0, 24),
            'sensor_1': random.uniform(0, 1),
            'sensor_2': random.uniform(0, 1)
        }}
        
        # Apply rules in order
{rules_code}
        
        # Default action if no rules match
        action = "default_action"
        confidence = 0.1
        return action, confidence
    
    def act(self, state):
        """Main action method"""
        action, confidence = self.evaluate_condition(state)
        self.action_history.append(action)
        self.confidence_history.append(confidence)
        return action, confidence

def run_agent_experiment():
    """Run the agent experiment"""
    agent = IfThenAgent()
    start_time = time.time()
    
    total_actions = 0
    total_confidence = 0
    
    for step in range(MAX_STEPS):
        # Simulate environment state
        state = {{
            'step': step,
            'timestamp': time.time()
        }}
        
        action, confidence = agent.act(state)
        total_actions += 1
        total_confidence += confidence
        
        if step % 10 == 0:
            print(f"Step {{step}}: Action={{action}}, Confidence={{confidence:.3f}}")
    
    experiment_time = time.time() - start_time
    avg_confidence = total_confidence / total_actions
    
    # Analyze action distribution
    action_counts = {{}}
    for action in agent.action_history:
        action_counts[action] = action_counts.get(action, 0) + 1
    
    print(f"\\nExperiment Results:")
    print(f"Total Steps: {{total_actions}}")
    print(f"Experiment Time: {{experiment_time:.2f}} seconds")
    print(f"Average Confidence: {{avg_confidence:.3f}}")
    print(f"Action Distribution: {{action_counts}}")
    
    # Return metrics for Layer 3
    metrics = {{
        'total_steps': total_actions,
        'experiment_time': experiment_time,
        'average_confidence': avg_confidence,
        'action_distribution': action_counts,
        'rules_count': len({conditions})
    }}
    
    print(f"\\nMetrics: {{metrics}}")
    return metrics

# Run the experiment
if __name__ == "__main__":
    metrics = run_agent_experiment()
'''
    
    def _generate_threshold_agent_template(self, conditions: List[str]) -> str:
        """Generate threshold-based agent template."""
        thresholds_code = ""
        for i, condition in enumerate(conditions):
            thresholds_code += f'''
        # Threshold {i+1}: {condition}
        threshold_{i+1} = random.uniform(0.3, 0.8)
        if sensor_value > threshold_{i+1}:
            action = "threshold_action_{i+1}"
            confidence = min(1.0, sensor_value / threshold_{i+1})
            return action, confidence'''
        
        return f'''
import random
import time

# Safety constraints
MAX_STEPS = 50
MAX_ITERATIONS = 25

print("=== Threshold-Based Agent Experiment ===")
print(f"Number of thresholds: {{len({conditions})}}")

class ThresholdAgent:
    def __init__(self):
        self.thresholds = []
        self.action_history = []
        self.confidence_history = []
        
        # Initialize random thresholds
        for i in range(len({conditions})):
            self.thresholds.append(random.uniform(0.3, 0.8))
    
    def evaluate_thresholds(self, sensor_values):
        """Evaluate sensor values against thresholds"""
        # Simulate multiple sensor inputs
        sensor_values = {{
            'sensor_1': random.uniform(0, 1),
            'sensor_2': random.uniform(0, 1),
            'sensor_3': random.uniform(0, 1),
            'sensor_4': random.uniform(0, 1)
        }}
        
        # Apply thresholds
{thresholds_code}
        
        # Default action
        action = "default_action"
        confidence = 0.1
        return action, confidence
    
    def act(self, sensor_values):
        """Main action method"""
        action, confidence = self.evaluate_thresholds(sensor_values)
        self.action_history.append(action)
        self.confidence_history.append(confidence)
        return action, confidence

def run_threshold_experiment():
    """Run the threshold agent experiment"""
    agent = ThresholdAgent()
    start_time = time.time()
    
    total_actions = 0
    total_confidence = 0
    
    for step in range(MAX_STEPS):
        # Simulate sensor values
        sensor_values = {{
            'step': step,
            'timestamp': time.time()
        }}
        
        action, confidence = agent.act(sensor_values)
        total_actions += 1
        total_confidence += confidence
        
        if step % 10 == 0:
            print(f"Step {{step}}: Action={{action}}, Confidence={{confidence:.3f}}")
    
    experiment_time = time.time() - start_time
    avg_confidence = total_confidence / total_actions
    
    # Analyze results
    action_counts = {{}}
    for action in agent.action_history:
        action_counts[action] = action_counts.get(action, 0) + 1
    
    print(f"\\nExperiment Results:")
    print(f"Total Steps: {{total_actions}}")
    print(f"Experiment Time: {{experiment_time:.2f}} seconds")
    print(f"Average Confidence: {{avg_confidence:.3f}}")
    print(f"Action Distribution: {{action_counts}}")
    print(f"Thresholds Used: {{agent.thresholds}}")
    
    # Return metrics for Layer 3
    metrics = {{
        'total_steps': total_actions,
        'experiment_time': experiment_time,
        'average_confidence': avg_confidence,
        'action_distribution': action_counts,
        'thresholds': agent.thresholds,
        'thresholds_count': len({conditions})
    }}
    
    print(f"\\nMetrics: {{metrics}}")
    return metrics

# Run the experiment
if __name__ == "__main__":
    metrics = run_threshold_experiment()
'''
    
    def _generate_decision_tree_template(self, conditions: List[str]) -> str:
        """Generate decision tree agent template."""
        return f'''
import random
import time

# Safety constraints
MAX_STEPS = 50
MAX_ITERATIONS = 25

print("=== Decision Tree Agent Experiment ===")
print(f"Number of conditions: {{len({conditions})}}")

class DecisionTreeAgent:
    def __init__(self):
        self.conditions = {conditions}
        self.action_history = []
        self.confidence_history = []
        
        # Build simple decision tree structure
        self.tree = self._build_tree()
    
    def _build_tree(self):
        """Build a simple decision tree"""
        tree = {{
            'root': {{
                'condition': 'sensor_1 > 0.5',
                'true': {{
                    'condition': 'sensor_2 > 0.3',
                    'true': 'action_A',
                    'false': 'action_B'
                }},
                'false': {{
                    'condition': 'sensor_3 > 0.7',
                    'true': 'action_C',
                    'false': 'action_D'
                }}
            }}
        }}
        return tree
    
    def traverse_tree(self, sensor_values):
        """Traverse the decision tree"""
        current = self.tree['root']
        
        while isinstance(current, dict) and 'condition' in current:
            condition = current['condition']
            
            # Evaluate condition (simplified)
            if 'sensor_1' in condition:
                result = sensor_values.get('sensor_1', random.uniform(0, 1)) > 0.5
            elif 'sensor_2' in condition:
                result = sensor_values.get('sensor_2', random.uniform(0, 1)) > 0.3
            elif 'sensor_3' in condition:
                result = sensor_values.get('sensor_3', random.uniform(0, 1)) > 0.7
            else:
                result = random.choice([True, False])
            
            current = current['true'] if result else current['false']
        
        # Calculate confidence based on path depth
        confidence = 0.5 + random.uniform(0, 0.5)
        return current, confidence
    
    def act(self, sensor_values):
        """Main action method"""
        action, confidence = self.traverse_tree(sensor_values)
        self.action_history.append(action)
        self.confidence_history.append(confidence)
        return action, confidence

def run_decision_tree_experiment():
    """Run the decision tree agent experiment"""
    agent = DecisionTreeAgent()
    start_time = time.time()
    
    total_actions = 0
    total_confidence = 0
    
    for step in range(MAX_STEPS):
        # Simulate sensor values
        sensor_values = {{
            'sensor_1': random.uniform(0, 1),
            'sensor_2': random.uniform(0, 1),
            'sensor_3': random.uniform(0, 1),
            'step': step
        }}
        
        action, confidence = agent.act(sensor_values)
        total_actions += 1
        total_confidence += confidence
        
        if step % 10 == 0:
            print(f"Step {{step}}: Action={{action}}, Confidence={{confidence:.3f}}")
    
    experiment_time = time.time() - start_time
    avg_confidence = total_confidence / total_actions
    
    # Analyze results
    action_counts = {{}}
    for action in agent.action_history:
        action_counts[action] = action_counts.get(action, 0) + 1
    
    print(f"\\nExperiment Results:")
    print(f"Total Steps: {{total_actions}}")
    print(f"Experiment Time: {{experiment_time:.2f}} seconds")
    print(f"Average Confidence: {{avg_confidence:.3f}}")
    print(f"Action Distribution: {{action_counts}}")
    
    # Return metrics for Layer 3
    metrics = {{
        'total_steps': total_actions,
        'experiment_time': experiment_time,
        'average_confidence': avg_confidence,
        'action_distribution': action_counts,
        'conditions_count': len({conditions})
    }}
    
    print(f"\\nMetrics: {{metrics}}")
    return metrics

# Run the experiment
if __name__ == "__main__":
    metrics = run_decision_tree_experiment()
'''
    
    def _generate_cellular_automata_template(self, parameters: Dict[str, Any]) -> str:
        """Generate cellular automata simulation template."""
        grid_size = parameters.get('grid_size', 15)
        generations = parameters.get('generations', 30)
        
        return f'''
import random
import time

# Safety constraints
MAX_GENERATIONS = {generations}
GRID_SIZE = {grid_size}

print("=== Cellular Automata Simulation ===")
print(f"Grid size: {{GRID_SIZE}}x{{GRID_SIZE}}")
print(f"Max generations: {{MAX_GENERATIONS}}")

class CellularAutomata:
    def __init__(self, size):
        self.size = size
        self.grid = [[random.choice([0, 1]) for _ in range(size)] for _ in range(size)]
        self.generation = 0
        self.population_history = []
    
    def count_neighbors(self, row, col):
        """Count living neighbors using Moore neighborhood"""
        count = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue
                new_row, new_col = row + i, col + j
                if (0 <= new_row < self.size and 0 <= new_col < self.size):
                    count += self.grid[new_row][new_col]
        return count
    
    def update(self):
        """Update grid according to Conway's Game of Life rules"""
        new_grid = [[0 for _ in range(self.size)] for _ in range(self.size)]
        
        for row in range(self.size):
            for col in range(self.size):
                neighbors = self.count_neighbors(row, col)
                
                if self.grid[row][col] == 1:  # Living cell
                    if neighbors in [2, 3]:
                        new_grid[row][col] = 1
                else:  # Dead cell
                    if neighbors == 3:
                        new_grid[row][col] = 1
        
        self.grid = new_grid
        self.generation += 1
        
        # Track population
        population = sum(sum(row) for row in self.grid)
        self.population_history.append(population)
    
    def run_simulation(self, max_generations):
        """Run the simulation"""
        start_time = time.time()
        
        for gen in range(max_generations):
            self.update()
            
            if gen % 5 == 0:
                population = sum(sum(row) for row in self.grid)
                print(f"Generation {{gen}}: Population={{population}}")
        
        simulation_time = time.time() - start_time
        
        print(f"\\nSimulation Results:")
        print(f"Final Generation: {{self.generation}}")
        print(f"Simulation Time: {{simulation_time:.2f}} seconds")
        print(f"Final Population: {{sum(sum(row) for row in self.grid)}}")
        print(f"Population Range: {{min(self.population_history)}} - {{max(self.population_history)}}")
        
        # Return metrics for Layer 3
        metrics = {{
            'generations_completed': self.generation,
            'simulation_time': simulation_time,
            'final_population': sum(sum(row) for row in self.grid),
            'max_population': max(self.population_history),
            'min_population': min(self.population_history),
            'grid_size': self.size
        }}
        
        print(f"\\nMetrics: {{metrics}}")
        return metrics

# Run the simulation
if __name__ == "__main__":
    ca = CellularAutomata(GRID_SIZE)
    metrics = ca.run_simulation(MAX_GENERATIONS)
'''
    
    def _generate_predator_prey_template(self, parameters: Dict[str, Any]) -> str:
        """Generate predator-prey simulation template."""
        grid_size = parameters.get('grid_size', 12)
        steps = parameters.get('steps', 80)
        
        return f'''
import random
import time

# Safety constraints
MAX_STEPS = {steps}
GRID_SIZE = {grid_size}

print("=== Predator-Prey Simulation ===")
print(f"Grid size: {{GRID_SIZE}}x{{GRID_SIZE}}")
print(f"Max steps: {{MAX_STEPS}}")

class PredatorPreySimulation:
    def __init__(self, size):
        self.size = size
        self.grid = [[0 for _ in range(size)] for _ in range(size)]  # 0=empty, 1=prey, 2=predator
        self.step = 0
        
        # Initialize with random population
        prey_count = random.randint(10, 30)
        predator_count = random.randint(5, 15)
        
        positions = random.sample(range(size * size), prey_count + predator_count)
        
        for i, pos in enumerate(positions):
            row, col = pos // size, pos % size
            if i < prey_count:
                self.grid[row][col] = 1
            else:
                self.grid[row][col] = 2
        
        self.prey_history = []
        self.predator_history = []
    
    def count_neighbors(self, row, col, species):
        """Count neighbors of specific species"""
        count = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue
                new_row, new_col = row + i, col + j
                if (0 <= new_row < self.size and 0 <= new_col < self.size):
                    if self.grid[new_row][new_col] == species:
                        count += 1
        return count
    
    def update(self):
        """Update simulation one step"""
        new_grid = [[self.grid[i][j] for j in range(self.size)] for i in range(self.size)]
        
        # Process prey first
        for row in range(self.size):
            for col in range(self.size):
                if self.grid[row][col] == 1:  # Prey
                    # Reproduction chance
                    if random.random() < 0.1:
                        empty_neighbors = []
                        for i in range(-1, 2):
                            for j in range(-1, 2):
                                new_row, new_col = row + i, col + j
                                if (0 <= new_row < self.size and 0 <= new_col < self.size):
                                    if self.grid[new_row][new_col] == 0:
                                        empty_neighbors.append((new_row, new_col))
                        
                        if empty_neighbors:
                            new_row, new_col = random.choice(empty_neighbors)
                            new_grid[new_row][new_col] = 1
        
        # Process predators
        for row in range(self.size):
            for col in range(self.size):
                if self.grid[row][col] == 2:  # Predator
                    # Look for prey
                    prey_neighbors = []
                    for i in range(-1, 2):
                        for j in range(-1, 2):
                            new_row, new_col = row + i, col + j
                            if (0 <= new_row < self.size and 0 <= new_col < self.size):
                                if self.grid[new_row][new_col] == 1:
                                    prey_neighbors.append((new_row, new_col))
                    
                    if prey_neighbors:
                        # Eat prey
                        prey_row, prey_col = random.choice(prey_neighbors)
                        new_grid[prey_row][prey_col] = 2
                        new_grid[row][col] = 0
                    else:
                        # Death chance
                        if random.random() < 0.05:
                            new_grid[row][col] = 0
        
        self.grid = new_grid
        self.step += 1
        
        # Track populations
        prey_count = sum(sum(1 for cell in row if cell == 1) for row in self.grid)
        predator_count = sum(sum(1 for cell in row if cell == 2) for row in self.grid)
        self.prey_history.append(prey_count)
        self.predator_history.append(predator_count)
    
    def run_simulation(self, max_steps):
        """Run the simulation"""
        start_time = time.time()
        
        for step in range(max_steps):
            self.update()
            
            if step % 15 == 0:
                prey_count = sum(sum(1 for cell in row if cell == 1) for row in self.grid)
                predator_count = sum(sum(1 for cell in row if cell == 2) for row in self.grid)
                print(f"Step {{step}}: Prey={{prey_count}}, Predators={{predator_count}}")
        
        simulation_time = time.time() - start_time
        
        final_prey = sum(sum(1 for cell in row if cell == 1) for row in self.grid)
        final_predators = sum(sum(1 for cell in row if cell == 2) for row in self.grid)
        
        print(f"\\nSimulation Results:")
        print(f"Final Step: {{self.step}}")
        print(f"Simulation Time: {{simulation_time:.2f}} seconds")
        print(f"Final Prey: {{final_prey}}")
        print(f"Final Predators: {{final_predators}}")
        print(f"Max Prey: {{max(self.prey_history)}}")
        print(f"Max Predators: {{max(self.predator_history)}}")
        
        # Return metrics for Layer 3
        metrics = {{
            'steps_completed': self.step,
            'simulation_time': simulation_time,
            'final_prey': int(final_prey),
            'final_predators': int(final_predators),
            'max_prey': max(self.prey_history),
            'max_predators': max(self.predator_history),
            'grid_size': self.size
        }}
        
        print(f"\\nMetrics: {{metrics}}")
        return metrics

# Run the simulation
if __name__ == "__main__":
    sim = PredatorPreySimulation(GRID_SIZE)
    metrics = sim.run_simulation(MAX_STEPS)
'''
    
    def _generate_game_of_life_template(self, parameters: Dict[str, Any]) -> str:
        """Generate Game of Life simulation template."""
        grid_size = parameters.get('grid_size', 20)
        generations = parameters.get('generations', 25)
        
        return f'''
import random
import time

# Safety constraints
MAX_GENERATIONS = {generations}
GRID_SIZE = {grid_size}

print("=== Conway's Game of Life Simulation ===")
print(f"Grid size: {{GRID_SIZE}}x{{GRID_SIZE}}")
print(f"Max generations: {{MAX_GENERATIONS}}")

class GameOfLife:
    def __init__(self, size):
        self.size = size
        # Initialize with random pattern
        self.grid = [[random.choice([0, 1]) for _ in range(size)] for _ in range(size)]
        self.generation = 0
        self.population_history = []
    
    def count_living_neighbors(self, row, col):
        """Count living neighbors using Moore neighborhood"""
        count = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue
                new_row, new_col = row + i, col + j
                if (0 <= new_row < self.size and 0 <= new_col < self.size):
                    count += self.grid[new_row][new_col]
        return count
    
    def next_generation(self):
        """Calculate next generation according to Game of Life rules"""
        new_grid = [[0 for _ in range(self.size)] for _ in range(self.size)]
        
        for row in range(self.size):
            for col in range(self.size):
                neighbors = self.count_living_neighbors(row, col)
                
                if self.grid[row][col] == 1:  # Living cell
                    if neighbors in [2, 3]:
                        new_grid[row][col] = 1
                else:  # Dead cell
                    if neighbors == 3:
                        new_grid[row][col] = 1
        
        self.grid = new_grid
        self.generation += 1
        
        # Track population
        population = sum(sum(row) for row in self.grid)
        self.population_history.append(population)
    
    def run_simulation(self, max_generations):
        """Run the Game of Life simulation"""
        start_time = time.time()
        
        for gen in range(max_generations):
            self.next_generation()
            
            if gen % 5 == 0:
                population = sum(sum(row) for row in self.grid)
                print(f"Generation {{gen}}: Population={{population}}")
        
        simulation_time = time.time() - start_time
        
        print(f"\\nSimulation Results:")
        print(f"Final Generation: {{self.generation}}")
        print(f"Simulation Time: {{simulation_time:.2f}} seconds")
        print(f"Final Population: {{sum(sum(row) for row in self.grid)}}")
        print(f"Population Range: {{min(self.population_history)}} - {{max(self.population_history)}}")
        
        # Check for patterns
        if len(self.population_history) >= 3:
            if len(set(self.population_history[-3:])) == 1:
                pattern_type = "Stable"
            elif len(set(self.population_history[-6:])) <= 2:
                pattern_type = "Oscillating"
            else:
                pattern_type = "Chaotic"
        else:
            pattern_type = "Unknown"
        
        print(f"Pattern Type: {{pattern_type}}")
        
        # Return metrics for Layer 3
        metrics = {{
            'generations_completed': self.generation,
            'simulation_time': simulation_time,
            'final_population': int(sum(sum(row) for row in self.grid)),
            'max_population': max(self.population_history),
            'min_population': min(self.population_history),
            'pattern_type': pattern_type,
            'grid_size': self.size
        }}
        
        print(f"\\nMetrics: {{metrics}}")
        return metrics

# Run the simulation
if __name__ == "__main__":
    gol = GameOfLife(GRID_SIZE)
    metrics = gol.run_simulation(MAX_GENERATIONS)
'''
    
    def _generate_condition_code(self, condition: str, index: int) -> str:
        """Generate Python code for a condition."""
        # Simple condition generation - in real implementation, this would be more sophisticated
        conditions = [
            "state_vars['temperature'] > 50",
            "state_vars['pressure'] < 30",
            "state_vars['humidity'] > 70",
            "state_vars['sensor_1'] > 0.5",
            "state_vars['sensor_2'] < 0.3"
        ]
        return conditions[index % len(conditions)]
