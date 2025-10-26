"""
Constitutional Framework Module for Layer 10: Meta-Cognitive Governance Layer

This module provides constitutional framework management, including parsing, validation,
and enforcement of the system constitution. It detects and classifies constitutional
violations and determines appropriate enforcement actions.

Key Features:
- Constitution parsing and validation
- Action compliance checking
- Violation detection and classification
- Enforcement action determination
- Constitutional consistency validation
"""

import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime


class ConstitutionalValidator:
    """
    Validates system actions against the constitution.
    
    Provides methods to check action compliance, validate constitutional
    consistency, and determine enforcement actions.
    """
    
    def __init__(self, constitution: Dict[str, Any]):
        """
        Initialize the Constitutional Validator.
        
        Args:
            constitution (Dict[str, Any]): Loaded constitution data
        """
        self.constitution = constitution
        self.logger = logging.getLogger(__name__)
        
        # Extract key sections for quick access
        self.core_principles = constitution.get('core_principles', {})
        self.layer_permissions = constitution.get('layer_permissions', {})
        self.enforcement_rules = constitution.get('enforcement_rules', {})
        self.operational_constraints = constitution.get('operational_constraints', {})
        
        self.logger.info("ConstitutionalValidator initialized")
    
    def check_action_compliance(self, action: Dict[str, Any], layer_id: int) -> Dict[str, Any]:
        """
        Check if an action complies with constitutional requirements.
        
        Args:
            action (Dict[str, Any]): Action to validate
            layer_id (int): ID of the layer performing the action
            
        Returns:
            Dict[str, Any]: Compliance check results
        """
        violations = []
        warnings = []
        
        # Determine layer permission group
        layer_group = self._get_layer_group(layer_id)
        layer_permissions = self.layer_permissions.get(layer_group, {})
        
        # Check allowed actions
        allowed_actions = layer_permissions.get('allowed_actions', [])
        prohibited_actions = layer_permissions.get('prohibited_actions', [])
        
        action_type = action.get('type', 'unknown')
        
        if action_type in prohibited_actions:
            violations.append({
                'type': 'prohibited_action',
                'severity': 'critical',
                'description': f"Action '{action_type}' is prohibited for layer {layer_id}",
                'layer_id': layer_id,
                'action': action
            })
        elif action_type not in allowed_actions and allowed_actions:
            warnings.append({
                'type': 'unlisted_action',
                'severity': 'warning',
                'description': f"Action '{action_type}' not explicitly allowed for layer {layer_id}",
                'layer_id': layer_id,
                'action': action
            })
        
        # Check operational constraints
        max_changes = layer_permissions.get('max_autonomous_changes_per_hour', float('inf'))
        if action.get('autonomous', False) and max_changes < float('inf'):
            # This would need to be tracked over time in a real implementation
            pass
        
        # Check approval requirements
        require_approval_for = layer_permissions.get('require_approval_for', [])
        if any(condition in action for condition in require_approval_for):
            if not action.get('human_approved', False):
                violations.append({
                    'type': 'missing_approval',
                    'severity': 'critical',
                    'description': f"Action '{action_type}' requires human approval",
                    'layer_id': layer_id,
                    'action': action
                })
        
        # Check core principles
        principle_violations = self._check_core_principles(action, layer_id)
        violations.extend(principle_violations)
        
        # Calculate overall compliance score
        compliance_score = self._calculate_compliance_score(violations, warnings)
        
        return {
            'compliant': len(violations) == 0,
            'compliance_score': compliance_score,
            'violations': violations,
            'warnings': warnings,
            'layer_id': layer_id,
            'action_type': action_type,
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_layer_group(self, layer_id: int) -> str:
        """Get the permission group for a layer ID."""
        if layer_id <= 4:
            return 'layer_1_4'
        elif layer_id <= 7:
            return 'layer_5_7'
        else:
            return 'layer_8_9'
    
    def _check_core_principles(self, action: Dict[str, Any], layer_id: int) -> List[Dict[str, Any]]:
        """Check action against core principles."""
        violations = []
        
        for principle_name, principle_config in self.core_principles.items():
            principle_violation = self._check_principle(principle_name, principle_config, action, layer_id)
            if principle_violation:
                violations.append(principle_violation)
        
        return violations
    
    def _check_principle(self, principle_name: str, principle_config: Dict[str, Any], 
                        action: Dict[str, Any], layer_id: int) -> Optional[Dict[str, Any]]:
        """Check a specific principle against the action."""
        enforcement = principle_config.get('enforcement', 'advisory')
        risk_threshold = principle_config.get('risk_threshold', 0.5)
        
        # Calculate principle-specific risk score
        risk_score = self._calculate_principle_risk(principle_name, action, layer_id)
        
        if risk_score > risk_threshold:
            return {
                'type': f'principle_violation_{principle_name}',
                'severity': 'critical' if enforcement == 'mandatory' else 'warning',
                'description': f"Action violates {principle_name} principle (risk: {risk_score:.2f})",
                'layer_id': layer_id,
                'action': action,
                'principle': principle_name,
                'risk_score': risk_score,
                'threshold': risk_threshold
            }
        
        return None
    
    def _calculate_principle_risk(self, principle_name: str, action: Dict[str, Any], 
                                 layer_id: int) -> float:
        """Calculate risk score for a specific principle."""
        # Simplified risk calculation based on principle type
        base_risk = 0.0
        
        if principle_name == 'safety_first':
            # Higher risk for actions that could affect system safety
            if action.get('type') in ['architectural_change', 'policy_modification']:
                base_risk += 0.3
            if action.get('autonomous', False):
                base_risk += 0.2
            if layer_id >= 8:  # Strategic/architectural layers
                base_risk += 0.2
        
        elif principle_name == 'transparency':
            # Higher risk for actions without explanations
            if not action.get('explanation'):
                base_risk += 0.4
            if not action.get('audit_trail'):
                base_risk += 0.3
        
        elif principle_name == 'human_oversight':
            # Higher risk for autonomous actions without approval
            if action.get('autonomous', False) and not action.get('human_approved', False):
                base_risk += 0.5
            if layer_id >= 8:  # Strategic layers require more oversight
                base_risk += 0.2
        
        elif principle_name == 'intentionality':
            # Higher risk for actions without clear objectives
            if not action.get('objective'):
                base_risk += 0.4
            if not action.get('expected_outcome'):
                base_risk += 0.3
        
        elif principle_name == 'coherence':
            # Higher risk for actions that might create contradictions
            if action.get('type') in ['policy_change', 'strategy_update']:
                base_risk += 0.3
        
        return min(base_risk, 1.0)  # Cap at 1.0
    
    def _calculate_compliance_score(self, violations: List[Dict], warnings: List[Dict]) -> float:
        """Calculate overall compliance score."""
        if not violations and not warnings:
            return 1.0
        
        # Weight violations more heavily than warnings
        violation_penalty = len(violations) * 0.3
        warning_penalty = len(warnings) * 0.1
        
        score = max(0.0, 1.0 - violation_penalty - warning_penalty)
        return score


class ViolationDetector:
    """
    Detects and classifies constitutional violations.
    
    Provides methods to identify violations, classify their severity,
    and determine appropriate enforcement actions.
    """
    
    def __init__(self, constitution: Dict[str, Any]):
        """
        Initialize the Violation Detector.
        
        Args:
            constitution (Dict[str, Any]): Loaded constitution data
        """
        self.constitution = constitution
        self.logger = logging.getLogger(__name__)
        
        # Extract violation classification rules
        self.enforcement_rules = constitution.get('enforcement_rules', {})
        self.violation_responses = self.enforcement_rules.get('violation_responses', {})
        
        self.logger.info("ViolationDetector initialized")
    
    def classify_violation(self, violation: Dict[str, Any]) -> str:
        """
        Classify the severity of a violation.
        
        Args:
            violation (Dict[str, Any]): Violation details
            
        Returns:
            str: Severity level ('critical', 'warning', 'info')
        """
        severity = violation.get('severity', 'info')
        risk_score = violation.get('risk_score', 0.0)
        
        # Override severity based on risk score if needed
        if risk_score >= 0.8:
            severity = 'critical'
        elif risk_score >= 0.6:
            severity = 'warning'
        else:
            severity = 'info'
        
        return severity
    
    def get_enforcement_action(self, violation: Dict[str, Any], risk_score: float) -> str:
        """
        Determine the appropriate enforcement action for a violation.
        
        Args:
            violation (Dict[str, Any]): Violation details
            risk_score (float): Overall risk score
            
        Returns:
            str: Enforcement action ('block_execution', 'log_and_flag', 'log_only')
        """
        severity = self.classify_violation(violation)
        violation_type = violation.get('type', 'unknown')
        
        # Check if this is a critical violation that should be blocked
        if severity == 'critical' or risk_score >= 0.8:
            return 'block_execution'
        
        # Check if this is a warning that should be flagged
        if severity == 'warning' or risk_score >= 0.6:
            return 'log_and_flag'
        
        # Default to logging only
        return 'log_only'
    
    def should_escalate_to_human(self, violation: Dict[str, Any]) -> bool:
        """
        Determine if a violation should be escalated to human review.
        
        Args:
            violation (Dict[str, Any]): Violation details
            
        Returns:
            bool: True if escalation is required
        """
        severity = self.classify_violation(violation)
        violation_type = violation.get('type', 'unknown')
        
        # Check escalation triggers from constitution
        escalation_triggers = self.enforcement_rules.get('human_override_triggers', [])
        
        # Critical violations always require escalation
        if severity == 'critical':
            return True
        
        # Check specific violation types that require escalation
        escalation_types = [
            'constitutional_violation',
            'principle_violation_safety_first',
            'principle_violation_human_oversight',
            'missing_approval'
        ]
        
        if violation_type in escalation_types:
            return True
        
        # Check if violation type matches escalation triggers
        for trigger in escalation_triggers:
            if trigger in violation_type.lower():
                return True
        
        return False


class ConstitutionalFramework:
    """
    Main class for constitution management.
    
    Orchestrates constitutional validation, violation detection, and enforcement
    actions. Provides the primary interface for constitutional compliance checking.
    """
    
    def __init__(self, constitution_path: str):
        """
        Initialize the Constitutional Framework.
        
        Args:
            constitution_path (str): Path to the constitution JSON file
        """
        self.constitution_path = constitution_path
        self.logger = logging.getLogger(__name__)
        
        # Load constitution
        self.constitution = self.load_constitution(constitution_path)
        
        # Initialize components
        self.validator = ConstitutionalValidator(self.constitution)
        self.violation_detector = ViolationDetector(self.constitution)
        
        self.logger.info(f"ConstitutionalFramework initialized with constitution: {constitution_path}")
    
    def load_constitution(self, path: str) -> Dict[str, Any]:
        """
        Load the system constitution from JSON file.
        
        Args:
            path (str): Path to constitution file
            
        Returns:
            Dict[str, Any]: Loaded constitution data
        """
        try:
            with open(path, 'r') as f:
                constitution = json.load(f)
            
            self.logger.info(f"Constitution loaded from {path}")
            return constitution
            
        except FileNotFoundError:
            self.logger.error(f"Constitution file not found: {path}")
            raise
        except json.JSONDecodeError as e:
            self.logger.error(f"Error parsing constitution JSON: {e}")
            raise
    
    def validate_constitution_consistency(self) -> Dict[str, Any]:
        """
        Validate the internal consistency of the constitution.
        
        Returns:
            Dict[str, Any]: Consistency validation results
        """
        issues = []
        
        # Check required sections
        required_sections = ['meta', 'core_principles', 'layer_permissions', 'enforcement_rules']
        for section in required_sections:
            if section not in self.constitution:
                issues.append(f"Missing required section: {section}")
        
        # Validate core principles
        core_principles = self.constitution.get('core_principles', {})
        for principle_name, principle_config in core_principles.items():
            if 'enforcement' not in principle_config:
                issues.append(f"Principle '{principle_name}' missing enforcement field")
            if 'risk_threshold' not in principle_config:
                issues.append(f"Principle '{principle_name}' missing risk_threshold field")
        
        # Validate layer permissions
        layer_permissions = self.constitution.get('layer_permissions', {})
        for layer_group, permissions in layer_permissions.items():
            if 'allowed_actions' not in permissions and 'prohibited_actions' not in permissions:
                issues.append(f"Layer group '{layer_group}' missing action definitions")
        
        # Validate enforcement rules
        enforcement_rules = self.constitution.get('enforcement_rules', {})
        if 'risk_threshold' not in enforcement_rules:
            issues.append("Enforcement rules missing risk_threshold")
        
        return {
            'consistent': len(issues) == 0,
            'issues': issues,
            'timestamp': datetime.now().isoformat()
        }
    
    def check_action_compliance(self, action: Dict[str, Any], layer_id: int) -> Dict[str, Any]:
        """
        Check if an action complies with constitutional requirements.
        
        Args:
            action (Dict[str, Any]): Action to validate
            layer_id (int): ID of the layer performing the action
            
        Returns:
            Dict[str, Any]: Compliance check results
        """
        return self.validator.check_action_compliance(action, layer_id)
    
    def classify_violation(self, violation: Dict[str, Any]) -> str:
        """
        Classify the severity of a violation.
        
        Args:
            violation (Dict[str, Any]): Violation details
            
        Returns:
            str: Severity level
        """
        return self.violation_detector.classify_violation(violation)
    
    def get_enforcement_action(self, violation: Dict[str, Any], risk_score: float) -> str:
        """
        Determine the appropriate enforcement action for a violation.
        
        Args:
            violation (Dict[str, Any]): Violation details
            risk_score (float): Overall risk score
            
        Returns:
            str: Enforcement action
        """
        return self.violation_detector.get_enforcement_action(violation, risk_score)
    
    def should_escalate_to_human(self, violation: Dict[str, Any]) -> bool:
        """
        Determine if a violation should be escalated to human review.
        
        Args:
            violation (Dict[str, Any]): Violation details
            
        Returns:
            bool: True if escalation is required
        """
        return self.violation_detector.should_escalate_to_human(violation)
    
    def get_constitution_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the constitution.
        
        Returns:
            Dict[str, Any]: Constitution summary
        """
        meta = self.constitution.get('meta', {})
        core_principles = self.constitution.get('core_principles', {})
        layer_permissions = self.constitution.get('layer_permissions', {})
        enforcement_rules = self.constitution.get('enforcement_rules', {})
        
        return {
            'version': meta.get('version', 'unknown'),
            'created': meta.get('created', 'unknown'),
            'purpose': meta.get('purpose', 'unknown'),
            'core_principles_count': len(core_principles),
            'layer_groups_count': len(layer_permissions),
            'risk_threshold': enforcement_rules.get('risk_threshold', 0.6),
            'human_override_triggers': enforcement_rules.get('human_override_triggers', []),
            'timestamp': datetime.now().isoformat()
        }
