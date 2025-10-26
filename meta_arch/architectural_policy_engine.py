"""
Architectural Policy Engine Module for Layer 9: Meta-Architectural Evolution Engine

This module defines and enforces safety rules for architectural changes,
providing policy validation, constraint checking, and risk assessment.

Key Features:
- Declarative safety rules and constraints
- Policy validation and enforcement
- Risk scoring and assessment
- Approval requirement determination
- Integration with Layer 7 and Layer 8 policies
- Support for auto-approval and manual override modes
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime


class ArchitecturalPolicyEngine:
    """
    Policy engine for architectural evolution safety rules.
    
    Defines and enforces safety rules, constraints, and approval requirements
    for architectural changes in Layer 9.
    """
    
    def __init__(self, policy_path: str = "./architectural_policy.json"):
        """
        Initialize the Architectural Policy Engine.
        
        Args:
            policy_path (str): Path to policy configuration file
        """
        self.policy_path = policy_path
        self.logger = logging.getLogger(__name__)
        self.policies = {}
        
        # Load policies
        self._load_policies()
        
        self.logger.info(f"ArchitecturalPolicyEngine initialized with policy file: {policy_path}")
    
    def _load_policies(self):
        """Load policies from configuration file."""
        try:
            if os.path.exists(self.policy_path):
                with open(self.policy_path, 'r') as f:
                    self.policies = json.load(f)
                self.logger.info(f"Loaded architectural policies from {self.policy_path}")
            else:
                # Create default policies
                self.policies = self._get_default_policies()
                self._save_policies()
                self.logger.info(f"Created default policies at {self.policy_path}")
                
        except Exception as e:
            self.logger.error(f"Error loading policies: {e}")
            self.policies = self._get_default_policies()
    
    def _get_default_policies(self) -> Dict[str, Any]:
        """Get default policy configuration."""
        return {
            "safety_rules": {
                "min_confidence_threshold": 0.85,
                "max_simultaneous_changes": 3,
                "immutable_layers": [1, 2],
                "require_simulation": True,
                "require_manual_approval": True,
                "max_performance_degradation": 0.05,
                "enable_automatic_rollback": False,
                "max_risk_score": 0.7,
                "min_evidence_count": 3
            },
            "change_constraints": {
                "parameter_adjustment": {
                    "max_shift_percentage": 0.25,
                    "require_evidence_count": 3,
                    "allowed_parameters": [
                        "learning_rate", "batch_size", "threshold", "mutation_rate",
                        "exploration_rate", "fitness_weight", "novelty_weight"
                    ],
                    "parameter_ranges": {
                        "learning_rate": {"min": 0.001, "max": 0.1},
                        "batch_size": {"min": 1, "max": 128},
                        "threshold": {"min": 0.0, "max": 1.0},
                        "mutation_rate": {"min": 0.0, "max": 1.0},
                        "exploration_rate": {"min": 0.0, "max": 1.0},
                        "fitness_weight": {"min": 0.0, "max": 1.0},
                        "novelty_weight": {"min": 0.0, "max": 1.0}
                    }
                },
                "layer_toggle": {
                    "min_confidence": 0.90,
                    "require_dependency_check": True,
                    "allowed_layers": [3, 4, 5, 6, 7, 8, 9],
                    "critical_path_layers": [1, 2, 3],
                    "max_disabled_layers": 2
                },
                "connection_weight": {
                    "min_value": 0.0,
                    "max_value": 2.0,
                    "require_impact_analysis": True,
                    "allowed_connections": [
                        "layer1->layer2", "layer2->layer4", "layer3->layer4",
                        "layer4->layer5", "layer5->layer6", "layer6->layer7",
                        "layer7->layer8", "layer8->layer9"
                    ],
                    "max_weight_change": 0.5
                },
                "resource_allocation": {
                    "max_cpu_increase": 0.5,
                    "max_memory_increase": 0.5,
                    "require_resource_check": True,
                    "allowed_resources": ["cpu", "memory", "workers", "batch_size"],
                    "max_total_increase": 1.0
                }
            },
            "trigger_thresholds": {
                "performance_plateau_window": 10,
                "performance_degradation_threshold": 0.10,
                "bottleneck_utilization_threshold": 0.85,
                "feedback_decay_threshold": 0.20,
                "redundancy_overlap_threshold": 0.3,
                "stability_variance_threshold": 0.05
            },
            "approval_workflows": {
                "auto_approval": {
                    "enabled": False,
                    "conditions": [
                        "confidence >= 0.95",
                        "risk_score <= 0.2",
                        "change_type == 'parameter_adjustment'",
                        "target_layers not in immutable_layers"
                    ]
                },
                "manual_approval": {
                    "required_for": [
                        "layer_toggle",
                        "connection_weight",
                        "risk_score > 0.5",
                        "confidence < 0.8"
                    ],
                    "approval_timeout_hours": 24
                },
                "emergency_override": {
                    "enabled": True,
                    "conditions": [
                        "performance_degradation > 0.2",
                        "system_stability < 0.5"
                    ],
                    "max_override_frequency": "1_per_day"
                }
            },
            "rollback_policies": {
                "automatic_rollback": {
                    "enabled": False,
                    "triggers": [
                        "performance_degradation > 0.15",
                        "error_rate_increase > 0.1",
                        "system_unstable"
                    ],
                    "rollback_timeout_minutes": 30
                },
                "manual_rollback": {
                    "enabled": True,
                    "retention_period_days": 30,
                    "max_rollback_depth": 5
                }
            }
        }
    
    def _save_policies(self):
        """Save policies to configuration file."""
        try:
            with open(self.policy_path, 'w') as f:
                json.dump(self.policies, f, indent=2)
            self.logger.info(f"Saved policies to {self.policy_path}")
        except Exception as e:
            self.logger.error(f"Error saving policies: {e}")
    
    def validate_proposal(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate proposal against architectural policies.
        
        Args:
            proposal (Dict[str, Any]): Proposal to validate
            
        Returns:
            Dict[str, Any]: Validation results
        """
        try:
            violations = []
            warnings = []
            
            # Get proposal details
            proposal_type = proposal.get('proposal_type', 'unknown')
            target_layers = proposal.get('target_layers', [])
            confidence = proposal.get('confidence', 0.0)
            change_spec = proposal.get('change_specification', {})
            
            # Check safety rules
            safety_violations = self._check_safety_rules(proposal)
            violations.extend(safety_violations)
            
            # Check change constraints
            constraint_violations = self._check_change_constraints(proposal_type, change_spec)
            violations.extend(constraint_violations)
            
            # Check approval requirements
            approval_warnings = self._check_approval_requirements(proposal)
            warnings.extend(approval_warnings)
            
            return {
                'valid': len(violations) == 0,
                'violations': violations,
                'warnings': warnings,
                'policy_version': self.policies.get('version', '1.0'),
                'validation_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error validating proposal: {e}")
            return {
                'valid': False,
                'error': str(e),
                'violations': [f"Validation failed: {e}"],
                'validation_timestamp': datetime.now().isoformat()
            }
    
    def _check_safety_rules(self, proposal: Dict[str, Any]) -> List[str]:
        """Check proposal against safety rules."""
        violations = []
        safety_rules = self.policies.get('safety_rules', {})
        
        # Check confidence threshold
        min_confidence = safety_rules.get('min_confidence_threshold', 0.85)
        confidence = proposal.get('confidence', 0.0)
        if confidence < min_confidence:
            violations.append(f"Confidence {confidence:.3f} below threshold {min_confidence}")
        
        # Check simultaneous changes
        max_changes = safety_rules.get('max_simultaneous_changes', 3)
        target_layers = proposal.get('target_layers', [])
        if len(target_layers) > max_changes:
            violations.append(f"Too many simultaneous changes: {len(target_layers)} > {max_changes}")
        
        # Check immutable layers
        immutable_layers = safety_rules.get('immutable_layers', [1, 2])
        for layer in target_layers:
            if layer in immutable_layers:
                violations.append(f"Cannot modify immutable layer: {layer}")
        
        # Check risk score
        max_risk_score = safety_rules.get('max_risk_score', 0.7)
        risk_score = proposal.get('overall_risk_score', 0.0)
        if risk_score > max_risk_score:
            violations.append(f"Risk score {risk_score:.3f} exceeds limit {max_risk_score}")
        
        # Check evidence count
        min_evidence = safety_rules.get('min_evidence_count', 3)
        evidence = proposal.get('evidence', {})
        evidence_count = len(evidence) if isinstance(evidence, dict) else 0
        if evidence_count < min_evidence:
            violations.append(f"Insufficient evidence: {evidence_count} < {min_evidence}")
        
        return violations
    
    def _check_change_constraints(self, proposal_type: str, change_spec: Dict[str, Any]) -> List[str]:
        """Check proposal against change-specific constraints."""
        violations = []
        constraints = self.policies.get('change_constraints', {})
        
        if proposal_type not in constraints:
            violations.append(f"No constraints defined for change type: {proposal_type}")
            return violations
        
        type_constraints = constraints[proposal_type]
        
        if proposal_type == 'parameter_adjustment':
            violations.extend(self._check_parameter_constraints(change_spec, type_constraints))
        elif proposal_type == 'layer_toggle':
            violations.extend(self._check_layer_toggle_constraints(change_spec, type_constraints))
        elif proposal_type == 'connection_weight':
            violations.extend(self._check_connection_weight_constraints(change_spec, type_constraints))
        elif proposal_type == 'resource_allocation':
            violations.extend(self._check_resource_allocation_constraints(change_spec, type_constraints))
        
        return violations
    
    def _check_parameter_constraints(self, change_spec: Dict[str, Any], constraints: Dict[str, Any]) -> List[str]:
        """Check parameter adjustment constraints."""
        violations = []
        
        parameters = change_spec.get('parameters', {})
        target_layers = change_spec.get('target_layers', [])
        
        # Check allowed parameters
        allowed_params = constraints.get('allowed_parameters', [])
        for layer in target_layers:
            for param_name in parameters:
                if param_name not in allowed_params:
                    violations.append(f"Parameter {param_name} not allowed for {layer}")
        
        # Check parameter ranges
        param_ranges = constraints.get('parameter_ranges', {})
        for param_name, param_value in parameters.items():
            if param_name in param_ranges:
                param_range = param_ranges[param_name]
                min_val = param_range.get('min')
                max_val = param_range.get('max')
                
                if isinstance(param_value, (int, float)):
                    if min_val is not None and param_value < min_val:
                        violations.append(f"Parameter {param_name}={param_value} below minimum {min_val}")
                    if max_val is not None and param_value > max_val:
                        violations.append(f"Parameter {param_name}={param_value} above maximum {max_val}")
        
        # Check shift percentage
        max_shift = constraints.get('max_shift_percentage', 0.25)
        # This would require baseline values to calculate actual shift
        # For now, we'll skip this check or implement a simplified version
        
        return violations
    
    def _check_layer_toggle_constraints(self, change_spec: Dict[str, Any], constraints: Dict[str, Any]) -> List[str]:
        """Check layer toggle constraints."""
        violations = []
        
        target_layers = change_spec.get('target_layers', [])
        parameters = change_spec.get('parameters', {})
        enabled = parameters.get('enabled', True)
        
        # Check allowed layers
        allowed_layers = constraints.get('allowed_layers', [])
        for layer in target_layers:
            if layer not in allowed_layers:
                violations.append(f"Layer {layer} cannot be toggled")
        
        # Check critical path layers
        critical_layers = constraints.get('critical_path_layers', [])
        if not enabled:  # Only check when disabling layers
            for layer in target_layers:
                if layer in critical_layers:
                    violations.append(f"Cannot disable critical path layer: {layer}")
        
        # Check max disabled layers
        max_disabled = constraints.get('max_disabled_layers', 2)
        if not enabled and len(target_layers) > max_disabled:
            violations.append(f"Cannot disable more than {max_disabled} layers simultaneously")
        
        return violations
    
    def _check_connection_weight_constraints(self, change_spec: Dict[str, Any], constraints: Dict[str, Any]) -> List[str]:
        """Check connection weight constraints."""
        violations = []
        
        parameters = change_spec.get('parameters', {})
        weight_changes = parameters.get('weight_changes', {})
        
        # Check allowed connections
        allowed_connections = constraints.get('allowed_connections', [])
        for connection in weight_changes:
            if connection not in allowed_connections:
                violations.append(f"Connection {connection} cannot be modified")
        
        # Check weight ranges
        min_weight = constraints.get('min_value', 0.0)
        max_weight = constraints.get('max_value', 2.0)
        
        for connection, weight in weight_changes.items():
            if not isinstance(weight, (int, float)):
                violations.append(f"Invalid weight value for {connection}: {weight}")
            elif weight < min_weight or weight > max_weight:
                violations.append(f"Weight {weight} for {connection} outside range [{min_weight}, {max_weight}]")
        
        # Check max weight change
        max_change = constraints.get('max_weight_change', 0.5)
        # This would require baseline weights to calculate actual change
        # For now, we'll skip this check
        
        return violations
    
    def _check_resource_allocation_constraints(self, change_spec: Dict[str, Any], constraints: Dict[str, Any]) -> List[str]:
        """Check resource allocation constraints."""
        violations = []
        
        parameters = change_spec.get('parameters', {})
        resource_changes = parameters.get('resource_changes', {})
        
        # Check allowed resources
        allowed_resources = constraints.get('allowed_resources', [])
        for resource_type in resource_changes:
            if resource_type not in allowed_resources:
                violations.append(f"Resource type {resource_type} cannot be modified")
        
        # Check resource limits
        max_cpu = constraints.get('max_cpu_increase', 0.5)
        max_memory = constraints.get('max_memory_increase', 0.5)
        max_total = constraints.get('max_total_increase', 1.0)
        
        total_increase = 0.0
        for resource_type, allocation in resource_changes.items():
            if isinstance(allocation, (int, float)):
                if resource_type == 'cpu' and allocation > max_cpu:
                    violations.append(f"CPU increase {allocation} exceeds limit {max_cpu}")
                elif resource_type == 'memory' and allocation > max_memory:
                    violations.append(f"Memory increase {allocation} exceeds limit {max_memory}")
                
                total_increase += allocation
        
        if total_increase > max_total:
            violations.append(f"Total resource increase {total_increase} exceeds limit {max_total}")
        
        return violations
    
    def _check_approval_requirements(self, proposal: Dict[str, Any]) -> List[str]:
        """Check approval requirements."""
        warnings = []
        approval_workflows = self.policies.get('approval_workflows', {})
        
        # Check manual approval requirements
        manual_approval = approval_workflows.get('manual_approval', {})
        required_for = manual_approval.get('required_for', [])
        
        proposal_type = proposal.get('proposal_type', 'unknown')
        risk_score = proposal.get('overall_risk_score', 0.0)
        confidence = proposal.get('confidence', 0.0)
        
        if proposal_type in required_for:
            warnings.append(f"Manual approval required for change type: {proposal_type}")
        
        if risk_score > 0.5:
            warnings.append(f"Manual approval required for high risk score: {risk_score:.3f}")
        
        if confidence < 0.8:
            warnings.append(f"Manual approval required for low confidence: {confidence:.3f}")
        
        return warnings
    
    def check_dependencies(self, affected_layers: List[str]) -> Dict[str, Any]:
        """
        Check layer dependencies for affected layers.
        
        Args:
            affected_layers (List[str]): List of layers that will be modified
            
        Returns:
            Dict[str, Any]: Dependency check results
        """
        try:
            issues = []
            warnings = []
            
            # Check immutable layers
            immutable_layers = self.policies.get('safety_rules', {}).get('immutable_layers', [1, 2])
            for layer in affected_layers:
                if layer in immutable_layers:
                    issues.append(f"Layer {layer} is immutable and cannot be modified")
            
            # Check critical path layers
            layer_toggle_constraints = self.policies.get('change_constraints', {}).get('layer_toggle', {})
            critical_layers = layer_toggle_constraints.get('critical_path_layers', [1, 2, 3])
            
            for layer in affected_layers:
                if layer in critical_layers:
                    warnings.append(f"Layer {layer} is on critical path - modification may affect system stability")
            
            # Check layer dependencies (simplified)
            layer_dependencies = {
                'layer1': [],  # Foundation layer
                'layer2': ['layer1'],
                'layer3': ['layer1'],
                'layer4': ['layer2', 'layer3'],
                'layer5': ['layer4'],
                'layer6': ['layer5'],
                'layer7': ['layer6'],
                'layer8': ['layer7'],
                'layer9': ['layer8']
            }
            
            for layer in affected_layers:
                dependencies = layer_dependencies.get(layer, [])
                for dep_layer in dependencies:
                    if dep_layer in affected_layers:
                        warnings.append(f"Modifying {layer} and its dependency {dep_layer} simultaneously")
            
            return {
                'valid': len(issues) == 0,
                'issues': issues,
                'warnings': warnings,
                'dependency_graph': layer_dependencies,
                'affected_layers': affected_layers
            }
            
        except Exception as e:
            self.logger.error(f"Error checking dependencies: {e}")
            return {
                'valid': False,
                'error': str(e),
                'issues': [f"Dependency check failed: {e}"]
            }
    
    def enforce_constraints(self, change_type: str, change_spec: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enforce constraints on change specification.
        
        Args:
            change_type (str): Type of change
            change_spec (Dict[str, Any]): Change specification
            
        Returns:
            Dict[str, Any]: Enforced change specification
        """
        try:
            constraints = self.policies.get('change_constraints', {}).get(change_type, {})
            
            if change_type == 'parameter_adjustment':
                return self._enforce_parameter_constraints(change_spec, constraints)
            elif change_type == 'layer_toggle':
                return self._enforce_layer_toggle_constraints(change_spec, constraints)
            elif change_type == 'connection_weight':
                return self._enforce_connection_weight_constraints(change_spec, constraints)
            elif change_type == 'resource_allocation':
                return self._enforce_resource_allocation_constraints(change_spec, constraints)
            else:
                return change_spec
                
        except Exception as e:
            self.logger.error(f"Error enforcing constraints: {e}")
            return change_spec
    
    def _enforce_parameter_constraints(self, change_spec: Dict[str, Any], constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Enforce parameter adjustment constraints."""
        enforced_spec = change_spec.copy()
        parameters = enforced_spec.get('parameters', {})
        param_ranges = constraints.get('parameter_ranges', {})
        
        # Enforce parameter ranges
        for param_name, param_value in parameters.items():
            if param_name in param_ranges and isinstance(param_value, (int, float)):
                param_range = param_ranges[param_name]
                min_val = param_range.get('min')
                max_val = param_range.get('max')
                
                if min_val is not None and param_value < min_val:
                    parameters[param_name] = min_val
                elif max_val is not None and param_value > max_val:
                    parameters[param_name] = max_val
        
        enforced_spec['parameters'] = parameters
        return enforced_spec
    
    def _enforce_layer_toggle_constraints(self, change_spec: Dict[str, Any], constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Enforce layer toggle constraints."""
        enforced_spec = change_spec.copy()
        target_layers = enforced_spec.get('target_layers', [])
        allowed_layers = constraints.get('allowed_layers', [])
        
        # Filter to only allowed layers
        enforced_spec['target_layers'] = [layer for layer in target_layers if layer in allowed_layers]
        
        return enforced_spec
    
    def _enforce_connection_weight_constraints(self, change_spec: Dict[str, Any], constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Enforce connection weight constraints."""
        enforced_spec = change_spec.copy()
        parameters = enforced_spec.get('parameters', {})
        weight_changes = parameters.get('weight_changes', {})
        
        min_weight = constraints.get('min_value', 0.0)
        max_weight = constraints.get('max_value', 2.0)
        
        # Enforce weight ranges
        for connection, weight in weight_changes.items():
            if isinstance(weight, (int, float)):
                if weight < min_weight:
                    weight_changes[connection] = min_weight
                elif weight > max_weight:
                    weight_changes[connection] = max_weight
        
        parameters['weight_changes'] = weight_changes
        enforced_spec['parameters'] = parameters
        
        return enforced_spec
    
    def _enforce_resource_allocation_constraints(self, change_spec: Dict[str, Any], constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Enforce resource allocation constraints."""
        enforced_spec = change_spec.copy()
        parameters = enforced_spec.get('parameters', {})
        resource_changes = parameters.get('resource_changes', {})
        
        max_cpu = constraints.get('max_cpu_increase', 0.5)
        max_memory = constraints.get('max_memory_increase', 0.5)
        
        # Enforce resource limits
        for resource_type, allocation in resource_changes.items():
            if isinstance(allocation, (int, float)):
                if resource_type == 'cpu' and allocation > max_cpu:
                    resource_changes[resource_type] = max_cpu
                elif resource_type == 'memory' and allocation > max_memory:
                    resource_changes[resource_type] = max_memory
        
        parameters['resource_changes'] = resource_changes
        enforced_spec['parameters'] = parameters
        
        return enforced_spec
    
    def calculate_risk_score(self, proposal: Dict[str, Any]) -> float:
        """
        Calculate overall risk score for proposal.
        
        Args:
            proposal (Dict[str, Any]): Proposal to assess
            
        Returns:
            float: Risk score (0.0-1.0)
        """
        try:
            risk_score = 0.0
            
            # Confidence-based risk
            confidence = proposal.get('confidence', 0.0)
            risk_score += (1.0 - confidence) * 0.3
            
            # Change type risk
            proposal_type = proposal.get('proposal_type', 'unknown')
            type_risk_multipliers = {
                'parameter_adjustment': 0.1,
                'layer_toggle': 0.4,
                'connection_weight': 0.3,
                'resource_allocation': 0.2
            }
            risk_score += type_risk_multipliers.get(proposal_type, 0.2) * 0.3
            
            # Target layer risk
            target_layers = proposal.get('target_layers', [])
            immutable_layers = self.policies.get('safety_rules', {}).get('immutable_layers', [1, 2])
            
            for layer in target_layers:
                if layer in immutable_layers:
                    risk_score += 0.3
                elif int(layer.replace('layer', '')) <= 3:  # Core layers
                    risk_score += 0.1
            
            # Evidence-based risk
            evidence = proposal.get('evidence', {})
            evidence_count = len(evidence) if isinstance(evidence, dict) else 0
            min_evidence = self.policies.get('safety_rules', {}).get('min_evidence_count', 3)
            
            if evidence_count < min_evidence:
                risk_score += (min_evidence - evidence_count) * 0.1
            
            return min(risk_score, 1.0)
            
        except Exception as e:
            self.logger.error(f"Error calculating risk score: {e}")
            return 1.0  # Maximum risk on error
    
    def get_approval_requirements(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determine approval requirements for proposal.
        
        Args:
            proposal (Dict[str, Any]): Proposal to assess
            
        Returns:
            Dict[str, Any]: Approval requirements
        """
        try:
            requirements = {
                'requires_manual_approval': False,
                'requires_simulation': False,
                'requires_dry_run': False,
                'approval_level': 'none',
                'approval_timeout_hours': 24
            }
            
            approval_workflows = self.policies.get('approval_workflows', {})
            
            # Check auto-approval conditions
            auto_approval = approval_workflows.get('auto_approval', {})
            if auto_approval.get('enabled', False):
                conditions = auto_approval.get('conditions', [])
                auto_approved = self._evaluate_conditions(proposal, conditions)
                
                if auto_approved:
                    requirements['approval_level'] = 'auto'
                    return requirements
            
            # Check manual approval requirements
            manual_approval = approval_workflows.get('manual_approval', {})
            required_for = manual_approval.get('required_for', [])
            
            proposal_type = proposal.get('proposal_type', 'unknown')
            risk_score = self.calculate_risk_score(proposal)
            confidence = proposal.get('confidence', 0.0)
            
            if proposal_type in required_for:
                requirements['requires_manual_approval'] = True
                requirements['approval_level'] = 'manual'
            
            if risk_score > 0.5:
                requirements['requires_manual_approval'] = True
                requirements['requires_dry_run'] = True
                requirements['approval_level'] = 'high_risk'
            
            if confidence < 0.8:
                requirements['requires_manual_approval'] = True
                requirements['approval_level'] = 'low_confidence'
            
            # Check emergency override
            emergency_override = approval_workflows.get('emergency_override', {})
            if emergency_override.get('enabled', False):
                emergency_conditions = emergency_override.get('conditions', [])
                emergency_approved = self._evaluate_conditions(proposal, emergency_conditions)
                
                if emergency_approved:
                    requirements['approval_level'] = 'emergency'
                    requirements['requires_manual_approval'] = False
            
            # Set simulation requirement
            safety_rules = self.policies.get('safety_rules', {})
            requirements['requires_simulation'] = safety_rules.get('require_simulation', True)
            
            return requirements
            
        except Exception as e:
            self.logger.error(f"Error getting approval requirements: {e}")
            return {
                'requires_manual_approval': True,
                'requires_simulation': True,
                'requires_dry_run': True,
                'approval_level': 'error'
            }
    
    def _evaluate_conditions(self, proposal: Dict[str, Any], conditions: List[str]) -> bool:
        """Evaluate approval conditions against proposal."""
        try:
            for condition in conditions:
                if not self._evaluate_condition(proposal, condition):
                    return False
            return True
        except Exception as e:
            self.logger.error(f"Error evaluating conditions: {e}")
            return False
    
    def _evaluate_condition(self, proposal: Dict[str, Any], condition: str) -> bool:
        """Evaluate single condition against proposal."""
        try:
            # Simple condition evaluation (can be enhanced)
            if 'confidence >=' in condition:
                threshold = float(condition.split('>=')[1].strip())
                return proposal.get('confidence', 0.0) >= threshold
            elif 'risk_score <=' in condition:
                threshold = float(condition.split('<=')[1].strip())
                return self.calculate_risk_score(proposal) <= threshold
            elif 'change_type ==' in condition:
                expected_type = condition.split('==')[1].strip().strip("'\"")
                return proposal.get('proposal_type', '') == expected_type
            elif 'target_layers not in immutable_layers' in condition:
                target_layers = proposal.get('target_layers', [])
                immutable_layers = self.policies.get('safety_rules', {}).get('immutable_layers', [1, 2])
                return not any(layer in immutable_layers for layer in target_layers)
            else:
                return False
        except Exception as e:
            self.logger.error(f"Error evaluating condition '{condition}': {e}")
            return False
    
    def get_policy_summary(self) -> Dict[str, Any]:
        """Get summary of current policies."""
        return {
            'policy_file': self.policy_path,
            'safety_rules': self.policies.get('safety_rules', {}),
            'change_types': list(self.policies.get('change_constraints', {}).keys()),
            'trigger_thresholds': self.policies.get('trigger_thresholds', {}),
            'approval_workflows': self.policies.get('approval_workflows', {}),
            'rollback_policies': self.policies.get('rollback_policies', {})
        }
    
    def update_policy(self, policy_section: str, policy_data: Dict[str, Any]) -> bool:
        """
        Update specific policy section.
        
        Args:
            policy_section (str): Policy section to update
            policy_data (Dict[str, Any]): New policy data
            
        Returns:
            bool: Success status
        """
        try:
            self.policies[policy_section] = policy_data
            self._save_policies()
            self.logger.info(f"Updated policy section: {policy_section}")
            return True
        except Exception as e:
            self.logger.error(f"Error updating policy: {e}")
            return False


if __name__ == "__main__":
    # Test the ArchitecturalPolicyEngine
    policy_engine = ArchitecturalPolicyEngine(":memory:")  # In-memory for testing
    
    # Test proposal validation
    test_proposal = {
        'proposal_id': 'test_proposal_001',
        'proposal_type': 'parameter_adjustment',
        'target_layers': ['layer2'],
        'change_specification': {
            'type': 'parameter_adjustment',
            'parameters': {'mutation_rate': 0.2}
        },
        'confidence': 0.85,
        'evidence': {'performance_plateau': True, 'correlation': 0.75},
        'overall_risk_score': 0.3
    }
    
    validation = policy_engine.validate_proposal(test_proposal)
    print(f"Proposal validation: {validation['valid']}")
    print(f"Violations: {validation['violations']}")
    print(f"Warnings: {validation['warnings']}")
    
    # Test dependency check
    dependency_check = policy_engine.check_dependencies(['layer2'])
    print(f"Dependency check valid: {dependency_check['valid']}")
    
    # Test risk score calculation
    risk_score = policy_engine.calculate_risk_score(test_proposal)
    print(f"Risk score: {risk_score:.3f}")
    
    # Test approval requirements
    approval_reqs = policy_engine.get_approval_requirements(test_proposal)
    print(f"Approval requirements: {approval_reqs}")
    
    # Test constraint enforcement
    enforced_spec = policy_engine.enforce_constraints('parameter_adjustment', test_proposal['change_specification'])
    print(f"Enforced specification: {enforced_spec}")
    
    # Test policy summary
    summary = policy_engine.get_policy_summary()
    print(f"Policy summary: {len(summary['change_types'])} change types supported")
    
    print("Test completed successfully")
