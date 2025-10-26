"""
Layer 11 Interface

Unified API orchestrating all Layer 11 functions including improvement cycles,
stress testing, proposal evaluation, and governance integration.
"""

import json
import logging
import time
import random
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path

from .improvement_ledger import ImprovementLedger
from .performance_monitor import PerformanceMonitor
from .improvement_generator import ImprovementGenerator, ImprovementProposal
from .stress_test_suite import StressTestSuite, StressTestType, StressTestResult
from .sandbox_manager import SandboxManager
from .risk_assessor import RiskAssessor, RiskAssessment

# Import Layer 10 for governance integration
try:
    from ..governance.layer10_interface import Layer10Interface
except ImportError:
    Layer10Interface = None


class Layer11Interface:
    """Unified API for Layer 11: Continuous Self-Improvement & Stress-Testing Engine."""
    
    def __init__(self, config_path_or_dict: str = "layer11_config.json"):
        self.logger = logging.getLogger(__name__)
        
        # Load configuration
        if isinstance(config_path_or_dict, dict):
            self.config = config_path_or_dict
            self.config_path = None
        else:
            self.config_path = config_path_or_dict
            self.config = self._load_config(config_path_or_dict)
        
        # Initialize components
        self.improvement_ledger = ImprovementLedger(
            self.config['integration']['layer11_improvement_ledger']
        )
        self.performance_monitor = PerformanceMonitor(self.config)
        self.improvement_generator = ImprovementGenerator(self.config)
        self.stress_test_suite = StressTestSuite(self.config)
        self.sandbox_manager = SandboxManager(self.config)
        self.risk_assessor = RiskAssessor(self.config)
        
        # Autonomy mode
        self.autonomy_mode = self.config.get('autonomy_mode', 'advisory_conditional')
        self.confidence_threshold = self.config.get('confidence_threshold_auto_apply', 0.85)
        self.risk_threshold = self.config.get('risk_threshold_max', 0.4)
        
        # Layer 10 integration (governance)
        self.layer10_interface = None
        self._initialize_layer10_integration()
        
        self.logger.info(f"Layer 11 Interface initialized in {self.autonomy_mode} mode")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from file."""
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            self.logger.info(f"Configuration loaded from {config_path}")
            return config
        except Exception as e:
            self.logger.error(f"Error loading configuration from {config_path}: {e}")
            raise
    
    def _initialize_layer10_integration(self):
        """Initialize Layer 10 governance integration."""
        try:
            # Import Layer 10 interface
            from governance.layer10_interface import Layer10Interface
            
            # Initialize with Layer 10 config
            layer10_config_path = self.config.get('integration', {}).get('layer10_config', 'layer10_config.json')
            self.layer10_interface = Layer10Interface(layer10_config_path)
            
            self.logger.info("Layer 10 governance integration initialized")
            
        except Exception as e:
            self.logger.warning(f"Layer 10 integration not available: {e}")
            self.layer10_interface = None
    
    def run_improvement_cycle(self, dry_run: bool = False) -> Dict[str, Any]:
        """Execute a full improvement cycle."""
        cycle_start = time.time()
        cycle_id = f"cycle_{int(cycle_start)}"
        
        self.logger.info(f"Starting improvement cycle {cycle_id} (dry_run={dry_run})")
        
        try:
            # Step 1: Collect performance data
            self.logger.info("Step 1: Collecting performance data")
            performance_summary = self.performance_monitor.get_performance_summary()
            
            # Log health snapshot
            health_snapshot_id = self.improvement_ledger.log_health_snapshot(
                coherence_score=performance_summary.get('overall_health_score', 0.0),
                performance_metrics=performance_summary,
                violation_count=len(performance_summary.get('anomalies', [])),
                layer_health={layer: data.get('health_score', 0.0) 
                            for layer, data in performance_summary.get('layers', {}).items()},
                overall_health_score=performance_summary.get('overall_health_score', 0.0)
            )
            
            # Step 2: Generate improvement proposals
            self.logger.info("Step 2: Generating improvement proposals")
            proposals = self.improvement_generator.generate_proposals(performance_summary)
            
            if not proposals:
                self.logger.info("No improvement proposals generated")
                return {
                    'cycle_id': cycle_id,
                    'status': 'completed',
                    'proposals_generated': 0,
                    'proposals_applied': 0,
                    'duration_seconds': time.time() - cycle_start,
                    'dry_run': dry_run
                }
            
            # Step 3: Assess risk for each proposal
            self.logger.info("Step 3: Assessing proposal risks")
            risk_assessments = []
            for proposal in proposals:
                # Get governance context
                governance_context = self._get_governance_context()
                
                # Assess risk
                risk_assessment = self.risk_assessor.assess_proposal_risk(
                    proposal.__dict__, governance_context
                )
                risk_assessments.append(risk_assessment)
                
                # Log proposal
                proposal_id = self.improvement_ledger.log_proposal(
                    proposal_type=proposal.proposal_type.value,
                    target_layer=proposal.target_layer,
                    proposal_data=proposal.proposal_data,
                    risk_score=risk_assessment.overall_risk_score,
                    confidence=risk_assessment.confidence,
                    rationale=proposal.rationale,
                    expected_outcome=proposal.expected_outcome
                )
                
                # Store proposal ID for tracking
                proposal.proposal_id = proposal_id
            
            # Step 4: Apply Pareto optimization
            self.logger.info("Step 4: Applying Pareto optimization")
            pareto_proposals = self.risk_assessor.apply_pareto_optimization(
                [p.__dict__ for p in proposals], risk_assessments
            )
            
            # Step 5: Execute proposals based on autonomy mode
            self.logger.info(f"Step 5: Executing proposals in {self.autonomy_mode} mode")
            applied_proposals = []
            
            for proposal_dict, risk_assessment in pareto_proposals:
                proposal = next(p for p in proposals if p.__dict__ == proposal_dict)
                
                # Check if should auto-apply
                should_apply = self._should_apply_proposal(proposal, risk_assessment, dry_run)
                
                if should_apply:
                    try:
                        # Execute proposal
                        execution_result = self._execute_proposal(proposal, risk_assessment, dry_run)
                        applied_proposals.append((proposal, execution_result))
                        
                        # Log applied improvement
                        if not dry_run:
                            self.improvement_ledger.log_applied_improvement(
                                proposal_id=proposal.proposal_id,
                                outcome=execution_result.get('outcome', 'success'),
                                rollback_snapshot=execution_result.get('rollback_snapshot'),
                                metrics_before=execution_result.get('metrics_before'),
                                metrics_after=execution_result.get('metrics_after'),
                                governance_approval=execution_result.get('governance_approval')
                            )
                        
                    except Exception as e:
                        self.logger.error(f"Error executing proposal: {e}")
                        # Log error
                        self.improvement_ledger.log_activity(
                            activity_type='proposal_execution_error',
                            activity_data={'proposal_id': proposal.proposal_id, 'error': str(e)},
                            outcome='failed',
                            error_message=str(e)
                        )
                else:
                    self.logger.info(f"Proposal {proposal.proposal_id} not applied (risk/confidence threshold)")
            
            # Step 6: Generate cycle report
            cycle_duration = time.time() - cycle_start
            cycle_report = {
                'cycle_id': cycle_id,
                'status': 'completed',
                'duration_seconds': cycle_duration,
                'dry_run': dry_run,
                'proposals_generated': len(proposals),
                'proposals_evaluated': len(pareto_proposals),
                'proposals_applied': len(applied_proposals),
                'performance_summary': performance_summary,
                'applied_proposals': [
                    {
                        'proposal_id': p.proposal_id,
                        'proposal_type': p.proposal_type.value,
                        'target_layer': p.target_layer,
                        'outcome': result.get('outcome', 'unknown')
                    }
                    for p, result in applied_proposals
                ],
                'autonomy_mode': self.autonomy_mode
            }
            
            # Log cycle completion
            self.improvement_ledger.log_activity(
                activity_type='improvement_cycle',
                activity_data=cycle_report,
                outcome='completed'
            )
            
            self.logger.info(f"Improvement cycle {cycle_id} completed in {cycle_duration:.2f}s")
            return cycle_report
            
        except Exception as e:
            self.logger.error(f"Error in improvement cycle {cycle_id}: {e}")
            
            # Log error
            self.improvement_ledger.log_activity(
                activity_type='improvement_cycle',
                activity_data={'cycle_id': cycle_id},
                outcome='failed',
                error_message=str(e)
            )
            
            return {
                'cycle_id': cycle_id,
                'status': 'failed',
                'error': str(e),
                'duration_seconds': time.time() - cycle_start,
                'dry_run': dry_run
            }
    
    def run_stress_tests(self, test_types: List[str] = None) -> Dict[str, Any]:
        """Execute stress test suite."""
        self.logger.info("Starting stress test execution")
        
        try:
            # Convert string test types to enum
            if test_types:
                stress_test_types = [StressTestType(test_type) for test_type in test_types]
            else:
                stress_test_types = None
            
            # Execute stress tests
            results = self.stress_test_suite.run_stress_tests(stress_test_types)
            
            # Log results
            for result in results:
                self.improvement_ledger.log_stress_test(
                    test_type=result.test_type.value,
                    parameters=result.parameters,
                    outcome=result.outcome,
                    metrics_before=result.metrics_before,
                    metrics_after=result.metrics_after,
                    rollback_snapshot=result.rollback_snapshot,
                    duration_seconds=result.duration_seconds
                )
            
            # Generate summary
            summary = {
                'timestamp': datetime.now().isoformat(),
                'total_tests': len(results),
                'passed_tests': sum(1 for r in results if r.success),
                'failed_tests': sum(1 for r in results if not r.success),
                'test_results': [
                    {
                        'test_type': r.test_type.value,
                        'outcome': r.outcome,
                        'success': r.success,
                        'duration_seconds': r.duration_seconds
                    }
                    for r in results
                ],
                'statistics': self.stress_test_suite.get_test_statistics()
            }
            
            self.logger.info(f"Stress tests completed: {summary['passed_tests']}/{summary['total_tests']} passed")
            return summary
            
        except Exception as e:
            self.logger.error(f"Error executing stress tests: {e}")
            return {
                'timestamp': datetime.now().isoformat(),
                'status': 'failed',
                'error': str(e)
            }
    
    def evaluate_proposal(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate a specific proposal."""
        self.logger.info(f"Evaluating proposal: {proposal.get('proposal_type', 'unknown')}")
        
        try:
            # Assess risk
            governance_context = self._get_governance_context()
            risk_assessment = self.risk_assessor.assess_proposal_risk(proposal, governance_context)
            
            # Check governance approval if Layer 10 is available
            governance_approval = None
            if self.layer10_interface:
                try:
                    governance_result = self.layer10_interface.validate_proposal(proposal)
                    governance_approval = governance_result.get('approval_status', 'unknown')
                except Exception as e:
                    self.logger.warning(f"Governance validation failed: {e}")
                    governance_approval = 'validation_failed'
            
            # Determine if should apply
            should_apply = self._should_apply_proposal(
                proposal, risk_assessment, dry_run=False
            )
            
            evaluation_result = {
                'proposal': proposal,
                'risk_assessment': {
                    'overall_risk_score': risk_assessment.overall_risk_score,
                    'risk_level': risk_assessment.risk_level.value,
                    'confidence': risk_assessment.confidence,
                    'recommendations': risk_assessment.recommendations
                },
                'governance_approval': governance_approval,
                'should_apply': should_apply,
                'autonomy_mode': self.autonomy_mode,
                'evaluation_timestamp': datetime.now().isoformat()
            }
            
            return evaluation_result
            
        except Exception as e:
            self.logger.error(f"Error evaluating proposal: {e}")
            return {
                'proposal': proposal,
                'error': str(e),
                'evaluation_timestamp': datetime.now().isoformat()
            }
    
    def get_system_health_report(self) -> Dict[str, Any]:
        """Get comprehensive system health report."""
        try:
            # Get performance summary
            performance_summary = self.performance_monitor.get_performance_summary()
            
            # Get improvement ledger statistics
            ledger_stats = self.improvement_ledger.get_statistics()
            
            # Get stress test statistics
            stress_test_stats = self.stress_test_suite.get_test_statistics()
            
            # Get sandbox status
            sandbox_status = self.sandbox_manager.get_sandbox_status()
            
            # Get governance health if available
            governance_health = None
            if self.layer10_interface:
                try:
                    governance_health = self.layer10_interface.get_governance_health()
                except Exception as e:
                    self.logger.warning(f"Could not get governance health: {e}")
            
            health_report = {
                'timestamp': datetime.now().isoformat(),
                'overall_health': performance_summary.get('overall_health', 'unknown'),
                'overall_health_score': performance_summary.get('overall_health_score', 0.0),
                'performance_summary': performance_summary,
                'improvement_statistics': ledger_stats,
                'stress_test_statistics': stress_test_stats,
                'sandbox_status': sandbox_status,
                'governance_health': governance_health,
                'autonomy_mode': self.autonomy_mode,
                'layer11_status': 'operational'
            }
            
            return health_report
            
        except Exception as e:
            self.logger.error(f"Error generating health report: {e}")
            return {
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'layer11_status': 'error'
            }
    
    def export_improvement_report(self, format: str = 'json') -> str:
        """Generate comprehensive improvement report."""
        try:
            # Get all data
            health_report = self.get_system_health_report()
            proposals = self.improvement_ledger.get_proposals(limit=100)
            stress_tests = self.improvement_ledger.get_stress_tests(limit=50)
            health_snapshots = self.improvement_ledger.get_health_snapshots(limit=20)
            
            report_data = {
                'report_timestamp': datetime.now().isoformat(),
                'health_report': health_report,
                'recent_proposals': proposals,
                'recent_stress_tests': stress_tests,
                'health_snapshots': health_snapshots,
                'layer11_configuration': {
                    'autonomy_mode': self.autonomy_mode,
                    'confidence_threshold': self.confidence_threshold,
                    'risk_threshold': self.risk_threshold
                }
            }
            
            if format == 'json':
                return json.dumps(report_data, indent=2, default=str)
            else:
                return str(report_data)
                
        except Exception as e:
            self.logger.error(f"Error generating improvement report: {e}")
            return f"Error generating report: {e}"
    
    def rollback_improvement(self, improvement_id: int) -> Dict[str, Any]:
        """Rollback a specific applied improvement."""
        self.logger.info(f"Rolling back improvement {improvement_id}")
        
        try:
            # Get applied improvement details
            applied_improvements = self.improvement_ledger.get_applied_improvements(improvement_id)
            
            if not applied_improvements:
                return {
                    'status': 'failed',
                    'error': f'Improvement {improvement_id} not found'
                }
            
            improvement = applied_improvements[0]
            rollback_snapshot = improvement.get('rollback_snapshot')
            
            if not rollback_snapshot:
                return {
                    'status': 'failed',
                    'error': 'No rollback snapshot available'
                }
            
            # Execute rollback
            rollback_result = self._execute_rollback(improvement_id, rollback_snapshot)
            
            # Log rollback activity
            self.improvement_ledger.log_activity(
                activity_type='rollback',
                activity_data={
                    'improvement_id': improvement_id,
                    'rollback_snapshot': rollback_snapshot
                },
                outcome=rollback_result.get('status', 'unknown')
            )
            
            return rollback_result
            
        except Exception as e:
            self.logger.error(f"Error rolling back improvement {improvement_id}: {e}")
            return {
                'status': 'failed',
                'error': str(e)
            }
    
    def _should_apply_proposal(self, proposal: Any, risk_assessment: RiskAssessment, 
                             dry_run: bool) -> bool:
        """Determine if proposal should be applied based on autonomy mode and risk."""
        if dry_run:
            return False
        
        if self.autonomy_mode == 'observer':
            return False
        elif self.autonomy_mode == 'advisory':
            return False
        elif self.autonomy_mode == 'advisory_conditional':
            return self.risk_assessor.should_auto_apply(risk_assessment, self.confidence_threshold)
        elif self.autonomy_mode == 'conditional_auto':
            return self.risk_assessor.should_auto_apply(risk_assessment, self.confidence_threshold)
        else:
            return False
    
    def _execute_proposal(self, proposal: ImprovementProposal, 
                         risk_assessment: RiskAssessment, dry_run: bool) -> Dict[str, Any]:
        """Execute a proposal with sandbox validation."""
        try:
            # Create sandbox for validation
            sandbox = self.sandbox_manager.create_sandbox(
                proposal_data=proposal.__dict__
            )
            
            # Execute in sandbox
            sandbox_result = self.sandbox_manager.execute_in_sandbox(
                sandbox.sandbox_id, proposal.__dict__
            )
            
            if not sandbox_result.get('success', False):
                # Sandbox execution failed
                self.sandbox_manager.destroy_sandbox(sandbox.sandbox_id)
                return {
                    'outcome': 'sandbox_failed',
                    'error': sandbox_result.get('error', 'Unknown sandbox error'),
                    'rollback_snapshot': None
                }
            
            if dry_run:
                # Dry run - just validate in sandbox
                self.sandbox_manager.destroy_sandbox(sandbox.sandbox_id)
                return {
                    'outcome': 'validated_in_sandbox',
                    'sandbox_result': sandbox_result,
                    'rollback_snapshot': None
                }
            
            # Get governance approval if required
            governance_approval = None
            if self.layer10_interface and risk_assessment.overall_risk_score > 0.3:
                try:
                    governance_result = self.layer10_interface.validate_proposal(proposal.__dict__)
                    governance_approval = governance_result.get('approval_status', 'unknown')
                    
                    if governance_approval != 'approved':
                        self.sandbox_manager.destroy_sandbox(sandbox.sandbox_id)
                        return {
                            'outcome': 'governance_rejected',
                            'governance_approval': governance_approval,
                            'rollback_snapshot': None
                        }
                except Exception as e:
                    self.logger.warning(f"Governance validation failed: {e}")
                    governance_approval = 'validation_failed'
            
            # Execute proposal in live system
            live_result = self._execute_live_proposal(proposal, sandbox_result)
            
            # Compare sandbox vs live results
            comparison = self.sandbox_manager.compare_sandbox_vs_live(
                sandbox.sandbox_id, live_result.get('metrics', {})
            )
            
            # Clean up sandbox
            self.sandbox_manager.destroy_sandbox(sandbox.sandbox_id)
            
            return {
                'outcome': 'executed_successfully',
                'sandbox_result': sandbox_result,
                'live_result': live_result,
                'sandbox_comparison': comparison,
                'governance_approval': governance_approval,
                'rollback_snapshot': live_result.get('rollback_snapshot')
            }
            
        except Exception as e:
            self.logger.error(f"Error executing proposal: {e}")
            return {
                'outcome': 'execution_failed',
                'error': str(e),
                'rollback_snapshot': None
            }
    
    def _execute_live_proposal(self, proposal: ImprovementProposal, 
                             sandbox_result: Dict[str, Any]) -> Dict[str, Any]:
        """Execute proposal in live system."""
        # In a real implementation, this would apply the proposal to the actual system
        # For now, simulate the execution
        
        proposal_type = proposal.proposal_type.value
        target_layer = proposal.target_layer
        
        # Simulate execution based on proposal type
        if proposal_type == 'parameter_tuning':
            # Simulate parameter update
            time.sleep(0.1)  # Simulate processing time
            outcome = 'parameter_updated'
        elif proposal_type == 'strategy_refinement':
            # Simulate strategy update
            time.sleep(0.2)
            outcome = 'strategy_updated'
        elif proposal_type == 'architectural_optimization':
            # Simulate architectural change
            time.sleep(0.3)
            outcome = 'architecture_updated'
        else:
            # Generic execution
            time.sleep(0.1)
            outcome = 'proposal_executed'
        
        return {
            'outcome': outcome,
            'target_layer': target_layer,
            'execution_time': 0.1,
            'metrics': {
                'performance_score': random.uniform(0.7, 0.9),
                'stability_score': random.uniform(0.8, 0.95)
            },
            'rollback_snapshot': f"snapshot_{int(time.time())}"
        }
    
    def _execute_rollback(self, improvement_id: int, rollback_snapshot: str) -> Dict[str, Any]:
        """Execute rollback to previous state."""
        # In a real implementation, this would restore the system state
        # For now, simulate the rollback
        
        time.sleep(0.1)  # Simulate rollback time
        
        return {
            'status': 'success',
            'improvement_id': improvement_id,
            'rollback_snapshot': rollback_snapshot,
            'rollback_time': datetime.now().isoformat()
        }
    
    def _get_governance_context(self) -> Dict[str, Any]:
        """Get governance context for risk assessment."""
        if not self.layer10_interface:
            return {}
        
        try:
            governance_health = self.layer10_interface.get_governance_health()
            return {
                'coherence_score': governance_health.get('coherence_score', 0.8),
                'violation_count': governance_health.get('violation_count', 0),
                'governance_status': governance_health.get('status', 'unknown')
            }
        except Exception as e:
            self.logger.warning(f"Could not get governance context: {e}")
            return {}
    
    def set_autonomy_mode(self, mode: str):
        """Set autonomy mode."""
        valid_modes = ['observer', 'advisory', 'advisory_conditional', 'conditional_auto']
        if mode not in valid_modes:
            raise ValueError(f"Invalid autonomy mode: {mode}. Valid modes: {valid_modes}")
        
        self.autonomy_mode = mode
        self.logger.info(f"Autonomy mode set to: {mode}")
    
    def get_applied_improvements(self, improvement_id: int = None) -> List[Dict[str, Any]]:
        """Get applied improvements from ledger."""
        # This would be implemented in the ImprovementLedger
        # For now, return empty list
        return []
