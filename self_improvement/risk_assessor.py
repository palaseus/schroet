"""
Risk Assessor for Layer 11

Evaluates risk for all proposals and stress-test outcomes using dynamic risk scoring
and Pareto optimization for multi-criteria selection.
"""

import json
import logging
import math
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from scipy.optimize import minimize


class RiskLevel(Enum):
    """Risk levels for proposals and outcomes."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class RiskAssessment:
    """Risk assessment result."""
    overall_risk_score: float
    risk_level: RiskLevel
    risk_factors: Dict[str, float]
    confidence: float
    recommendations: List[str]
    mitigation_strategies: List[str]


class RiskAssessor:
    """Assesses risk for proposals and stress-test outcomes."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.improvement_config = config.get('improvement_config', {})
        
        # Risk thresholds
        self.risk_threshold_max = config.get('risk_threshold_max', 0.4)
        self.confidence_threshold_auto_apply = config.get('confidence_threshold_auto_apply', 0.85)
        
        # MCDA weights
        self.mcda_weights = self.improvement_config.get('mcda_weights', {
            'performance_gain': 0.3,
            'risk': 0.25,
            'coherence_impact': 0.25,
            'complexity': 0.2
        })
        
        # Risk factor weights
        self.risk_factor_weights = {
            'constitutional_compliance': 0.3,
            'coherence_impact': 0.25,
            'performance_variance': 0.2,
            'rollback_complexity': 0.15,
            'cross_layer_dependencies': 0.1
        }
        
        self.logger.info("RiskAssessor initialized")
    
    def assess_proposal_risk(self, proposal: Dict[str, Any], 
                           governance_context: Dict[str, Any] = None) -> RiskAssessment:
        """Assess risk for an improvement proposal."""
        try:
            # Extract proposal details
            proposal_type = proposal.get('proposal_type', '')
            target_layer = proposal.get('target_layer', 0)
            proposal_data = proposal.get('proposal_data', {})
            
            # Calculate individual risk factors
            risk_factors = {}
            
            # Constitutional compliance risk
            risk_factors['constitutional_compliance'] = self._assess_constitutional_risk(
                proposal, governance_context
            )
            
            # Coherence impact risk
            risk_factors['coherence_impact'] = self._assess_coherence_risk(proposal)
            
            # Performance variance risk
            risk_factors['performance_variance'] = self._assess_performance_variance_risk(proposal)
            
            # Rollback complexity risk
            risk_factors['rollback_complexity'] = self._assess_rollback_risk(proposal)
            
            # Cross-layer dependencies risk
            risk_factors['cross_layer_dependencies'] = self._assess_dependency_risk(proposal)
            
            # Calculate overall risk score
            overall_risk_score = self._calculate_weighted_risk_score(risk_factors)
            
            # Determine risk level
            risk_level = self._determine_risk_level(overall_risk_score)
            
            # Calculate confidence
            confidence = self._calculate_confidence(risk_factors, proposal)
            
            # Generate recommendations and mitigation strategies
            recommendations = self._generate_recommendations(risk_factors, risk_level)
            mitigation_strategies = self._generate_mitigation_strategies(risk_factors, risk_level)
            
            assessment = RiskAssessment(
                overall_risk_score=overall_risk_score,
                risk_level=risk_level,
                risk_factors=risk_factors,
                confidence=confidence,
                recommendations=recommendations,
                mitigation_strategies=mitigation_strategies
            )
            
            self.logger.info(f"Risk assessment completed: {risk_level.value} (score: {overall_risk_score:.3f})")
            return assessment
            
        except Exception as e:
            self.logger.error(f"Error assessing proposal risk: {e}")
            return self._create_error_assessment(str(e))
    
    def _assess_constitutional_risk(self, proposal: Dict[str, Any], 
                                  governance_context: Dict[str, Any] = None) -> float:
        """Assess constitutional compliance risk."""
        try:
            # Base constitutional risk
            base_risk = 0.1
            
            # Check proposal type against constitutional constraints
            proposal_type = proposal.get('proposal_type', '')
            target_layer = proposal.get('target_layer', 0)
            
            # Higher risk for governance layer changes
            if target_layer == 10:
                base_risk += 0.3
            
            # Higher risk for architectural changes
            if 'architectural' in proposal_type.lower():
                base_risk += 0.2
            
            # Check governance context if available
            if governance_context:
                violation_count = governance_context.get('violation_count', 0)
                coherence_score = governance_context.get('coherence_score', 0.8)
                
                # Increase risk if recent violations
                if violation_count > 0:
                    base_risk += min(0.3, violation_count * 0.1)
                
                # Increase risk if low coherence
                if coherence_score < 0.6:
                    base_risk += 0.2
            
            return min(1.0, base_risk)
            
        except Exception as e:
            self.logger.error(f"Error assessing constitutional risk: {e}")
            return 0.5  # Default medium risk
    
    def _assess_coherence_risk(self, proposal: Dict[str, Any]) -> float:
        """Assess coherence impact risk."""
        try:
            proposal_type = proposal.get('proposal_type', '')
            target_layer = proposal.get('target_layer', 0)
            
            # Base coherence risk
            base_risk = 0.1
            
            # Higher risk for coherence-related changes
            if 'coherence' in proposal_type.lower():
                base_risk += 0.3
            
            # Higher risk for strategy changes (affects beliefs)
            if 'strategy' in proposal_type.lower():
                base_risk += 0.2
            
            # Higher risk for meta-layer changes
            if target_layer >= 8:
                base_risk += 0.15
            
            return min(1.0, base_risk)
            
        except Exception as e:
            self.logger.error(f"Error assessing coherence risk: {e}")
            return 0.3
    
    def _assess_performance_variance_risk(self, proposal: Dict[str, Any]) -> float:
        """Assess performance variance risk."""
        try:
            proposal_data = proposal.get('proposal_data', {})
            proposal_type = proposal.get('proposal_type', '')
            
            # Base performance risk
            base_risk = 0.1
            
            # Higher risk for performance-critical changes
            if 'performance' in proposal_type.lower() or 'optimization' in proposal_type.lower():
                base_risk += 0.2
            
            # Check for significant parameter changes
            if 'proposed_value' in proposal_data and 'current_value' in proposal_data:
                current = proposal_data['current_value']
                proposed = proposal_data['proposed_value']
                
                if current > 0:
                    change_ratio = abs(proposed - current) / current
                    if change_ratio > 0.5:  # >50% change
                        base_risk += 0.3
                    elif change_ratio > 0.2:  # >20% change
                        base_risk += 0.15
            
            return min(1.0, base_risk)
            
        except Exception as e:
            self.logger.error(f"Error assessing performance variance risk: {e}")
            return 0.2
    
    def _assess_rollback_risk(self, proposal: Dict[str, Any]) -> float:
        """Assess rollback complexity risk."""
        try:
            proposal_type = proposal.get('proposal_type', '')
            target_layer = proposal.get('target_layer', 0)
            
            # Base rollback risk
            base_risk = 0.1
            
            # Higher risk for architectural changes (harder to rollback)
            if 'architectural' in proposal_type.lower():
                base_risk += 0.4
            
            # Higher risk for governance changes
            if target_layer == 10:
                base_risk += 0.3
            
            # Higher risk for meta-layer changes
            if target_layer >= 8:
                base_risk += 0.2
            
            # Check for complex implementation steps
            implementation_steps = proposal.get('implementation_steps', [])
            if len(implementation_steps) > 5:
                base_risk += 0.1
            
            return min(1.0, base_risk)
            
        except Exception as e:
            self.logger.error(f"Error assessing rollback risk: {e}")
            return 0.3
    
    def _assess_dependency_risk(self, proposal: Dict[str, Any]) -> float:
        """Assess cross-layer dependencies risk."""
        try:
            dependencies = proposal.get('dependencies', [])
            target_layer = proposal.get('target_layer', 0)
            
            # Base dependency risk
            base_risk = 0.1
            
            # Higher risk with more dependencies
            if len(dependencies) > 3:
                base_risk += 0.2
            elif len(dependencies) > 1:
                base_risk += 0.1
            
            # Higher risk for changes affecting multiple layers
            if target_layer <= 7:  # Lower layers affect more systems
                base_risk += 0.15
            
            # Higher risk for cross-layer proposals
            if 'cross_layer' in proposal.get('proposal_type', '').lower():
                base_risk += 0.25
            
            return min(1.0, base_risk)
            
        except Exception as e:
            self.logger.error(f"Error assessing dependency risk: {e}")
            return 0.2
    
    def _calculate_weighted_risk_score(self, risk_factors: Dict[str, float]) -> float:
        """Calculate weighted overall risk score."""
        weighted_sum = 0.0
        total_weight = 0.0
        
        for factor, score in risk_factors.items():
            weight = self.risk_factor_weights.get(factor, 0.1)
            weighted_sum += score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def _determine_risk_level(self, risk_score: float) -> RiskLevel:
        """Determine risk level from score."""
        if risk_score >= 0.8:
            return RiskLevel.CRITICAL
        elif risk_score >= 0.6:
            return RiskLevel.HIGH
        elif risk_score >= 0.4:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def _calculate_confidence(self, risk_factors: Dict[str, float], 
                           proposal: Dict[str, Any]) -> float:
        """Calculate confidence in the risk assessment."""
        try:
            # Base confidence
            base_confidence = 0.8
            
            # Reduce confidence for high-risk factors
            max_risk_factor = max(risk_factors.values()) if risk_factors else 0.0
            if max_risk_factor > 0.7:
                base_confidence -= 0.2
            elif max_risk_factor > 0.5:
                base_confidence -= 0.1
            
            # Reduce confidence for complex proposals
            implementation_steps = proposal.get('implementation_steps', [])
            if len(implementation_steps) > 5:
                base_confidence -= 0.1
            
            # Reduce confidence for novel proposal types
            proposal_type = proposal.get('proposal_type', '')
            if proposal_type in ['architectural_optimization', 'governance_adjustment']:
                base_confidence -= 0.1
            
            return max(0.1, min(1.0, base_confidence))
            
        except Exception as e:
            self.logger.error(f"Error calculating confidence: {e}")
            return 0.5
    
    def _generate_recommendations(self, risk_factors: Dict[str, float], 
                                risk_level: RiskLevel) -> List[str]:
        """Generate risk-based recommendations."""
        recommendations = []
        
        # High constitutional risk
        if risk_factors.get('constitutional_compliance', 0) > 0.6:
            recommendations.append("Require explicit governance approval before implementation")
            recommendations.append("Conduct thorough constitutional compliance review")
        
        # High coherence risk
        if risk_factors.get('coherence_impact', 0) > 0.6:
            recommendations.append("Implement gradual rollout to monitor coherence impact")
            recommendations.append("Prepare coherence monitoring and rollback procedures")
        
        # High performance variance risk
        if risk_factors.get('performance_variance', 0) > 0.6:
            recommendations.append("Conduct extensive performance testing in sandbox")
            recommendations.append("Implement performance monitoring and alerting")
        
        # High rollback complexity
        if risk_factors.get('rollback_complexity', 0) > 0.6:
            recommendations.append("Create comprehensive rollback plan before implementation")
            recommendations.append("Test rollback procedures in sandbox environment")
        
        # High dependency risk
        if risk_factors.get('cross_layer_dependencies', 0) > 0.6:
            recommendations.append("Coordinate with affected layers before implementation")
            recommendations.append("Implement dependency monitoring and validation")
        
        # Risk level specific recommendations
        if risk_level == RiskLevel.CRITICAL:
            recommendations.append("Require human approval before implementation")
            recommendations.append("Implement in observer mode first")
        elif risk_level == RiskLevel.HIGH:
            recommendations.append("Implement with enhanced monitoring")
            recommendations.append("Prepare immediate rollback capability")
        
        return recommendations
    
    def _generate_mitigation_strategies(self, risk_factors: Dict[str, float], 
                                      risk_level: RiskLevel) -> List[str]:
        """Generate risk mitigation strategies."""
        strategies = []
        
        # Constitutional compliance mitigation
        if risk_factors.get('constitutional_compliance', 0) > 0.4:
            strategies.append("Pre-implementation constitutional review")
            strategies.append("Governance validation checkpoint")
        
        # Coherence impact mitigation
        if risk_factors.get('coherence_impact', 0) > 0.4:
            strategies.append("Belief consistency validation")
            strategies.append("Coherence monitoring during implementation")
        
        # Performance variance mitigation
        if risk_factors.get('performance_variance', 0) > 0.4:
            strategies.append("Performance baseline establishment")
            strategies.append("Real-time performance monitoring")
        
        # Rollback complexity mitigation
        if risk_factors.get('rollback_complexity', 0) > 0.4:
            strategies.append("Automated rollback trigger setup")
            strategies.append("State snapshot creation")
        
        # Dependency mitigation
        if risk_factors.get('cross_layer_dependencies', 0) > 0.4:
            strategies.append("Dependency impact analysis")
            strategies.append("Cross-layer coordination protocol")
        
        return strategies
    
    def assess_stress_test_risk(self, stress_test_result: Dict[str, Any]) -> RiskAssessment:
        """Assess risk from stress test outcomes."""
        try:
            test_type = stress_test_result.get('test_type', '')
            outcome = stress_test_result.get('outcome', '')
            success = stress_test_result.get('success', False)
            
            # Base risk factors for stress tests
            risk_factors = {}
            
            # Test outcome risk
            if not success:
                risk_factors['test_failure'] = 0.8
            elif outcome == 'passed_with_degradation':
                risk_factors['test_failure'] = 0.4
            else:
                risk_factors['test_failure'] = 0.1
            
            # Test type specific risks
            if test_type == 'constitutional_violation':
                risk_factors['governance_risk'] = 0.6
            elif test_type == 'cascade_failure':
                risk_factors['system_stability_risk'] = 0.7
            elif test_type == 'coherence_degradation':
                risk_factors['coherence_risk'] = 0.5
            
            # Calculate overall risk
            overall_risk_score = self._calculate_weighted_risk_score(risk_factors)
            risk_level = self._determine_risk_level(overall_risk_score)
            confidence = 0.9 if success else 0.7
            
            # Generate recommendations
            recommendations = []
            if not success:
                recommendations.append("Investigate test failure root cause")
                recommendations.append("Review system stability and resilience")
            
            mitigation_strategies = []
            if overall_risk_score > 0.5:
                mitigation_strategies.append("Implement additional safety measures")
                mitigation_strategies.append("Increase monitoring frequency")
            
            return RiskAssessment(
                overall_risk_score=overall_risk_score,
                risk_level=risk_level,
                risk_factors=risk_factors,
                confidence=confidence,
                recommendations=recommendations,
                mitigation_strategies=mitigation_strategies
            )
            
        except Exception as e:
            self.logger.error(f"Error assessing stress test risk: {e}")
            return self._create_error_assessment(str(e))
    
    def apply_pareto_optimization(self, proposals: List[Dict[str, Any]], 
                                risk_assessments: List[RiskAssessment]) -> List[Tuple[Dict[str, Any], RiskAssessment]]:
        """Apply Pareto optimization to select non-dominated proposals."""
        if len(proposals) != len(risk_assessments):
            raise ValueError("Proposals and risk assessments must have same length")
        
        if len(proposals) <= 1:
            return list(zip(proposals, risk_assessments))
        
        # Create Pareto optimization data
        pareto_data = []
        for proposal, assessment in zip(proposals, risk_assessments):
            # Objectives: maximize performance_gain, minimize risk, maximize coherence_impact, minimize complexity
            objectives = [
                proposal.get('performance_gain', 0.0),  # Maximize
                -assessment.overall_risk_score,        # Minimize (negated)
                proposal.get('coherence_impact', 0.0), # Maximize
                -proposal.get('complexity', 0.0)       # Minimize (negated)
            ]
            pareto_data.append((objectives, proposal, assessment))
        
        # Find Pareto front
        pareto_front = []
        
        for i, (obj1, prop1, assess1) in enumerate(pareto_data):
            is_dominated = False
            
            for j, (obj2, prop2, assess2) in enumerate(pareto_data):
                if i != j:
                    # Check if obj1 is dominated by obj2
                    if all(obj2[k] >= obj1[k] for k in range(len(obj1))) and any(obj2[k] > obj1[k] for k in range(len(obj1))):
                        is_dominated = True
                        break
            
            if not is_dominated:
                pareto_front.append((prop1, assess1))
        
        self.logger.info(f"Pareto optimization: {len(proposals)} proposals -> {len(pareto_front)} non-dominated")
        return pareto_front
    
    def should_auto_apply(self, risk_assessment: RiskAssessment, 
                        confidence_threshold: float = None) -> bool:
        """Determine if proposal should be auto-applied based on risk and confidence."""
        if confidence_threshold is None:
            confidence_threshold = self.confidence_threshold_auto_apply
        
        # Check risk threshold
        if risk_assessment.overall_risk_score > self.risk_threshold_max:
            return False
        
        # Check confidence threshold
        if risk_assessment.confidence < confidence_threshold:
            return False
        
        # Check risk level
        if risk_assessment.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            return False
        
        return True
    
    def _create_error_assessment(self, error_message: str) -> RiskAssessment:
        """Create error assessment for failed risk evaluation."""
        return RiskAssessment(
            overall_risk_score=1.0,  # Maximum risk for errors
            risk_level=RiskLevel.CRITICAL,
            risk_factors={'error': 1.0},
            confidence=0.0,
            recommendations=[f"Risk assessment failed: {error_message}"],
            mitigation_strategies=["Manual risk review required"]
        )
    
    def export_risk_assessment(self, assessment: RiskAssessment, format: str = 'json') -> str:
        """Export risk assessment in specified format."""
        if format == 'json':
            assessment_dict = {
                'overall_risk_score': assessment.overall_risk_score,
                'risk_level': assessment.risk_level.value,
                'risk_factors': assessment.risk_factors,
                'confidence': assessment.confidence,
                'recommendations': assessment.recommendations,
                'mitigation_strategies': assessment.mitigation_strategies
            }
            return json.dumps(assessment_dict, indent=2, default=str)
        else:
            return str(assessment)
