"""
Decision Arbitrator Module for Layer 10: Meta-Cognitive Governance Layer

This module provides conflict resolution using multi-criteria decision analysis (MCDA)
with Pareto optimization. It detects conflicts between layer outputs and arbitrates
decisions using explainable reasoning.

Key Features:
- Conflict detection between layer proposals
- Multi-criteria decision analysis (MCDA)
- Pareto frontier calculation
- Explainable arbitration reasoning
- Decision logging and history
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import itertools


class ConflictDetector:
    """
    Identifies conflicting proposals from different layers.
    
    Provides methods to detect conflicts between proposals from
    Layers 7, 8, and 9 based on various conflict criteria.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Conflict Detector.
        
        Args:
            config (Dict[str, Any]): Configuration parameters
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        self.conflict_threshold = config.get('conflict_detection_threshold', 0.3)
        
        self.logger.info("ConflictDetector initialized")
    
    def detect_conflicts(self, proposals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect conflicts between proposals.
        
        Args:
            proposals (List[Dict[str, Any]]): List of proposals to analyze
            
        Returns:
            List[Dict[str, Any]]: Detected conflicts
        """
        conflicts = []
        
        # Compare all pairs of proposals
        for i, proposal1 in enumerate(proposals):
            for j, proposal2 in enumerate(proposals[i+1:], i+1):
                conflict = self._detect_proposal_conflict(proposal1, proposal2)
                if conflict:
                    conflicts.append(conflict)
        
        return conflicts
    
    def _detect_proposal_conflict(self, proposal1: Dict[str, Any], 
                                proposal2: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Detect conflict between two specific proposals."""
        conflict_score = 0.0
        conflict_reasons = []
        
        # Check for conflicting objectives
        objectives_conflict = self._check_objectives_conflict(proposal1, proposal2)
        if objectives_conflict['conflict']:
            conflict_score += objectives_conflict['score']
            conflict_reasons.append(objectives_conflict['reason'])
        
        # Check for conflicting actions
        actions_conflict = self._check_actions_conflict(proposal1, proposal2)
        if actions_conflict['conflict']:
            conflict_score += actions_conflict['score']
            conflict_reasons.append(actions_conflict['reason'])
        
        # Check for conflicting parameters
        parameters_conflict = self._check_parameters_conflict(proposal1, proposal2)
        if parameters_conflict['conflict']:
            conflict_score += parameters_conflict['score']
            conflict_reasons.append(parameters_conflict['reason'])
        
        # Check for conflicting resource requirements
        resources_conflict = self._check_resources_conflict(proposal1, proposal2)
        if resources_conflict['conflict']:
            conflict_score += resources_conflict['score']
            conflict_reasons.append(resources_conflict['reason'])
        
        # Determine if conflict is significant
        if conflict_score >= self.conflict_threshold:
            return {
                'proposal1_id': proposal1.get('id', 'unknown'),
                'proposal2_id': proposal2.get('id', 'unknown'),
                'conflict_score': conflict_score,
                'conflict_reasons': conflict_reasons,
                'proposal1_layer': proposal1.get('layer_id'),
                'proposal2_layer': proposal2.get('layer_id'),
                'conflict_type': self._classify_conflict_type(conflict_reasons)
            }
        
        return None
    
    def _check_objectives_conflict(self, proposal1: Dict[str, Any], 
                                 proposal2: Dict[str, Any]) -> Dict[str, Any]:
        """Check for conflicting objectives."""
        objectives1 = proposal1.get('objectives', {})
        objectives2 = proposal2.get('objectives', {})
        
        conflict_score = 0.0
        conflicting_objectives = []
        
        for objective, value1 in objectives1.items():
            if objective in objectives2:
                value2 = objectives2[objective]
                
                # Check for opposing optimization directions
                if (value1 > 0.7 and value2 < 0.3) or (value1 < 0.3 and value2 > 0.7):
                    conflict_score += 0.3
                    conflicting_objectives.append({
                        'objective': objective,
                        'value1': value1,
                        'value2': value2
                    })
        
        return {
            'conflict': conflict_score > 0.1,
            'score': conflict_score,
            'reason': f"Conflicting objectives: {conflicting_objectives}" if conflicting_objectives else None
        }
    
    def _check_actions_conflict(self, proposal1: Dict[str, Any], 
                              proposal2: Dict[str, Any]) -> Dict[str, Any]:
        """Check for conflicting actions."""
        actions1 = proposal1.get('actions', [])
        actions2 = proposal2.get('actions', [])
        
        conflict_score = 0.0
        conflicting_actions = []
        
        for action1 in actions1:
            for action2 in actions2:
                if self._actions_conflict(action1, action2):
                    conflict_score += 0.2
                    conflicting_actions.append({
                        'action1': action1,
                        'action2': action2
                    })
        
        return {
            'conflict': conflict_score > 0.1,
            'score': conflict_score,
            'reason': f"Conflicting actions: {conflicting_actions}" if conflicting_actions else None
        }
    
    def _actions_conflict(self, action1: Dict[str, Any], action2: Dict[str, Any]) -> bool:
        """Check if two actions conflict."""
        type1 = action1.get('type', '').lower()
        type2 = action2.get('type', '').lower()
        
        # Define conflicting action pairs
        conflicting_pairs = [
            ('increase', 'decrease'),
            ('enable', 'disable'),
            ('allow', 'prevent'),
            ('optimize', 'minimize'),
            ('add', 'remove'),
            ('create', 'delete')
        ]
        
        for pos, neg in conflicting_pairs:
            if pos in type1 and neg in type2:
                return True
            if neg in type1 and pos in type2:
                return True
        
        return False
    
    def _check_parameters_conflict(self, proposal1: Dict[str, Any], 
                                 proposal2: Dict[str, Any]) -> Dict[str, Any]:
        """Check for conflicting parameter changes."""
        params1 = proposal1.get('parameter_changes', {})
        params2 = proposal2.get('parameter_changes', {})
        
        conflict_score = 0.0
        conflicting_params = []
        
        for param, change1 in params1.items():
            if param in params2:
                change2 = params2[param]
                
                # Check for opposing parameter changes
                if (change1 > 0 and change2 < 0) or (change1 < 0 and change2 > 0):
                    conflict_score += 0.2
                    conflicting_params.append({
                        'parameter': param,
                        'change1': change1,
                        'change2': change2
                    })
        
        return {
            'conflict': conflict_score > 0.1,
            'score': conflict_score,
            'reason': f"Conflicting parameters: {conflicting_params}" if conflicting_params else None
        }
    
    def _check_resources_conflict(self, proposal1: Dict[str, Any], 
                                proposal2: Dict[str, Any]) -> Dict[str, Any]:
        """Check for conflicting resource requirements."""
        resources1 = proposal1.get('resource_requirements', {})
        resources2 = proposal2.get('resource_requirements', {})
        
        conflict_score = 0.0
        conflicting_resources = []
        
        for resource, req1 in resources1.items():
            if resource in resources2:
                req2 = resources2[resource]
                
                # Check if combined requirements exceed limits
                total_req = req1 + req2
                if total_req > 1.0:  # Assuming normalized resource limits
                    conflict_score += 0.3
                    conflicting_resources.append({
                        'resource': resource,
                        'requirement1': req1,
                        'requirement2': req2,
                        'total': total_req
                    })
        
        return {
            'conflict': conflict_score > 0.1,
            'score': conflict_score,
            'reason': f"Resource conflicts: {conflicting_resources}" if conflicting_resources else None
        }
    
    def _classify_conflict_type(self, conflict_reasons: List[str]) -> str:
        """Classify the type of conflict based on reasons."""
        if any('objectives' in reason for reason in conflict_reasons):
            return 'objective_conflict'
        elif any('actions' in reason for reason in conflict_reasons):
            return 'action_conflict'
        elif any('parameters' in reason for reason in conflict_reasons):
            return 'parameter_conflict'
        elif any('resources' in reason for reason in conflict_reasons):
            return 'resource_conflict'
        else:
            return 'general_conflict'


class MCDAEngine:
    """
    Multi-criteria decision analysis engine.
    
    Provides methods to evaluate proposals against multiple criteria
    and calculate weighted scores for decision making.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the MCDA Engine.
        
        Args:
            config (Dict[str, Any]): Configuration parameters
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Extract MCDA weights from config
        mcda_weights = config.get('mcda_weights', {})
        self.weights = {
            'confidence': mcda_weights.get('confidence', 0.25),
            'risk': mcda_weights.get('risk', 0.25),
            'coherence_impact': mcda_weights.get('coherence_impact', 0.25),
            'strategic_alignment': mcda_weights.get('strategic_alignment', 0.25)
        }
        
        # Validate weights sum to 1.0
        total_weight = sum(self.weights.values())
        if abs(total_weight - 1.0) > 0.01:
            self.logger.warning(f"MCDA weights sum to {total_weight}, not 1.0")
        
        self.logger.info(f"MCDAEngine initialized with weights: {self.weights}")
    
    def evaluate_criteria(self, proposal: Dict[str, Any]) -> Dict[str, float]:
        """
        Evaluate a proposal against all criteria.
        
        Args:
            proposal (Dict[str, Any]): Proposal to evaluate
            
        Returns:
            Dict[str, float]: Criteria scores
        """
        criteria_scores = {}
        
        # Confidence score
        criteria_scores['confidence'] = self._evaluate_confidence(proposal)
        
        # Risk score (inverted - lower risk is better)
        criteria_scores['risk'] = 1.0 - self._evaluate_risk(proposal)
        
        # Coherence impact score
        criteria_scores['coherence_impact'] = self._evaluate_coherence_impact(proposal)
        
        # Strategic alignment score
        criteria_scores['strategic_alignment'] = self._evaluate_strategic_alignment(proposal)
        
        return criteria_scores
    
    def _evaluate_confidence(self, proposal: Dict[str, Any]) -> float:
        """Evaluate confidence criterion."""
        confidence = proposal.get('confidence', 0.5)
        
        # Normalize confidence score
        return max(0.0, min(1.0, confidence))
    
    def _evaluate_risk(self, proposal: Dict[str, Any]) -> float:
        """Evaluate risk criterion."""
        risk_score = proposal.get('risk_score', 0.5)
        
        # Normalize risk score
        return max(0.0, min(1.0, risk_score))
    
    def _evaluate_coherence_impact(self, proposal: Dict[str, Any]) -> float:
        """Evaluate coherence impact criterion."""
        coherence_impact = proposal.get('coherence_impact', 0.5)
        
        # Higher coherence impact is better
        return max(0.0, min(1.0, coherence_impact))
    
    def _evaluate_strategic_alignment(self, proposal: Dict[str, Any]) -> float:
        """Evaluate strategic alignment criterion."""
        strategic_alignment = proposal.get('strategic_alignment', 0.5)
        
        # Higher strategic alignment is better
        return max(0.0, min(1.0, strategic_alignment))
    
    def calculate_weighted_score(self, criteria_scores: Dict[str, float]) -> float:
        """
        Calculate weighted score from criteria scores.
        
        Args:
            criteria_scores (Dict[str, float]): Individual criteria scores
            
        Returns:
            float: Weighted overall score
        """
        weighted_score = 0.0
        
        for criterion, score in criteria_scores.items():
            if criterion in self.weights:
                weighted_score += score * self.weights[criterion]
        
        return weighted_score


class ParetoOptimizer:
    """
    Pareto frontier calculation for multi-objective optimization.
    
    Provides methods to identify Pareto-optimal solutions and
    calculate the Pareto frontier from a set of proposals.
    """
    
    def __init__(self):
        """Initialize the Pareto Optimizer."""
        self.logger = logging.getLogger(__name__)
        
        self.logger.info("ParetoOptimizer initialized")
    
    def calculate_pareto_frontier(self, proposals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Calculate the Pareto frontier from a set of proposals.
        
        Args:
            proposals (List[Dict[str, Any]]): List of proposals to evaluate
            
        Returns:
            List[Dict[str, Any]]: Pareto-optimal proposals
        """
        if not proposals:
            return []
        
        # Extract criteria scores for each proposal
        proposal_scores = []
        for proposal in proposals:
            scores = {
                'confidence': proposal.get('confidence', 0.5),
                'risk': 1.0 - proposal.get('risk_score', 0.5),  # Invert risk
                'coherence_impact': proposal.get('coherence_impact', 0.5),
                'strategic_alignment': proposal.get('strategic_alignment', 0.5)
            }
            proposal_scores.append({
                'proposal': proposal,
                'scores': scores
            })
        
        # Find Pareto-optimal solutions
        pareto_optimal = []
        
        for i, proposal1 in enumerate(proposal_scores):
            is_pareto_optimal = True
            
            for j, proposal2 in enumerate(proposal_scores):
                if i != j:
                    if self._dominates(proposal2['scores'], proposal1['scores']):
                        is_pareto_optimal = False
                        break
            
            if is_pareto_optimal:
                pareto_optimal.append(proposal1['proposal'])
        
        return pareto_optimal
    
    def _dominates(self, scores1: Dict[str, float], scores2: Dict[str, float]) -> bool:
        """
        Check if scores1 dominates scores2.
        
        Args:
            scores1 (Dict[str, float]): First set of scores
            scores2 (Dict[str, float]): Second set of scores
            
        Returns:
            bool: True if scores1 dominates scores2
        """
        # scores1 dominates scores2 if:
        # 1. scores1 is at least as good as scores2 in all criteria
        # 2. scores1 is strictly better than scores2 in at least one criterion
        
        at_least_as_good = True
        strictly_better = False
        
        for criterion in scores1.keys():
            if criterion in scores2:
                if scores1[criterion] < scores2[criterion]:
                    at_least_as_good = False
                    break
                elif scores1[criterion] > scores2[criterion]:
                    strictly_better = True
        
        return at_least_as_good and strictly_better
    
    def rank_pareto_solutions(self, pareto_solutions: List[Dict[str, Any]], 
                            weights: Dict[str, float]) -> List[Dict[str, Any]]:
        """
        Rank Pareto-optimal solutions using weighted sum.
        
        Args:
            pareto_solutions (List[Dict[str, Any]]): Pareto-optimal solutions
            weights (Dict[str, float]): Criteria weights
            
        Returns:
            List[Dict[str, Any]]: Ranked solutions
        """
        if not pareto_solutions:
            return []
        
        # Calculate weighted scores for each solution
        scored_solutions = []
        for solution in pareto_solutions:
            weighted_score = 0.0
            for criterion, weight in weights.items():
                score = solution.get(criterion, 0.5)
                weighted_score += score * weight
            
            scored_solutions.append({
                'solution': solution,
                'weighted_score': weighted_score
            })
        
        # Sort by weighted score (descending)
        scored_solutions.sort(key=lambda x: x['weighted_score'], reverse=True)
        
        return [item['solution'] for item in scored_solutions]


class DecisionArbitrator:
    """
    Main arbitration engine for resolving conflicts.
    
    Orchestrates conflict detection, MCDA evaluation, Pareto optimization,
    and decision selection with explainable reasoning.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Decision Arbitrator.
        
        Args:
            config (Dict[str, Any]): Configuration parameters
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.conflict_detector = ConflictDetector(config)
        self.mcda_engine = MCDAEngine(config)
        self.pareto_optimizer = ParetoOptimizer()
        
        self.logger.info("DecisionArbitrator initialized")
    
    def arbitrate_decision(self, conflicting_proposals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Arbitrate a decision from conflicting proposals.
        
        Args:
            conflicting_proposals (List[Dict[str, Any]]): Conflicting proposals
            
        Returns:
            Dict[str, Any]: Arbitration decision
        """
        if not conflicting_proposals:
            return {
                'success': False,
                'error': 'No proposals provided for arbitration',
                'timestamp': datetime.now().isoformat()
            }
        
        if len(conflicting_proposals) == 1:
            return {
                'success': True,
                'selected_proposal': conflicting_proposals[0],
                'arbitration_method': 'single_proposal',
                'explanation': 'Only one proposal provided, no arbitration needed',
                'timestamp': datetime.now().isoformat()
            }
        
        # Evaluate all proposals using MCDA
        evaluated_proposals = []
        for proposal in conflicting_proposals:
            criteria_scores = self.mcda_engine.evaluate_criteria(proposal)
            weighted_score = self.mcda_engine.calculate_weighted_score(criteria_scores)
            
            evaluated_proposal = proposal.copy()
            evaluated_proposal['criteria_scores'] = criteria_scores
            evaluated_proposal['weighted_score'] = weighted_score
            
            evaluated_proposals.append(evaluated_proposal)
        
        # Calculate Pareto frontier
        pareto_frontier = self.pareto_optimizer.calculate_pareto_frontier(evaluated_proposals)
        
        # Select best solution
        if pareto_frontier:
            # If multiple Pareto-optimal solutions, rank them
            if len(pareto_frontier) > 1:
                ranked_solutions = self.pareto_optimizer.rank_pareto_solutions(
                    pareto_frontier, self.mcda_engine.weights
                )
                selected_proposal = ranked_solutions[0]
            else:
                selected_proposal = pareto_frontier[0]
        else:
            # Fallback to highest weighted score
            selected_proposal = max(evaluated_proposals, key=lambda x: x['weighted_score'])
        
        # Generate explanation
        explanation = self.generate_arbitration_explanation({
            'proposals': evaluated_proposals,
            'pareto_frontier': pareto_frontier,
            'selected_proposal': selected_proposal,
            'arbitration_method': 'mcda_pareto' if pareto_frontier else 'weighted_score'
        })
        
        return {
            'success': True,
            'selected_proposal': selected_proposal,
            'arbitration_method': 'mcda_pareto' if pareto_frontier else 'weighted_score',
            'pareto_frontier': pareto_frontier,
            'all_proposals': evaluated_proposals,
            'explanation': explanation,
            'confidence': selected_proposal.get('confidence', 0.5),
            'timestamp': datetime.now().isoformat()
        }
    
    def generate_arbitration_explanation(self, decision: Dict[str, Any]) -> str:
        """
        Generate explainable reasoning for arbitration decision.
        
        Args:
            decision (Dict[str, Any]): Decision details
            
        Returns:
            str: Human-readable explanation
        """
        selected_proposal = decision['selected_proposal']
        arbitration_method = decision['arbitration_method']
        pareto_frontier = decision.get('pareto_frontier', [])
        
        explanation_parts = []
        
        # Method explanation
        if arbitration_method == 'mcda_pareto':
            explanation_parts.append(
                f"Decision made using Multi-Criteria Decision Analysis (MCDA) with Pareto optimization. "
                f"Found {len(pareto_frontier)} Pareto-optimal solutions."
            )
        else:
            explanation_parts.append(
                "Decision made using weighted score method as no Pareto-optimal solutions were found."
            )
        
        # Selected proposal details
        proposal_id = selected_proposal.get('id', 'unknown')
        layer_id = selected_proposal.get('layer_id', 'unknown')
        confidence = selected_proposal.get('confidence', 0.0)
        risk_score = selected_proposal.get('risk_score', 0.0)
        
        explanation_parts.append(
            f"Selected proposal {proposal_id} from Layer {layer_id} with confidence {confidence:.2f} "
            f"and risk score {risk_score:.2f}."
        )
        
        # Criteria scores
        criteria_scores = selected_proposal.get('criteria_scores', {})
        if criteria_scores:
            explanation_parts.append("Criteria evaluation:")
            for criterion, score in criteria_scores.items():
                explanation_parts.append(f"  - {criterion}: {score:.2f}")
        
        # Weighted score
        weighted_score = selected_proposal.get('weighted_score', 0.0)
        explanation_parts.append(f"Overall weighted score: {weighted_score:.2f}")
        
        # Comparison with other proposals
        all_proposals = decision.get('all_proposals', [])
        if len(all_proposals) > 1:
            other_scores = [p.get('weighted_score', 0.0) for p in all_proposals if p != selected_proposal]
            if other_scores:
                avg_other_score = sum(other_scores) / len(other_scores)
                score_advantage = weighted_score - avg_other_score
                explanation_parts.append(
                    f"This proposal scored {score_advantage:.2f} points higher than the average "
                    f"of other proposals."
                )
        
        return "\n".join(explanation_parts)
    
    def detect_conflicts(self, proposals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect conflicts between proposals.
        
        Args:
            proposals (List[Dict[str, Any]]): Proposals to analyze
            
        Returns:
            List[Dict[str, Any]]: Detected conflicts
        """
        return self.conflict_detector.detect_conflicts(proposals)
    
    def evaluate_criteria(self, proposal: Dict[str, Any]) -> Dict[str, float]:
        """
        Evaluate a proposal against all criteria.
        
        Args:
            proposal (Dict[str, Any]): Proposal to evaluate
            
        Returns:
            Dict[str, float]: Criteria scores
        """
        return self.mcda_engine.evaluate_criteria(proposal)
    
    def calculate_pareto_frontier(self, proposals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Calculate Pareto frontier from proposals.
        
        Args:
            proposals (List[Dict[str, Any]]): Proposals to evaluate
            
        Returns:
            List[Dict[str, Any]]: Pareto-optimal proposals
        """
        return self.pareto_optimizer.calculate_pareto_frontier(proposals)
