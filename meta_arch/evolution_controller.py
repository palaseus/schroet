"""
Evolution Controller Module for Layer 9: Meta-Architectural Evolution Engine

This module manages architectural change proposals and coordinates with other
layers, providing structured change proposals with validation and rollback planning.

Key Features:
- Change proposal generation and validation
- Dependency graph management and constraint checking
- Version control and configuration management
- Safety validation and risk assessment
- Integration with Layer 7 and Layer 8 data sources
- Export functionality for manual review and application
"""

import os
import json
import sqlite3
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import networkx as nx


class ChangeProposalGenerator:
    """Generates structured architectural change proposals."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.max_structural_shift = config.get('max_structural_shift', 0.25)
        self.immutable_layers = config.get('immutable_layers', [1, 2])
    
    def propose_change(self, change_spec: Dict[str, Any], evidence: Dict[str, Any],
                       confidence: float) -> Dict[str, Any]:
        """
        Create structured change proposal.
        
        Args:
            change_spec (Dict[str, Any]): Specification of proposed change
            evidence (Dict[str, Any]): Supporting evidence
            confidence (float): Confidence score (0.0-1.0)
            
        Returns:
            Dict[str, Any]: Structured proposal
        """
        try:
            proposal_id = f"proposal_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            proposal = {
                'proposal_id': proposal_id,
                'timestamp': datetime.now().isoformat(),
                'proposal_type': change_spec.get('type', 'unknown'),
                'target_layers': change_spec.get('target_layers', []),
                'change_specification': change_spec,
                'confidence': confidence,
                'evidence': evidence,
                'status': 'proposed',
                'risk_assessment': self._assess_risk(change_spec, confidence),
                'implementation_complexity': self._assess_complexity(change_spec),
                'expected_impact': self._estimate_impact(change_spec),
                'rollback_plan': self._generate_rollback_plan(change_spec)
            }
            
            return proposal
            
        except Exception as e:
            logging.getLogger(__name__).error(f"Error generating proposal: {e}")
            return {
                'proposal_id': f"error_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'error': str(e),
                'status': 'error'
            }
    
    def _assess_risk(self, change_spec: Dict[str, Any], confidence: float) -> Dict[str, Any]:
        """Assess risk level of proposed change."""
        risk_factors = []
        risk_score = 0.0
        
        # Check immutable layers
        target_layers = change_spec.get('target_layers', [])
        for layer in target_layers:
            if layer in self.immutable_layers:
                risk_factors.append(f"Targets immutable layer: {layer}")
                risk_score += 0.5
        
        # Check change magnitude
        change_type = change_spec.get('type')
        if change_type == 'parameter_adjustment':
            parameters = change_spec.get('parameters', {})
            for param_name, param_value in parameters.items():
                if isinstance(param_value, (int, float)):
                    # Estimate magnitude of change
                    if abs(param_value) > 0.5:  # Large parameter change
                        risk_factors.append(f"Large parameter change: {param_name}={param_value}")
                        risk_score += 0.2
        
        # Confidence-based risk adjustment
        if confidence < 0.7:
            risk_factors.append("Low confidence score")
            risk_score += 0.3
        
        # Determine risk level
        if risk_score > 0.7:
            risk_level = 'high'
        elif risk_score > 0.4:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        return {
            'risk_level': risk_level,
            'risk_score': min(risk_score, 1.0),
            'risk_factors': risk_factors
        }
    
    def _assess_complexity(self, change_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Assess implementation complexity."""
        complexity_score = 0.0
        complexity_factors = []
        
        change_type = change_spec.get('type')
        target_layers = change_spec.get('target_layers', [])
        
        # Layer count complexity
        if len(target_layers) > 3:
            complexity_factors.append("Multiple layers affected")
            complexity_score += 0.3
        elif len(target_layers) > 1:
            complexity_score += 0.1
        
        # Change type complexity
        if change_type == 'connection_weight':
            complexity_factors.append("Inter-layer connection modification")
            complexity_score += 0.4
        elif change_type == 'resource_allocation':
            complexity_factors.append("Resource allocation adjustment")
            complexity_score += 0.2
        elif change_type == 'layer_toggle':
            complexity_factors.append("Layer enable/disable")
            complexity_score += 0.1
        
        # Parameter complexity
        parameters = change_spec.get('parameters', {})
        if len(parameters) > 5:
            complexity_factors.append("Many parameters modified")
            complexity_score += 0.2
        
        # Determine complexity level
        if complexity_score > 0.6:
            complexity_level = 'high'
        elif complexity_score > 0.3:
            complexity_level = 'medium'
        else:
            complexity_level = 'low'
        
        return {
            'complexity_level': complexity_level,
            'complexity_score': min(complexity_score, 1.0),
            'complexity_factors': complexity_factors
        }
    
    def _estimate_impact(self, change_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate expected impact of change."""
        impact_metrics = {
            'performance_change': 0.0,
            'stability_change': 0.0,
            'resource_change': 0.0,
            'maintainability_change': 0.0
        }
        
        change_type = change_spec.get('type')
        
        if change_type == 'parameter_adjustment':
            # Estimate performance impact based on parameter changes
            parameters = change_spec.get('parameters', {})
            for param_name, param_value in parameters.items():
                if 'learning_rate' in param_name.lower():
                    impact_metrics['performance_change'] += 0.1
                    impact_metrics['stability_change'] -= 0.05
                elif 'batch_size' in param_name.lower():
                    impact_metrics['performance_change'] += 0.15
                    impact_metrics['resource_change'] += 0.1
                elif 'threshold' in param_name.lower():
                    impact_metrics['stability_change'] += 0.1
        
        elif change_type == 'layer_toggle':
            enabled = change_spec.get('parameters', {}).get('enabled', True)
            if enabled:
                impact_metrics['performance_change'] += 0.2
                impact_metrics['resource_change'] += 0.1
            else:
                impact_metrics['performance_change'] -= 0.3
                impact_metrics['resource_change'] -= 0.2
        
        elif change_type == 'connection_weight':
            impact_metrics['stability_change'] += 0.1
            impact_metrics['maintainability_change'] += 0.05
        
        # Clamp values
        for metric in impact_metrics:
            impact_metrics[metric] = max(-1.0, min(1.0, impact_metrics[metric]))
        
        return impact_metrics
    
    def _generate_rollback_plan(self, change_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Generate rollback plan for proposed change."""
        rollback_steps = []
        
        change_type = change_spec.get('type')
        target_layers = change_spec.get('target_layers', [])
        parameters = change_spec.get('parameters', {})
        
        if change_type == 'parameter_adjustment':
            for layer in target_layers:
                rollback_steps.append({
                    'step': f"Restore original parameters in {layer}",
                    'action': 'parameter_restore',
                    'target': layer,
                    'parameters': parameters
                })
        
        elif change_type == 'layer_toggle':
            enabled = parameters.get('enabled', True)
            for layer in target_layers:
                rollback_steps.append({
                    'step': f"Toggle {layer} to {not enabled}",
                    'action': 'layer_toggle',
                    'target': layer,
                    'enabled': not enabled
                })
        
        elif change_type == 'connection_weight':
            weight_changes = parameters.get('weight_changes', {})
            for connection, weight in weight_changes.items():
                rollback_steps.append({
                    'step': f"Restore connection weight for {connection}",
                    'action': 'connection_weight_restore',
                    'target': connection,
                    'original_weight': 1.0  # Default weight
                })
        
        return {
            'rollback_steps': rollback_steps,
            'estimated_rollback_time': len(rollback_steps) * 0.1,  # 0.1 seconds per step
            'rollback_complexity': 'low' if len(rollback_steps) <= 2 else 'medium' if len(rollback_steps) <= 5 else 'high'
        }


class DependencyGraphManager:
    """Manages layer dependencies and constraint checking."""
    
    def __init__(self):
        self.dependency_graph = nx.DiGraph()
        self.constraints = {}
        self._initialize_default_dependencies()
    
    def _initialize_default_dependencies(self):
        """Initialize default layer dependencies."""
        # Define layer dependencies (Layer 1 is foundation, others depend on previous layers)
        dependencies = [
            (1, 2),  # Layer 2 depends on Layer 1
            (1, 3),  # Layer 3 depends on Layer 1
            (2, 4),  # Layer 4 depends on Layer 2
            (3, 4),  # Layer 4 depends on Layer 3
            (4, 5),  # Layer 5 depends on Layer 4
            (5, 6),  # Layer 6 depends on Layer 5
            (6, 7),  # Layer 7 depends on Layer 6
            (7, 8),  # Layer 8 depends on Layer 7
            (8, 9),  # Layer 9 depends on Layer 8
        ]
        
        for source, target in dependencies:
            self.dependency_graph.add_edge(f"layer{source}", f"layer{target}")
        
        # Add constraints
        self.constraints = {
            'no_circular_dependencies': True,
            'immutable_layers': [1, 2],
            'critical_path_layers': [1, 2, 3],  # Layers that cannot be disabled
            'max_dependency_depth': 8
        }
    
    def check_dependencies(self, affected_layers: List[str]) -> Dict[str, Any]:
        """
        Check dependencies for affected layers.
        
        Args:
            affected_layers (List[str]): List of layers that will be modified
            
        Returns:
            Dict[str, Any]: Dependency check results
        """
        try:
            issues = []
            warnings = []
            
            # Check for circular dependencies
            if self._check_circular_dependencies(affected_layers):
                issues.append("Circular dependency detected")
            
            # Check immutable layers
            immutable_layers = self.constraints.get('immutable_layers', [])
            for layer in affected_layers:
                if layer in immutable_layers:
                    issues.append(f"Layer {layer} is immutable and cannot be modified")
            
            # Check critical path
            critical_layers = self.constraints.get('critical_path_layers', [])
            for layer in affected_layers:
                if layer in critical_layers:
                    warnings.append(f"Layer {layer} is on critical path - modification may affect system stability")
            
            # Check dependency depth
            max_depth = self.constraints.get('max_dependency_depth', 8)
            for layer in affected_layers:
                depth = self._calculate_dependency_depth(layer)
                if depth > max_depth:
                    warnings.append(f"Layer {layer} has high dependency depth: {depth}")
            
            return {
                'valid': len(issues) == 0,
                'issues': issues,
                'warnings': warnings,
                'dependency_graph': dict(self.dependency_graph.edges()),
                'affected_layers': affected_layers
            }
            
        except Exception as e:
            return {
                'valid': False,
                'error': str(e),
                'issues': [f"Dependency check failed: {e}"]
            }
    
    def _check_circular_dependencies(self, affected_layers: List[str]) -> bool:
        """Check for circular dependencies."""
        # Create temporary subgraph with affected layers
        subgraph = self.dependency_graph.subgraph(affected_layers)
        
        # Check for cycles
        try:
            cycles = list(nx.simple_cycles(subgraph))
            return len(cycles) > 0
        except:
            return False
    
    def _calculate_dependency_depth(self, layer: str) -> int:
        """Calculate dependency depth for a layer."""
        try:
            # Calculate longest path from layer to any other layer
            if layer not in self.dependency_graph:
                return 0
            
            # Use topological sort to find depth
            try:
                depth = nx.dag_longest_path_length(self.dependency_graph, layer)
                return depth
            except:
                return 0
        except:
            return 0
    
    def get_dependency_summary(self) -> Dict[str, Any]:
        """Get comprehensive dependency summary."""
        return {
            'total_layers': len(self.dependency_graph.nodes()),
            'total_dependencies': len(self.dependency_graph.edges()),
            'dependency_graph': dict(self.dependency_graph.edges()),
            'constraints': self.constraints,
            'critical_paths': self._find_critical_paths()
        }
    
    def _find_critical_paths(self) -> List[List[str]]:
        """Find critical dependency paths."""
        try:
            # Find all paths from layer1 to layer9
            critical_paths = []
            
            if 'layer1' in self.dependency_graph and 'layer9' in self.dependency_graph:
                try:
                    paths = list(nx.all_simple_paths(self.dependency_graph, 'layer1', 'layer9'))
                    critical_paths = paths[:3]  # Limit to first 3 paths
                except:
                    pass
            
            return critical_paths
        except:
            return []


class VersionController:
    """Manages configuration versioning and snapshots."""
    
    def __init__(self):
        self.versions = {}
        self.current_version = None
        self.version_history = []
    
    def create_version_snapshot(self, config: Dict[str, Any], 
                               proposal_id: Optional[str] = None,
                               description: str = "") -> str:
        """
        Create version snapshot of configuration.
        
        Args:
            config (Dict[str, Any]): Configuration to snapshot
            proposal_id (Optional[str]): Associated proposal ID
            description (str): Description of version
            
        Returns:
            str: Version ID
        """
        import time
        version_id = f"v{datetime.now().strftime('%Y%m%d_%H%M%S')}_{int(time.time() * 1000000) % 1000000}"
        
        version_snapshot = {
            'version_id': version_id,
            'timestamp': datetime.now().isoformat(),
            'proposal_id': proposal_id,
            'description': description,
            'config': config.copy(),
            'is_active': False
        }
        
        self.versions[version_id] = version_snapshot
        self.version_history.append(version_id)
        
        # Mark as active if it's the first version
        if self.current_version is None:
            self.current_version = version_id
            version_snapshot['is_active'] = True
        
        return version_id
    
    def get_version(self, version_id: str) -> Optional[Dict[str, Any]]:
        """Get specific version snapshot."""
        return self.versions.get(version_id)
    
    def list_versions(self) -> List[Dict[str, Any]]:
        """List all version snapshots."""
        return list(self.versions.values())
    
    def get_current_version(self) -> Optional[Dict[str, Any]]:
        """Get current active version."""
        if self.current_version:
            return self.versions.get(self.current_version)
        return None
    
    def activate_version(self, version_id: str) -> bool:
        """Activate specific version."""
        if version_id in self.versions:
            # Deactivate current version
            if self.current_version:
                self.versions[self.current_version]['is_active'] = False
            
            # Activate new version
            self.versions[version_id]['is_active'] = True
            self.current_version = version_id
            return True
        return False
    
    def get_version_diff(self, version1_id: str, version2_id: str) -> Dict[str, Any]:
        """Get differences between two versions."""
        version1 = self.get_version(version1_id)
        version2 = self.get_version(version2_id)
        
        if not version1 or not version2:
            return {'error': 'One or both versions not found'}
        
        config1 = version1['config']
        config2 = version2['config']
        
        # Calculate differences (simplified)
        differences = {
            'added_keys': [],
            'removed_keys': [],
            'modified_keys': []
        }
        
        all_keys = set(config1.keys()) | set(config2.keys())
        
        for key in all_keys:
            if key not in config1:
                differences['added_keys'].append(key)
            elif key not in config2:
                differences['removed_keys'].append(key)
            elif config1[key] != config2[key]:
                differences['modified_keys'].append({
                    'key': key,
                    'from': config1[key],
                    'to': config2[key]
                })
        
        return differences


class SafetyValidator:
    """Enforces safety rules and thresholds."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.safety_rules = config.get('safety_rules', {})
        self.min_confidence_threshold = self.safety_rules.get('min_confidence_threshold', 0.85)
        self.max_simultaneous_changes = self.safety_rules.get('max_simultaneous_changes', 3)
        self.require_simulation = self.safety_rules.get('require_simulation', True)
        self.require_manual_approval = self.safety_rules.get('require_manual_approval', True)
        self.max_performance_degradation = self.safety_rules.get('max_performance_degradation', 0.05)
    
    def validate_proposal(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate proposal against safety rules.
        
        Args:
            proposal (Dict[str, Any]): Proposal to validate
            
        Returns:
            Dict[str, Any]: Validation results
        """
        try:
            violations = []
            warnings = []
            
            # Check confidence threshold
            confidence = proposal.get('confidence', 0.0)
            if confidence < self.min_confidence_threshold:
                violations.append(f"Confidence {confidence:.3f} below threshold {self.min_confidence_threshold}")
            
            # Check change count
            target_layers = proposal.get('target_layers', [])
            if len(target_layers) > self.max_simultaneous_changes:
                violations.append(f"Too many simultaneous changes: {len(target_layers)} > {self.max_simultaneous_changes}")
            
            # Check risk level
            risk_assessment = proposal.get('risk_assessment', {})
            risk_level = risk_assessment.get('risk_level', 'low')
            if risk_level == 'high':
                violations.append("High risk level detected")
            elif risk_level == 'medium':
                warnings.append("Medium risk level - proceed with caution")
            
            # Check immutable layers
            immutable_layers = self.safety_rules.get('immutable_layers', [1, 2])
            for layer in target_layers:
                if layer in immutable_layers:
                    violations.append(f"Cannot modify immutable layer: {layer}")
            
            # Check expected performance degradation
            expected_impact = proposal.get('expected_impact', {})
            performance_change = expected_impact.get('performance_change', 0.0)
            if performance_change < -self.max_performance_degradation:
                violations.append(f"Expected performance degradation {abs(performance_change):.3f} exceeds limit {self.max_performance_degradation}")
            
            return {
                'valid': len(violations) == 0,
                'violations': violations,
                'warnings': warnings,
                'requires_manual_approval': self.require_manual_approval and len(violations) == 0,
                'requires_simulation': self.require_simulation
            }
            
        except Exception as e:
            return {
                'valid': False,
                'error': str(e),
                'violations': [f"Validation failed: {e}"]
            }
    
    def calculate_risk_score(self, proposal: Dict[str, Any]) -> float:
        """Calculate overall risk score for proposal."""
        try:
            risk_score = 0.0
            
            # Confidence-based risk
            confidence = proposal.get('confidence', 0.0)
            risk_score += (1.0 - confidence) * 0.3
            
            # Risk assessment
            risk_assessment = proposal.get('risk_assessment', {})
            risk_level = risk_assessment.get('risk_level', 'low')
            risk_multipliers = {'low': 0.1, 'medium': 0.3, 'high': 0.6}
            risk_score += risk_multipliers.get(risk_level, 0.1) * 0.4
            
            # Complexity-based risk
            implementation_complexity = proposal.get('implementation_complexity', {})
            complexity_level = implementation_complexity.get('complexity_level', 'low')
            complexity_multipliers = {'low': 0.1, 'medium': 0.2, 'high': 0.4}
            risk_score += complexity_multipliers.get(complexity_level, 0.1) * 0.3
            
            return min(risk_score, 1.0)
            
        except Exception as e:
            logging.getLogger(__name__).error(f"Error calculating risk score: {e}")
            return 1.0  # Maximum risk on error
    
    def get_approval_requirements(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Determine approval requirements for proposal."""
        try:
            requirements = {
                'requires_manual_approval': False,
                'requires_simulation': False,
                'requires_dry_run': False,
                'approval_level': 'none'
            }
            
            # Check if manual approval is required
            if self.require_manual_approval:
                requirements['requires_manual_approval'] = True
                requirements['approval_level'] = 'manual'
            
            # Check if simulation is required
            if self.require_simulation:
                requirements['requires_simulation'] = True
            
            # Check risk-based requirements
            risk_score = self.calculate_risk_score(proposal)
            if risk_score > 0.7:
                requirements['requires_manual_approval'] = True
                requirements['requires_dry_run'] = True
                requirements['approval_level'] = 'high_risk'
            elif risk_score > 0.4:
                requirements['requires_simulation'] = True
                requirements['approval_level'] = 'medium_risk'
            
            return requirements
            
        except Exception as e:
            logging.getLogger(__name__).error(f"Error getting approval requirements: {e}")
            return {
                'requires_manual_approval': True,
                'requires_simulation': True,
                'requires_dry_run': True,
                'approval_level': 'error'
            }


class EvolutionController:
    """
    Main evolution controller for Layer 9.
    
    Manages architectural change proposals, coordinates with other layers,
    and provides structured proposals with validation and rollback planning.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Evolution Controller.
        
        Args:
            config (Dict[str, Any]): Configuration parameters
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.proposal_generator = ChangeProposalGenerator(config)
        self.dependency_manager = DependencyGraphManager()
        self.version_controller = VersionController()
        self.safety_validator = SafetyValidator(config)
        
        self.logger.info("EvolutionController initialized")
    
    def propose_change(self, change_spec: Dict[str, Any], evidence: Dict[str, Any],
                       confidence: float) -> Dict[str, Any]:
        """
        Create and validate architectural change proposal.
        
        Args:
            change_spec (Dict[str, Any]): Specification of proposed change
            evidence (Dict[str, Any]): Supporting evidence
            confidence (float): Confidence score (0.0-1.0)
            
        Returns:
            Dict[str, Any]): Complete proposal with validation
        """
        try:
            # Generate proposal
            proposal = self.proposal_generator.propose_change(change_spec, evidence, confidence)
            
            if proposal.get('status') == 'error':
                return proposal
            
            # Check dependencies
            dependency_check = self.dependency_manager.check_dependencies(
                proposal.get('target_layers', [])
            )
            proposal['dependency_check'] = dependency_check
            
            # Validate safety
            safety_validation = self.safety_validator.validate_proposal(proposal)
            proposal['safety_validation'] = safety_validation
            
            # Calculate risk score
            risk_score = self.safety_validator.calculate_risk_score(proposal)
            proposal['overall_risk_score'] = risk_score
            
            # Get approval requirements
            approval_requirements = self.safety_validator.get_approval_requirements(proposal)
            proposal['approval_requirements'] = approval_requirements
            
            # Update status based on validation
            if not dependency_check.get('valid', False):
                proposal['status'] = 'dependency_violation'
            elif not safety_validation.get('valid', False):
                proposal['status'] = 'safety_violation'
            elif approval_requirements.get('requires_manual_approval', False):
                proposal['status'] = 'pending_approval'
            else:
                proposal['status'] = 'ready_for_simulation'
            
            self.logger.info(f"Generated proposal: {proposal['proposal_id']} (status: {proposal['status']})")
            return proposal
            
        except Exception as e:
            self.logger.error(f"Error proposing change: {e}")
            return {
                'proposal_id': f"error_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'error': str(e),
                'status': 'error'
            }
    
    def validate_proposal(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate existing proposal against current rules.
        
        Args:
            proposal (Dict[str, Any]): Proposal to validate
            
        Returns:
            Dict[str, Any]: Validation results
        """
        try:
            # Re-run dependency check
            dependency_check = self.dependency_manager.check_dependencies(
                proposal.get('target_layers', [])
            )
            
            # Re-run safety validation
            safety_validation = self.safety_validator.validate_proposal(proposal)
            
            # Recalculate risk score
            risk_score = self.safety_validator.calculate_risk_score(proposal)
            
            # Get approval requirements
            approval_requirements = self.safety_validator.get_approval_requirements(proposal)
            
            return {
                'proposal_id': proposal.get('proposal_id'),
                'dependency_check': dependency_check,
                'safety_validation': safety_validation,
                'overall_risk_score': risk_score,
                'approval_requirements': approval_requirements,
                'validation_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error validating proposal: {e}")
            return {
                'proposal_id': proposal.get('proposal_id'),
                'error': str(e),
                'validation_timestamp': datetime.now().isoformat()
            }
    
    def generate_rollback_plan(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate detailed rollback plan for proposal.
        
        Args:
            proposal (Dict[str, Any]): Proposal to create rollback plan for
            
        Returns:
            Dict[str, Any]: Detailed rollback plan
        """
        try:
            # Get rollback plan from proposal
            rollback_plan = proposal.get('rollback_plan', {})
            
            # Enhance with version control information
            current_version = self.version_controller.get_current_version()
            if current_version:
                rollback_plan['current_version_id'] = current_version['version_id']
                rollback_plan['current_config_snapshot'] = current_version['config']
            
            # Add dependency-aware rollback steps
            target_layers = proposal.get('target_layers', [])
            dependency_check = proposal.get('dependency_check', {})
            
            if dependency_check.get('valid', False):
                rollback_plan['dependency_safe'] = True
            else:
                rollback_plan['dependency_safe'] = False
                rollback_plan['dependency_warnings'] = dependency_check.get('warnings', [])
            
            # Add safety considerations
            safety_validation = proposal.get('safety_validation', {})
            rollback_plan['safety_considerations'] = safety_validation.get('warnings', [])
            
            return rollback_plan
            
        except Exception as e:
            self.logger.error(f"Error generating rollback plan: {e}")
            return {
                'error': str(e),
                'rollback_steps': []
            }
    
    def export_proposal(self, proposal: Dict[str, Any], format: str = 'json') -> Dict[str, Any]:
        """
        Export proposal for human review/approval.
        
        Args:
            proposal (Dict[str, Any]): Proposal to export
            format (str): Export format ('json', 'yaml', 'human_readable')
            
        Returns:
            Dict[str, Any]: Export result
        """
        try:
            if format == 'json':
                return {
                    'success': True,
                    'format': 'json',
                    'data': proposal,
                    'export_timestamp': datetime.now().isoformat()
                }
            
            elif format == 'human_readable':
                # Generate human-readable summary
                summary = self._generate_human_readable_summary(proposal)
                return {
                    'success': True,
                    'format': 'human_readable',
                    'data': summary,
                    'export_timestamp': datetime.now().isoformat()
                }
            
            else:
                return {
                    'success': False,
                    'error': f'Unsupported format: {format}'
                }
                
        except Exception as e:
            self.logger.error(f"Error exporting proposal: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _generate_human_readable_summary(self, proposal: Dict[str, Any]) -> str:
        """Generate human-readable summary of proposal."""
        try:
            summary_lines = []
            
            # Header
            summary_lines.append(f"Architectural Change Proposal: {proposal.get('proposal_id', 'Unknown')}")
            summary_lines.append(f"Generated: {proposal.get('timestamp', 'Unknown')}")
            summary_lines.append(f"Status: {proposal.get('status', 'Unknown')}")
            summary_lines.append("")
            
            # Change details
            change_spec = proposal.get('change_specification', {})
            summary_lines.append("CHANGE DETAILS:")
            summary_lines.append(f"  Type: {change_spec.get('type', 'Unknown')}")
            summary_lines.append(f"  Target Layers: {', '.join(change_spec.get('target_layers', []))}")
            summary_lines.append(f"  Confidence: {proposal.get('confidence', 0.0):.3f}")
            summary_lines.append("")
            
            # Risk assessment
            risk_assessment = proposal.get('risk_assessment', {})
            summary_lines.append("RISK ASSESSMENT:")
            summary_lines.append(f"  Risk Level: {risk_assessment.get('risk_level', 'Unknown')}")
            summary_lines.append(f"  Risk Score: {risk_assessment.get('risk_score', 0.0):.3f}")
            if risk_assessment.get('risk_factors'):
                summary_lines.append("  Risk Factors:")
                for factor in risk_assessment['risk_factors']:
                    summary_lines.append(f"    - {factor}")
            summary_lines.append("")
            
            # Expected impact
            expected_impact = proposal.get('expected_impact', {})
            summary_lines.append("EXPECTED IMPACT:")
            for metric, change in expected_impact.items():
                summary_lines.append(f"  {metric}: {change:+.3f}")
            summary_lines.append("")
            
            # Approval requirements
            approval_requirements = proposal.get('approval_requirements', {})
            summary_lines.append("APPROVAL REQUIREMENTS:")
            summary_lines.append(f"  Manual Approval Required: {approval_requirements.get('requires_manual_approval', False)}")
            summary_lines.append(f"  Simulation Required: {approval_requirements.get('requires_simulation', False)}")
            summary_lines.append(f"  Dry Run Required: {approval_requirements.get('requires_dry_run', False)}")
            summary_lines.append(f"  Approval Level: {approval_requirements.get('approval_level', 'none')}")
            
            return "\n".join(summary_lines)
            
        except Exception as e:
            return f"Error generating summary: {e}"
    
    def get_dependency_summary(self) -> Dict[str, Any]:
        """Get comprehensive dependency summary."""
        return self.dependency_manager.get_dependency_summary()
    
    def get_version_summary(self) -> Dict[str, Any]:
        """Get version control summary."""
        versions = self.version_controller.list_versions()
        current_version = self.version_controller.get_current_version()
        
        return {
            'total_versions': len(versions),
            'current_version': current_version['version_id'] if current_version else None,
            'version_history': self.version_controller.version_history,
            'latest_versions': versions[-5:] if versions else []  # Last 5 versions
        }


if __name__ == "__main__":
    # Test the EvolutionController
    config = {
        'max_structural_shift': 0.25,
        'immutable_layers': [1, 2],
        'safety_rules': {
            'min_confidence_threshold': 0.85,
            'max_simultaneous_changes': 3,
            'require_simulation': True,
            'require_manual_approval': True,
            'max_performance_degradation': 0.05
        }
    }
    
    controller = EvolutionController(config)
    
    # Test proposal generation
    change_spec = {
        'type': 'parameter_adjustment',
        'target_layers': ['layer2'],
        'parameters': {'mutation_rate': 0.2}
    }
    
    evidence = {
        'performance_plateau_detected': True,
        'historical_correlation': 0.75,
        'sample_size': 50
    }
    
    proposal = controller.propose_change(change_spec, evidence, 0.9)
    print(f"Generated proposal: {proposal['proposal_id']}")
    print(f"Status: {proposal['status']}")
    print(f"Risk Level: {proposal['risk_assessment']['risk_level']}")
    
    # Test validation
    validation = controller.validate_proposal(proposal)
    print(f"Validation valid: {validation['safety_validation']['valid']}")
    
    # Test rollback plan
    rollback_plan = controller.generate_rollback_plan(proposal)
    print(f"Rollback steps: {len(rollback_plan['rollback_steps'])}")
    
    # Test export
    export_result = controller.export_proposal(proposal, 'human_readable')
    if export_result['success']:
        print("Human-readable summary:")
        print(export_result['data'])
    
    print("Test completed successfully")
