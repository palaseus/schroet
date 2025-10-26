"""
Strategy Interface Module for Layer 8: Strategic Meta-Synthesis Engine

This module provides the unified API interface for Layer 8 operations,
integrating all components to provide a cohesive interface for strategic
meta-synthesis, simulation, and policy application.

Key Features:
- Unified API for all Layer 8 operations
- Integration with Layer 6 and Layer 7 pipelines
- Dry-run simulation support
- Configuration validation and safety checks
- Comprehensive logging and reporting
"""

import os
import json
import glob
import logging
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from pathlib import Path

from .strategy_synthesizer import StrategySynthesizer
from .outcome_simulator import OutcomeSimulator, HeuristicSimulator, MonteCarloSimulator, load_historical_data
from .meta_policy_engine import MetaPolicyEngine
from .strategy_ledger import StrategyLedger


class StrategyInterface:
    """
    Unified API for Layer 8: Strategic Meta-Synthesis Engine.
    
    Provides a cohesive interface for strategic synthesis, simulation,
    policy application, and ledger management.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Strategy Interface.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.default_config = {
            'strategy_update_mode': 'manual',
            'simulation_mode': 'heuristic',
            'confidence_threshold': 0.75,
            'max_strategic_shift': 0.2,
            'ledger_path': './strategy_ledger.db',
            'meta_policy_path': './meta_policy.json',
            'layer7_integration': {
                'insights_source': './insights/insights_export_*.json',
                'recommendations_source': './insights/recommendations.json',
                'knowledge_graph_path': './insight_cache.db'
            },
            'simulation_config': {
                'historical_data_window': 5,
                'monte_carlo_iterations': 1000,
                'confidence_level': 0.95
            },
            'strategy_synthesis': {
                'objectives': {
                    'accuracy': 0.3,
                    'diversity': 0.25,
                    'stability': 0.25,
                    'novelty': 0.2
                },
                'min_evidence_count': 3,
                'cross_layer_optimization': True
            }
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Initialize components
        self.strategy_synthesizer = None
        self.outcome_simulator = None
        self.meta_policy_engine = None
        self.strategy_ledger = None
        
        # State tracking
        self._initialized = False
        self._current_strategies = None
        
        # Initialize components
        self._initialize_components()
        
        self.logger.info("StrategyInterface initialized")
    
    def _initialize_components(self):
        """Initialize all Layer 8 components."""
        try:
            # Initialize Strategy Synthesizer
            synthesizer_config = self.config.get('strategy_synthesis', {})
            self.strategy_synthesizer = StrategySynthesizer(synthesizer_config)
            
            # Initialize Outcome Simulator
            simulation_mode = self.config.get('simulation_mode', 'heuristic')
            simulation_config = self.config.get('simulation_config', {})
            
            if simulation_mode == 'monte_carlo':
                self.outcome_simulator = MonteCarloSimulator(simulation_config)
            else:
                self.outcome_simulator = HeuristicSimulator(simulation_config)
            
            # Initialize Meta Policy Engine
            meta_policy_path = self.config.get('meta_policy_path', './meta_policy.json')
            self.meta_policy_engine = MetaPolicyEngine(meta_policy_path)
            
            # Initialize Strategy Ledger
            ledger_path = self.config.get('ledger_path', './strategy_ledger.db')
            self.strategy_ledger = StrategyLedger(ledger_path)
            
            self._initialized = True
            self.logger.info("All Layer 8 components initialized")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
            raise
    
    def run_synthesis_cycle(self, dry_run: bool = False) -> Dict[str, Any]:
        """
        Execute a full meta-synthesis cycle.
        
        Args:
            dry_run (bool): If True, only simulate without applying changes
            
        Returns:
            Dict[str, Any]: Synthesis cycle results
        """
        try:
            self.logger.info(f"Starting synthesis cycle (dry_run={dry_run})")
            
            # Step 1: Load Layer 7 insights and recommendations
            layer7_data = self._load_layer7_data()
            
            if not layer7_data['insights'] and not layer7_data['recommendations']:
                return {
                    'success': False,
                    'error': 'No Layer 7 data available for synthesis',
                    'cycle_timestamp': datetime.now().isoformat()
                }
            
            # Step 2: Synthesize strategic proposals
            strategies = self.strategy_synthesizer.synthesize_from_insights(
                layer7_data['insights'],
                layer7_data['recommendations'],
                layer7_data.get('knowledge_graph')
            )
            
            if not strategies:
                return {
                    'success': False,
                    'error': 'No strategic proposals generated',
                    'cycle_timestamp': datetime.now().isoformat()
                }
            
            # Step 3: Simulate outcomes for each strategy
            simulation_results = []
            for strategy in strategies:
                if strategy['confidence_score'] >= self.config['confidence_threshold']:
                    simulation_result = self.simulate_strategy(strategy)
                    
                    # If simulation failed due to no historical data, create a fallback simulation
                    if not simulation_result.get('success', False) and 'No historical data' in simulation_result.get('error', ''):
                        simulation_result = {
                            'success': True,
                            'strategy': strategy,
                            'simulation': {
                                'simulation_type': 'fallback',
                                'predictions': {
                                    'performance_metrics': {
                                        'accuracy': 0.5,
                                        'diversity': 0.5,
                                        'stability': 0.5,
                                        'novelty': 0.5
                                    }
                                },
                                'confidence_intervals': {
                                    'accuracy': {'lower': 0.4, 'upper': 0.6},
                                    'diversity': {'lower': 0.4, 'upper': 0.6},
                                    'stability': {'lower': 0.4, 'upper': 0.6},
                                    'novelty': {'lower': 0.4, 'upper': 0.6}
                                }
                            }
                        }
                    
                    simulation_results.append(simulation_result)
            
            # Step 4: Rank strategies by confidence and expected impact
            ranked_strategies = self._rank_strategies(strategies, simulation_results)
            
            # Step 5: Apply approved strategies (if not dry run)
            application_results = []
            if not dry_run:
                approved_strategies = [
                    s for s in ranked_strategies 
                    if s['confidence_score'] >= self.config['confidence_threshold']
                ]
                
                for strategy in approved_strategies[:3]:  # Apply top 3 strategies
                    application_result = self.apply_strategy(strategy)
                    application_results.append(application_result)
            
            # Step 6: Record decisions in ledger
            ledger_records = []
            for strategy in ranked_strategies:
                strategy_id = self.strategy_ledger.record_strategy(
                    description=strategy['description'],
                    confidence=strategy['confidence_score'],
                    evidence={'strategies': [strategy]},
                    status='applied' if not dry_run else 'simulated'
                )
                ledger_records.append(strategy_id)
            
            # Step 7: Generate strategy report
            report = self._generate_strategy_report(ranked_strategies, simulation_results, application_results)
            
            results = {
                'success': True,
                'cycle_timestamp': datetime.now().isoformat(),
                'strategies_generated': len(strategies),
                'strategies_simulated': len(simulation_results),
                'strategies_applied': len(application_results) if not dry_run else 0,
                'ledger_records': ledger_records,
                'top_strategies': ranked_strategies[:5],
                'simulation_results': simulation_results,
                'application_results': application_results,
                'report': report,
                'dry_run': dry_run
            }
            
            self._current_strategies = ranked_strategies
            
            self.logger.info(f"Synthesis cycle completed: {len(strategies)} strategies generated")
            return results
            
        except Exception as e:
            self.logger.error(f"Synthesis cycle failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'cycle_timestamp': datetime.now().isoformat()
            }
    
    def simulate_strategy(self, strategy: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run simulation for a specific strategy.
        
        Args:
            strategy (Dict[str, Any]): Strategy to simulate
            
        Returns:
            Dict[str, Any]: Simulation results
        """
        try:
            # Load historical data
            historical_data = self._load_historical_data()
            
            if not historical_data:
                # Return a fallback simulation when no historical data is available
                return {
                    'success': True,
                    'strategy': strategy,
                    'simulation': {
                        'simulation_type': 'fallback',
                        'predictions': {
                            'performance_metrics': {
                                'accuracy': 0.5,
                                'diversity': 0.5,
                                'stability': 0.5,
                                'novelty': 0.5
                            }
                        },
                        'confidence_intervals': {
                            'accuracy': {'lower': 0.4, 'upper': 0.6},
                            'diversity': {'lower': 0.4, 'upper': 0.6},
                            'stability': {'lower': 0.4, 'upper': 0.6},
                            'novelty': {'lower': 0.4, 'upper': 0.6}
                        }
                    }
                }
            
            # Run simulation
            simulation_result = self.outcome_simulator.simulate(strategy, historical_data)
            
            # Record simulation in ledger
            if 'strategy_id' in strategy:
                self.strategy_ledger.record_simulation(
                    strategy_id=strategy['strategy_id'],
                    simulation_type=self.config['simulation_mode'],
                    predicted_outcomes=simulation_result.get('predictions', {}),
                    confidence_interval=simulation_result.get('confidence_intervals', {})
                )
            
            return {
                'success': True,
                'strategy': strategy,
                'simulation': simulation_result,
                'simulation_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Strategy simulation failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'strategy': strategy
            }
    
    def apply_strategy(self, strategy: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply a strategy to the system.
        
        Args:
            strategy (Dict[str, Any]): Strategy to apply
            
        Returns:
            Dict[str, Any]: Application results
        """
        try:
            # Validate strategy
            validation_result = self._validate_strategy(strategy)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': f"Strategy validation failed: {validation_result['error']}",
                    'strategy': strategy
                }
            
            # Apply policy changes
            application_results = []
            strategy_id = None
            
            for policy_change in strategy.get('policy_changes', []):
                # Apply through meta-policy engine
                policy_result = self.meta_policy_engine._apply_action(
                    policy_change, 
                    strategy.get('strategy_id')
                )
                
                if policy_result['success']:
                    # Record policy change in ledger
                    if strategy_id is None:
                        strategy_id = self.strategy_ledger.record_strategy(
                            description=strategy['description'],
                            confidence=strategy['confidence_score'],
                            evidence=strategy.get('evidence', []),
                            status='applied'
                        )
                    
                    change_id = self.strategy_ledger.record_policy_change(
                        strategy_id=strategy_id,
                        layer=policy_change['layer'],
                        parameter=policy_change['parameter'],
                        old_value=policy_result['old_value'],
                        new_value=policy_result['new_value'],
                        rationale=policy_change.get('rationale', 'Strategic adjustment')
                    )
                    
                    policy_result['change_id'] = change_id
                
                application_results.append(policy_result)
            
            # Save configuration snapshots
            if strategy_id:
                config_snapshot = self._create_config_snapshot()
                self.strategy_ledger.save_config_snapshot(strategy_id, config_snapshot)
            
            success_count = sum(1 for result in application_results if result['success'])
            
            return {
                'success': success_count > 0,
                'strategy': strategy,
                'strategy_id': strategy_id,
                'policy_changes': application_results,
                'successful_changes': success_count,
                'total_changes': len(application_results),
                'application_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Strategy application failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'strategy': strategy
            }
    
    def query_ledger(self, status: Optional[str] = None, 
                    min_confidence: Optional[float] = None,
                    limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Query the strategy ledger for historical decisions.
        
        Args:
            status (str, optional): Filter by status
            min_confidence (float, optional): Minimum confidence threshold
            limit (int, optional): Maximum number of results
            
        Returns:
            List[Dict[str, Any]]: List of strategy records
        """
        return self.strategy_ledger.query_strategies(status, min_confidence, limit)
    
    def rollback_strategy(self, strategy_id: int, version_number: int) -> Dict[str, Any]:
        """
        Rollback a strategy to a previous version.
        
        Args:
            strategy_id (int): Strategy ID to rollback
            version_number (int): Version number to rollback to
            
        Returns:
            Dict[str, Any]: Rollback results
        """
        try:
            # Get configuration snapshot
            config_snapshot = self.strategy_ledger.rollback_to_version(strategy_id, version_number)
            
            # Apply rollback through meta-policy engine
            rollback_result = self.meta_policy_engine.rollback_policy(f"strategy_{strategy_id}")
            
            return {
                'success': True,
                'strategy_id': strategy_id,
                'version_number': version_number,
                'config_snapshot': config_snapshot,
                'rollback_result': rollback_result,
                'rollback_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Strategy rollback failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'strategy_id': strategy_id,
                'version_number': version_number
            }
    
    def _load_layer7_data(self) -> Dict[str, Any]:
        """Load Layer 7 insights and recommendations."""
        layer7_data = {
            'insights': {},
            'recommendations': {},
            'knowledge_graph': None
        }
        
        try:
            # Load insights
            insights_source = self.config['layer7_integration']['insights_source']
            insights_files = glob.glob(insights_source)
            
            if insights_files:
                # Load the most recent insights file
                latest_file = max(insights_files, key=os.path.getctime)
                with open(latest_file, 'r') as f:
                    layer7_data['insights'] = json.load(f)
            
            # Load recommendations
            recommendations_source = self.config['layer7_integration']['recommendations_source']
            if os.path.exists(recommendations_source):
                with open(recommendations_source, 'r') as f:
                    layer7_data['recommendations'] = json.load(f)
            
            # Load knowledge graph data (placeholder)
            kg_path = self.config['layer7_integration']['knowledge_graph_path']
            if os.path.exists(kg_path):
                layer7_data['knowledge_graph'] = {'path': kg_path}
            
        except Exception as e:
            self.logger.error(f"Failed to load Layer 7 data: {e}")
        
        return layer7_data
    
    def _load_historical_data(self) -> List[Dict[str, Any]]:
        """Load historical experiment data from Layer 6 archives."""
        # Look for Layer 6 archives
        archive_patterns = [
            './layer6_run_*.tar.gz',
            './archives/layer6_run_*.tar.gz',
            './layer6_archives/*.tar.gz'
        ]
        
        archive_paths = []
        for pattern in archive_patterns:
            archive_paths.extend(glob.glob(pattern))
        
        if not archive_paths:
            self.logger.warning("No Layer 6 archives found for historical data")
            return []
        
        # Load historical data
        historical_data = load_historical_data(archive_paths)
        
        self.logger.info(f"Loaded {len(historical_data)} historical experiments from {len(archive_paths)} archives")
        return historical_data
    
    def _rank_strategies(self, strategies: List[Dict[str, Any]], 
                        simulation_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank strategies by confidence and expected impact."""
        # Create simulation lookup
        simulation_lookup = {}
        for sim_result in simulation_results:
            strategy_desc = sim_result['strategy']['description']
            simulation_lookup[strategy_desc] = sim_result['simulation']
        
        # Add simulation data to strategies
        for strategy in strategies:
            strategy_desc = strategy['description']
            if strategy_desc in simulation_lookup:
                simulation = simulation_lookup[strategy_desc]
                strategy['simulation'] = simulation
                
                # Update expected impact based on simulation
                predictions = simulation.get('predictions', {})
                if 'performance_metrics' in predictions:
                    strategy['simulated_impact'] = predictions['performance_metrics']
        
        # Sort by combined score (confidence + objective score)
        ranked = sorted(strategies, key=lambda x: x.get('combined_score', 0), reverse=True)
        
        return ranked
    
    def _validate_strategy(self, strategy: Dict[str, Any]) -> Dict[str, Any]:
        """Validate a strategy before application."""
        validation = {
            'valid': True,
            'error': None,
            'warnings': []
        }
        
        # Check confidence threshold
        confidence = strategy.get('confidence_score', 0.0)
        if confidence < self.config['confidence_threshold']:
            validation['valid'] = False
            validation['error'] = f"Confidence {confidence:.3f} below threshold {self.config['confidence_threshold']}"
            return validation
        
        # Check strategic shift magnitude
        policy_changes = strategy.get('policy_changes', [])
        for change in policy_changes:
            if 'value' in change and isinstance(change['value'], (int, float)):
                if abs(change['value']) > self.config['max_strategic_shift']:
                    validation['warnings'].append(
                        f"Large strategic shift detected: {change['parameter']} = {change['value']}"
                    )
        
        # Check implementation complexity
        complexity = strategy.get('implementation_complexity', 0.5)
        if complexity > 0.8:
            validation['warnings'].append("High implementation complexity detected")
        
        return validation
    
    def _create_config_snapshot(self) -> Dict[str, Any]:
        """Create a snapshot of current system configuration."""
        snapshot = {
            'timestamp': datetime.now().isoformat(),
            'layer_configs': {}
        }
        
        # Snapshot layer configurations
        layer_configs = {
            'layer6': './layer6_config.json',
            'layer7': './layer7_config.json',
            'layer8': './layer8_config.json'
        }
        
        for layer, config_path in layer_configs.items():
            if os.path.exists(config_path):
                try:
                    with open(config_path, 'r') as f:
                        snapshot['layer_configs'][layer] = json.load(f)
                except Exception as e:
                    self.logger.warning(f"Failed to snapshot {layer} config: {e}")
        
        return snapshot
    
    def _generate_strategy_report(self, strategies: List[Dict[str, Any]], 
                                 simulation_results: List[Dict[str, Any]],
                                 application_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate a comprehensive strategy report."""
        report = {
            'generated_at': datetime.now().isoformat(),
            'summary': {
                'total_strategies': len(strategies),
                'high_confidence_strategies': len([s for s in strategies if s.get('confidence_score', 0) >= 0.8]),
                'simulated_strategies': len(simulation_results),
                'applied_strategies': len(application_results)
            },
            'top_strategies': strategies[:3],
            'performance_projections': self._calculate_performance_projections(simulation_results),
            'risk_assessment': self._assess_strategic_risks(strategies),
            'recommendations': self._generate_report_recommendations(strategies, simulation_results)
        }
        
        return report
    
    def _calculate_performance_projections(self, simulation_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate projected performance improvements."""
        projections = {
            'accuracy': 0.0,
            'diversity': 0.0,
            'stability': 0.0,
            'novelty': 0.0
        }
        
        if not simulation_results:
            return projections
        
        # Aggregate predictions from simulations
        for sim_result in simulation_results:
            simulation = sim_result.get('simulation', {})
            predictions = simulation.get('predictions', {})
            performance_metrics = predictions.get('performance_metrics', {})
            
            for metric, value in performance_metrics.items():
                if metric in projections:
                    projections[metric] += value
        
        # Average the projections
        if simulation_results:
            for metric in projections:
                projections[metric] /= len(simulation_results)
        
        return projections
    
    def _assess_strategic_risks(self, strategies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Assess strategic risks."""
        risks = {
            'high_complexity_strategies': len([s for s in strategies if s.get('implementation_complexity', 0) > 0.8]),
            'low_confidence_strategies': len([s for s in strategies if s.get('confidence_score', 0) < 0.6]),
            'conflicting_strategies': 0,  # Would be calculated from strategy analysis
            'overall_risk_level': 'medium'
        }
        
        # Calculate overall risk level
        if risks['high_complexity_strategies'] > 2 or risks['low_confidence_strategies'] > 3:
            risks['overall_risk_level'] = 'high'
        elif risks['high_complexity_strategies'] == 0 and risks['low_confidence_strategies'] == 0:
            risks['overall_risk_level'] = 'low'
        
        return risks
    
    def _generate_report_recommendations(self, strategies: List[Dict[str, Any]], 
                                       simulation_results: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations based on analysis."""
        recommendations = []
        
        # Check for high-confidence strategies
        high_conf_strategies = [s for s in strategies if s.get('confidence_score', 0) >= 0.8]
        if high_conf_strategies:
            recommendations.append(f"Consider applying {len(high_conf_strategies)} high-confidence strategies")
        
        # Check for simulation results
        if simulation_results:
            recommendations.append("Review simulation results before applying strategies")
        
        # Check for complexity
        complex_strategies = [s for s in strategies if s.get('implementation_complexity', 0) > 0.8]
        if complex_strategies:
            recommendations.append(f"Exercise caution with {len(complex_strategies)} high-complexity strategies")
        
        return recommendations
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics from all components."""
        stats = {
            'interface_config': self.config,
            'synthesizer_stats': self.strategy_synthesizer.get_statistics() if self.strategy_synthesizer else {},
            'policy_engine_stats': self.meta_policy_engine.get_statistics() if self.meta_policy_engine else {},
            'ledger_stats': self.strategy_ledger.get_statistics() if self.strategy_ledger else {}
        }
        
        return stats
    
    def close(self):
        """Close all components."""
        try:
            if self.strategy_ledger:
                self.strategy_ledger.close()
            
            if self.meta_policy_engine:
                self.meta_policy_engine.close()
            
            self.logger.info("StrategyInterface closed")
            
        except Exception as e:
            self.logger.error(f"Failed to close StrategyInterface: {e}")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
