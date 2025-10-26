"""
Sandbox Manager for Layer 11

Manages hybrid sandbox environments leveraging Layer 9's EvolutionSimulator
for architectural changes and dedicated Layer 11 sandbox for cross-layer experiments.
"""

import json
import logging
import time
import copy
import threading
import random
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import tempfile
import shutil


@dataclass
class SandboxEnvironment:
    """Represents a sandbox environment."""
    sandbox_id: str
    sandbox_type: str  # 'layer9_simulator' or 'dedicated'
    created_at: datetime
    state: Dict[str, Any]
    active: bool
    timeout_seconds: int


class SandboxManager:
    """Manages hybrid sandbox environments for safe experimentation."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.sandbox_config = config.get('sandbox_config', {})
        
        # Sandbox configuration
        self.use_layer9_simulator = self.sandbox_config.get('use_layer9_simulator', True)
        self.dedicated_sandbox_enabled = self.sandbox_config.get('dedicated_sandbox_enabled', True)
        self.sandbox_timeout = self.sandbox_config.get('sandbox_timeout_seconds', 600)
        self.max_parallel_sandboxes = self.sandbox_config.get('max_parallel_sandboxes', 3)
        
        # Active sandboxes
        self.active_sandboxes = {}
        self.sandbox_lock = threading.Lock()
        
        # Integration paths
        self.integration_paths = config.get('integration', {})
        
        self.logger.info("SandboxManager initialized")
    
    def create_sandbox(self, sandbox_type: str = 'auto', 
                      proposal_data: Dict[str, Any] = None) -> SandboxEnvironment:
        """Create a new sandbox environment."""
        with self.sandbox_lock:
            # Check parallel sandbox limit
            if len(self.active_sandboxes) >= self.max_parallel_sandboxes:
                raise RuntimeError(f"Maximum parallel sandboxes ({self.max_parallel_sandboxes}) exceeded")
            
            # Determine sandbox type
            if sandbox_type == 'auto':
                sandbox_type = self._determine_sandbox_type(proposal_data)
            
            # Generate sandbox ID
            sandbox_id = f"sandbox_{int(time.time())}_{len(self.active_sandboxes)}"
            
            # Create sandbox environment
            sandbox = SandboxEnvironment(
                sandbox_id=sandbox_id,
                sandbox_type=sandbox_type,
                created_at=datetime.now(),
                state={},
                active=True,
                timeout_seconds=self.sandbox_timeout
            )
            
            # Initialize sandbox state
            sandbox.state = self._initialize_sandbox_state(sandbox_type)
            
            # Store active sandbox
            self.active_sandboxes[sandbox_id] = sandbox
            
            self.logger.info(f"Created {sandbox_type} sandbox: {sandbox_id}")
            return sandbox
    
    def _determine_sandbox_type(self, proposal_data: Dict[str, Any] = None) -> str:
        """Determine appropriate sandbox type based on proposal data."""
        if proposal_data:
            proposal_type = proposal_data.get('proposal_type', '')
            target_layer = proposal_data.get('target_layer', 0)
            
            # Use Layer 9 simulator for architectural changes
            if (proposal_type == 'architectural_optimization' or 
                target_layer == 9 or
                'architecture' in proposal_type.lower()):
                return 'layer9_simulator'
            
            # Use dedicated sandbox for cross-layer experiments
            elif (proposal_type in ['strategy_refinement', 'governance_adjustment', 'coherence_improvement'] or
                  target_layer in [6, 7, 8, 10]):
                return 'dedicated'
        
        # Default to dedicated sandbox
        return 'dedicated'
    
    def _initialize_sandbox_state(self, sandbox_type: str) -> Dict[str, Any]:
        """Initialize sandbox state based on type."""
        state = {
            'sandbox_type': sandbox_type,
            'created_at': datetime.now().isoformat(),
            'configurations': {},
            'databases': {},
            'metrics': {},
            'layers': {}
        }
        
        if sandbox_type == 'layer9_simulator':
            # Initialize Layer 9 simulator state
            state['layer9_simulator'] = {
                'evolution_proposals': [],
                'architectural_changes': [],
                'simulation_results': {},
                'policy_constraints': {}
            }
        
        elif sandbox_type == 'dedicated':
            # Initialize dedicated sandbox state
            state['dedicated_sandbox'] = {
                'experiments': [],
                'cross_layer_interactions': [],
                'performance_metrics': {},
                'rollback_points': []
            }
        
        return state
    
    def execute_in_sandbox(self, sandbox_id: str, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a proposal in the specified sandbox."""
        with self.sandbox_lock:
            if sandbox_id not in self.active_sandboxes:
                raise ValueError(f"Sandbox {sandbox_id} not found")
            
            sandbox = self.active_sandboxes[sandbox_id]
            
            if not sandbox.active:
                raise RuntimeError(f"Sandbox {sandbox_id} is not active")
            
            # Check timeout
            if self._is_sandbox_timed_out(sandbox):
                self.logger.warning(f"Sandbox {sandbox_id} timed out")
                sandbox.active = False
                raise RuntimeError(f"Sandbox {sandbox_id} timed out")
            
            try:
                # Execute based on sandbox type
                if sandbox.sandbox_type == 'layer9_simulator':
                    result = self._execute_layer9_simulation(sandbox, proposal)
                elif sandbox.sandbox_type == 'dedicated':
                    result = self._execute_dedicated_sandbox(sandbox, proposal)
                else:
                    raise ValueError(f"Unknown sandbox type: {sandbox.sandbox_type}")
                
                # Update sandbox state
                sandbox.state['last_execution'] = {
                    'timestamp': datetime.now().isoformat(),
                    'proposal': proposal,
                    'result': result
                }
                
                self.logger.info(f"Executed proposal in sandbox {sandbox_id}")
                return result
                
            except Exception as e:
                self.logger.error(f"Error executing proposal in sandbox {sandbox_id}: {e}")
                sandbox.state['last_error'] = {
                    'timestamp': datetime.now().isoformat(),
                    'error': str(e),
                    'proposal': proposal
                }
                raise
    
    def _execute_layer9_simulation(self, sandbox: SandboxEnvironment, 
                                  proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Execute proposal using Layer 9 simulator."""
        try:
            # Simulate Layer 9 EvolutionSimulator execution
            # In a real implementation, this would interface with Layer 9
            
            proposal_type = proposal.get('proposal_type', '')
            target_layer = proposal.get('target_layer', 0)
            
            # Simulate architectural evolution
            simulation_result = {
                'simulation_id': f"sim_{int(time.time())}",
                'proposal_type': proposal_type,
                'target_layer': target_layer,
                'execution_time': random.uniform(0.1, 2.0),
                'success': True,
                'outcome': 'simulated_success',
                'metrics': {
                    'performance_improvement': random.uniform(0.1, 0.3),
                    'stability_score': random.uniform(0.7, 0.9),
                    'coherence_impact': random.uniform(0.1, 0.2)
                },
                'constraints_satisfied': True,
                'rollback_available': True
            }
            
            # Update sandbox state
            sandbox.state['layer9_simulator']['simulation_results'][simulation_result['simulation_id']] = simulation_result
            
            return simulation_result
            
        except Exception as e:
            self.logger.error(f"Layer 9 simulation error: {e}")
            return {
                'success': False,
                'error': str(e),
                'outcome': 'simulation_failed'
            }
    
    def _execute_dedicated_sandbox(self, sandbox: SandboxEnvironment, 
                                  proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Execute proposal in dedicated sandbox."""
        try:
            # Simulate dedicated sandbox execution
            proposal_type = proposal.get('proposal_type', '')
            target_layer = proposal.get('target_layer', 0)
            
            # Create rollback point
            rollback_point = {
                'point_id': f"rollback_{int(time.time())}",
                'timestamp': datetime.now().isoformat(),
                'state_snapshot': copy.deepcopy(sandbox.state)
            }
            sandbox.state['dedicated_sandbox']['rollback_points'].append(rollback_point)
            
            # Simulate proposal execution
            execution_result = {
                'execution_id': f"exec_{int(time.time())}",
                'proposal_type': proposal_type,
                'target_layer': target_layer,
                'execution_time': random.uniform(0.2, 1.5),
                'success': True,
                'outcome': 'executed_successfully',
                'metrics_before': self._collect_sandbox_metrics(sandbox),
                'metrics_after': self._simulate_metrics_change(sandbox, proposal),
                'rollback_point': rollback_point['point_id']
            }
            
            # Update sandbox metrics
            sandbox.state['dedicated_sandbox']['experiments'].append(execution_result)
            
            return execution_result
            
        except Exception as e:
            self.logger.error(f"Dedicated sandbox execution error: {e}")
            return {
                'success': False,
                'error': str(e),
                'outcome': 'execution_failed'
            }
    
    def _collect_sandbox_metrics(self, sandbox: SandboxEnvironment) -> Dict[str, Any]:
        """Collect metrics from sandbox environment."""
        return {
            'timestamp': datetime.now().isoformat(),
            'sandbox_id': sandbox.sandbox_id,
            'active_experiments': len(sandbox.state.get('dedicated_sandbox', {}).get('experiments', [])),
            'rollback_points': len(sandbox.state.get('dedicated_sandbox', {}).get('rollback_points', [])),
            'performance_score': random.uniform(0.6, 0.9),
            'stability_score': random.uniform(0.7, 0.95)
        }
    
    def _simulate_metrics_change(self, sandbox: SandboxEnvironment, 
                               proposal: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate metrics change after proposal execution."""
        base_metrics = self._collect_sandbox_metrics(sandbox)
        
        # Simulate improvement based on proposal type
        proposal_type = proposal.get('proposal_type', '')
        
        if 'performance' in proposal_type.lower():
            base_metrics['performance_score'] = min(1.0, base_metrics['performance_score'] + 0.1)
        
        if 'stability' in proposal_type.lower():
            base_metrics['stability_score'] = min(1.0, base_metrics['stability_score'] + 0.05)
        
        return base_metrics
    
    def compare_sandbox_vs_live(self, sandbox_id: str, live_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Compare sandbox results with live system metrics."""
        with self.sandbox_lock:
            if sandbox_id not in self.active_sandboxes:
                raise ValueError(f"Sandbox {sandbox_id} not found")
            
            sandbox = self.active_sandboxes[sandbox_id]
            
            # Get sandbox metrics
            sandbox_metrics = self._collect_sandbox_metrics(sandbox)
            
            # Calculate differences
            comparison = {
                'sandbox_id': sandbox_id,
                'comparison_timestamp': datetime.now().isoformat(),
                'sandbox_metrics': sandbox_metrics,
                'live_metrics': live_metrics,
                'differences': {},
                'performance_delta': 0.0,
                'stability_delta': 0.0,
                'overall_delta': 0.0
            }
            
            # Calculate performance delta
            if 'performance_score' in sandbox_metrics and 'performance_score' in live_metrics:
                comparison['performance_delta'] = (
                    sandbox_metrics['performance_score'] - live_metrics.get('performance_score', 0.5)
                )
            
            # Calculate stability delta
            if 'stability_score' in sandbox_metrics and 'stability_score' in live_metrics:
                comparison['stability_delta'] = (
                    sandbox_metrics['stability_score'] - live_metrics.get('stability_score', 0.5)
                )
            
            # Calculate overall delta
            comparison['overall_delta'] = (
                comparison['performance_delta'] + comparison['stability_delta']
            ) / 2
            
            # Determine validation result
            if comparison['overall_delta'] > 0.1:
                comparison['validation_result'] = 'improvement_confirmed'
            elif comparison['overall_delta'] > -0.1:
                comparison['validation_result'] = 'neutral'
            else:
                comparison['validation_result'] = 'degradation_detected'
            
            return comparison
    
    def rollback_sandbox(self, sandbox_id: str, rollback_point_id: str = None) -> bool:
        """Rollback sandbox to a previous state."""
        with self.sandbox_lock:
            if sandbox_id not in self.active_sandboxes:
                self.logger.warning(f"Sandbox {sandbox_id} not found for rollback")
                return False
            
            sandbox = self.active_sandboxes[sandbox_id]
            
            try:
                if sandbox.sandbox_type == 'dedicated':
                    # Find rollback point
                    rollback_points = sandbox.state.get('dedicated_sandbox', {}).get('rollback_points', [])
                    
                    if rollback_point_id:
                        rollback_point = next((rp for rp in rollback_points if rp['point_id'] == rollback_point_id), None)
                    else:
                        # Use most recent rollback point
                        rollback_point = rollback_points[-1] if rollback_points else None
                    
                    if rollback_point:
                        # Restore state
                        sandbox.state = copy.deepcopy(rollback_point['state_snapshot'])
                        self.logger.info(f"Rolled back sandbox {sandbox_id} to point {rollback_point['point_id']}")
                        return True
                    else:
                        self.logger.warning(f"No rollback point found for sandbox {sandbox_id}")
                        return False
                
                elif sandbox.sandbox_type == 'layer9_simulator':
                    # Layer 9 simulator rollback
                    sandbox.state['layer9_simulator']['simulation_results'] = {}
                    self.logger.info(f"Reset Layer 9 simulator state for sandbox {sandbox_id}")
                    return True
                
            except Exception as e:
                self.logger.error(f"Error rolling back sandbox {sandbox_id}: {e}")
                return False
    
    def destroy_sandbox(self, sandbox_id: str) -> bool:
        """Destroy a sandbox environment."""
        with self.sandbox_lock:
            if sandbox_id not in self.active_sandboxes:
                return False
            
            sandbox = self.active_sandboxes[sandbox_id]
            sandbox.active = False
            
            # Clean up sandbox resources
            del self.active_sandboxes[sandbox_id]
            
            self.logger.info(f"Destroyed sandbox {sandbox_id}")
            return True
    
    def _is_sandbox_timed_out(self, sandbox: SandboxEnvironment) -> bool:
        """Check if sandbox has timed out."""
        elapsed = (datetime.now() - sandbox.created_at).total_seconds()
        return elapsed > sandbox.timeout_seconds
    
    def cleanup_timed_out_sandboxes(self):
        """Clean up timed out sandboxes."""
        with self.sandbox_lock:
            timed_out_sandboxes = []
            
            for sandbox_id, sandbox in self.active_sandboxes.items():
                if self._is_sandbox_timed_out(sandbox):
                    timed_out_sandboxes.append(sandbox_id)
            
            for sandbox_id in timed_out_sandboxes:
                self.logger.warning(f"Cleaning up timed out sandbox: {sandbox_id}")
                self.destroy_sandbox(sandbox_id)
    
    def get_sandbox_status(self) -> Dict[str, Any]:
        """Get status of all active sandboxes."""
        with self.sandbox_lock:
            status = {
                'total_sandboxes': len(self.active_sandboxes),
                'max_parallel': self.max_parallel_sandboxes,
                'sandboxes': {}
            }
            
            for sandbox_id, sandbox in self.active_sandboxes.items():
                elapsed = (datetime.now() - sandbox.created_at).total_seconds()
                
                status['sandboxes'][sandbox_id] = {
                    'type': sandbox.sandbox_type,
                    'active': sandbox.active,
                    'created_at': sandbox.created_at.isoformat(),
                    'elapsed_seconds': elapsed,
                    'timeout_seconds': sandbox.timeout_seconds,
                    'timeout_remaining': max(0, sandbox.timeout_seconds - elapsed)
                }
            
            return status
    
    def export_sandbox_data(self, sandbox_id: str, format: str = 'json') -> str:
        """Export sandbox data."""
        with self.sandbox_lock:
            if sandbox_id not in self.active_sandboxes:
                raise ValueError(f"Sandbox {sandbox_id} not found")
            
            sandbox = self.active_sandboxes[sandbox_id]
            
            if format == 'json':
                return json.dumps(sandbox.state, indent=2, default=str)
            else:
                return str(sandbox.state)
