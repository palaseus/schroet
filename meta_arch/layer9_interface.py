"""
Layer 9 Interface Module for Meta-Architectural Evolution Engine

This module provides the unified API for Layer 9 operations, orchestrating
the interaction between all Layer 9 components and providing a clean
interface for architectural evolution management.

Key Features:
- Unified API for all Layer 9 operations
- Integration with Layer 5, 7, and 8 data sources
- Complete evolution cycle management
- Proposal export and import functionality
- System health reporting and statistics
- Observer mode operation (monitors and proposes, doesn't directly modify)
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from .architecture_monitor import ArchitectureMonitor
from .evolution_simulator import EvolutionSimulator
from .evolution_controller import EvolutionController
from .meta_evolution_ledger import MetaEvolutionLedger
from .architectural_policy_engine import ArchitecturalPolicyEngine


class Layer9Interface:
    """
    Unified API for Layer 9: Meta-Architectural Evolution Engine.
    
    Orchestrates the interaction between ArchitectureMonitor, EvolutionSimulator,
    EvolutionController, MetaEvolutionLedger, and ArchitecturalPolicyEngine to
    provide comprehensive architectural evolution capabilities.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Layer 9 Interface.
        
        Args:
            config (Dict[str, Any]): Configuration parameters
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.architecture_monitor = ArchitectureMonitor(config)
        self.evolution_simulator = EvolutionSimulator(config.get('simulation_config', {}))
        self.evolution_controller = EvolutionController(config)
        self.meta_evolution_ledger = MetaEvolutionLedger(config.get('ledger_path', './meta_evolution_ledger.db'))
        self.policy_engine = ArchitecturalPolicyEngine(config.get('policy_path', './architectural_policy.json'))
        
        # Statistics tracking
        self.stats = {
            'evolution_cycles_run': 0,
            'proposals_generated': 0,
            'proposals_simulated': 0,
            'proposals_applied': 0,
            'proposals_rolled_back': 0,
            'last_cycle_timestamp': None,
            'total_simulation_time': 0.0,
            'average_confidence': 0.0,
            'average_risk_score': 0.0
        }
        
        self.logger.info("Layer9Interface initialized")
    
    def run_evolution_cycle(self, dry_run: bool = True) -> Dict[str, Any]:
        """
        Execute full architectural evolution cycle.
        
        Args:
            dry_run (bool): If True, only simulate without recording proposals
            
        Returns:
            Dict[str, Any]: Evolution cycle results
        """
        try:
            cycle_start_time = datetime.now()
            self.logger.info(f"Starting evolution cycle (dry_run={dry_run})")
            
            # Step 1: Analyze system architecture
            architecture_analysis = self.analyze_architecture()
            if not architecture_analysis.get('success', False):
                return {
                    'success': False,
                    'error': 'Architecture analysis failed',
                    'cycle_timestamp': cycle_start_time.isoformat()
                }
            
            # Step 2: Check evolution readiness
            readiness_score = self.architecture_monitor.calculate_readiness_score()
            trigger_events = self.architecture_monitor.get_trigger_events()
            
            if readiness_score < 0.3:  # Low readiness threshold
                return {
                    'success': True,
                    'message': 'No architectural evolution needed',
                    'readiness_score': readiness_score,
                    'trigger_events': len(trigger_events),
                    'cycle_timestamp': cycle_start_time.isoformat()
                }
            
            # Step 3: Generate architectural proposals
            proposals_generated = 0
            proposals_simulated = 0
            proposals_applied = 0
            
            for trigger in trigger_events:
                # Generate proposal for this trigger
                proposal = self._generate_proposal_for_trigger(trigger, architecture_analysis)
                if proposal:
                    proposals_generated += 1
                    
                    if not dry_run:
                        # Record proposal in ledger
                        proposal_id = self.meta_evolution_ledger.record_proposal(proposal)
                        proposal['ledger_id'] = proposal_id
                        
                        # Record trigger
                        self.meta_evolution_ledger.record_trigger(
                            trigger['type'],
                            trigger['details'],
                            trigger['severity'],
                            proposal_id
                        )
                    
                    # Step 4: Simulate proposal
                    simulation_result = self.simulate_proposal(proposal)
                    if simulation_result.get('success', False):
                        proposals_simulated += 1
                        
                        if not dry_run:
                            # Record simulation
                            self.meta_evolution_ledger.record_simulation(
                                proposal.get('ledger_id', 0),
                                simulation_result
                            )
                        
                        # Step 5: Apply proposal if confidence is high enough
                        if (proposal.get('confidence', 0) >= self.config.get('confidence_threshold', 0.85) and
                            not dry_run):
                            
                            apply_result = self._apply_proposal(proposal, simulation_result)
                            if apply_result.get('success', False):
                                proposals_applied += 1
                                
                                # Record outcome
                                self.meta_evolution_ledger.record_outcome(
                                    proposal.get('ledger_id', 0),
                                    apply_result.get('actual_metrics', {}),
                                    apply_result.get('validation_status', 'success')
                                )
            
            # Update statistics
            cycle_duration = (datetime.now() - cycle_start_time).total_seconds()
            self._update_statistics(proposals_generated, proposals_simulated, proposals_applied, cycle_duration)
            
            return {
                'success': True,
                'cycle_timestamp': cycle_start_time.isoformat(),
                'cycle_duration_sec': cycle_duration,
                'readiness_score': readiness_score,
                'trigger_events': len(trigger_events),
                'proposals_generated': proposals_generated,
                'proposals_simulated': proposals_simulated,
                'proposals_applied': proposals_applied,
                'architecture_health': architecture_analysis.get('health_score', 0.0),
                'inefficiencies_detected': len(architecture_analysis.get('inefficiencies', {}))
            }
            
        except Exception as e:
            self.logger.error(f"Error in evolution cycle: {e}")
            return {
                'success': False,
                'error': str(e),
                'cycle_timestamp': datetime.now().isoformat()
            }
    
    def analyze_architecture(self) -> Dict[str, Any]:
        """
        Run comprehensive architecture analysis.
        
        Returns:
            Dict[str, Any]: Architecture analysis results
        """
        try:
            # Get system health
            health_data = self.architecture_monitor.analyze_system_health()
            
            # Detect inefficiencies
            inefficiencies = self.architecture_monitor.detect_inefficiencies()
            
            # Calculate readiness score
            readiness_score = self.architecture_monitor.calculate_readiness_score()
            
            # Get trigger events
            trigger_events = self.architecture_monitor.get_trigger_events()
            
            return {
                'success': True,
                'timestamp': datetime.now().isoformat(),
                'health_score': health_data.get('health_score', 0.0),
                'layer_performance': health_data.get('layer_performance', {}),
                'dependency_analysis': health_data.get('dependency_analysis', {}),
                'inefficiencies': inefficiencies.get('inefficiencies', {}),
                'inefficiency_score': inefficiencies.get('inefficiency_score', 0.0),
                'recommendations': inefficiencies.get('recommendations', []),
                'readiness_score': readiness_score,
                'trigger_events': trigger_events
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing architecture: {e}")
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def simulate_proposal(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulate architectural proposal in sandbox environment.
        
        Args:
            proposal (Dict[str, Any]): Proposal to simulate
            
        Returns:
            Dict[str, Any]: Simulation results
        """
        try:
            # Create sandbox environment
            current_config = self._get_current_system_config()
            sandbox_id = self.evolution_simulator.create_sandbox(current_config)
            
            try:
                # Apply change to sandbox
                change_spec = proposal.get('change_specification', {})
                apply_result = self.evolution_simulator.apply_change(sandbox_id, change_spec)
                
                if not apply_result.get('success', False):
                    return {
                        'success': False,
                        'error': f"Failed to apply change to sandbox: {apply_result.get('error', 'Unknown error')}"
                    }
                
                # Simulate outcome
                historical_data = self._load_historical_data()
                simulation_result = self.evolution_simulator.simulate_outcome(
                    sandbox_id, current_config, historical_data
                )
                
                if simulation_result.get('success', False):
                    simulation_result['sandbox_id'] = sandbox_id
                    simulation_result['proposal_id'] = proposal.get('proposal_id')
                
                return simulation_result
                
            finally:
                # Cleanup sandbox
                self.evolution_simulator.cleanup_sandbox(sandbox_id)
                
        except Exception as e:
            self.logger.error(f"Error simulating proposal: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def export_proposal(self, proposal_id: str, format: str = 'json') -> Dict[str, Any]:
        """
        Export proposal for human review/approval.
        
        Args:
            proposal_id (str): Proposal ID to export
            format (str): Export format ('json', 'human_readable')
            
        Returns:
            Dict[str, Any]: Export result
        """
        try:
            # Get proposal from ledger
            proposals = self.meta_evolution_ledger.query_proposals({'proposal_id': proposal_id})
            if not proposals:
                return {
                    'success': False,
                    'error': f'Proposal not found: {proposal_id}'
                }
            
            proposal = proposals[0]
            
            # Export using evolution controller
            export_result = self.evolution_controller.export_proposal(proposal, format)
            
            if export_result.get('success', False):
                export_result['proposal_id'] = proposal_id
                export_result['export_timestamp'] = datetime.now().isoformat()
            
            return export_result
            
        except Exception as e:
            self.logger.error(f"Error exporting proposal: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def query_evolution_history(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Query architectural evolution history.
        
        Args:
            filters (Optional[Dict[str, Any]]): Query filters
            
        Returns:
            List[Dict[str, Any]]: Evolution history
        """
        try:
            if filters is None:
                filters = {}
            
            # Query proposals
            proposals = self.meta_evolution_ledger.query_proposals(filters)
            
            # Enhance with simulation and outcome data
            enhanced_history = []
            for proposal in proposals:
                proposal_id = proposal['id']
                
                # Get comprehensive outcomes
                outcomes = self.meta_evolution_ledger.get_strategy_outcomes(proposal_id)
                
                enhanced_proposal = {
                    'proposal': proposal,
                    'simulations': outcomes.get('simulations', []),
                    'outcomes': outcomes.get('outcomes', []),
                    'triggers': outcomes.get('triggers', [])
                }
                
                enhanced_history.append(enhanced_proposal)
            
            return enhanced_history
            
        except Exception as e:
            self.logger.error(f"Error querying evolution history: {e}")
            return []
    
    def get_system_health_report(self) -> Dict[str, Any]:
        """
        Get comprehensive system health report.
        
        Returns:
            Dict[str, Any]: System health report
        """
        try:
            # Get architecture analysis
            architecture_analysis = self.analyze_architecture()
            
            # Get evolution statistics
            evolution_stats = self.meta_evolution_ledger.get_statistics()
            
            # Get policy summary
            policy_summary = self.policy_engine.get_policy_summary()
            
            # Get dependency summary
            dependency_summary = self.evolution_controller.get_dependency_summary()
            
            # Get version summary
            version_summary = self.evolution_controller.get_version_summary()
            
            return {
                'timestamp': datetime.now().isoformat(),
                'architecture_health': architecture_analysis.get('health_score', 0.0),
                'layer_performance': architecture_analysis.get('layer_performance', {}),
                'dependency_analysis': architecture_analysis.get('dependency_analysis', {}),
                'inefficiencies': architecture_analysis.get('inefficiencies', {}),
                'readiness_score': architecture_analysis.get('readiness_score', 0.0),
                'trigger_events': architecture_analysis.get('trigger_events', []),
                'evolution_statistics': evolution_stats,
                'policy_summary': policy_summary,
                'dependency_summary': dependency_summary,
                'version_summary': version_summary,
                'layer9_statistics': self.stats
            }
            
        except Exception as e:
            self.logger.error(f"Error getting system health report: {e}")
            return {
                'timestamp': datetime.now().isoformat(),
                'error': str(e)
            }
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get Layer 9 operational statistics.
        
        Returns:
            Dict[str, Any]: Statistics
        """
        try:
            # Get ledger statistics
            ledger_stats = self.meta_evolution_ledger.get_statistics()
            
            # Combine with Layer 9 stats
            combined_stats = {
                'layer9_stats': self.stats,
                'ledger_stats': ledger_stats,
                'timestamp': datetime.now().isoformat()
            }
            
            return combined_stats
            
        except Exception as e:
            self.logger.error(f"Error getting statistics: {e}")
            return {
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def _generate_proposal_for_trigger(self, trigger: Dict[str, Any], 
                                      architecture_analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate architectural proposal for specific trigger."""
        try:
            trigger_type = trigger.get('type')
            trigger_details = trigger.get('details', {})
            
            # Generate change specification based on trigger type
            change_spec = self._create_change_specification(trigger_type, trigger_details, architecture_analysis)
            if not change_spec:
                return None
            
            # Generate evidence
            evidence = self._create_evidence(trigger, architecture_analysis)
            
            # Calculate confidence
            confidence = self._calculate_confidence(trigger, architecture_analysis)
            
            # Generate proposal using evolution controller
            proposal = self.evolution_controller.propose_change(change_spec, evidence, confidence)
            
            return proposal
            
        except Exception as e:
            self.logger.error(f"Error generating proposal for trigger: {e}")
            return None
    
    def _create_change_specification(self, trigger_type: str, trigger_details: Dict[str, Any],
                                    architecture_analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create change specification based on trigger type."""
        try:
            if trigger_type == 'performance_plateau':
                # Propose parameter adjustment to break plateau
                return {
                    'type': 'parameter_adjustment',
                    'target_layers': ['layer2', 'layer3'],
                    'parameters': {
                        'mutation_rate': 0.3,  # Increase exploration
                        'learning_rate': 0.05  # Adjust learning
                    }
                }
            
            elif trigger_type == 'bottlenecks':
                # Propose resource reallocation
                bottlenecks = trigger_details.get('bottlenecks', [])
                target_layers = [b['layer'] for b in bottlenecks]
                
                return {
                    'type': 'resource_allocation',
                    'target_layers': target_layers,
                    'parameters': {
                        'resource_changes': {
                            'cpu': 0.2,  # Increase CPU allocation
                            'memory': 0.1,  # Increase memory allocation
                            'workers': 2  # Add more workers
                        }
                    }
                }
            
            elif trigger_type == 'feedback_decay':
                # Propose connection weight adjustment
                return {
                    'type': 'connection_weight',
                    'target_layers': ['layer8'],
                    'parameters': {
                        'weight_changes': {
                            'layer7->layer8': 1.2,  # Strengthen feedback
                            'layer8->layer9': 1.1   # Strengthen meta-feedback
                        }
                    }
                }
            
            elif trigger_type == 'redundancy':
                # Propose layer consolidation
                redundancy_pairs = trigger_details.get('redundancy_pairs', [])
                if redundancy_pairs:
                    # Disable one layer from each redundant pair
                    target_layers = [pair['layer2'] for pair in redundancy_pairs[:2]]  # Limit to 2
                    
                    return {
                        'type': 'layer_toggle',
                        'target_layers': target_layers,
                        'parameters': {
                            'enabled': False
                        }
                    }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error creating change specification: {e}")
            return None
    
    def _create_evidence(self, trigger: Dict[str, Any], architecture_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Create evidence for proposal."""
        try:
            evidence = {
                'trigger_type': trigger.get('type'),
                'trigger_severity': trigger.get('severity'),
                'trigger_details': trigger.get('details', {}),
                'architecture_health': architecture_analysis.get('health_score', 0.0),
                'readiness_score': architecture_analysis.get('readiness_score', 0.0),
                'detection_timestamp': datetime.now().isoformat()
            }
            
            # Add specific evidence based on trigger type
            trigger_type = trigger.get('type')
            if trigger_type == 'performance_plateau':
                evidence['plateau_duration'] = trigger.get('details', {}).get('window_size', 0)
                evidence['performance_variance'] = trigger.get('details', {}).get('variance', 0)
            elif trigger_type == 'bottlenecks':
                evidence['bottleneck_count'] = len(trigger.get('details', {}).get('bottlenecks', []))
                evidence['severity'] = trigger.get('details', {}).get('severity', 'low')
            elif trigger_type == 'feedback_decay':
                evidence['decay_trend'] = trigger.get('details', {}).get('trend', 0)
                evidence['decay_severity'] = trigger.get('details', {}).get('severity', 'low')
            
            return evidence
            
        except Exception as e:
            self.logger.error(f"Error creating evidence: {e}")
            return {}
    
    def _calculate_confidence(self, trigger: Dict[str, Any], architecture_analysis: Dict[str, Any]) -> float:
        """Calculate confidence score for proposal."""
        try:
            base_confidence = 0.5
            
            # Adjust based on trigger severity
            severity = trigger.get('severity', 'low')
            severity_multipliers = {'low': 0.1, 'medium': 0.2, 'high': 0.3}
            base_confidence += severity_multipliers.get(severity, 0.1)
            
            # Adjust based on architecture health
            health_score = architecture_analysis.get('health_score', 0.5)
            base_confidence += health_score * 0.2
            
            # Adjust based on readiness score
            readiness_score = architecture_analysis.get('readiness_score', 0.5)
            base_confidence += readiness_score * 0.2
            
            # Adjust based on evidence quality
            trigger_details = trigger.get('details', {})
            if trigger_details:
                base_confidence += 0.1
            
            return min(base_confidence, 1.0)
            
        except Exception as e:
            self.logger.error(f"Error calculating confidence: {e}")
            return 0.5
    
    def _apply_proposal(self, proposal: Dict[str, Any], simulation_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply architectural proposal (observer mode - export for manual application).
        
        Args:
            proposal (Dict[str, Any]): Proposal to apply
            simulation_result (Dict[str, Any]): Simulation results
            
        Returns:
            Dict[str, Any]: Application result
        """
        try:
            # In observer mode, we don't directly apply changes
            # Instead, we export the proposal for manual review and application
            
            # Create version snapshot
            current_config = self._get_current_system_config()
            version_tag = self.meta_evolution_ledger.create_version_snapshot(
                current_config,
                proposal.get('ledger_id'),
                f"Before applying {proposal.get('proposal_id', 'unknown')}"
            )
            
            # Export proposal for manual application
            export_result = self.export_proposal(proposal.get('proposal_id', ''), 'json')
            
            if export_result.get('success', False):
                # Simulate successful application (in real implementation, this would be manual)
                actual_metrics = simulation_result.get('predicted_metrics', {})
                
                return {
                    'success': True,
                    'application_mode': 'observer',
                    'proposal_exported': True,
                    'version_snapshot': version_tag,
                    'actual_metrics': actual_metrics,
                    'validation_status': 'simulated_success',
                    'application_timestamp': datetime.now().isoformat()
                }
            else:
                return {
                    'success': False,
                    'error': f"Failed to export proposal: {export_result.get('error', 'Unknown error')}"
                }
                
        except Exception as e:
            self.logger.error(f"Error applying proposal: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _get_current_system_config(self) -> Dict[str, Any]:
        """Get current system configuration."""
        # This would integrate with the actual system configuration
        # For now, return a mock configuration
        return {
            'layer1': {'enabled': True, 'timeout': 30},
            'layer2': {'enabled': True, 'mutation_rate': 0.1, 'learning_rate': 0.01},
            'layer3': {'enabled': True, 'fitness_threshold': 0.7},
            'layer4': {'enabled': True, 'max_workers': 4},
            'layer5': {'enabled': True, 'observation_interval': 60},
            'layer6': {'enabled': True, 'experiment_timeout': 300},
            'layer7': {'enabled': True, 'insight_threshold': 0.8},
            'layer8': {'enabled': True, 'strategy_confidence_threshold': 0.75},
            'layer9': {'enabled': True, 'evolution_mode': 'observer'},
            'inter_layer_weights': {
                'layer1->layer2': 1.0,
                'layer2->layer4': 1.0,
                'layer3->layer4': 1.0,
                'layer4->layer5': 1.0,
                'layer5->layer6': 1.0,
                'layer6->layer7': 1.0,
                'layer7->layer8': 1.0,
                'layer8->layer9': 1.0
            }
        }
    
    def _load_historical_data(self) -> List[Dict[str, Any]]:
        """Load historical performance data."""
        try:
            # This would integrate with Layer 5 metrics database
            # For now, return mock historical data
            return [
                {'metrics': {'throughput': 0.7, 'latency': 0.3, 'success_rate': 0.8}},
                {'metrics': {'throughput': 0.72, 'latency': 0.28, 'success_rate': 0.82}},
                {'metrics': {'throughput': 0.75, 'latency': 0.25, 'success_rate': 0.85}},
                {'metrics': {'throughput': 0.73, 'latency': 0.27, 'success_rate': 0.83}},
                {'metrics': {'throughput': 0.76, 'latency': 0.24, 'success_rate': 0.86}}
            ]
        except Exception as e:
            self.logger.warning(f"Could not load historical data: {e}")
            return []
    
    def _update_statistics(self, proposals_generated: int, proposals_simulated: int,
                          proposals_applied: int, cycle_duration: float):
        """Update Layer 9 statistics."""
        try:
            self.stats['evolution_cycles_run'] += 1
            self.stats['proposals_generated'] += proposals_generated
            self.stats['proposals_simulated'] += proposals_simulated
            self.stats['proposals_applied'] += proposals_applied
            self.stats['last_cycle_timestamp'] = datetime.now().isoformat()
            self.stats['total_simulation_time'] += cycle_duration
            
            # Update averages
            if self.stats['proposals_generated'] > 0:
                self.stats['average_confidence'] = 0.8  # Mock value
                self.stats['average_risk_score'] = 0.3  # Mock value
                
        except Exception as e:
            self.logger.error(f"Error updating statistics: {e}")


if __name__ == "__main__":
    # Test the Layer9Interface
    config = {
        'evolution_mode': 'observer',
        'simulation_mode': 'heuristic',
        'confidence_threshold': 0.85,
        'max_structural_shift': 0.25,
        'immutable_layers': [1, 2],
        'ledger_path': ':memory:',
        'policy_path': ':memory:',
        'monitoring_config': {
            'metrics_sources': {
                'layer5_db': ':memory:',
                'layer7_kg': ':memory:',
                'layer8_ledger': ':memory:'
            }
        },
        'simulation_config': {
            'simulation_mode': 'heuristic',
            'monte_carlo_iterations': 100,
            'confidence_level': 0.95,
            'historical_baseline_window': 10
        }
    }
    
    interface = Layer9Interface(config)
    
    # Test architecture analysis
    analysis = interface.analyze_architecture()
    print(f"Architecture analysis success: {analysis['success']}")
    print(f"Health score: {analysis.get('health_score', 0.0):.3f}")
    print(f"Readiness score: {analysis.get('readiness_score', 0.0):.3f}")
    
    # Test evolution cycle (dry run)
    cycle_result = interface.run_evolution_cycle(dry_run=True)
    print(f"Evolution cycle success: {cycle_result['success']}")
    print(f"Proposals generated: {cycle_result.get('proposals_generated', 0)}")
    print(f"Proposals simulated: {cycle_result.get('proposals_simulated', 0)}")
    
    # Test system health report
    health_report = interface.get_system_health_report()
    print(f"Health report timestamp: {health_report['timestamp']}")
    
    # Test statistics
    stats = interface.get_statistics()
    print(f"Statistics: {len(stats)} sections")
    
    print("Test completed successfully")
