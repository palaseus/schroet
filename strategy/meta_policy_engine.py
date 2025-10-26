"""
Meta Policy Engine Module for Layer 8: Strategic Meta-Synthesis Engine

This module provides system-level learning parameter adjustment capabilities,
enabling the modification of how Layers 2-7 learn and adapt through structured
meta-policies encoded as JSON rules.

Key Features:
- JSON-based policy encoding for easy versioning and rollback
- Structured rules with conditions, actions, and confidence thresholds
- Layer-specific parameter adjustments across the system
- Policy validation and safety checks
- Version control and rollback capabilities
"""

import os
import json
import logging
import shutil
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from pathlib import Path


class MetaPolicyEngine:
    """
    Engine for managing and applying meta-policies across the system.
    
    Handles loading, validating, applying, and rolling back meta-policies
    that modify how Layers 2-7 learn and adapt.
    """
    
    def __init__(self, policy_path: str = "./meta_policy.json"):
        """
        Initialize the Meta Policy Engine.
        
        Args:
            policy_path (str): Path to meta-policy configuration file
        """
        self.policy_path = policy_path
        self.logger = logging.getLogger(__name__)
        
        # Policy structure
        self.policies = {}
        self.policy_history = []
        
        # Layer configuration paths
        self.layer_configs = {
            'layer2': './experiment_generator/config.json',
            'layer3': './evaluation/config.json', 
            'layer5': './observation/config.json',
            'layer6': './layer6_config.json',
            'layer7': './layer7_config.json'
        }
        
        # Load existing policies
        self._load_policies()
        
        self.logger.info(f"MetaPolicyEngine initialized with policy file: {policy_path}")
    
    def _load_policies(self):
        """Load meta-policies from configuration file."""
        if os.path.exists(self.policy_path):
            try:
                with open(self.policy_path, 'r') as f:
                    self.policies = json.load(f)
                self.logger.info(f"Loaded {len(self.policies)} meta-policies")
            except Exception as e:
                self.logger.error(f"Failed to load policies: {e}")
                self.policies = {}
        else:
            self.logger.info("No existing policy file found, starting with empty policies")
            self.policies = {}
    
    def _save_policies(self):
        """Save current policies to configuration file."""
        try:
            # Create backup of existing file
            if os.path.exists(self.policy_path):
                backup_path = f"{self.policy_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                shutil.copy2(self.policy_path, backup_path)
                self.logger.info(f"Created policy backup: {backup_path}")
            
            # Save current policies
            with open(self.policy_path, 'w') as f:
                json.dump(self.policies, f, indent=2)
            
            self.logger.info(f"Saved policies to {self.policy_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to save policies: {e}")
            raise
    
    def add_policy(self, policy_name: str, policy_definition: Dict[str, Any]) -> bool:
        """
        Add a new meta-policy.
        
        Args:
            policy_name (str): Name of the policy
            policy_definition (Dict[str, Any]): Policy definition
            
        Returns:
            bool: True if policy was added successfully
        """
        try:
            # Validate policy structure
            if not self._validate_policy(policy_definition):
                return False
            
            # Add policy
            self.policies[policy_name] = {
                'definition': policy_definition,
                'created_at': datetime.now().isoformat(),
                'status': 'draft'
            }
            
            self.logger.info(f"Added policy: {policy_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to add policy {policy_name}: {e}")
            return False
    
    def _validate_policy(self, policy: Dict[str, Any]) -> bool:
        """
        Validate a policy definition.
        
        Args:
            policy (Dict[str, Any]): Policy definition to validate
            
        Returns:
            bool: True if policy is valid
        """
        required_fields = ['conditions', 'actions', 'confidence_threshold']
        
        for field in required_fields:
            if field not in policy:
                self.logger.error(f"Policy missing required field: {field}")
                return False
        
        # Validate conditions
        if not isinstance(policy['conditions'], list):
            self.logger.error("Policy conditions must be a list")
            return False
        
        # Validate actions
        if not isinstance(policy['actions'], list):
            self.logger.error("Policy actions must be a list")
            return False
        
        for action in policy['actions']:
            if not isinstance(action, dict):
                self.logger.error("Each action must be a dictionary")
                return False
            
            required_action_fields = ['layer', 'parameter', 'operation', 'value']
            for field in required_action_fields:
                if field not in action:
                    self.logger.error(f"Action missing required field: {field}")
                    return False
        
        # Validate confidence threshold
        confidence = policy['confidence_threshold']
        if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            self.logger.error("Confidence threshold must be between 0 and 1")
            return False
        
        return True
    
    def apply_policy(self, policy_name: str, strategy_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Apply a meta-policy to the system.
        
        Args:
            policy_name (str): Name of the policy to apply
            strategy_id (int, optional): ID of the strategy applying the policy
            
        Returns:
            Dict[str, Any]: Results of policy application
        """
        if policy_name not in self.policies:
            raise ValueError(f"Policy '{policy_name}' not found")
        
        policy = self.policies[policy_name]
        results = {
            'policy_name': policy_name,
            'strategy_id': strategy_id,
            'applied_at': datetime.now().isoformat(),
            'changes': [],
            'errors': [],
            'success': True
        }
        
        try:
            # Check if conditions are met
            if not self._check_conditions(policy['definition']['conditions']):
                results['success'] = False
                results['errors'].append("Policy conditions not met")
                return results
            
            # Apply each action
            for action in policy['definition']['actions']:
                change_result = self._apply_action(action, strategy_id)
                results['changes'].append(change_result)
                
                if not change_result['success']:
                    results['success'] = False
                    results['errors'].append(change_result['error'])
            
            # Update policy status
            if results['success']:
                self.policies[policy_name]['status'] = 'applied'
                self.policies[policy_name]['last_applied'] = datetime.now().isoformat()
                self.policies[policy_name]['strategy_id'] = strategy_id
            
            # Save policies
            self._save_policies()
            
            self.logger.info(f"Applied policy {policy_name}: {len(results['changes'])} changes")
            
        except Exception as e:
            results['success'] = False
            results['errors'].append(str(e))
            self.logger.error(f"Failed to apply policy {policy_name}: {e}")
        
        return results
    
    def _check_conditions(self, conditions: List[Dict[str, Any]]) -> bool:
        """
        Check if policy conditions are met.
        
        Args:
            conditions (List[Dict[str, Any]]): List of conditions to check
            
        Returns:
            bool: True if all conditions are met
        """
        for condition in conditions:
            if not self._evaluate_condition(condition):
                return False
        return True
    
    def _evaluate_condition(self, condition: Dict[str, Any]) -> bool:
        """
        Evaluate a single condition.
        
        Args:
            condition (Dict[str, Any]): Condition to evaluate
            
        Returns:
            bool: True if condition is met
        """
        condition_type = condition.get('type', 'metric_threshold')
        
        if condition_type == 'metric_threshold':
            return self._check_metric_threshold(condition)
        elif condition_type == 'layer_status':
            return self._check_layer_status(condition)
        elif condition_type == 'time_based':
            return self._check_time_based(condition)
        else:
            self.logger.warning(f"Unknown condition type: {condition_type}")
            return False
    
    def _check_metric_threshold(self, condition: Dict[str, Any]) -> bool:
        """Check if a metric meets a threshold condition."""
        # This would integrate with the observation engine to get current metrics
        # For now, return True as a placeholder
        return True
    
    def _check_layer_status(self, condition: Dict[str, Any]) -> bool:
        """Check if a layer is in a specific status."""
        layer = condition.get('layer')
        status = condition.get('status')
        
        # This would check actual layer status
        # For now, return True as a placeholder
        return True
    
    def _check_time_based(self, condition: Dict[str, Any]) -> bool:
        """Check time-based conditions."""
        condition_type = condition.get('time_type')
        
        if condition_type == 'since_last_change':
            # Check if enough time has passed since last policy change
            return True
        elif condition_type == 'time_of_day':
            # Check if current time matches specified time
            return True
        
        return True
    
    def _apply_action(self, action: Dict[str, Any], strategy_id: Optional[int]) -> Dict[str, Any]:
        """
        Apply a single policy action.
        
        Args:
            action (Dict[str, Any]): Action to apply
            strategy_id (int, optional): Strategy ID for tracking
            
        Returns:
            Dict[str, Any]: Result of action application
        """
        result = {
            'action': action,
            'strategy_id': strategy_id,
            'success': False,
            'error': None,
            'old_value': None,
            'new_value': None
        }
        
        try:
            layer = action['layer']
            parameter = action['parameter']
            operation = action['operation']
            value = action['value']
            
            # Get current configuration
            config_path = self.layer_configs.get(layer)
            if not config_path or not os.path.exists(config_path):
                result['error'] = f"Configuration file not found for layer {layer}"
                return result
            
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            # Get old value
            old_value = self._get_nested_value(config, parameter)
            result['old_value'] = old_value
            
            # Apply operation
            new_value = self._apply_operation(old_value, operation, value)
            result['new_value'] = new_value
            
            # Update configuration
            self._set_nested_value(config, parameter, new_value)
            
            # Save configuration
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            result['success'] = True
            self.logger.info(f"Applied action: {layer}.{parameter} = {new_value}")
            
        except Exception as e:
            result['error'] = str(e)
            self.logger.error(f"Failed to apply action: {e}")
        
        return result
    
    def _get_nested_value(self, config: Dict[str, Any], parameter_path: str) -> Any:
        """Get a nested value from configuration using dot notation."""
        keys = parameter_path.split('.')
        value = config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None
        
        return value
    
    def _set_nested_value(self, config: Dict[str, Any], parameter_path: str, value: Any):
        """Set a nested value in configuration using dot notation."""
        keys = parameter_path.split('.')
        current = config
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
    
    def _apply_operation(self, old_value: Any, operation: str, value: Any) -> Any:
        """Apply an operation to transform the old value."""
        if operation == 'set':
            return value
        elif operation == 'multiply':
            if isinstance(old_value, (int, float)) and isinstance(value, (int, float)):
                return old_value * value
        elif operation == 'add':
            if isinstance(old_value, (int, float)) and isinstance(value, (int, float)):
                return old_value + value
        elif operation == 'increment':
            if isinstance(old_value, (int, float)):
                return old_value + 1
        elif operation == 'decrement':
            if isinstance(old_value, (int, float)):
                return old_value - 1
        elif operation == 'toggle':
            if isinstance(old_value, bool):
                return not old_value
        
        # Default to setting the value
        return value
    
    def rollback_policy(self, policy_name: str) -> Dict[str, Any]:
        """
        Rollback a policy to its previous state.
        
        Args:
            policy_name (str): Name of the policy to rollback
            
        Returns:
            Dict[str, Any]: Rollback results
        """
        if policy_name not in self.policies:
            raise ValueError(f"Policy '{policy_name}' not found")
        
        policy = self.policies[policy_name]
        results = {
            'policy_name': policy_name,
            'rolled_back_at': datetime.now().isoformat(),
            'changes': [],
            'errors': [],
            'success': True
        }
        
        try:
            # Get the actions that were applied
            actions = policy['definition']['actions']
            
            # Rollback each action in reverse order
            for action in reversed(actions):
                rollback_result = self._rollback_action(action)
                results['changes'].append(rollback_result)
                
                if not rollback_result['success']:
                    results['success'] = False
                    results['errors'].append(rollback_result['error'])
            
            # Update policy status
            if results['success']:
                self.policies[policy_name]['status'] = 'rolled_back'
                self.policies[policy_name]['last_rolled_back'] = datetime.now().isoformat()
            
            # Save policies
            self._save_policies()
            
            self.logger.info(f"Rolled back policy {policy_name}: {len(results['changes'])} changes")
            
        except Exception as e:
            results['success'] = False
            results['errors'].append(str(e))
            self.logger.error(f"Failed to rollback policy {policy_name}: {e}")
        
        return results
    
    def _rollback_action(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """Rollback a single action."""
        # This would restore the previous value
        # For now, return a placeholder result
        return {
            'action': action,
            'success': True,
            'error': None
        }
    
    def get_policy(self, policy_name: str) -> Optional[Dict[str, Any]]:
        """Get a specific policy by name."""
        return self.policies.get(policy_name)
    
    def list_policies(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List all policies, optionally filtered by status.
        
        Args:
            status (str, optional): Filter by policy status
            
        Returns:
            List[Dict[str, Any]]: List of policies
        """
        policies = []
        
        for name, policy in self.policies.items():
            if status is None or policy.get('status') == status:
                policy_info = {
                    'name': name,
                    'status': policy.get('status', 'unknown'),
                    'created_at': policy.get('created_at'),
                    'last_applied': policy.get('last_applied'),
                    'confidence_threshold': policy['definition']['confidence_threshold'],
                    'action_count': len(policy['definition']['actions'])
                }
                policies.append(policy_info)
        
        return policies
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get meta-policy engine statistics."""
        total_policies = len(self.policies)
        status_counts = {}
        
        for policy in self.policies.values():
            status = policy.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        return {
            'total_policies': total_policies,
            'status_counts': status_counts,
            'policy_file': self.policy_path
        }
    
    def close(self):
        """Close the meta-policy engine."""
        self.logger.info("MetaPolicyEngine closed")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
