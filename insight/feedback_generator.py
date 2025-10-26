"""
FeedbackGenerator Module for Layer 7 Emergent Insight Engine

This module generates actionable recommendations for Layers 2, 3, and 5
based on pattern analysis and emergent behavior detection.

Key Features:
- Layer 2 recommendations: Adjust experiment generation strategies
- Layer 3 recommendations: Refine evaluation criteria and thresholds
- Layer 5 recommendations: Improve observation and monitoring strategies
- Confidence scoring for recommendations
- JSON export for recommendation files
- Optional real-time API updates
"""

import json
import os
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime


class FeedbackGenerator:
    """
    Generates actionable recommendations for system improvement.
    
    Creates recommendations for Layers 2, 3, and 5 based on pattern
    analysis and emergent behavior detection results.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the FeedbackGenerator.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.default_config = {
            'recommendation_path': './insights/recommendations.json',
            'auto_update': False,
            'confidence_threshold': 0.7,
            'max_recommendations_per_layer': 10,
            'backup_recommendations': True,
            'include_evidence': True,
            'recommendation_categories': {
                'layer2': ['template_selection', 'parameter_ranges', 'generation_strategy'],
                'layer3': ['fitness_weights', 'novelty_thresholds', 'evaluation_criteria'],
                'layer5': ['anomaly_thresholds', 'metric_priorities', 'observation_frequency']
            }
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Statistics
        self._stats = {
            'recommendations_generated': 0,
            'layer2_recommendations': 0,
            'layer3_recommendations': 0,
            'layer5_recommendations': 0,
            'recommendations_applied': 0
        }
    
    def generate_layer2_recommendations(self, patterns: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate recommendations for Layer 2 (Experiment Generator).
        
        Args:
            patterns (Dict[str, Any]): Pattern analysis results
            
        Returns:
            List[Dict[str, Any]]: List of Layer 2 recommendations
        """
        try:
            recommendations = []
            
            # Analyze correlation patterns for parameter adjustments
            correlation_patterns = patterns.get('correlation_patterns', {})
            correlations = correlation_patterns.get('correlations', [])
            
            # Generate parameter range recommendations
            param_recommendations = self._analyze_parameter_correlations(correlations)
            recommendations.extend(param_recommendations)
            
            # Analyze clustering patterns for template selection
            clustering_patterns = patterns.get('clustering_patterns', {})
            clusters = clustering_patterns.get('clusters', [])
            
            # Generate template selection recommendations
            template_recommendations = self._analyze_template_patterns(clusters)
            recommendations.extend(template_recommendations)
            
            # Analyze code patterns for generation strategy
            code_patterns = patterns.get('code_patterns', {})
            
            # Generate generation strategy recommendations
            strategy_recommendations = self._analyze_generation_strategy(code_patterns)
            recommendations.extend(strategy_recommendations)
            
            # Limit recommendations
            recommendations = recommendations[:self.config['max_recommendations_per_layer']]
            
            self._stats['layer2_recommendations'] += len(recommendations)
            
            self.logger.info(f"Generated {len(recommendations)} Layer 2 recommendations")
            
            return recommendations
            
        except Exception as e:
            self.logger.error(f"Failed to generate Layer 2 recommendations: {e}")
            raise
    
    def generate_layer3_recommendations(self, patterns: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate recommendations for Layer 3 (Evaluation Engine).
        
        Args:
            patterns (Dict[str, Any]): Pattern analysis results
            
        Returns:
            List[Dict[str, Any]]: List of Layer 3 recommendations
        """
        try:
            recommendations = []
            
            # Analyze correlation patterns for fitness function adjustments
            correlation_patterns = patterns.get('correlation_patterns', {})
            correlations = correlation_patterns.get('correlations', [])
            
            # Generate fitness weight recommendations
            fitness_recommendations = self._analyze_fitness_correlations(correlations)
            recommendations.extend(fitness_recommendations)
            
            # Analyze clustering patterns for novelty thresholds
            clustering_patterns = patterns.get('clustering_patterns', {})
            clusters = clustering_patterns.get('clusters', [])
            
            # Generate novelty threshold recommendations
            novelty_recommendations = self._analyze_novelty_patterns(clusters)
            recommendations.extend(novelty_recommendations)
            
            # Analyze behavioral patterns for evaluation criteria
            behavior_patterns = patterns.get('behavior_patterns', {})
            
            # Generate evaluation criteria recommendations
            criteria_recommendations = self._analyze_evaluation_criteria(behavior_patterns)
            recommendations.extend(criteria_recommendations)
            
            # Limit recommendations
            recommendations = recommendations[:self.config['max_recommendations_per_layer']]
            
            self._stats['layer3_recommendations'] += len(recommendations)
            
            self.logger.info(f"Generated {len(recommendations)} Layer 3 recommendations")
            
            return recommendations
            
        except Exception as e:
            self.logger.error(f"Failed to generate Layer 3 recommendations: {e}")
            raise
    
    def generate_layer5_recommendations(self, patterns: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate recommendations for Layer 5 (Observation Engine).
        
        Args:
            patterns (Dict[str, Any]): Pattern analysis results
            
        Returns:
            List[Dict[str, Any]]: List of Layer 5 recommendations
        """
        try:
            recommendations = []
            
            # Analyze behavioral patterns for anomaly detection
            behavior_patterns = patterns.get('behavior_patterns', {})
            
            # Generate anomaly threshold recommendations
            anomaly_recommendations = self._analyze_anomaly_patterns(behavior_patterns)
            recommendations.extend(anomaly_recommendations)
            
            # Analyze clustering patterns for metric priorities
            clustering_patterns = patterns.get('clustering_patterns', {})
            clusters = clustering_patterns.get('clusters', [])
            
            # Generate metric priority recommendations
            metric_recommendations = self._analyze_metric_patterns(clusters)
            recommendations.extend(metric_recommendations)
            
            # Analyze correlation patterns for observation frequency
            correlation_patterns = patterns.get('correlation_patterns', {})
            
            # Generate observation frequency recommendations
            frequency_recommendations = self._analyze_observation_frequency(correlation_patterns)
            recommendations.extend(frequency_recommendations)
            
            # Limit recommendations
            recommendations = recommendations[:self.config['max_recommendations_per_layer']]
            
            self._stats['layer5_recommendations'] += len(recommendations)
            
            self.logger.info(f"Generated {len(recommendations)} Layer 5 recommendations")
            
            return recommendations
            
        except Exception as e:
            self.logger.error(f"Failed to generate Layer 5 recommendations: {e}")
            raise
    
    def _analyze_parameter_correlations(self, correlations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze parameter correlations for Layer 2 recommendations."""
        recommendations = []
        
        # Group correlations by parameter
        param_correlations = {}
        for corr in correlations:
            if corr['outcome'] == 'fitness':
                param = corr['feature']
                if param not in param_correlations:
                    param_correlations[param] = []
                param_correlations[param].append(corr)
        
        # Generate recommendations for highly correlated parameters
        for param, corrs in param_correlations.items():
            if len(corrs) >= 2:  # Multiple correlations for this parameter
                avg_correlation = sum(abs(c['correlation']) for c in corrs) / len(corrs)
                
                if avg_correlation >= self.config['confidence_threshold']:
                    # Determine if parameter should be increased or decreased
                    positive_corrs = [c for c in corrs if c['correlation'] > 0]
                    negative_corrs = [c for c in corrs if c['correlation'] < 0]
                    
                    if len(positive_corrs) > len(negative_corrs):
                        action = 'increase_range'
                        confidence = avg_correlation
                    else:
                        action = 'decrease_range'
                        confidence = avg_correlation
                    
                    recommendation = {
                        'layer': 'layer2',
                        'category': 'parameter_ranges',
                        'parameter': param,
                        'action': action,
                        'confidence': confidence,
                        'description': f'Adjust {param} parameter range based on correlation with fitness',
                        'evidence': {
                            'correlations': corrs,
                            'average_correlation': avg_correlation,
                            'correlation_count': len(corrs)
                        }
                    }
                    
                    recommendations.append(recommendation)
        
        return recommendations
    
    def _analyze_template_patterns(self, clusters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze template patterns for Layer 2 recommendations."""
        recommendations = []
        
        # Find high-performing clusters
        high_performing_clusters = []
        for cluster in clusters:
            success_rate = cluster.get('characteristics', {}).get('success_rate', 0.0)
            if success_rate >= 0.8:  # High success rate
                high_performing_clusters.append(cluster)
        
        if high_performing_clusters:
            # Analyze common frameworks in high-performing clusters
            framework_counts = {}
            for cluster in high_performing_clusters:
                frameworks = cluster.get('characteristics', {}).get('common_frameworks', [])
                for framework in frameworks:
                    framework_counts[framework] = framework_counts.get(framework, 0) + 1
            
            # Recommend increasing probability for successful frameworks
            for framework, count in framework_counts.items():
                if count >= 2:  # Appears in multiple successful clusters
                    recommendation = {
                        'layer': 'layer2',
                        'category': 'template_selection',
                        'parameter': 'framework_probability',
                        'action': 'increase_probability',
                        'confidence': min(0.9, count / len(high_performing_clusters)),
                        'description': f'Increase probability of {framework} framework selection',
                        'evidence': {
                            'framework': framework,
                            'successful_clusters': count,
                            'total_high_performing_clusters': len(high_performing_clusters),
                            'cluster_success_rates': [c.get('characteristics', {}).get('success_rate', 0) for c in high_performing_clusters]
                        }
                    }
                    
                    recommendations.append(recommendation)
        
        return recommendations
    
    def _analyze_generation_strategy(self, code_patterns: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze generation strategy patterns."""
        recommendations = []
        
        patterns = code_patterns.get('patterns', {})
        
        # Analyze import patterns
        import_patterns = patterns.get('import_patterns', {})
        if import_patterns:
            # Find most common imports
            common_imports = sorted(import_patterns.items(), key=lambda x: x[1], reverse=True)[:3]
            
            for import_name, count in common_imports:
                if count >= 5:  # Appears in many experiments
                    recommendation = {
                        'layer': 'layer2',
                        'category': 'generation_strategy',
                        'parameter': 'import_preferences',
                        'action': 'prioritize_import',
                        'confidence': min(0.9, count / 20),  # Normalize by expected count
                        'description': f'Prioritize {import_name} import in generated code',
                        'evidence': {
                            'import_name': import_name,
                            'usage_count': count,
                            'total_experiments': sum(import_patterns.values())
                        }
                    }
                    
                    recommendations.append(recommendation)
        
        return recommendations
    
    def _analyze_fitness_correlations(self, correlations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze fitness correlations for Layer 3 recommendations."""
        recommendations = []
        
        # Find metrics that correlate strongly with fitness
        fitness_correlations = [c for c in correlations if c['outcome'] == 'fitness']
        
        for corr in fitness_correlations:
            if abs(corr['correlation']) >= self.config['confidence_threshold']:
                metric = corr['feature']
                
                # Recommend adjusting fitness function weights
                weight_adjustment = 'increase' if corr['correlation'] > 0 else 'decrease'
                
                recommendation = {
                    'layer': 'layer3',
                    'category': 'fitness_weights',
                    'parameter': f'{metric}_weight',
                    'action': weight_adjustment,
                    'confidence': abs(corr['correlation']),
                    'description': f'Adjust {metric} weight in fitness function',
                    'evidence': {
                        'metric': metric,
                        'correlation': corr['correlation'],
                        'p_value': corr['p_value'],
                        'direction': corr['direction']
                    }
                }
                
                recommendations.append(recommendation)
        
        return recommendations
    
    def _analyze_novelty_patterns(self, clusters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze novelty patterns for Layer 3 recommendations."""
        recommendations = []
        
        # Analyze cluster diversity
        if len(clusters) >= 3:
            # Calculate cluster diversity
            cluster_sizes = [c['size'] for c in clusters]
            diversity_score = len(set(cluster_sizes)) / len(cluster_sizes)
            
            if diversity_score < 0.5:  # Low diversity
                recommendation = {
                    'layer': 'layer3',
                    'category': 'novelty_thresholds',
                    'parameter': 'novelty_threshold',
                    'action': 'decrease_threshold',
                    'confidence': 0.7,
                    'description': 'Decrease novelty threshold to encourage more diverse experiments',
                    'evidence': {
                        'cluster_diversity_score': diversity_score,
                        'cluster_sizes': cluster_sizes,
                        'total_clusters': len(clusters)
                    }
                }
                
                recommendations.append(recommendation)
        
        return recommendations
    
    def _analyze_evaluation_criteria(self, behavior_patterns: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze evaluation criteria based on behavioral patterns."""
        recommendations = []
        
        # Check for performance jumps
        performance_jumps = behavior_patterns.get('performance_jumps', [])
        if performance_jumps:
            # Recommend adjusting evaluation criteria for jump detection
            recommendation = {
                'layer': 'layer3',
                'category': 'evaluation_criteria',
                'parameter': 'performance_jump_detection',
                'action': 'enable_jump_detection',
                'confidence': 0.8,
                'description': 'Enable performance jump detection in evaluation',
                'evidence': {
                    'performance_jumps_detected': len(performance_jumps),
                    'jump_details': performance_jumps[:3]  # First 3 jumps
                }
            }
            
            recommendations.append(recommendation)
        
        return recommendations
    
    def _analyze_anomaly_patterns(self, behavior_patterns: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze anomaly patterns for Layer 5 recommendations."""
        recommendations = []
        
        # Check for feedback loops
        feedback_loops = behavior_patterns.get('feedback_loops', [])
        if feedback_loops:
            # Recommend adjusting anomaly detection for feedback loops
            recommendation = {
                'layer': 'layer5',
                'category': 'anomaly_thresholds',
                'parameter': 'feedback_loop_detection',
                'action': 'enable_feedback_detection',
                'confidence': 0.8,
                'description': 'Enable feedback loop detection in anomaly monitoring',
                'evidence': {
                    'feedback_loops_detected': len(feedback_loops),
                    'loop_types': [loop['type'] for loop in feedback_loops]
                }
            }
            
            recommendations.append(recommendation)
        
        # Check for degenerative patterns
        degenerative_patterns = behavior_patterns.get('degenerative_patterns', [])
        if degenerative_patterns:
            # Recommend adjusting thresholds for degenerative pattern detection
            recommendation = {
                'layer': 'layer5',
                'category': 'anomaly_thresholds',
                'parameter': 'degenerative_pattern_threshold',
                'action': 'decrease_threshold',
                'confidence': 0.7,
                'description': 'Decrease threshold for degenerative pattern detection',
                'evidence': {
                    'degenerative_patterns_detected': len(degenerative_patterns),
                    'pattern_types': [p['type'] for p in degenerative_patterns]
                }
            }
            
            recommendations.append(recommendation)
        
        return recommendations
    
    def _analyze_metric_patterns(self, clusters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze metric patterns for Layer 5 recommendations."""
        recommendations = []
        
        # Analyze cluster performance profiles
        for cluster in clusters:
            performance_profile = cluster.get('characteristics', {}).get('performance_profile', {})
            
            if 'avg_execution_time' in performance_profile:
                avg_time = performance_profile['avg_execution_time']
                if avg_time > 10.0:  # Slow execution
                    recommendation = {
                        'layer': 'layer5',
                        'category': 'metric_priorities',
                        'parameter': 'execution_time_monitoring',
                        'action': 'increase_priority',
                        'confidence': 0.8,
                        'description': 'Increase priority for execution time monitoring',
                        'evidence': {
                            'cluster_id': cluster['cluster_id'],
                            'avg_execution_time': avg_time,
                            'cluster_size': cluster['size']
                        }
                    }
                    
                    recommendations.append(recommendation)
        
        return recommendations
    
    def _analyze_observation_frequency(self, correlation_patterns: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze observation frequency patterns."""
        recommendations = []
        
        # Check correlation analysis frequency
        correlations = correlation_patterns.get('correlations', [])
        if len(correlations) > 20:  # Many correlations found
            recommendation = {
                'layer': 'layer5',
                'category': 'observation_frequency',
                'parameter': 'analysis_frequency',
                'action': 'increase_frequency',
                'confidence': 0.7,
                'description': 'Increase frequency of correlation analysis',
                'evidence': {
                    'correlations_found': len(correlations),
                    'analysis_complexity': 'high'
                }
            }
            
            recommendations.append(recommendation)
        
        return recommendations
    
    def create_recommendations_file(self, output_path: str, 
                                  layer2_recs: List[Dict[str, Any]],
                                  layer3_recs: List[Dict[str, Any]],
                                  layer5_recs: List[Dict[str, Any]]) -> str:
        """
        Create recommendations file in JSON format.
        
        Args:
            output_path (str): Path to output file
            layer2_recs (List[Dict[str, Any]]): Layer 2 recommendations
            layer3_recs (List[Dict[str, Any]]): Layer 3 recommendations
            layer5_recs (List[Dict[str, Any]]): Layer 5 recommendations
            
        Returns:
            str: Path to created file
        """
        try:
            # Create output directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Backup existing file if configured
            if self.config['backup_recommendations'] and os.path.exists(output_path):
                backup_path = f"{output_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                os.rename(output_path, backup_path)
                self.logger.info(f"Backed up existing recommendations to {backup_path}")
            
            # Create recommendations structure
            recommendations = {
                'metadata': {
                    'generated_at': datetime.now().isoformat(),
                    'generator_version': '1.0.0',
                    'total_recommendations': len(layer2_recs) + len(layer3_recs) + len(layer5_recs),
                    'confidence_threshold': self.config['confidence_threshold']
                },
                'layer2_recommendations': {
                    'count': len(layer2_recs),
                    'recommendations': layer2_recs
                },
                'layer3_recommendations': {
                    'count': len(layer3_recs),
                    'recommendations': layer3_recs
                },
                'layer5_recommendations': {
                    'count': len(layer5_recs),
                    'recommendations': layer5_recs
                },
                'summary': {
                    'high_confidence_recommendations': len([
                        r for r in layer2_recs + layer3_recs + layer5_recs 
                        if r.get('confidence', 0) >= 0.8
                    ]),
                    'medium_confidence_recommendations': len([
                        r for r in layer2_recs + layer3_recs + layer5_recs 
                        if 0.6 <= r.get('confidence', 0) < 0.8
                    ]),
                    'low_confidence_recommendations': len([
                        r for r in layer2_recs + layer3_recs + layer5_recs 
                        if r.get('confidence', 0) < 0.6
                    ])
                }
            }
            
            # Write to file
            with open(output_path, 'w') as f:
                json.dump(recommendations, f, indent=2, default=str)
            
            self._stats['recommendations_generated'] += len(layer2_recs) + len(layer3_recs) + len(layer5_recs)
            
            self.logger.info(f"Created recommendations file: {output_path}")
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"Failed to create recommendations file: {e}")
            raise
    
    def apply_realtime_updates(self, layers: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply real-time updates to layers (if supported).
        
        Args:
            layers (Dict[str, Any]): Dictionary of layer instances
            
        Returns:
            Dict[str, Any]: Update results
        """
        try:
            if not self.config['auto_update']:
                return {'status': 'disabled', 'message': 'Auto-update is disabled'}
            
            update_results = {
                'layer2_updates': 0,
                'layer3_updates': 0,
                'layer5_updates': 0,
                'errors': []
            }
            
            # This would require layer APIs to support real-time updates
            # For now, just log that updates would be applied
            
            self.logger.info("Real-time updates would be applied to layers (not implemented)")
            
            return update_results
            
        except Exception as e:
            self.logger.error(f"Failed to apply real-time updates: {e}")
            raise
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get processing statistics.
        
        Returns:
            Dict[str, Any]: Processing statistics
        """
        return self._stats.copy()
