"""
Layer 10 Interface Module for Meta-Cognitive Governance Layer

This module provides the unified API for Layer 10 operations, orchestrating
all governance components and providing comprehensive governance management.

Key Features:
- Unified API for all Layer 10 operations
- Governance cycle orchestration
- JSON export/import for external review
- Human override handling
- Comprehensive governance reporting
- Status monitoring and health checks
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from .constitutional_framework import ConstitutionalFramework
from .cross_layer_auditor import CrossLayerAuditor
from .decision_arbitrator import DecisionArbitrator
from .coherence_monitor import CoherenceMonitor
from .governance_ledger import GovernanceLedger


class GovernanceReporter:
    """
    Generates comprehensive governance reports.
    
    Provides methods to create detailed governance reports
    combining all Layer 10 activities and findings.
    """
    
    def __init__(self, governance_ledger: GovernanceLedger):
        """
        Initialize the Governance Reporter.
        
        Args:
            governance_ledger: Governance ledger instance
        """
        self.governance_ledger = governance_ledger
        self.logger = logging.getLogger(__name__)
        
        self.logger.info("GovernanceReporter initialized")
    
    def generate_governance_report(self, format: str = 'json') -> str:
        """
        Generate a comprehensive governance report.
        
        Args:
            format (str): Report format ('json' or 'text')
            
        Returns:
            str: Governance report
        """
        # Get ledger statistics
        stats = self.governance_ledger.get_statistics()
        
        # Get recent audits
        recent_audits = self.governance_ledger.query_audits({'start_date': 
            (datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)).isoformat()})
        
        # Get violation summary
        violation_summary = self.governance_ledger.get_violation_summary(days=7)
        
        # Get arbitration history
        arbitration_history = self.governance_ledger.get_arbitration_history(limit=10)
        
        # Get coherence history
        coherence_history = self.governance_ledger.get_coherence_history(window=10)
        
        report_data = {
            'report_timestamp': datetime.now().isoformat(),
            'report_type': 'comprehensive_governance_report',
            'ledger_statistics': stats,
            'recent_audits': recent_audits,
            'violation_summary': violation_summary,
            'arbitration_history': arbitration_history,
            'coherence_history': coherence_history,
            'governance_health': self._assess_governance_health(stats, violation_summary)
        }
        
        if format == 'json':
            return json.dumps(report_data, indent=2)
        else:
            return self._format_text_report(report_data)
    
    def _assess_governance_health(self, stats: Dict[str, Any], 
                                violation_summary: Dict[str, Any]) -> Dict[str, Any]:
        """Assess overall governance health."""
        health_score = 1.0
        
        # Penalize based on violations
        total_violations = violation_summary.get('total_violations', 0)
        critical_violations = violation_summary.get('critical_violations', 0)
        
        if critical_violations > 0:
            health_score -= 0.3
        if total_violations > 10:
            health_score -= 0.2
        
        # Assess based on activity levels
        if stats.get('total_audits', 0) == 0:
            health_score -= 0.1  # No audits might indicate issues
        
        health_score = max(0.0, min(1.0, health_score))
        
        if health_score >= 0.8:
            status = 'healthy'
        elif health_score >= 0.6:
            status = 'warning'
        else:
            status = 'critical'
        
        return {
            'health_score': health_score,
            'status': status,
            'assessment_timestamp': datetime.now().isoformat()
        }
    
    def _format_text_report(self, report_data: Dict[str, Any]) -> str:
        """Format report as human-readable text."""
        lines = []
        
        lines.append("=== Layer 10 Governance Report ===")
        lines.append(f"Generated: {report_data['report_timestamp']}")
        lines.append("")
        
        # Governance health
        health = report_data['governance_health']
        lines.append(f"Governance Health: {health['status'].upper()} (Score: {health['health_score']:.2f})")
        lines.append("")
        
        # Ledger statistics
        stats = report_data['ledger_statistics']
        lines.append("=== Ledger Statistics ===")
        lines.append(f"Total Audits: {stats.get('total_audits', 0)}")
        lines.append(f"Total Arbitrations: {stats.get('total_arbitrations', 0)}")
        lines.append(f"Total Coherence Snapshots: {stats.get('total_coherence_snapshots', 0)}")
        lines.append(f"Total Violations: {stats.get('total_violations', 0)}")
        lines.append("")
        
        # Violation summary
        violations = report_data['violation_summary']
        lines.append("=== Violation Summary (Last 7 Days) ===")
        lines.append(f"Total Violations: {violations.get('total_violations', 0)}")
        lines.append(f"Critical: {violations.get('critical_violations', 0)}")
        lines.append(f"Warnings: {violations.get('warning_violations', 0)}")
        lines.append(f"Info: {violations.get('info_violations', 0)}")
        lines.append(f"Blocked Actions: {violations.get('blocked_actions', 0)}")
        avg_risk_score = violations.get('avg_risk_score', 0.0)
        if avg_risk_score is None:
            avg_risk_score = 0.0
        lines.append(f"Average Risk Score: {avg_risk_score:.2f}")
        lines.append("")
        
        return "\n".join(lines)


class HumanOverrideHandler:
    """
    Manages manual interventions and human overrides.
    
    Provides methods to handle human overrides, validate override requests,
    and integrate manual decisions into the governance system.
    """
    
    def __init__(self, governance_ledger: GovernanceLedger):
        """
        Initialize the Human Override Handler.
        
        Args:
            governance_ledger: Governance ledger instance
        """
        self.governance_ledger = governance_ledger
        self.logger = logging.getLogger(__name__)
        
        self.logger.info("HumanOverrideHandler initialized")
    
    def import_human_override(self, override_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Import and process a human override.
        
        Args:
            override_data (Dict[str, Any]): Override data
            
        Returns:
            Dict[str, Any]: Override processing results
        """
        try:
            # Validate override data
            validation_result = self._validate_override_data(override_data)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': 'Invalid override data',
                    'validation_errors': validation_result['errors']
                }
            
            # Process override based on type
            override_type = override_data.get('type', 'unknown')
            
            if override_type == 'violation_override':
                result = self._process_violation_override(override_data)
            elif override_type == 'arbitration_override':
                result = self._process_arbitration_override(override_data)
            elif override_type == 'coherence_override':
                result = self._process_coherence_override(override_data)
            else:
                result = {
                    'success': False,
                    'error': f'Unknown override type: {override_type}'
                }
            
            # Record override in ledger
            if result['success']:
                self.governance_ledger.record_audit(
                    'human_override',
                    None,
                    override_data,
                    enforcement_action='override_applied'
                )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing human override: {e}")
            return {
                'success': False,
                'error': f'Exception during override processing: {str(e)}'
            }
    
    def _validate_override_data(self, override_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate human override data."""
        errors = []
        
        # Check required fields
        required_fields = ['type', 'reason', 'author', 'timestamp']
        for field in required_fields:
            if field not in override_data:
                errors.append(f"Missing required field: {field}")
        
        # Validate override type
        valid_types = ['violation_override', 'arbitration_override', 'coherence_override']
        if override_data.get('type') not in valid_types:
            errors.append(f"Invalid override type: {override_data.get('type')}")
        
        # Validate timestamp format
        timestamp = override_data.get('timestamp')
        if timestamp:
            try:
                datetime.fromisoformat(timestamp)
            except ValueError:
                errors.append("Invalid timestamp format")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    def _process_violation_override(self, override_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a violation override."""
        violation_id = override_data.get('violation_id')
        action = override_data.get('action', 'override')
        
        if violation_id:
            # Mark violation as reviewed
            self.governance_ledger.mark_violation_reviewed(violation_id, 'overridden')
            
            return {
                'success': True,
                'message': f'Violation {violation_id} overridden',
                'action': action
            }
        else:
            return {
                'success': False,
                'error': 'Missing violation_id for violation override'
            }
    
    def _process_arbitration_override(self, override_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process an arbitration override."""
        arbitration_id = override_data.get('arbitration_id')
        selected_proposal = override_data.get('selected_proposal')
        
        if arbitration_id and selected_proposal:
            # Record the override decision
            override_decision = {
                'conflict_type': 'human_override',
                'involved_layers': override_data.get('involved_layers', []),
                'proposals': override_data.get('proposals', []),
                'selected_proposal_id': selected_proposal.get('id'),
                'criteria_scores': {},
                'explanation': f"Human override: {override_data.get('reason', 'No reason provided')}",
                'confidence': 1.0  # Human decisions have full confidence
            }
            
            self.governance_ledger.record_arbitration(override_decision)
            
            return {
                'success': True,
                'message': f'Arbitration {arbitration_id} overridden',
                'selected_proposal': selected_proposal
            }
        else:
            return {
                'success': False,
                'error': 'Missing arbitration_id or selected_proposal for arbitration override'
            }
    
    def _process_coherence_override(self, override_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a coherence override."""
        coherence_score = override_data.get('coherence_score')
        beliefs_snapshot = override_data.get('beliefs_snapshot', {})
        
        if coherence_score is not None:
            # Record the override coherence snapshot
            self.governance_ledger.record_coherence_snapshot(
                coherence_score,
                beliefs_snapshot,
                recommendations=[{
                    'type': 'human_override',
                    'description': override_data.get('reason', 'Human coherence override'),
                    'priority': 'high'
                }]
            )
            
            return {
                'success': True,
                'message': f'Coherence score overridden to {coherence_score}',
                'coherence_score': coherence_score
            }
        else:
            return {
                'success': False,
                'error': 'Missing coherence_score for coherence override'
            }


class Layer10Interface:
    """
    Unified API for Layer 10: Meta-Cognitive Governance Layer.
    
    Orchestrates all Layer 10 components to provide comprehensive
    governance management and monitoring capabilities.
    """
    
    def __init__(self, config_path_or_dict = "layer10_config.json"):
        """
        Initialize the Layer 10 Interface.
        
        Args:
            config_path_or_dict (str or dict): Path to configuration file or config dictionary
        """
        self.logger = logging.getLogger(__name__)
        
        # Load configuration
        if isinstance(config_path_or_dict, dict):
            self.config = config_path_or_dict
            self.config_path = None
        else:
            self.config_path = config_path_or_dict
            self.config = self._load_config(config_path_or_dict)
        
        # Initialize components
        self.constitutional_framework = ConstitutionalFramework(
            self.config.get('constitution_path', './system_constitution.json')
        )
        
        self.governance_ledger = GovernanceLedger(
            self.config.get('ledger_path', './governance_ledger.db')
        )
        
        self.cross_layer_auditor = CrossLayerAuditor(
            self.constitutional_framework, self.config
        )
        
        self.decision_arbitrator = DecisionArbitrator(
            self.config.get('arbitration_config', {})
        )
        
        self.coherence_monitor = CoherenceMonitor(
            self.config.get('coherence_config', {})
        )
        
        # Initialize helper components
        self.governance_reporter = GovernanceReporter(self.governance_ledger)
        self.human_override_handler = HumanOverrideHandler(self.governance_ledger)
        
        # Statistics tracking
        self.stats = {
            'governance_cycles_run': 0,
            'audits_performed': 0,
            'arbitrations_resolved': 0,
            'violations_detected': 0,
            'coherence_checks': 0,
            'human_overrides': 0,
            'last_cycle_timestamp': None
        }
        
        self.logger.info("Layer10Interface initialized")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.error(f"Configuration file not found: {config_path}")
            return {}
        except json.JSONDecodeError as e:
            self.logger.error(f"Error parsing configuration JSON: {e}")
            return {}
    
    def run_governance_cycle(self, dry_run: bool = True) -> Dict[str, Any]:
        """
        Execute a complete governance cycle.
        
        Args:
            dry_run (bool): If True, only simulate without applying changes
            
        Returns:
            Dict[str, Any]: Governance cycle results
        """
        self.logger.info(f"Starting governance cycle (dry_run={dry_run})")
        
        cycle_start = datetime.now()
        cycle_results = {
            'success': True,
            'cycle_timestamp': cycle_start.isoformat(),
            'dry_run': dry_run,
            'steps_completed': [],
            'audits_performed': 0,
            'violations_detected': 0,
            'arbitrations_resolved': 0,
            'coherence_score': 0.0,
            'governance_health': 'unknown'
        }
        
        try:
            # Step 1: Collect layer outputs (simulated for demo)
            layer_outputs = self._collect_layer_outputs()
            cycle_results['steps_completed'].append('layer_outputs_collected')
            
            # Step 2: Audit all layers
            audit_results = self.audit_all_layers(layer_outputs)
            cycle_results['audits_performed'] = len(audit_results)
            cycle_results['steps_completed'].append('layers_audited')
            
            # Step 3: Check system coherence
            coherence_result = self.check_system_coherence(layer_outputs)
            cycle_results['coherence_score'] = coherence_result.get('coherence_score', 0.0)
            cycle_results['steps_completed'].append('coherence_checked')
            
            # Step 4: Detect and resolve conflicts
            conflicts = self._detect_conflicts(audit_results)
            if conflicts:
                arbitration_result = self.arbitrate_conflicts(conflicts)
                cycle_results['arbitrations_resolved'] = len(conflicts)
                cycle_results['steps_completed'].append('conflicts_arbitrated')
            
            # Step 5: Record all activities
            self._record_cycle_activities(audit_results, coherence_result, conflicts)
            cycle_results['steps_completed'].append('activities_recorded')
            
            # Step 6: Generate governance report
            governance_report = self.governance_reporter.generate_governance_report()
            cycle_results['governance_report'] = json.loads(governance_report)
            cycle_results['steps_completed'].append('report_generated')
            
            # Step 7: Assess governance health
            cycle_results['governance_health'] = self._assess_governance_health()
            
            # Update statistics
            self.stats['governance_cycles_run'] += 1
            self.stats['last_cycle_timestamp'] = cycle_start.isoformat()
            
            cycle_results['success'] = True
            cycle_results['cycle_duration'] = (datetime.now() - cycle_start).total_seconds()
            
            self.logger.info(f"Governance cycle completed successfully in {cycle_results['cycle_duration']:.2f}s")
            
        except Exception as e:
            self.logger.error(f"Error during governance cycle: {e}")
            cycle_results['success'] = False
            cycle_results['error'] = str(e)
        
        return cycle_results
    
    def _collect_layer_outputs(self) -> Dict[int, Dict[str, Any]]:
        """Collect outputs from Layers 5-9 (simulated for demo)."""
        # In a real implementation, this would connect to actual layer databases
        return {
            5: {
                'metrics': {'performance': 0.8, 'stability': 0.9},
                'anomalies': [],
                'recommendations': [{'action': 'optimize_performance', 'confidence': 0.7}]
            },
            6: {
                'decisions': [{'id': 'dec1', 'rationale': 'Resource optimization', 'confidence': 0.8}],
                'resource_allocation': {'cpu': 0.7, 'memory': 0.6}
            },
            7: {
                'insights': [{'conclusion': 'Performance is improving', 'confidence': 0.8}],
                'recommendations': [{'action': 'continue_current_strategy', 'confidence': 0.7}]
            },
            8: {
                'strategies': [{'type': 'optimization', 'confidence': 0.8}],
                'policies': [{'type': 'performance', 'description': 'Maintain current approach'}]
            },
            9: {
                'proposals': [{'type': 'parameter_adjustment', 'confidence': 0.7, 'risk_score': 0.3}],
                'architecture_changes': []
            }
        }
    
    def audit_all_layers(self, layer_outputs: Optional[Dict[int, Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
        """
        Audit all monitored layers.
        
        Args:
            layer_outputs (Optional[Dict[int, Dict[str, Any]]]): Layer outputs to audit
            
        Returns:
            List[Dict[str, Any]]: Audit results for all layers
        """
        if layer_outputs is None:
            layer_outputs = self._collect_layer_outputs()
        
        audit_results = []
        
        for layer_id, output in layer_outputs.items():
            audit_result = self.cross_layer_auditor.audit_layer_output(layer_id, output)
            audit_results.append(audit_result)
            
            # Record audit in ledger
            self.governance_ledger.record_audit(
                'layer_output',
                layer_id,
                output,
                violations=audit_result.get('violations', []),
                risk_score=audit_result.get('compliance_score', 1.0),
                enforcement_action='logged'
            )
        
        self.stats['audits_performed'] += len(audit_results)
        return audit_results
    
    def check_system_coherence(self, layer_outputs: Optional[Dict[int, Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Check system coherence across layers.
        
        Args:
            layer_outputs (Optional[Dict[int, Dict[str, Any]]]): Layer outputs to analyze
            
        Returns:
            Dict[str, Any]: Coherence analysis results
        """
        if layer_outputs is None:
            layer_outputs = self._collect_layer_outputs()
        
        # Extract beliefs
        beliefs = self.coherence_monitor.extract_beliefs(layer_outputs)
        
        # Detect contradictions
        contradictions = self.coherence_monitor.detect_contradictions(beliefs)
        
        # Calculate coherence score
        coherence_score = self.coherence_monitor.calculate_coherence_score(beliefs, contradictions)
        
        # Identify self-defeating logic
        self_defeating_logic = self.coherence_monitor.identify_self_defeating_logic(layer_outputs)
        
        # Record coherence snapshot
        self.governance_ledger.record_coherence_snapshot(
            coherence_score,
            beliefs,
            contradictions,
            self_defeating_logic
        )
        
        self.stats['coherence_checks'] += 1
        
        return {
            'coherence_score': coherence_score,
            'beliefs': beliefs,
            'contradictions': contradictions,
            'self_defeating_logic': self_defeating_logic,
            'timestamp': datetime.now().isoformat()
        }
    
    def arbitrate_conflicts(self, proposals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Arbitrate conflicts between proposals.
        
        Args:
            proposals (List[Dict[str, Any]]): Conflicting proposals
            
        Returns:
            Dict[str, Any]: Arbitration results
        """
        arbitration_result = self.decision_arbitrator.arbitrate_decision(proposals)
        
        if arbitration_result['success']:
            # Record arbitration decision
            self.governance_ledger.record_arbitration(arbitration_result)
            self.stats['arbitrations_resolved'] += 1
        
        return arbitration_result
    
    def validate_action(self, action: Dict[str, Any], layer_id: int) -> Dict[str, Any]:
        """
        Validate an action against constitutional requirements.
        
        Args:
            action (Dict[str, Any]): Action to validate
            layer_id (int): ID of the layer performing the action
            
        Returns:
            Dict[str, Any]: Validation results
        """
        compliance_result = self.constitutional_framework.check_action_compliance(action, layer_id)
        
        # Record validation in ledger
        self.governance_ledger.record_audit(
            'action_validation',
            layer_id,
            action,
            violations=compliance_result.get('violations', []),
            risk_score=1.0 - compliance_result.get('compliance_score', 1.0),
            enforcement_action='validated'
        )
        
        return compliance_result
    
    def export_governance_report(self, format: str = 'json') -> str:
        """
        Export governance report.
        
        Args:
            format (str): Export format ('json' or 'text')
            
        Returns:
            str: Governance report
        """
        return self.governance_reporter.generate_governance_report(format)
    
    def import_human_override(self, override_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Import and process a human override.
        
        Args:
            override_data (Dict[str, Any]): Override data
            
        Returns:
            Dict[str, Any]: Override processing results
        """
        result = self.human_override_handler.import_human_override(override_data)
        
        if result['success']:
            self.stats['human_overrides'] += 1
        
        return result
    
    def get_governance_status(self) -> Dict[str, Any]:
        """
        Get current governance status.
        
        Returns:
            Dict[str, Any]: Governance status
        """
        ledger_stats = self.governance_ledger.get_statistics()
        violation_summary = self.governance_ledger.get_violation_summary(days=1)
        
        return {
            'status': 'active',
            'governance_mode': self.config.get('governance_mode', 'observer_advisory'),
            'statistics': self.stats,
            'ledger_statistics': ledger_stats,
            'recent_violations': violation_summary,
            'last_update': datetime.now().isoformat()
        }
    
    def get_audit_history(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Get audit history.
        
        Args:
            filters (Optional[Dict[str, Any]]): Query filters
            
        Returns:
            List[Dict[str, Any]]: Audit history
        """
        return self.governance_ledger.query_audits(filters)
    
    def get_coherence_history(self, window: int = 10) -> List[Dict[str, Any]]:
        """
        Get coherence history.
        
        Args:
            window (int): Number of recent snapshots
            
        Returns:
            List[Dict[str, Any]]: Coherence history
        """
        return self.governance_ledger.get_coherence_history(window)
    
    def _detect_conflicts(self, audit_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect conflicts from audit results."""
        # Extract proposals from audit results
        proposals = []
        for audit_result in audit_results:
            if 'proposals' in audit_result:
                proposals.extend(audit_result['proposals'])
        
        if len(proposals) > 1:
            return self.decision_arbitrator.detect_conflicts(proposals)
        
        return []
    
    def _record_cycle_activities(self, audit_results: List[Dict[str, Any]], 
                               coherence_result: Dict[str, Any], 
                               conflicts: List[Dict[str, Any]]):
        """Record all cycle activities in the ledger."""
        # Count violations
        total_violations = sum(len(result.get('violations', [])) for result in audit_results)
        self.stats['violations_detected'] += total_violations
        
        # Record cycle summary
        cycle_summary = {
            'audit_results': audit_results,
            'coherence_result': coherence_result,
            'conflicts_detected': len(conflicts),
            'violations_detected': total_violations
        }
        
        self.governance_ledger.record_audit(
            'governance_cycle',
            None,
            cycle_summary,
            enforcement_action='cycle_completed'
        )
    
    def _assess_governance_health(self) -> str:
        """Assess overall governance health."""
        violation_summary = self.governance_ledger.get_violation_summary(days=1)
        
        critical_violations = violation_summary.get('critical_violations', 0)
        total_violations = violation_summary.get('total_violations', 0)
        
        if critical_violations > 0:
            return 'critical'
        elif total_violations > 5:
            return 'warning'
        else:
            return 'healthy'
