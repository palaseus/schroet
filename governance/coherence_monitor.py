"""
Coherence Monitor Module for Layer 10: Meta-Cognitive Governance Layer

This module provides coherence monitoring for Layers 5-9, including belief extraction,
contradiction detection, coherence scoring, and self-defeating logic identification.

Key Features:
- Belief extraction from layer outputs
- Contradiction detection across layers
- Coherence score calculation
- Self-defeating logic identification
- Coherence reporting and recommendations
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import re
from collections import defaultdict


class BeliefExtractor:
    """
    Extracts implicit beliefs from layer outputs.
    
    Provides methods to identify and extract beliefs, assumptions,
    and implicit knowledge from layer outputs using pattern analysis.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Belief Extractor.
        
        Args:
            config (Dict[str, Any]): Configuration parameters
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Extract belief extraction methods from config
        self.extraction_methods = config.get('belief_extraction_methods', [
            'pattern_analysis',
            'decision_tracing',
            'policy_inference',
            'behavioral_analysis'
        ])
        
        # Define belief patterns
        self.belief_patterns = {
            'performance_beliefs': [
                r'performance.*(?:improve|degrade|increase|decrease)',
                r'(?:better|worse|optimal|suboptimal).*performance',
                r'efficiency.*(?:high|low|good|bad)'
            ],
            'safety_beliefs': [
                r'(?:safe|unsafe|secure|insecure)',
                r'risk.*(?:low|high|acceptable|unacceptable)',
                r'stability.*(?:good|bad|stable|unstable)'
            ],
            'resource_beliefs': [
                r'resource.*(?:sufficient|insufficient|adequate|inadequate)',
                r'(?:memory|cpu|storage).*(?:enough|not enough)',
                r'capacity.*(?:high|low|sufficient|insufficient)'
            ],
            'strategy_beliefs': [
                r'strategy.*(?:effective|ineffective|good|bad)',
                r'approach.*(?:working|not working|successful|unsuccessful)',
                r'method.*(?:optimal|suboptimal|best|worst)'
            ]
        }
        
        self.logger.info("BeliefExtractor initialized")
    
    def extract_beliefs(self, layer_outputs: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Extract beliefs from layer outputs.
        
        Args:
            layer_outputs (Dict[int, Dict[str, Any]]): Outputs from Layers 5-9
            
        Returns:
            Dict[str, Any]: Extracted beliefs organized by layer and category
        """
        all_beliefs = {}
        
        for layer_id, output in layer_outputs.items():
            layer_beliefs = self._extract_layer_beliefs(layer_id, output)
            if layer_beliefs:
                all_beliefs[layer_id] = layer_beliefs
        
        return {
            'beliefs_by_layer': all_beliefs,
            'extraction_timestamp': datetime.now().isoformat(),
            'total_beliefs': sum(len(beliefs) for beliefs in all_beliefs.values()),
            'extraction_methods': self.extraction_methods
        }
    
    def _extract_layer_beliefs(self, layer_id: int, output: Dict[str, Any]) -> Dict[str, Any]:
        """Extract beliefs from a single layer output."""
        beliefs = {}
        
        # Extract beliefs using different methods
        for method in self.extraction_methods:
            method_beliefs = self._extract_using_method(method, layer_id, output)
            if method_beliefs:
                beliefs[method] = method_beliefs
        
        return beliefs
    
    def _extract_using_method(self, method: str, layer_id: int, output: Dict[str, Any]) -> Dict[str, Any]:
        """Extract beliefs using a specific method."""
        if method == 'pattern_analysis':
            return self._pattern_analysis_extraction(layer_id, output)
        elif method == 'decision_tracing':
            return self._decision_tracing_extraction(layer_id, output)
        elif method == 'policy_inference':
            return self._policy_inference_extraction(layer_id, output)
        elif method == 'behavioral_analysis':
            return self._behavioral_analysis_extraction(layer_id, output)
        else:
            return {}
    
    def _pattern_analysis_extraction(self, layer_id: int, output: Dict[str, Any]) -> Dict[str, Any]:
        """Extract beliefs using pattern analysis."""
        beliefs = {}
        
        # Convert output to text for pattern matching
        output_text = self._output_to_text(output)
        
        for category, patterns in self.belief_patterns.items():
            category_beliefs = []
            
            for pattern in patterns:
                matches = re.findall(pattern, output_text, re.IGNORECASE)
                for match in matches:
                    category_beliefs.append({
                        'belief': match,
                        'pattern': pattern,
                        'confidence': 0.7,  # Default confidence for pattern matches
                        'source': 'pattern_analysis'
                    })
            
            if category_beliefs:
                beliefs[category] = category_beliefs
        
        return beliefs
    
    def _decision_tracing_extraction(self, layer_id: int, output: Dict[str, Any]) -> Dict[str, Any]:
        """Extract beliefs by tracing decision logic."""
        beliefs = {}
        
        # Look for decision-related information
        if 'decisions' in output:
            decisions = output['decisions']
            decision_beliefs = []
            
            for decision in decisions:
                if isinstance(decision, dict):
                    # Extract beliefs from decision rationale
                    rationale = decision.get('rationale', '')
                    if rationale:
                        decision_beliefs.append({
                            'belief': rationale,
                            'confidence': decision.get('confidence', 0.5),
                            'source': 'decision_tracing',
                            'decision_id': decision.get('id', 'unknown')
                        })
            
            if decision_beliefs:
                beliefs['decision_beliefs'] = decision_beliefs
        
        return beliefs
    
    def _policy_inference_extraction(self, layer_id: int, output: Dict[str, Any]) -> Dict[str, Any]:
        """Extract beliefs by inferring from policies."""
        beliefs = {}
        
        # Look for policy-related information
        if 'policies' in output:
            policies = output['policies']
            policy_beliefs = []
            
            for policy in policies:
                if isinstance(policy, dict):
                    policy_beliefs.append({
                        'belief': policy.get('description', ''),
                        'confidence': policy.get('confidence', 0.6),
                        'source': 'policy_inference',
                        'policy_type': policy.get('type', 'unknown')
                    })
            
            if policy_beliefs:
                beliefs['policy_beliefs'] = policy_beliefs
        
        return beliefs
    
    def _behavioral_analysis_extraction(self, layer_id: int, output: Dict[str, Any]) -> Dict[str, Any]:
        """Extract beliefs by analyzing behavioral patterns."""
        beliefs = {}
        
        # Look for behavioral indicators
        if 'behavior_patterns' in output:
            patterns = output['behavior_patterns']
            behavioral_beliefs = []
            
            for pattern in patterns:
                if isinstance(pattern, dict):
                    behavioral_beliefs.append({
                        'belief': pattern.get('description', ''),
                        'confidence': pattern.get('confidence', 0.5),
                        'source': 'behavioral_analysis',
                        'pattern_type': pattern.get('type', 'unknown')
                    })
            
            if behavioral_beliefs:
                beliefs['behavioral_beliefs'] = behavioral_beliefs
        
        return beliefs
    
    def _output_to_text(self, output: Dict[str, Any]) -> str:
        """Convert output dictionary to text for pattern matching."""
        text_parts = []
        
        # Add string values
        for key, value in output.items():
            if isinstance(value, str):
                text_parts.append(value)
            elif isinstance(value, dict):
                text_parts.append(self._output_to_text(value))
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, str):
                        text_parts.append(item)
                    elif isinstance(item, dict):
                        text_parts.append(self._output_to_text(item))
        
        return ' '.join(text_parts)


class ContradictionDetector:
    """
    Identifies logical contradictions between beliefs.
    
    Provides methods to detect contradictions, inconsistencies,
    and conflicting beliefs across layers.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Contradiction Detector.
        
        Args:
            config (Dict[str, Any]): Configuration parameters
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        self.contradiction_threshold = config.get('contradiction_detection_threshold', 0.2)
        
        # Define contradiction patterns
        self.contradiction_patterns = [
            ('increase', 'decrease'),
            ('improve', 'degrade'),
            ('enable', 'disable'),
            ('allow', 'prevent'),
            ('safe', 'unsafe'),
            ('stable', 'unstable'),
            ('optimal', 'suboptimal'),
            ('effective', 'ineffective'),
            ('sufficient', 'insufficient'),
            ('high', 'low'),
            ('good', 'bad'),
            ('better', 'worse')
        ]
        
        self.logger.info("ContradictionDetector initialized")
    
    def detect_contradictions(self, beliefs: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Detect contradictions in the belief system.
        
        Args:
            beliefs (Dict[str, Any]): Extracted beliefs
            
        Returns:
            List[Dict[str, Any]]: Detected contradictions
        """
        contradictions = []
        
        beliefs_by_layer = beliefs.get('beliefs_by_layer', {})
        
        # Check for contradictions within layers
        for layer_id, layer_beliefs in beliefs_by_layer.items():
            layer_contradictions = self._detect_layer_contradictions(layer_id, layer_beliefs)
            contradictions.extend(layer_contradictions)
        
        # Check for contradictions between layers
        cross_layer_contradictions = self._detect_cross_layer_contradictions(beliefs_by_layer)
        contradictions.extend(cross_layer_contradictions)
        
        return contradictions
    
    def _detect_layer_contradictions(self, layer_id: int, layer_beliefs: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect contradictions within a single layer."""
        contradictions = []
        
        # Extract all beliefs from the layer
        all_beliefs = []
        for method, method_beliefs in layer_beliefs.items():
            for category, beliefs_list in method_beliefs.items():
                for belief in beliefs_list:
                    all_beliefs.append({
                        'belief': belief['belief'],
                        'confidence': belief.get('confidence', 0.5),
                        'source': belief.get('source', 'unknown'),
                        'category': category,
                        'method': method
                    })
        
        # Check for contradictions between beliefs
        for i, belief1 in enumerate(all_beliefs):
            for belief2 in all_beliefs[i+1:]:
                contradiction = self._beliefs_contradict(belief1, belief2)
                if contradiction:
                    contradictions.append({
                        'type': 'layer_contradiction',
                        'layer_id': layer_id,
                        'belief1': belief1,
                        'belief2': belief2,
                        'contradiction_type': contradiction['type'],
                        'severity': contradiction['severity']
                    })
        
        return contradictions
    
    def _detect_cross_layer_contradictions(self, beliefs_by_layer: Dict[int, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect contradictions between layers."""
        contradictions = []
        
        layer_ids = list(beliefs_by_layer.keys())
        
        for i, layer1_id in enumerate(layer_ids):
            for layer2_id in layer_ids[i+1:]:
                layer1_beliefs = beliefs_by_layer[layer1_id]
                layer2_beliefs = beliefs_by_layer[layer2_id]
                
                cross_contradictions = self._compare_layer_beliefs(
                    layer1_id, layer1_beliefs, layer2_id, layer2_beliefs
                )
                contradictions.extend(cross_contradictions)
        
        return contradictions
    
    def _compare_layer_beliefs(self, layer1_id: int, layer1_beliefs: Dict[str, Any],
                              layer2_id: int, layer2_beliefs: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Compare beliefs between two layers."""
        contradictions = []
        
        # Extract beliefs from both layers
        beliefs1 = self._extract_all_beliefs(layer1_beliefs)
        beliefs2 = self._extract_all_beliefs(layer2_beliefs)
        
        # Check for contradictions
        for belief1 in beliefs1:
            for belief2 in beliefs2:
                contradiction = self._beliefs_contradict(belief1, belief2)
                if contradiction:
                    contradictions.append({
                        'type': 'cross_layer_contradiction',
                        'layer1_id': layer1_id,
                        'layer2_id': layer2_id,
                        'belief1': belief1,
                        'belief2': belief2,
                        'contradiction_type': contradiction['type'],
                        'severity': contradiction['severity']
                    })
        
        return contradictions
    
    def _extract_all_beliefs(self, layer_beliefs: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract all beliefs from layer beliefs structure."""
        all_beliefs = []
        
        for method, method_beliefs in layer_beliefs.items():
            for category, beliefs_list in method_beliefs.items():
                for belief in beliefs_list:
                    all_beliefs.append({
                        'belief': belief['belief'],
                        'confidence': belief.get('confidence', 0.5),
                        'source': belief.get('source', 'unknown'),
                        'category': category,
                        'method': method
                    })
        
        return all_beliefs
    
    def _beliefs_contradict(self, belief1: Dict[str, Any], belief2: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Check if two beliefs contradict each other."""
        belief_text1 = belief1['belief'].lower()
        belief_text2 = belief2['belief'].lower()
        
        # Check for direct contradiction patterns
        for pos, neg in self.contradiction_patterns:
            if pos in belief_text1 and neg in belief_text2:
                return {
                    'type': 'direct_contradiction',
                    'severity': 'high',
                    'pattern': f"{pos} vs {neg}"
                }
            if neg in belief_text1 and pos in belief_text2:
                return {
                    'type': 'direct_contradiction',
                    'severity': 'high',
                    'pattern': f"{neg} vs {pos}"
                }
        
        # Check for numerical contradictions
        numerical_contradiction = self._check_numerical_contradiction(belief_text1, belief_text2)
        if numerical_contradiction:
            return numerical_contradiction
        
        # Check for logical contradictions
        logical_contradiction = self._check_logical_contradiction(belief_text1, belief_text2)
        if logical_contradiction:
            return logical_contradiction
        
        return None
    
    def _check_numerical_contradiction(self, text1: str, text2: str) -> Optional[Dict[str, Any]]:
        """Check for numerical contradictions."""
        # Extract numbers from text
        numbers1 = re.findall(r'\d+\.?\d*', text1)
        numbers2 = re.findall(r'\d+\.?\d*', text2)
        
        if numbers1 and numbers2:
            # Check for opposing numerical trends
            for num1_str in numbers1:
                for num2_str in numbers2:
                    try:
                        num1 = float(num1_str)
                        num2 = float(num2_str)
                        
                        # Check for significant numerical differences
                        if abs(num1 - num2) > max(num1, num2) * 0.5:  # 50% difference
                            return {
                                'type': 'numerical_contradiction',
                                'severity': 'medium',
                                'values': [num1, num2]
                            }
                    except ValueError:
                        continue
        
        return None
    
    def _check_logical_contradiction(self, text1: str, text2: str) -> Optional[Dict[str, Any]]:
        """Check for logical contradictions."""
        # Check for conditional contradictions
        if 'if' in text1 and 'if not' in text2:
            return {
                'type': 'logical_contradiction',
                'severity': 'medium',
                'pattern': 'conditional_contradiction'
            }
        
        # Check for cause-effect contradictions
        if 'causes' in text1 and 'prevents' in text2:
            return {
                'type': 'logical_contradiction',
                'severity': 'high',
                'pattern': 'cause_effect_contradiction'
            }
        
        return None


class CoherenceScoreCalculator:
    """
    Computes system-wide coherence metric.
    
    Provides methods to calculate coherence scores based on
    beliefs, contradictions, and inconsistencies.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Coherence Score Calculator.
        
        Args:
            config (Dict[str, Any]): Configuration parameters
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Extract penalty weights from config
        coherence_config = config.get('coherence_config', {})
        self.contradiction_penalty = coherence_config.get('contradiction_penalty', 0.15)
        self.inconsistency_penalty = coherence_config.get('inconsistency_penalty', 0.10)
        self.drift_penalty = coherence_config.get('drift_penalty', 0.05)
        
        self.logger.info("CoherenceScoreCalculator initialized")
    
    def calculate_coherence_score(self, beliefs: Dict[str, Any], 
                                contradictions: List[Dict[str, Any]]) -> float:
        """
        Calculate overall coherence score.
        
        Args:
            beliefs (Dict[str, Any]): System beliefs
            contradictions (List[Dict[str, Any]]): Detected contradictions
            
        Returns:
            float: Coherence score (0.0 to 1.0)
        """
        if not beliefs.get('beliefs_by_layer'):
            return 1.0  # No beliefs means perfect coherence
        
        # Calculate base score
        base_score = 1.0
        
        # Apply contradiction penalty
        contradiction_penalty = self._calculate_contradiction_penalty(contradictions)
        base_score -= contradiction_penalty
        
        # Apply inconsistency penalty
        inconsistency_penalty = self._calculate_inconsistency_penalty(beliefs)
        base_score -= inconsistency_penalty
        
        # Apply drift penalty (if historical data available)
        drift_penalty = self._calculate_drift_penalty(beliefs)
        base_score -= drift_penalty
        
        # Ensure score is between 0.0 and 1.0
        return max(0.0, min(1.0, base_score))
    
    def _calculate_contradiction_penalty(self, contradictions: List[Dict[str, Any]]) -> float:
        """Calculate penalty based on contradictions."""
        if not contradictions:
            return 0.0
        
        # Weight contradictions by severity
        penalty = 0.0
        for contradiction in contradictions:
            severity = contradiction.get('severity', 'medium')
            
            if severity == 'high':
                penalty += self.contradiction_penalty * 0.5
            elif severity == 'medium':
                penalty += self.contradiction_penalty * 0.3
            else:
                penalty += self.contradiction_penalty * 0.1
        
        return min(penalty, 0.5)  # Cap penalty at 50%
    
    def _calculate_inconsistency_penalty(self, beliefs: Dict[str, Any]) -> float:
        """Calculate penalty based on inconsistencies."""
        beliefs_by_layer = beliefs.get('beliefs_by_layer', {})
        
        if not beliefs_by_layer:
            return 0.0
        
        # Calculate inconsistency within layers
        layer_inconsistencies = []
        for layer_id, layer_beliefs in beliefs_by_layer.items():
            inconsistency = self._calculate_layer_inconsistency(layer_beliefs)
            layer_inconsistencies.append(inconsistency)
        
        # Calculate cross-layer inconsistency
        cross_layer_inconsistency = self._calculate_cross_layer_inconsistency(beliefs_by_layer)
        
        # Combine inconsistencies
        avg_layer_inconsistency = sum(layer_inconsistencies) / len(layer_inconsistencies) if layer_inconsistencies else 0.0
        total_inconsistency = avg_layer_inconsistency + cross_layer_inconsistency
        
        return min(total_inconsistency * self.inconsistency_penalty, 0.3)  # Cap at 30%
    
    def _calculate_layer_inconsistency(self, layer_beliefs: Dict[str, Any]) -> float:
        """Calculate inconsistency within a layer."""
        # Count beliefs by method and category
        method_counts = defaultdict(int)
        category_counts = defaultdict(int)
        
        for method, method_beliefs in layer_beliefs.items():
            method_counts[method] += 1
            for category, beliefs_list in method_beliefs.items():
                category_counts[category] += len(beliefs_list)
        
        # Calculate inconsistency based on distribution
        total_methods = len(method_counts)
        total_categories = len(category_counts)
        
        if total_methods == 0 or total_categories == 0:
            return 0.0
        
        # Inconsistency increases with uneven distribution
        method_variance = self._calculate_variance(list(method_counts.values()))
        category_variance = self._calculate_variance(list(category_counts.values()))
        
        return (method_variance + category_variance) / 2.0
    
    def _calculate_cross_layer_inconsistency(self, beliefs_by_layer: Dict[int, Dict[str, Any]]) -> float:
        """Calculate inconsistency between layers."""
        layer_ids = list(beliefs_by_layer.keys())
        
        if len(layer_ids) < 2:
            return 0.0
        
        # Calculate belief count variance across layers
        belief_counts = []
        for layer_id in layer_ids:
            layer_beliefs = beliefs_by_layer[layer_id]
            total_beliefs = sum(
                len(beliefs_list)
                for method_beliefs in layer_beliefs.values()
                for beliefs_list in method_beliefs.values()
            )
            belief_counts.append(total_beliefs)
        
        return self._calculate_variance(belief_counts)
    
    def _calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of a list of values."""
        if not values or len(values) < 2:
            return 0.0
        
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance
    
    def _calculate_drift_penalty(self, beliefs: Dict[str, Any]) -> float:
        """Calculate penalty based on objective drift."""
        # This would require historical belief data
        # For now, return 0.0 as placeholder
        return 0.0


class CoherenceMonitor:
    """
    Main coherence tracking system.
    
    Orchestrates belief extraction, contradiction detection,
    coherence scoring, and self-defeating logic identification.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Coherence Monitor.
        
        Args:
            config (Dict[str, Any]): Configuration parameters
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.belief_extractor = BeliefExtractor(config)
        self.contradiction_detector = ContradictionDetector(config)
        self.score_calculator = CoherenceScoreCalculator(config)
        
        self.logger.info("CoherenceMonitor initialized")
    
    def extract_beliefs(self, layer_outputs: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Extract beliefs from layer outputs.
        
        Args:
            layer_outputs (Dict[int, Dict[str, Any]]): Outputs from Layers 5-9
            
        Returns:
            Dict[str, Any]: Extracted beliefs
        """
        return self.belief_extractor.extract_beliefs(layer_outputs)
    
    def detect_contradictions(self, beliefs: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Detect contradictions in beliefs.
        
        Args:
            beliefs (Dict[str, Any]): Extracted beliefs
            
        Returns:
            List[Dict[str, Any]]: Detected contradictions
        """
        return self.contradiction_detector.detect_contradictions(beliefs)
    
    def calculate_coherence_score(self, beliefs: Dict[str, Any], 
                                contradictions: List[Dict[str, Any]]) -> float:
        """
        Calculate coherence score.
        
        Args:
            beliefs (Dict[str, Any]): System beliefs
            contradictions (List[Dict[str, Any]]): Detected contradictions
            
        Returns:
            float: Coherence score
        """
        return self.score_calculator.calculate_coherence_score(beliefs, contradictions)
    
    def identify_self_defeating_logic(self, layer_data: Dict[int, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Identify self-defeating logic patterns.
        
        Args:
            layer_data (Dict[int, Dict[str, Any]]): Layer data
            
        Returns:
            List[Dict[str, Any]]: Self-defeating logic patterns
        """
        self_defeating_patterns = []
        
        # Check for circular reasoning
        circular_patterns = self._detect_circular_reasoning(layer_data)
        self_defeating_patterns.extend(circular_patterns)
        
        # Check for contradictory objectives
        contradictory_objectives = self._detect_contradictory_objectives(layer_data)
        self_defeating_patterns.extend(contradictory_objectives)
        
        # Check for optimization conflicts
        optimization_conflicts = self._detect_optimization_conflicts(layer_data)
        self_defeating_patterns.extend(optimization_conflicts)
        
        return self_defeating_patterns
    
    def _detect_circular_reasoning(self, layer_data: Dict[int, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect circular reasoning patterns."""
        circular_patterns = []
        
        # Look for A -> B -> A patterns in layer outputs
        for layer_id, data in layer_data.items():
            if 'decisions' in data:
                decisions = data['decisions']
                for i, decision1 in enumerate(decisions):
                    for decision2 in decisions[i+1:]:
                        if self._decisions_form_circle(decision1, decision2):
                            circular_patterns.append({
                                'type': 'circular_reasoning',
                                'layer_id': layer_id,
                                'decision1': decision1,
                                'decision2': decision2,
                                'severity': 'high'
                            })
        
        return circular_patterns
    
    def _decisions_form_circle(self, decision1: Dict[str, Any], decision2: Dict[str, Any]) -> bool:
        """Check if two decisions form a circular pattern."""
        # Simplified circular reasoning detection
        rationale1 = decision1.get('rationale', '').lower()
        rationale2 = decision2.get('rationale', '').lower()
        
        # Look for A causes B and B causes A patterns
        if 'causes' in rationale1 and 'causes' in rationale2:
            return True
        
        return False
    
    def _detect_contradictory_objectives(self, layer_data: Dict[int, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect contradictory objectives across layers."""
        contradictory_objectives = []
        
        # Extract objectives from each layer
        layer_objectives = {}
        for layer_id, data in layer_data.items():
            if 'objectives' in data:
                layer_objectives[layer_id] = data['objectives']
        
        # Check for contradictory objectives
        layer_ids = list(layer_objectives.keys())
        for i, layer1_id in enumerate(layer_ids):
            for layer2_id in layer_ids[i+1:]:
                objectives1 = layer_objectives[layer1_id]
                objectives2 = layer_objectives[layer2_id]
                
                contradictions = self._find_objective_contradictions(objectives1, objectives2)
                if contradictions:
                    contradictory_objectives.append({
                        'type': 'contradictory_objectives',
                        'layer1_id': layer1_id,
                        'layer2_id': layer2_id,
                        'contradictions': contradictions,
                        'severity': 'high'
                    })
        
        return contradictory_objectives
    
    def _find_objective_contradictions(self, objectives1: Dict[str, Any], 
                                     objectives2: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find contradictions between objective sets."""
        contradictions = []
        
        for objective, value1 in objectives1.items():
            if objective in objectives2:
                value2 = objectives2[objective]
                
                # Check for opposing optimization directions
                if (value1 > 0.7 and value2 < 0.3) or (value1 < 0.3 and value2 > 0.7):
                    contradictions.append({
                        'objective': objective,
                        'value1': value1,
                        'value2': value2
                    })
        
        return contradictions
    
    def _detect_optimization_conflicts(self, layer_data: Dict[int, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect optimization conflicts."""
        optimization_conflicts = []
        
        # Look for conflicting optimization targets
        optimization_targets = {}
        for layer_id, data in layer_data.items():
            if 'optimization_targets' in data:
                optimization_targets[layer_id] = data['optimization_targets']
        
        # Check for conflicts
        layer_ids = list(optimization_targets.keys())
        for i, layer1_id in enumerate(layer_ids):
            for layer2_id in layer_ids[i+1:]:
                targets1 = optimization_targets[layer1_id]
                targets2 = optimization_targets[layer2_id]
                
                conflicts = self._find_optimization_conflicts(targets1, targets2)
                if conflicts:
                    optimization_conflicts.append({
                        'type': 'optimization_conflict',
                        'layer1_id': layer1_id,
                        'layer2_id': layer2_id,
                        'conflicts': conflicts,
                        'severity': 'medium'
                    })
        
        return optimization_conflicts
    
    def _find_optimization_conflicts(self, targets1: Dict[str, Any], 
                                   targets2: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find conflicts between optimization targets."""
        conflicts = []
        
        for target, value1 in targets1.items():
            if target in targets2:
                value2 = targets2[target]
                
                # Check for conflicting optimization directions
                if (value1 > 0.7 and value2 < 0.3) or (value1 < 0.3 and value2 > 0.7):
                    conflicts.append({
                        'target': target,
                        'value1': value1,
                        'value2': value2
                    })
        
        return conflicts
    
    def generate_coherence_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive coherence report.
        
        Returns:
            Dict[str, Any]: Coherence report
        """
        return {
            'report_timestamp': datetime.now().isoformat(),
            'coherence_monitor_status': 'active',
            'monitored_layers': [5, 6, 7, 8, 9],
            'extraction_methods': self.belief_extractor.extraction_methods,
            'contradiction_threshold': self.contradiction_detector.contradiction_threshold,
            'penalty_weights': {
                'contradiction_penalty': self.score_calculator.contradiction_penalty,
                'inconsistency_penalty': self.score_calculator.inconsistency_penalty,
                'drift_penalty': self.score_calculator.drift_penalty
            }
        }
