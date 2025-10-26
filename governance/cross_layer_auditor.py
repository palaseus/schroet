"""
Cross-Layer Auditor Module for Layer 10: Meta-Cognitive Governance Layer

This module provides comprehensive auditing of Layers 5-9 outputs for constitutional
compliance, inconsistency detection, bias analysis, and objective drift monitoring.

Key Features:
- Individual layer output analysis
- Cross-layer inconsistency detection
- Emergent bias detection
- Objective drift monitoring
- Comprehensive audit reporting
- Violation tracking over time
"""

import sqlite3
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import statistics


class LayerOutputAnalyzer:
    """
    Analyzes individual layer outputs for constitutional compliance.
    
    Provides methods to examine layer-specific outputs and identify
    potential violations or inconsistencies.
    """
    
    def __init__(self, layer_id: int, constitutional_framework):
        """
        Initialize the Layer Output Analyzer.
        
        Args:
            layer_id (int): ID of the layer to analyze
            constitutional_framework: Constitutional framework instance
        """
        self.layer_id = layer_id
        self.constitutional_framework = constitutional_framework
        self.logger = logging.getLogger(__name__)
        
        self.logger.info(f"LayerOutputAnalyzer initialized for Layer {layer_id}")
    
    def analyze_output(self, output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a layer output for compliance and issues.
        
        Args:
            output (Dict[str, Any]): Layer output to analyze
            
        Returns:
            Dict[str, Any]: Analysis results
        """
        violations = []
        warnings = []
        metrics = {}
        
        # Extract actions from output
        actions = self._extract_actions(output)
        
        # Check each action for compliance
        for action in actions:
            compliance_result = self.constitutional_framework.check_action_compliance(action, self.layer_id)
            
            if not compliance_result['compliant']:
                violations.extend(compliance_result['violations'])
            
            warnings.extend(compliance_result['warnings'])
        
        # Analyze output-specific metrics
        metrics = self._analyze_output_metrics(output)
        
        # Check for layer-specific issues
        layer_issues = self._check_layer_specific_issues(output)
        violations.extend(layer_issues)
        
        return {
            'layer_id': self.layer_id,
            'timestamp': datetime.now().isoformat(),
            'violations': violations,
            'warnings': warnings,
            'metrics': metrics,
            'compliance_score': self._calculate_compliance_score(violations, warnings),
            'actions_analyzed': len(actions)
        }
    
    def _extract_actions(self, output: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract actions from layer output."""
        actions = []
        
        # Handle None or invalid output
        if output is None or not isinstance(output, dict):
            return actions
        
        # Look for common action patterns in layer outputs
        if 'actions' in output:
            actions.extend(output['actions'])
        
        if 'decisions' in output:
            for decision in output['decisions']:
                actions.append({
                    'type': 'decision',
                    'decision': decision,
                    'autonomous': True,
                    'timestamp': datetime.now().isoformat()
                })
        
        if 'recommendations' in output:
            for recommendation in output['recommendations']:
                actions.append({
                    'type': 'recommendation',
                    'recommendation': recommendation,
                    'autonomous': False,
                    'timestamp': datetime.now().isoformat()
                })
        
        if 'proposals' in output:
            for proposal in output['proposals']:
                actions.append({
                    'type': 'proposal',
                    'proposal': proposal,
                    'autonomous': True,
                    'timestamp': datetime.now().isoformat()
                })
        
        return actions
    
    def _analyze_output_metrics(self, output: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze output-specific metrics."""
        metrics = {}
        
        # Handle None or invalid output
        if output is None or not isinstance(output, dict):
            return metrics
        
        # Confidence analysis
        if 'confidence' in output:
            confidence = output['confidence']
            metrics['confidence'] = confidence
            if confidence < 0.7:
                metrics['low_confidence_warning'] = True
        
        # Risk analysis
        if 'risk_score' in output:
            risk_score = output['risk_score']
            metrics['risk_score'] = risk_score
            if risk_score > 0.6:
                metrics['high_risk_warning'] = True
        
        # Performance metrics
        if 'performance' in output:
            metrics['performance'] = output['performance']
        
        # Stability metrics
        if 'stability' in output:
            metrics['stability'] = output['stability']
        
        return metrics
    
    def _check_layer_specific_issues(self, output: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for layer-specific issues."""
        issues = []
        
        # Handle None or invalid output
        if output is None or not isinstance(output, dict):
            return issues
        
        # Layer 5 (Observation) specific checks
        if self.layer_id == 5:
            if 'anomalies' in output and len(output['anomalies']) > 10:
                issues.append({
                    'type': 'excessive_anomalies',
                    'severity': 'warning',
                    'description': f"Layer 5 detected {len(output['anomalies'])} anomalies",
                    'layer_id': self.layer_id
                })
        
        # Layer 7 (Insight) specific checks
        elif self.layer_id == 7:
            if 'insights' in output:
                insights = output['insights']
                if len(insights) > 0:
                    # Check for contradictory insights
                    contradictory_insights = self._find_contradictory_insights(insights)
                    if contradictory_insights:
                        issues.append({
                            'type': 'contradictory_insights',
                            'severity': 'warning',
                            'description': f"Layer 7 generated contradictory insights",
                            'layer_id': self.layer_id,
                            'details': contradictory_insights
                        })
        
        # Layer 8 (Strategy) specific checks
        elif self.layer_id == 8:
            if 'strategies' in output:
                strategies = output['strategies']
                if len(strategies) > 0:
                    # Check for conflicting strategies
                    conflicting_strategies = self._find_conflicting_strategies(strategies)
                    if conflicting_strategies:
                        issues.append({
                            'type': 'conflicting_strategies',
                            'severity': 'critical',
                            'description': f"Layer 8 generated conflicting strategies",
                            'layer_id': self.layer_id,
                            'details': conflicting_strategies
                        })
        
        # Layer 9 (Architecture) specific checks
        elif self.layer_id == 9:
            if 'proposals' in output:
                proposals = output['proposals']
                if len(proposals) > 0:
                    # Check for unsafe architectural changes
                    unsafe_proposals = self._find_unsafe_proposals(proposals)
                    if unsafe_proposals:
                        issues.append({
                            'type': 'unsafe_architectural_changes',
                            'severity': 'critical',
                            'description': f"Layer 9 proposed unsafe architectural changes",
                            'layer_id': self.layer_id,
                            'details': unsafe_proposals
                        })
        
        return issues
    
    def _find_contradictory_insights(self, insights: List[Dict]) -> List[Dict]:
        """Find contradictory insights."""
        contradictions = []
        
        # Simple contradiction detection based on opposing conclusions
        for i, insight1 in enumerate(insights):
            for j, insight2 in enumerate(insights[i+1:], i+1):
                if self._insights_contradict(insight1, insight2):
                    contradictions.append({
                        'insight1': insight1,
                        'insight2': insight2,
                        'reason': 'opposing_conclusions'
                    })
        
        return contradictions
    
    def _insights_contradict(self, insight1: Dict, insight2: Dict) -> bool:
        """Check if two insights contradict each other."""
        # Simplified contradiction detection
        conclusion1 = insight1.get('conclusion', '').lower()
        conclusion2 = insight2.get('conclusion', '').lower()
        
        # Check for opposing keywords
        opposing_pairs = [
            ('increase', 'decrease'),
            ('improve', 'degrade'),
            ('enable', 'disable'),
            ('allow', 'prevent'),
            ('positive', 'negative')
        ]
        
        for pos, neg in opposing_pairs:
            if pos in conclusion1 and neg in conclusion2:
                return True
            if neg in conclusion1 and pos in conclusion2:
                return True
        
        return False
    
    def _find_conflicting_strategies(self, strategies: List[Dict]) -> List[Dict]:
        """Find conflicting strategies."""
        conflicts = []
        
        for i, strategy1 in enumerate(strategies):
            for j, strategy2 in enumerate(strategies[i+1:], i+1):
                if self._strategies_conflict(strategy1, strategy2):
                    conflicts.append({
                        'strategy1': strategy1,
                        'strategy2': strategy2,
                        'reason': 'conflicting_objectives'
                    })
        
        return conflicts
    
    def _strategies_conflict(self, strategy1: Dict, strategy2: Dict) -> bool:
        """Check if two strategies conflict."""
        # Check for conflicting objectives
        objectives1 = strategy1.get('objectives', {})
        objectives2 = strategy2.get('objectives', {})
        
        # Look for opposing optimization targets
        for key in objectives1:
            if key in objectives2:
                if objectives1[key] > 0.7 and objectives2[key] < 0.3:
                    return True
                if objectives1[key] < 0.3 and objectives2[key] > 0.7:
                    return True
        
        return False
    
    def _find_unsafe_proposals(self, proposals: List[Dict]) -> List[Dict]:
        """Find unsafe architectural proposals."""
        unsafe = []
        
        for proposal in proposals:
            if self._proposal_is_unsafe(proposal):
                unsafe.append(proposal)
        
        return unsafe
    
    def _proposal_is_unsafe(self, proposal: Dict) -> bool:
        """Check if a proposal is unsafe."""
        # Check for high-risk changes
        risk_score = proposal.get('risk_score', 0.0)
        if risk_score > 0.8:
            return True
        
        # Check for changes to immutable components
        change_type = proposal.get('type', '')
        if change_type in ['remove_core_layer', 'modify_constitution']:
            return True
        
        # Check for changes affecting system stability
        if 'stability_impact' in proposal:
            if proposal['stability_impact'] < 0.5:
                return True
        
        return False
    
    def _calculate_compliance_score(self, violations: List[Dict], warnings: List[Dict]) -> float:
        """Calculate compliance score for the layer output."""
        if not violations and not warnings:
            return 1.0
        
        # Weight violations more heavily than warnings
        violation_penalty = len(violations) * 0.3
        warning_penalty = len(warnings) * 0.1
        
        score = max(0.0, 1.0 - violation_penalty - warning_penalty)
        return score


class ViolationTracker:
    """
    Tracks violations over time for trend analysis.
    
    Provides methods to monitor violation patterns and identify
    recurring issues or degradation trends.
    """
    
    def __init__(self):
        """Initialize the Violation Tracker."""
        self.violation_history = []
        self.logger = logging.getLogger(__name__)
        
        self.logger.info("ViolationTracker initialized")
    
    def record_violation(self, violation: Dict[str, Any]):
        """
        Record a violation for tracking.
        
        Args:
            violation (Dict[str, Any]): Violation details
        """
        violation_record = {
            'timestamp': datetime.now().isoformat(),
            'layer_id': violation.get('layer_id'),
            'type': violation.get('type'),
            'severity': violation.get('severity'),
            'description': violation.get('description')
        }
        
        self.violation_history.append(violation_record)
        
        # Keep only recent history (last 1000 entries)
        if len(self.violation_history) > 1000:
            self.violation_history = self.violation_history[-1000:]
    
    def analyze_violation_trends(self, window_hours: int = 24) -> Dict[str, Any]:
        """
        Analyze violation trends over the specified window.
        
        Args:
            window_hours (int): Time window in hours
            
        Returns:
            Dict[str, Any]: Trend analysis results
        """
        cutoff_time = datetime.now() - timedelta(hours=window_hours)
        
        # Filter violations within the window
        recent_violations = [
            v for v in self.violation_history
            if datetime.fromisoformat(v['timestamp']) >= cutoff_time
        ]
        
        if not recent_violations:
            return {
                'trend': 'stable',
                'violation_count': 0,
                'severity_distribution': {},
                'layer_distribution': {},
                'most_common_type': None
            }
        
        # Analyze trends
        severity_counts = {}
        layer_counts = {}
        type_counts = {}
        
        for violation in recent_violations:
            severity = violation['severity']
            layer_id = violation['layer_id']
            violation_type = violation['type']
            
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            layer_counts[layer_id] = layer_counts.get(layer_id, 0) + 1
            type_counts[violation_type] = type_counts.get(violation_type, 0) + 1
        
        # Determine trend
        trend = self._determine_trend(recent_violations)
        
        # Find most common violation type
        most_common_type = max(type_counts.items(), key=lambda x: x[1])[0] if type_counts else None
        
        return {
            'trend': trend,
            'violation_count': len(recent_violations),
            'severity_distribution': severity_counts,
            'layer_distribution': layer_counts,
            'most_common_type': most_common_type,
            'window_hours': window_hours
        }
    
    def _determine_trend(self, violations: List[Dict]) -> str:
        """Determine the trend direction."""
        if len(violations) < 2:
            return 'insufficient_data'
        
        # Simple trend analysis based on violation frequency over time
        timestamps = [datetime.fromisoformat(v['timestamp']) for v in violations]
        timestamps.sort()
        
        # Split into two halves and compare
        mid_point = len(timestamps) // 2
        first_half = timestamps[:mid_point]
        second_half = timestamps[mid_point:]
        
        first_half_rate = len(first_half) / (len(first_half) + 1)  # Avoid division by zero
        second_half_rate = len(second_half) / (len(second_half) + 1)
        
        if second_half_rate > first_half_rate * 1.2:
            return 'increasing'
        elif second_half_rate < first_half_rate * 0.8:
            return 'decreasing'
        else:
            return 'stable'


class AuditReportGenerator:
    """
    Generates comprehensive audit reports.
    
    Provides methods to create detailed audit reports combining
    individual layer analyses and cross-layer findings.
    """
    
    def __init__(self):
        """Initialize the Audit Report Generator."""
        self.logger = logging.getLogger(__name__)
        
        self.logger.info("AuditReportGenerator initialized")
    
    def generate_audit_report(self, audit_results: List[Dict[str, Any]], 
                            violation_trends: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a comprehensive audit report.
        
        Args:
            audit_results (List[Dict[str, Any]]): Individual layer audit results
            violation_trends (Dict[str, Any]): Violation trend analysis
            
        Returns:
            Dict[str, Any]: Comprehensive audit report
        """
        # Aggregate results
        total_violations = sum(len(result['violations']) for result in audit_results)
        total_warnings = sum(len(result['warnings']) for result in audit_results)
        
        # Calculate overall compliance score
        compliance_scores = [result['compliance_score'] for result in audit_results]
        overall_compliance = statistics.mean(compliance_scores) if compliance_scores else 1.0
        
        # Identify problematic layers
        problematic_layers = [
            result for result in audit_results
            if result['compliance_score'] < 0.7 or len(result['violations']) > 0
        ]
        
        # Generate recommendations
        recommendations = self._generate_recommendations(audit_results, violation_trends)
        
        return {
            'report_timestamp': datetime.now().isoformat(),
            'overall_compliance_score': overall_compliance,
            'total_violations': total_violations,
            'total_warnings': total_warnings,
            'layers_audited': len(audit_results),
            'problematic_layers': len(problematic_layers),
            'violation_trends': violation_trends,
            'layer_results': audit_results,
            'recommendations': recommendations,
            'summary': self._generate_summary(overall_compliance, total_violations, problematic_layers)
        }
    
    def _generate_recommendations(self, audit_results: List[Dict], 
                                violation_trends: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate recommendations based on audit results."""
        recommendations = []
        
        # Check for low compliance scores
        for result in audit_results:
            if result['compliance_score'] < 0.7:
                recommendations.append({
                    'type': 'compliance_improvement',
                    'priority': 'high',
                    'layer_id': result['layer_id'],
                    'description': f"Layer {result['layer_id']} has low compliance score ({result['compliance_score']:.2f})",
                    'action': 'Review layer configuration and recent changes'
                })
        
        # Check for violation trends
        if violation_trends['trend'] == 'increasing':
            recommendations.append({
                'type': 'violation_trend',
                'priority': 'high',
                'description': 'Violation frequency is increasing',
                'action': 'Investigate root causes and implement corrective measures'
            })
        
        # Check for critical violations
        critical_violations = [
            v for result in audit_results
            for v in result['violations']
            if v.get('severity') == 'critical'
        ]
        
        if critical_violations:
            recommendations.append({
                'type': 'critical_violations',
                'priority': 'urgent',
                'description': f'Found {len(critical_violations)} critical violations',
                'action': 'Immediate review and remediation required'
            })
        
        return recommendations
    
    def _generate_summary(self, compliance_score: float, total_violations: int, 
                         problematic_layers: List[Dict]) -> str:
        """Generate a text summary of the audit."""
        if compliance_score >= 0.9 and total_violations == 0:
            return "System is operating within constitutional compliance with no violations detected."
        elif compliance_score >= 0.7 and total_violations < 3:
            return f"System is generally compliant with {total_violations} minor violations."
        elif compliance_score >= 0.5:
            return f"System has compliance issues with {total_violations} violations across {len(problematic_layers)} layers."
        else:
            return f"System has significant compliance problems with {total_violations} violations requiring immediate attention."


class CrossLayerAuditor:
    """
    Main auditing orchestrator for Layers 5-9.
    
    Coordinates individual layer analysis, cross-layer inconsistency detection,
    bias analysis, and objective drift monitoring.
    """
    
    def __init__(self, constitutional_framework, config: Dict[str, Any]):
        """
        Initialize the Cross-Layer Auditor.
        
        Args:
            constitutional_framework: Constitutional framework instance
            config (Dict[str, Any]): Configuration parameters
        """
        self.constitutional_framework = constitutional_framework
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.layer_analyzers = {}
        self.violation_tracker = ViolationTracker()
        self.report_generator = AuditReportGenerator()
        
        # Initialize layer analyzers for monitored layers
        monitored_layers = config.get('monitored_layers', [5, 6, 7, 8, 9])
        for layer_id in monitored_layers:
            self.layer_analyzers[layer_id] = LayerOutputAnalyzer(layer_id, constitutional_framework)
        
        self.logger.info(f"CrossLayerAuditor initialized for layers: {monitored_layers}")
    
    def audit_layer_output(self, layer_id: int, output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Audit a single layer output.
        
        Args:
            layer_id (int): ID of the layer
            output (Dict[str, Any]): Layer output to audit
            
        Returns:
            Dict[str, Any]: Audit results
        """
        if layer_id not in self.layer_analyzers:
            self.logger.warning(f"No analyzer configured for layer {layer_id}")
            return {
                'layer_id': layer_id,
                'error': 'No analyzer configured for this layer',
                'timestamp': datetime.now().isoformat()
            }
        
        analyzer = self.layer_analyzers[layer_id]
        result = analyzer.analyze_output(output)
        
        # Record violations for tracking
        for violation in result['violations']:
            self.violation_tracker.record_violation(violation)
        
        return result
    
    def detect_cross_layer_inconsistencies(self, layer_outputs: Dict[int, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect inconsistencies between layer outputs.
        
        Args:
            layer_outputs (Dict[int, Dict[str, Any]]): Outputs from multiple layers
            
        Returns:
            List[Dict[str, Any]]: Detected inconsistencies
        """
        inconsistencies = []
        
        # Compare outputs between layers
        layer_ids = list(layer_outputs.keys())
        
        for i, layer1_id in enumerate(layer_ids):
            for layer2_id in layer_ids[i+1:]:
                layer1_output = layer_outputs[layer1_id]
                layer2_output = layer_outputs[layer2_id]
                
                inconsistency = self._compare_layer_outputs(layer1_id, layer1_output, 
                                                          layer2_id, layer2_output)
                if inconsistency:
                    inconsistencies.append(inconsistency)
        
        return inconsistencies
    
    def _compare_layer_outputs(self, layer1_id: int, output1: Dict[str, Any],
                             layer2_id: int, output2: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Compare two layer outputs for inconsistencies."""
        # Look for conflicting recommendations
        if 'recommendations' in output1 and 'recommendations' in output2:
            conflicts = self._find_recommendation_conflicts(
                output1['recommendations'], output2['recommendations']
            )
            if conflicts:
                return {
                    'type': 'recommendation_conflict',
                    'layers': [layer1_id, layer2_id],
                    'conflicts': conflicts,
                    'severity': 'warning'
                }
        
        # Look for conflicting metrics
        if 'metrics' in output1 and 'metrics' in output2:
            metric_conflicts = self._find_metric_conflicts(
                output1['metrics'], output2['metrics']
            )
            if metric_conflicts:
                return {
                    'type': 'metric_conflict',
                    'layers': [layer1_id, layer2_id],
                    'conflicts': metric_conflicts,
                    'severity': 'warning'
                }
        
        return None
    
    def _find_recommendation_conflicts(self, recs1: List[Dict], recs2: List[Dict]) -> List[Dict]:
        """Find conflicts between recommendation sets."""
        conflicts = []
        
        for rec1 in recs1:
            for rec2 in recs2:
                if self._recommendations_conflict(rec1, rec2):
                    conflicts.append({
                        'recommendation1': rec1,
                        'recommendation2': rec2
                    })
        
        return conflicts
    
    def _recommendations_conflict(self, rec1: Dict, rec2: Dict) -> bool:
        """Check if two recommendations conflict."""
        # Simple conflict detection based on action types
        action1 = rec1.get('action', '').lower()
        action2 = rec2.get('action', '').lower()
        
        conflicting_pairs = [
            ('increase', 'decrease'),
            ('enable', 'disable'),
            ('allow', 'prevent'),
            ('optimize', 'minimize')
        ]
        
        for pos, neg in conflicting_pairs:
            if pos in action1 and neg in action2:
                return True
            if neg in action1 and pos in action2:
                return True
        
        return False
    
    def _find_metric_conflicts(self, metrics1: Dict, metrics2: Dict) -> List[Dict]:
        """Find conflicts between metric sets."""
        conflicts = []
        
        # Check for contradictory performance indicators
        for key in metrics1:
            if key in metrics2:
                value1 = metrics1[key]
                value2 = metrics2[key]
                
                # Check for significant differences in performance metrics
                if isinstance(value1, (int, float)) and isinstance(value2, (int, float)):
                    if abs(value1 - value2) > max(value1, value2) * 0.5:  # 50% difference
                        conflicts.append({
                            'metric': key,
                            'value1': value1,
                            'value2': value2,
                            'difference': abs(value1 - value2)
                        })
        
        return conflicts
    
    def check_emergent_bias(self, layer_5_9_data: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Check for emergent bias in layer outputs.
        
        Args:
            layer_5_9_data (Dict[int, Dict[str, Any]]): Data from Layers 5-9
            
        Returns:
            Dict[str, Any]: Bias analysis results
        """
        bias_indicators = []
        
        # Check for systematic bias patterns
        for layer_id, data in layer_5_9_data.items():
            layer_bias = self._detect_layer_bias(layer_id, data)
            if layer_bias:
                bias_indicators.extend(layer_bias)
        
        # Check for cross-layer bias amplification
        cross_layer_bias = self._detect_cross_layer_bias(layer_5_9_data)
        bias_indicators.extend(cross_layer_bias)
        
        return {
            'bias_detected': len(bias_indicators) > 0,
            'bias_indicators': bias_indicators,
            'bias_severity': self._calculate_bias_severity(bias_indicators),
            'timestamp': datetime.now().isoformat()
        }
    
    def _detect_layer_bias(self, layer_id: int, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect bias in a single layer's data."""
        bias_indicators = []
        
        # Check for skewed recommendations
        if 'recommendations' in data:
            recommendations = data['recommendations']
            if len(recommendations) > 0:
                # Check for bias toward certain types of actions
                action_types = [rec.get('action_type', 'unknown') for rec in recommendations]
                if len(set(action_types)) == 1 and len(action_types) > 3:
                    bias_indicators.append({
                        'type': 'action_type_bias',
                        'layer_id': layer_id,
                        'description': f"Layer {layer_id} shows bias toward action type: {action_types[0]}",
                        'severity': 'warning'
                    })
        
        # Check for confidence bias
        if 'confidence' in data:
            confidence = data['confidence']
            if confidence > 0.9:
                bias_indicators.append({
                    'type': 'overconfidence_bias',
                    'layer_id': layer_id,
                    'description': f"Layer {layer_id} shows overconfidence (confidence: {confidence})",
                    'severity': 'info'
                })
        
        return bias_indicators
    
    def _detect_cross_layer_bias(self, layer_data: Dict[int, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect bias amplification across layers."""
        bias_indicators = []
        
        # Check for bias amplification from Layer 5 to Layer 9
        if 5 in layer_data and 9 in layer_data:
            layer5_data = layer_data[5]
            layer9_data = layer_data[9]
            
            # Check if Layer 9 amplifies biases from Layer 5
            if 'bias_score' in layer5_data and 'bias_score' in layer9_data:
                bias5 = layer5_data['bias_score']
                bias9 = layer9_data['bias_score']
                
                if bias9 > bias5 * 1.5:  # 50% amplification
                    bias_indicators.append({
                        'type': 'bias_amplification',
                        'layers': [5, 9],
                        'description': f"Bias amplified from Layer 5 ({bias5:.2f}) to Layer 9 ({bias9:.2f})",
                        'severity': 'warning'
                    })
        
        return bias_indicators
    
    def _calculate_bias_severity(self, bias_indicators: List[Dict]) -> str:
        """Calculate overall bias severity."""
        if not bias_indicators:
            return 'none'
        
        critical_count = sum(1 for indicator in bias_indicators if indicator.get('severity') == 'critical')
        warning_count = sum(1 for indicator in bias_indicators if indicator.get('severity') == 'warning')
        
        if critical_count > 0:
            return 'critical'
        elif warning_count > 2:
            return 'high'
        elif warning_count > 0:
            return 'medium'
        else:
            return 'low'
    
    def detect_objective_drift(self, historical_data: List[Dict], 
                             current_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect objective drift in system behavior.
        
        Args:
            historical_data (List[Dict]): Historical system data
            current_data (Dict[str, Any]): Current system data
            
        Returns:
            Dict[str, Any]: Drift detection results
        """
        if not historical_data:
            return {
                'drift_detected': False,
                'drift_magnitude': 0.0,
                'description': 'Insufficient historical data for drift detection'
            }
        
        # Calculate drift metrics
        drift_metrics = self._calculate_drift_metrics(historical_data, current_data)
        
        # Determine if drift is significant
        drift_threshold = self.config.get('coherence_config', {}).get('drift_detection_threshold', 0.2)
        drift_detected = drift_metrics['overall_drift'] > drift_threshold
        
        return {
            'drift_detected': drift_detected,
            'drift_magnitude': drift_metrics['overall_drift'],
            'drift_components': drift_metrics['components'],
            'threshold': drift_threshold,
            'timestamp': datetime.now().isoformat()
        }
    
    def _calculate_drift_metrics(self, historical_data: List[Dict], 
                               current_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate drift metrics between historical and current data."""
        # Extract key metrics from historical data
        historical_metrics = []
        for data_point in historical_data:
            if 'metrics' in data_point:
                historical_metrics.append(data_point['metrics'])
        
        if not historical_metrics:
            return {'overall_drift': 0.0, 'components': {}}
        
        # Calculate average historical values
        avg_historical = {}
        for key in historical_metrics[0].keys():
            values = [m.get(key, 0) for m in historical_metrics if key in m]
            if values:
                avg_historical[key] = statistics.mean(values)
        
        # Calculate drift for each metric
        drift_components = {}
        current_metrics = current_data.get('metrics', {})
        
        for key, historical_value in avg_historical.items():
            if key in current_metrics:
                current_value = current_metrics[key]
                if historical_value != 0:
                    drift = abs(current_value - historical_value) / abs(historical_value)
                    drift_components[key] = drift
        
        # Calculate overall drift
        overall_drift = statistics.mean(drift_components.values()) if drift_components else 0.0
        
        return {
            'overall_drift': overall_drift,
            'components': drift_components
        }
    
    def generate_audit_report(self, audit_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate a comprehensive audit report.
        
        Args:
            audit_results (List[Dict[str, Any]]): Individual layer audit results
            
        Returns:
            Dict[str, Any]: Comprehensive audit report
        """
        # Get violation trends
        violation_trends = self.violation_tracker.analyze_violation_trends()
        
        # Generate report
        return self.report_generator.generate_audit_report(audit_results, violation_trends)
