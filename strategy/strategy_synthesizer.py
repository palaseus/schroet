"""
Strategy Synthesizer Module for Layer 8: Strategic Meta-Synthesis Engine

This module provides the core reasoning engine that converts Layer 7 insights
into strategic directives through multi-objective analysis and evidence-based
confidence scoring.

Key Features:
- Multi-objective reasoning balancing accuracy, diversity, stability, novelty
- Evidence-based confidence scoring from Layer 7 insights
- Cross-layer impact analysis for systemic changes
- Strategic proposal generation with supporting evidence
- Prioritization based on expected impact and confidence
"""

import os
import json
import logging
import statistics
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from collections import defaultdict


class StrategySynthesizer:
    """
    Core reasoning engine for strategic directive generation.
    
    Converts Layer 7 insights and recommendations into actionable strategic
    proposals with confidence scoring and evidence tracking.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Strategy Synthesizer.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.default_config = {
            'objectives': {
                'accuracy': 0.3,
                'diversity': 0.25,
                'stability': 0.25,
                'novelty': 0.2
            },
            'min_evidence_count': 3,
            'cross_layer_optimization': True,
            'confidence_threshold': 0.75,
            'max_strategic_shift': 0.2,
            'evidence_weights': {
                'correlation_strength': 0.3,
                'sample_size': 0.2,
                'consistency': 0.25,
                'historical_success': 0.25
            }
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        self.logger.info("StrategySynthesizer initialized")
    
    def synthesize_from_insights(self, insights: Dict[str, Any], 
                                recommendations: Dict[str, Any],
                                knowledge_graph_data: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Synthesize strategic proposals from Layer 7 insights.
        
        Args:
            insights (Dict[str, Any]): Layer 7 insights data
            recommendations (Dict[str, Any]): Layer 7 recommendations
            knowledge_graph_data (Dict[str, Any], optional): Knowledge graph data
            
        Returns:
            List[Dict[str, Any]]: List of strategic proposals
        """
        try:
            self.logger.info("Starting strategic synthesis from insights")
            
            # Extract and analyze insights
            insight_analysis = self._analyze_insights(insights)
            recommendation_analysis = self._analyze_recommendations(recommendations)
            
            # Generate strategic proposals
            proposals = self._generate_strategic_proposals(insight_analysis, recommendation_analysis)
            
            # Apply multi-objective optimization
            optimized_proposals = self._multi_objective_analysis(proposals)
            
            # Calculate confidence scores
            proposals_with_confidence = self._calculate_confidence_scores(optimized_proposals)
            
            # Prioritize proposals
            prioritized_proposals = self._prioritize_proposals(proposals_with_confidence)
            
            self.logger.info(f"Generated {len(prioritized_proposals)} strategic proposals")
            return prioritized_proposals
            
        except Exception as e:
            self.logger.error(f"Strategic synthesis failed: {e}")
            return []
    
    def _analyze_insights(self, insights: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze Layer 7 insights for strategic opportunities."""
        analysis = {
            'what_we_learned': [],
            'emergent_behaviors': [],
            'recommended_adjustments': [],
            'patterns': {},
            'anomalies': []
        }
        
        # Analyze "what we learned" insights
        learnings = insights.get('what_we_learned', [])
        for learning in learnings:
            analysis['what_we_learned'].append({
                'description': learning.get('description', ''),
                'confidence': learning.get('confidence', 0.0),
                'evidence': learning.get('evidence', {}),
                'type': learning.get('type', 'unknown'),
                'strategic_relevance': self._assess_strategic_relevance(learning)
            })
        
        # Analyze emergent behaviors
        behaviors = insights.get('emergent_behaviors', [])
        for behavior in behaviors:
            analysis['emergent_behaviors'].append({
                'description': behavior.get('description', ''),
                'severity': behavior.get('severity', 'low'),
                'evidence': behavior.get('evidence', {}),
                'type': behavior.get('type', 'unknown'),
                'strategic_impact': self._assess_behavioral_impact(behavior)
            })
        
        # Analyze recommended adjustments
        adjustments = insights.get('recommended_adjustments', [])
        for adjustment in adjustments:
            analysis['recommended_adjustments'].append({
                'description': adjustment.get('description', ''),
                'confidence': adjustment.get('confidence', 0.0),
                'evidence': adjustment.get('evidence', {}),
                'type': adjustment.get('type', 'unknown'),
                'implementation_complexity': self._assess_implementation_complexity(adjustment)
            })
        
        return analysis
    
    def _analyze_recommendations(self, recommendations: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze Layer 7 recommendations for strategic opportunities."""
        analysis = {
            'layer2_recommendations': [],
            'layer3_recommendations': [],
            'layer5_recommendations': [],
            'cross_layer_synergies': [],
            'conflicts': []
        }
        
        # Analyze layer-specific recommendations
        for layer in ['layer2', 'layer3', 'layer5']:
            layer_recs = recommendations.get(f'{layer}_recommendations', [])
            for rec in layer_recs:
                analysis[f'{layer}_recommendations'].append({
                    'description': rec.get('description', ''),
                    'action': rec.get('action', ''),
                    'confidence': rec.get('confidence', 0.0),
                    'evidence': rec.get('evidence', {}),
                    'priority': rec.get('priority', 'medium'),
                    'impact_estimate': self._estimate_recommendation_impact(rec)
                })
        
        # Identify cross-layer synergies and conflicts
        analysis['cross_layer_synergies'] = self._identify_synergies(analysis)
        analysis['conflicts'] = self._identify_conflicts(analysis)
        
        return analysis
    
    def _assess_strategic_relevance(self, learning: Dict[str, Any]) -> float:
        """Assess the strategic relevance of a learning insight."""
        relevance = 0.0
        
        # Base relevance on confidence
        confidence = learning.get('confidence', 0.0)
        relevance += confidence * 0.4
        
        # Assess based on type
        learning_type = learning.get('type', '')
        if learning_type == 'correlation_discovery':
            relevance += 0.3
        elif learning_type == 'pattern_discovery':
            relevance += 0.4
        elif learning_type == 'anomaly_detection':
            relevance += 0.2
        
        # Assess based on evidence strength
        evidence = learning.get('evidence', {})
        if 'correlation' in evidence and abs(evidence['correlation']) > 0.7:
            relevance += 0.2
        if 'p_value' in evidence and evidence['p_value'] < 0.05:
            relevance += 0.1
        
        return min(relevance, 1.0)
    
    def _assess_behavioral_impact(self, behavior: Dict[str, Any]) -> float:
        """Assess the strategic impact of an emergent behavior."""
        impact = 0.0
        
        # Base impact on severity
        severity = behavior.get('severity', 'low')
        severity_map = {'low': 0.2, 'medium': 0.5, 'high': 0.8, 'critical': 1.0}
        impact += severity_map.get(severity, 0.2)
        
        # Assess based on type
        behavior_type = behavior.get('type', '')
        if behavior_type == 'performance_jump':
            impact += 0.3
        elif behavior_type == 'feedback_loop':
            impact += 0.2
        elif behavior_type == 'degenerative_pattern':
            impact += 0.4
        
        return min(impact, 1.0)
    
    def _assess_implementation_complexity(self, adjustment: Dict[str, Any]) -> float:
        """Assess the implementation complexity of a recommended adjustment."""
        complexity = 0.5  # Default medium complexity
        
        # Assess based on type
        adjustment_type = adjustment.get('type', '')
        if adjustment_type == 'template_optimization':
            complexity = 0.3  # Low complexity
        elif adjustment_type == 'parameter_tuning':
            complexity = 0.4  # Low-medium complexity
        elif adjustment_type == 'architecture_change':
            complexity = 0.8  # High complexity
        elif adjustment_type == 'algorithm_replacement':
            complexity = 0.9  # Very high complexity
        
        return complexity
    
    def _estimate_recommendation_impact(self, recommendation: Dict[str, Any]) -> Dict[str, float]:
        """Estimate the impact of a recommendation."""
        impact = {
            'accuracy': 0.0,
            'diversity': 0.0,
            'stability': 0.0,
            'novelty': 0.0
        }
        
        # Base impact on confidence
        confidence = recommendation.get('confidence', 0.0)
        
        # Estimate impact based on action type
        action = recommendation.get('action', '')
        if 'increase' in action.lower() or 'improve' in action.lower():
            impact['accuracy'] = confidence * 0.3
            impact['stability'] = confidence * 0.2
        elif 'explore' in action.lower() or 'diversify' in action.lower():
            impact['diversity'] = confidence * 0.4
            impact['novelty'] = confidence * 0.3
        elif 'optimize' in action.lower():
            impact['accuracy'] = confidence * 0.2
            impact['stability'] = confidence * 0.3
        
        return impact
    
    def _identify_synergies(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify synergies between layer recommendations."""
        synergies = []
        
        # Look for complementary recommendations across layers
        layer_recs = {
            'layer2': analysis['layer2_recommendations'],
            'layer3': analysis['layer3_recommendations'],
            'layer5': analysis['layer5_recommendations']
        }
        
        # Check for exploration-exploitation synergies
        exploration_recs = []
        exploitation_recs = []
        
        for layer, recs in layer_recs.items():
            for rec in recs:
                action = rec.get('action', '').lower()
                if 'explore' in action or 'diversify' in action:
                    exploration_recs.append((layer, rec))
                elif 'optimize' in action or 'improve' in action:
                    exploitation_recs.append((layer, rec))
        
        # Create synergies
        for layer1, rec1 in exploration_recs:
            for layer2, rec2 in exploitation_recs:
                if layer1 != layer2:
                    synergy = {
                        'type': 'exploration_exploitation',
                        'layers': [layer1, layer2],
                        'recommendations': [rec1, rec2],
                        'synergy_strength': (rec1['confidence'] + rec2['confidence']) / 2,
                        'description': f"Exploration in {layer1} complements exploitation in {layer2}"
                    }
                    synergies.append(synergy)
        
        return synergies
    
    def _identify_conflicts(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify conflicts between layer recommendations."""
        conflicts = []
        
        # Look for conflicting objectives
        layer_recs = {
            'layer2': analysis['layer2_recommendations'],
            'layer3': analysis['layer3_recommendations'],
            'layer5': analysis['layer5_recommendations']
        }
        
        # Check for stability vs exploration conflicts
        stability_recs = []
        exploration_recs = []
        
        for layer, recs in layer_recs.items():
            for rec in recs:
                action = rec.get('action', '').lower()
                if 'stabilize' in action or 'conserve' in action:
                    stability_recs.append((layer, rec))
                elif 'explore' in action or 'experiment' in action:
                    exploration_recs.append((layer, rec))
        
        # Create conflicts
        for layer1, rec1 in stability_recs:
            for layer2, rec2 in exploration_recs:
                if layer1 != layer2:
                    conflict = {
                        'type': 'stability_exploration',
                        'layers': [layer1, layer2],
                        'recommendations': [rec1, rec2],
                        'conflict_strength': abs(rec1['confidence'] - rec2['confidence']),
                        'description': f"Stability focus in {layer1} conflicts with exploration in {layer2}"
                    }
                    conflicts.append(conflict)
        
        return conflicts
    
    def _generate_strategic_proposals(self, insight_analysis: Dict[str, Any], 
                                     recommendation_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate strategic proposals from analysis."""
        proposals = []
        
        # Generate proposals from high-relevance learnings
        for learning in insight_analysis['what_we_learned']:
            if learning['strategic_relevance'] >= 0.7:
                proposal = self._create_learning_based_proposal(learning)
                proposals.append(proposal)
        
        # Generate proposals from high-impact behaviors
        for behavior in insight_analysis['emergent_behaviors']:
            if behavior['strategic_impact'] >= 0.6:
                proposal = self._create_behavior_based_proposal(behavior)
                proposals.append(proposal)
        
        # Generate proposals from recommendations
        for layer in ['layer2', 'layer3', 'layer5']:
            layer_recs = recommendation_analysis[f'{layer}_recommendations']
            for rec in layer_recs:
                if rec['confidence'] >= 0.7:
                    proposal = self._create_recommendation_based_proposal(rec, layer)
                    proposals.append(proposal)
        
        # Generate cross-layer optimization proposals
        if self.config['cross_layer_optimization']:
            synergy_proposals = self._create_synergy_proposals(recommendation_analysis['cross_layer_synergies'])
            proposals.extend(synergy_proposals)
        
        return proposals
    
    def _create_learning_based_proposal(self, learning: Dict[str, Any]) -> Dict[str, Any]:
        """Create a strategic proposal based on a learning insight."""
        proposal = {
            'type': 'learning_based',
            'description': f"Strategic adjustment based on: {learning['description']}",
            'source': 'insight_learning',
            'evidence': [learning['evidence']],
            'policy_changes': [],
            'expected_impact': {
                'accuracy': 0.0,
                'diversity': 0.0,
                'stability': 0.0,
                'novelty': 0.0
            },
            'confidence': learning['confidence'],
            'implementation_complexity': 0.5,
            'priority': 'medium'
        }
        
        # Generate specific policy changes based on learning type
        learning_type = learning.get('type', '')
        if learning_type == 'correlation_discovery':
            proposal['policy_changes'] = self._generate_correlation_policy_changes(learning)
        elif learning_type == 'pattern_discovery':
            proposal['policy_changes'] = self._generate_pattern_policy_changes(learning)
        
        return proposal
    
    def _create_behavior_based_proposal(self, behavior: Dict[str, Any]) -> Dict[str, Any]:
        """Create a strategic proposal based on an emergent behavior."""
        proposal = {
            'type': 'behavior_based',
            'description': f"Strategic response to: {behavior['description']}",
            'source': 'emergent_behavior',
            'evidence': [behavior['evidence']],
            'policy_changes': [],
            'expected_impact': {
                'accuracy': 0.0,
                'diversity': 0.0,
                'stability': 0.0,
                'novelty': 0.0
            },
            'confidence': self._severity_to_confidence(behavior['severity']),
            'implementation_complexity': 0.6,
            'priority': 'high' if behavior['severity'] in ['high', 'critical'] else 'medium'
        }
        
        # Generate policy changes based on behavior type
        behavior_type = behavior.get('type', '')
        if behavior_type == 'performance_jump':
            proposal['policy_changes'] = self._generate_performance_jump_policy_changes(behavior)
        elif behavior_type == 'feedback_loop':
            proposal['policy_changes'] = self._generate_feedback_loop_policy_changes(behavior)
        
        return proposal
    
    def _create_recommendation_based_proposal(self, recommendation: Dict[str, Any], layer: str) -> Dict[str, Any]:
        """Create a strategic proposal based on a layer recommendation."""
        proposal = {
            'type': 'recommendation_based',
            'description': f"Implement recommendation: {recommendation['description']}",
            'source': f'{layer}_recommendation',
            'evidence': [recommendation['evidence']],
            'policy_changes': [{
                'layer': layer,
                'parameter': recommendation.get('parameter', 'unknown'),
                'operation': 'set',
                'value': recommendation.get('suggested_value', 'unknown'),
                'rationale': recommendation['description']
            }],
            'expected_impact': recommendation['impact_estimate'],
            'confidence': recommendation['confidence'],
            'implementation_complexity': 0.4,
            'priority': recommendation['priority']
        }
        
        return proposal
    
    def _create_synergy_proposals(self, synergies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create strategic proposals from synergies."""
        proposals = []
        
        for synergy in synergies:
            if synergy['synergy_strength'] >= 0.7:
                proposal = {
                    'type': 'synergy_based',
                    'description': f"Cross-layer optimization: {synergy['description']}",
                    'source': 'synergy',
                    'evidence': [rec['evidence'] for rec in synergy['recommendations']],
                    'policy_changes': [],
                    'expected_impact': {
                        'accuracy': 0.0,
                        'diversity': 0.0,
                        'stability': 0.0,
                        'novelty': 0.0
                    },
                    'confidence': synergy['synergy_strength'],
                    'implementation_complexity': 0.7,
                    'priority': 'high'
                }
                
                # Generate policy changes for each layer in the synergy
                for layer, rec in zip(synergy['layers'], synergy['recommendations']):
                    policy_change = {
                        'layer': layer,
                        'parameter': rec.get('parameter', 'unknown'),
                        'operation': 'set',
                        'value': rec.get('suggested_value', 'unknown'),
                        'rationale': f"Synergy optimization for {layer}"
                    }
                    proposal['policy_changes'].append(policy_change)
                
                proposals.append(proposal)
        
        return proposals
    
    def _generate_correlation_policy_changes(self, learning: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate policy changes based on correlation discovery."""
        changes = []
        
        evidence = learning.get('evidence', {})
        feature = evidence.get('feature', '')
        outcome = evidence.get('outcome', '')
        correlation = evidence.get('correlation', 0.0)
        
        # Generate changes based on correlation strength and direction
        if abs(correlation) > 0.7:
            if 'learning_rate' in feature.lower():
                changes.append({
                    'layer': 'layer2',
                    'parameter': 'learning_rate_range',
                    'operation': 'multiply',
                    'value': 1.1 if correlation > 0 else 0.9,
                    'rationale': f"Adjust learning rate based on {outcome} correlation"
                })
            elif 'batch_size' in feature.lower():
                changes.append({
                    'layer': 'layer2',
                    'parameter': 'batch_size_range',
                    'operation': 'multiply',
                    'value': 1.1 if correlation > 0 else 0.9,
                    'rationale': f"Adjust batch size based on {outcome} correlation"
                })
        
        return changes
    
    def _generate_pattern_policy_changes(self, learning: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate policy changes based on pattern discovery."""
        changes = []
        
        # Generate changes based on pattern characteristics
        changes.append({
            'layer': 'layer3',
            'parameter': 'novelty_threshold',
            'operation': 'multiply',
            'value': 1.05,
            'rationale': "Increase novelty threshold based on discovered patterns"
        })
        
        return changes
    
    def _generate_performance_jump_policy_changes(self, behavior: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate policy changes based on performance jump detection."""
        changes = []
        
        # Generate changes to capitalize on performance jumps
        changes.append({
            'layer': 'layer2',
            'parameter': 'mutation_ratio',
            'operation': 'multiply',
            'value': 1.2,
            'rationale': "Increase mutation ratio to capitalize on performance jumps"
        })
        
        return changes
    
    def _generate_feedback_loop_policy_changes(self, behavior: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate policy changes based on feedback loop detection."""
        changes = []
        
        # Generate changes to break or enhance feedback loops
        changes.append({
            'layer': 'layer5',
            'parameter': 'feedback_intensity',
            'operation': 'multiply',
            'value': 0.8,
            'rationale': "Reduce feedback intensity to break detected feedback loop"
        })
        
        return changes
    
    def _severity_to_confidence(self, severity: str) -> float:
        """Convert severity level to confidence score."""
        severity_map = {
            'low': 0.3,
            'medium': 0.6,
            'high': 0.8,
            'critical': 0.9
        }
        return severity_map.get(severity, 0.5)
    
    def _multi_objective_analysis(self, proposals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply multi-objective optimization to proposals."""
        objectives = self.config['objectives']
        
        for proposal in proposals:
            # Calculate objective scores
            objective_scores = {}
            for objective, weight in objectives.items():
                score = proposal['expected_impact'].get(objective, 0.0)
                objective_scores[objective] = score * weight
            
            # Calculate weighted sum
            proposal['objective_score'] = sum(objective_scores.values())
            proposal['objective_breakdown'] = objective_scores
        
        return proposals
    
    def _calculate_confidence_scores(self, proposals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Calculate comprehensive confidence scores for proposals."""
        for proposal in proposals:
            confidence_factors = []
            
            # Evidence count factor
            evidence_count = len(proposal.get('evidence', []))
            evidence_factor = min(evidence_count / self.config['min_evidence_count'], 1.0)
            confidence_factors.append(evidence_factor)
            
            # Evidence quality factor
            evidence_quality = self._assess_evidence_quality(proposal['evidence'])
            confidence_factors.append(evidence_quality)
            
            # Implementation complexity factor (lower complexity = higher confidence)
            complexity_factor = 1.0 - proposal.get('implementation_complexity', 0.5)
            confidence_factors.append(complexity_factor)
            
            # Historical success factor (placeholder)
            historical_factor = 0.7  # Would be calculated from historical data
            confidence_factors.append(historical_factor)
            
            # Calculate weighted confidence
            weights = list(self.config['evidence_weights'].values())
            weighted_confidence = sum(factor * weight for factor, weight in zip(confidence_factors, weights))
            
            proposal['confidence_score'] = min(weighted_confidence, 1.0)
            proposal['confidence_factors'] = {
                'evidence_count': evidence_factor,
                'evidence_quality': evidence_quality,
                'implementation_complexity': complexity_factor,
                'historical_success': historical_factor
            }
        
        return proposals
    
    def _assess_evidence_quality(self, evidence_list: List[Dict[str, Any]]) -> float:
        """Assess the quality of evidence supporting a proposal."""
        if not evidence_list:
            return 0.0
        
        quality_scores = []
        
        for evidence in evidence_list:
            score = 0.0
            
            # Check for correlation strength
            if 'correlation' in evidence and abs(evidence['correlation']) > 0.7:
                score += 0.3
            
            # Check for statistical significance
            if 'p_value' in evidence and evidence['p_value'] < 0.05:
                score += 0.2
            
            # Check for sample size
            if 'sample_size' in evidence and evidence['sample_size'] > 10:
                score += 0.2
            
            # Check for consistency
            if 'consistency_score' in evidence and evidence['consistency_score'] > 0.8:
                score += 0.3
            
            quality_scores.append(score)
        
        return statistics.mean(quality_scores) if quality_scores else 0.0
    
    def _prioritize_proposals(self, proposals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Prioritize proposals based on multiple criteria."""
        # Sort by combined score (objective score + confidence score)
        for proposal in proposals:
            objective_score = proposal.get('objective_score', 0.0)
            confidence_score = proposal.get('confidence_score', 0.0)
            proposal['combined_score'] = objective_score + confidence_score
        
        # Sort by combined score (descending)
        prioritized = sorted(proposals, key=lambda x: x['combined_score'], reverse=True)
        
        # Assign priority levels
        for i, proposal in enumerate(prioritized):
            if i < len(prioritized) * 0.2:  # Top 20%
                proposal['priority_level'] = 'high'
            elif i < len(prioritized) * 0.5:  # Next 30%
                proposal['priority_level'] = 'medium'
            else:  # Bottom 50%
                proposal['priority_level'] = 'low'
        
        return prioritized
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get synthesizer statistics."""
        return {
            'objectives': self.config['objectives'],
            'min_evidence_count': self.config['min_evidence_count'],
            'cross_layer_optimization': self.config['cross_layer_optimization'],
            'confidence_threshold': self.config['confidence_threshold'],
            'max_strategic_shift': self.config['max_strategic_shift']
        }
