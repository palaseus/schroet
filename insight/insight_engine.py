"""
InsightEngine Module for Layer 7 Emergent Insight Engine

This module provides the main API for Layer 7, integrating all components
to analyze experiment archives, detect patterns, and generate actionable insights.

Key Features:
- Unified API for all Layer 7 functionality
- Archive processing and data aggregation
- Pattern mining and behavior detection
- Knowledge graph storage and reasoning
- Feedback generation and recommendation export
- Configurable execution modes and explainability levels
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from pathlib import Path

from .archive_processor import ArchiveProcessor
from .pattern_miner import PatternMiner
from .behavior_detector import BehaviorDetector
from .knowledge_graph import KnowledgeGraph
from .feedback_generator import FeedbackGenerator


class InsightEngine:
    """
    Main API for Layer 7: Emergent Insight Engine.
    
    Integrates all Layer 7 components to provide comprehensive analysis
    of experiment archives and generate actionable insights for system improvement.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the InsightEngine.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.default_config = {
            'pattern_mining': 'hybrid',
            'knowledge_graph': 'hybrid',
            'feedback_integration': 'hybrid',
            'explainability': 'configurable',
            'execution_trigger': 'configurable',
            'params': {
                'correlation_threshold': 0.7,
                'cluster_algorithm': 'DBSCAN',
                'min_cluster_size': 3,
                'auto_update': False,
                'recommendation_path': './insights/recommendations.json',
                'insight_cache': './insight_cache.db',
                'min_experiments_for_analysis': 10,
                'explainability_level': 'basic'
            }
        }
        
        # Merge with provided config
        self.config = self._deep_merge(self.default_config, self.config)
        
        # Initialize components
        self.archive_processor = None
        self.pattern_miner = None
        self.behavior_detector = None
        self.knowledge_graph = None
        self.feedback_generator = None
        
        # State tracking
        self._initialized = False
        self._last_analysis = None
        self._current_insights = None
        
        # Statistics
        self._stats = {
            'archives_analyzed': 0,
            'experiments_processed': 0,
            'insights_generated': 0,
            'recommendations_created': 0,
            'analysis_time_seconds': 0.0
        }
        
        # Initialize components
        self._initialize_components()
    
    def _deep_merge(self, default: Dict[str, Any], user: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge user configuration with defaults."""
        result = default.copy()
        
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def _initialize_components(self):
        """Initialize all Layer 7 components."""
        try:
            # Initialize ArchiveProcessor
            self.archive_processor = ArchiveProcessor(self.config.get('archive_processor', {}))
            
            # Initialize PatternMiner
            pattern_config = self.config.get('pattern_miner', {})
            if not isinstance(pattern_config, dict):
                pattern_config = {}
            pattern_config.update(self.config['params'])
            self.pattern_miner = PatternMiner(pattern_config)
            
            # Initialize BehaviorDetector
            behavior_config = self.config.get('behavior_detector', {})
            if not isinstance(behavior_config, dict):
                behavior_config = {}
            self.behavior_detector = BehaviorDetector(behavior_config)
            
            # Initialize KnowledgeGraph
            kg_config = self.config.get('knowledge_graph', {})
            if not isinstance(kg_config, dict):
                kg_config = {}
            db_path = self.config['params']['insight_cache']
            self.knowledge_graph = KnowledgeGraph(db_path, kg_config)
            
            # Initialize FeedbackGenerator
            feedback_config = self.config.get('feedback_generator', {})
            if not isinstance(feedback_config, dict):
                feedback_config = {}
            feedback_config['recommendation_path'] = self.config['params']['recommendation_path']
            self.feedback_generator = FeedbackGenerator(feedback_config)
            
            self._initialized = True
            self.logger.info("Initialized all Layer 7 components")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
            raise
    
    def analyze_archives(self, archive_paths: Union[str, List[str]]) -> Dict[str, Any]:
        """
        Analyze experiment archives and generate insights.
        
        Args:
            archive_paths (Union[str, List[str]]): Path(s) to Layer 6 archives
            
        Returns:
            Dict[str, Any]: Analysis results and insights
        """
        try:
            start_time = datetime.now()
            
            # Normalize input
            if isinstance(archive_paths, str):
                archive_paths = [archive_paths]
            
            self.logger.info(f"Starting analysis of {len(archive_paths)} archives")
            
            # Step 1: Process archives
            self.logger.info("Step 1: Processing archives...")
            processed_archives = self.archive_processor.process_multiple_archives(archive_paths)
            
            if not processed_archives:
                self.logger.warning("No archives were successfully processed")
                return {'error': 'No archives processed', 'archives_processed': 0}
            
            # Step 2: Aggregate data
            self.logger.info("Step 2: Aggregating data...")
            aggregated_metrics = self.archive_processor.aggregate_metrics(processed_archives)
            
            # Step 3: Extract experiments for analysis
            all_experiments = []
            for archive_data in processed_archives:
                all_experiments.extend(archive_data.get('experiments', []))
            
            if len(all_experiments) < self.config['params']['min_experiments_for_analysis']:
                self.logger.warning(f"Insufficient experiments for analysis: {len(all_experiments)} < {self.config['params']['min_experiments_for_analysis']}")
                return {
                    'error': 'Insufficient experiments',
                    'experiments_count': len(all_experiments),
                    'required_count': self.config['params']['min_experiments_for_analysis']
                }
            
            # Step 4: Pattern mining
            self.logger.info("Step 4: Mining patterns...")
            pattern_results = self.pattern_miner.extract_patterns(all_experiments)
            
            # Step 5: Behavior detection
            self.logger.info("Step 5: Detecting emergent behaviors...")
            behavior_results = self.behavior_detector.analyze_all_behaviors(all_experiments)
            
            # Step 6: Generate insights
            self.logger.info("Step 6: Generating insights...")
            insights = self.generate_insights(pattern_results, behavior_results, aggregated_metrics)
            
            # Step 7: Store in knowledge graph
            self.logger.info("Step 7: Storing insights in knowledge graph...")
            self._store_insights_in_knowledge_graph(insights, all_experiments)
            
            # Step 8: Generate recommendations
            self.logger.info("Step 8: Generating recommendations...")
            recommendations = self._generate_recommendations(pattern_results, behavior_results)
            
            # Calculate analysis time
            end_time = datetime.now()
            analysis_time = (end_time - start_time).total_seconds()
            
            # Update statistics
            self._stats['archives_analyzed'] += len(processed_archives)
            self._stats['experiments_processed'] += len(all_experiments)
            self._stats['insights_generated'] += len(insights.get('insights', []))
            self._stats['recommendations_created'] += len(recommendations.get('all_recommendations', []))
            self._stats['analysis_time_seconds'] = analysis_time
            
            # Store current insights
            self._current_insights = {
                'analysis_timestamp': end_time.isoformat(),
                'archives_analyzed': len(processed_archives),
                'experiments_analyzed': len(all_experiments),
                'analysis_time_seconds': analysis_time,
                'insights': insights,
                'recommendations': recommendations,
                'pattern_results': pattern_results,
                'behavior_results': behavior_results,
                'aggregated_metrics': aggregated_metrics
            }
            
            self._last_analysis = end_time
            
            self.logger.info(f"Analysis completed in {analysis_time:.2f} seconds")
            
            return self._current_insights
            
        except Exception as e:
            self.logger.error(f"Failed to analyze archives: {e}")
            raise
    
    def generate_insights(self, pattern_results: Dict[str, Any], 
                         behavior_results: Dict[str, Any],
                         aggregated_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate structured insights from analysis results.
        
        Args:
            pattern_results (Dict[str, Any]): Pattern mining results
            behavior_results (Dict[str, Any]): Behavior detection results
            aggregated_metrics (Dict[str, Any]): Aggregated metrics
            
        Returns:
            Dict[str, Any]: Structured insights
        """
        try:
            insights = {
                'what_we_learned': [],
                'emergent_behaviors': [],
                'recommended_adjustments': [],
                'metadata': {
                    'generated_at': datetime.now().isoformat(),
                    'explainability_level': self.config['params']['explainability_level']
                }
            }
            
            # Extract "what we learned" from correlations
            correlation_patterns = pattern_results.get('correlation_patterns', {})
            correlations = correlation_patterns.get('correlations', [])
            
            for corr in correlations[:5]:  # Top 5 correlations
                if corr['strength'] >= self.config['params']['correlation_threshold']:
                    insight = {
                        'type': 'correlation_discovery',
                        'description': f"{corr['feature']} has {corr['direction']} correlation with {corr['outcome']} (strength: {corr['strength']:.3f})",
                        'confidence': corr['strength'],
                        'evidence': {
                            'correlation': corr['correlation'],
                            'p_value': corr['p_value'],
                            'feature': corr['feature'],
                            'outcome': corr['outcome']
                        }
                    }
                    insights['what_we_learned'].append(insight)
            
            # Extract emergent behaviors
            performance_jumps = behavior_results.get('performance_jumps', [])
            for jump in performance_jumps[:3]:  # Top 3 jumps
                behavior = {
                    'type': 'performance_jump',
                    'description': f"Performance {jump['direction']} detected in {jump['metric']} (z-score: {jump['z_score']:.2f})",
                    'severity': jump['severity'],
                    'evidence': jump['evidence']
                }
                insights['emergent_behaviors'].append(behavior)
            
            feedback_loops = behavior_results.get('feedback_loops', [])
            for loop in feedback_loops[:3]:  # Top 3 loops
                behavior = {
                    'type': 'feedback_loop',
                    'description': f"{loop['type']} detected in {loop['metric']} (strength: {loop['trend_strength']:.3f})",
                    'severity': loop['severity'],
                    'evidence': loop['evidence']
                }
                insights['emergent_behaviors'].append(behavior)
            
            # Extract recommended adjustments from clustering
            clustering_patterns = pattern_results.get('clustering_patterns', {})
            clusters = clustering_patterns.get('clusters', [])
            
            high_performing_clusters = [c for c in clusters if c.get('characteristics', {}).get('success_rate', 0) >= 0.8]
            
            if high_performing_clusters:
                adjustment = {
                    'type': 'template_optimization',
                    'description': f"Focus on templates used in {len(high_performing_clusters)} high-performing clusters",
                    'confidence': 0.8,
                    'evidence': {
                        'high_performing_clusters': len(high_performing_clusters),
                        'total_clusters': len(clusters),
                        'cluster_success_rates': [c.get('characteristics', {}).get('success_rate', 0) for c in clusters]
                    }
                }
                insights['recommended_adjustments'].append(adjustment)
            
            # Add explainability based on configuration
            if self.config['params']['explainability_level'] in ['detailed', 'comprehensive']:
                insights['detailed_analysis'] = {
                    'pattern_summary': pattern_results.get('summary', {}),
                    'behavior_summary': behavior_results.get('summary', {}),
                    'aggregated_metrics': aggregated_metrics
                }
            
            self.logger.info(f"Generated {len(insights['what_we_learned'])} learnings, {len(insights['emergent_behaviors'])} behaviors, {len(insights['recommended_adjustments'])} adjustments")
            
            return insights
            
        except Exception as e:
            self.logger.error(f"Failed to generate insights: {e}")
            raise
    
    def _store_insights_in_knowledge_graph(self, insights: Dict[str, Any], experiments: List[Dict[str, Any]]):
        """Store insights in the knowledge graph."""
        try:
            # Store "what we learned" insights
            for learning in insights.get('what_we_learned', []):
                self.knowledge_graph.add_insight(
                    description=learning['description'],
                    confidence=learning['confidence'],
                    category='learning',
                    evidence=learning.get('evidence', {}),
                    metadata={'type': learning['type']}
                )
            
            # Store emergent behaviors
            for behavior in insights.get('emergent_behaviors', []):
                self.knowledge_graph.add_insight(
                    description=behavior['description'],
                    confidence=self._severity_to_confidence(behavior['severity']),
                    category='emergent_behavior',
                    evidence=behavior.get('evidence', {}),
                    metadata={'type': behavior['type'], 'severity': behavior['severity']}
                )
            
            # Store experiment metrics
            for exp in experiments[:100]:  # Limit to prevent memory issues
                self.knowledge_graph.add_experiment_metrics(
                    experiment_id=exp.get('experiment_id', 'unknown'),
                    run_id=exp.get('run_id', 'unknown'),
                    experiment_type=exp.get('experiment_type', 'unknown'),
                    parameters=exp.get('parameters', {}),
                    fitness=0.0,  # Would need evaluation data
                    novelty=0.0,  # Would need evaluation data
                    success=exp.get('execution_result', {}).get('success', False),
                    execution_time=exp.get('execution_result', {}).get('execution_time', 0.0),
                    metadata={'generation_method': exp.get('generation_method', 'unknown')}
                )
            
            self.logger.info("Stored insights in knowledge graph")
            
        except Exception as e:
            self.logger.error(f"Failed to store insights in knowledge graph: {e}")
            raise
    
    def _generate_recommendations(self, pattern_results: Dict[str, Any], 
                                 behavior_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate recommendations for all layers."""
        try:
            # Combine pattern and behavior results
            combined_patterns = {
                'correlation_patterns': pattern_results.get('correlation_patterns', {}),
                'clustering_patterns': pattern_results.get('clustering_patterns', {}),
                'code_patterns': pattern_results.get('code_patterns', {}),
                'behavior_patterns': behavior_results
            }
            
            # Generate recommendations for each layer
            layer2_recs = self.feedback_generator.generate_layer2_recommendations(combined_patterns)
            layer3_recs = self.feedback_generator.generate_layer3_recommendations(combined_patterns)
            layer5_recs = self.feedback_generator.generate_layer5_recommendations(combined_patterns)
            
            # Create recommendations file
            output_path = self.config['params']['recommendation_path']
            self.feedback_generator.create_recommendations_file(
                output_path, layer2_recs, layer3_recs, layer5_recs
            )
            
            recommendations = {
                'layer2_recommendations': layer2_recs,
                'layer3_recommendations': layer3_recs,
                'layer5_recommendations': layer5_recs,
                'all_recommendations': layer2_recs + layer3_recs + layer5_recs,
                'recommendations_file': output_path,
                'summary': {
                    'total_recommendations': len(layer2_recs) + len(layer3_recs) + len(layer5_recs),
                    'high_confidence': len([r for r in layer2_recs + layer3_recs + layer5_recs if r.get('confidence', 0) >= 0.8]),
                    'medium_confidence': len([r for r in layer2_recs + layer3_recs + layer5_recs if 0.6 <= r.get('confidence', 0) < 0.8]),
                    'low_confidence': len([r for r in layer2_recs + layer3_recs + layer5_recs if r.get('confidence', 0) < 0.6])
                }
            }
            
            self.logger.info(f"Generated {recommendations['summary']['total_recommendations']} recommendations")
            
            return recommendations
            
        except Exception as e:
            self.logger.error(f"Failed to generate recommendations: {e}")
            raise
    
    def _severity_to_confidence(self, severity: str) -> float:
        """Convert severity level to confidence score."""
        severity_map = {
            'low': 0.3,
            'medium': 0.6,
            'high': 0.8,
            'critical': 0.9
        }
        return severity_map.get(severity, 0.5)
    
    def export_insights(self, format: str = 'json', output_path: Optional[str] = None) -> str:
        """
        Export insights to specified format.
        
        Args:
            format (str): Export format ('json', 'knowledge_graph')
            output_path (str, optional): Output file path
            
        Returns:
            str: Path to exported file
        """
        try:
            if not self._current_insights:
                raise ValueError("No insights available. Run analyze_archives() first.")
            
            if format == 'json':
                if not output_path:
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    output_path = f"./insights/insights_export_{timestamp}.json"
                
                # Create output directory
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                # Export insights
                with open(output_path, 'w') as f:
                    json.dump(self._current_insights, f, indent=2, default=str)
                
                self.logger.info(f"Exported insights to {output_path}")
                
            elif format == 'knowledge_graph':
                if not output_path:
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    output_path = f"./insights/knowledge_graph_export_{timestamp}.json"
                
                # Export knowledge graph
                self.knowledge_graph.export_to_json(output_path)
                
                self.logger.info(f"Exported knowledge graph to {output_path}")
            
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"Failed to export insights: {e}")
            raise
    
    def get_system_learnings(self) -> List[Dict[str, Any]]:
        """
        Get "what we learned" insights.
        
        Returns:
            List[Dict[str, Any]]: List of system learnings
        """
        if not self._current_insights:
            return []
        
        return self._current_insights.get('insights', {}).get('what_we_learned', [])
    
    def get_emergent_behaviors(self) -> List[Dict[str, Any]]:
        """
        Get detected emergent behaviors.
        
        Returns:
            List[Dict[str, Any]]: List of emergent behaviors
        """
        if not self._current_insights:
            return []
        
        return self._current_insights.get('insights', {}).get('emergent_behaviors', [])
    
    def get_recommendations(self) -> Dict[str, Any]:
        """
        Get generated recommendations.
        
        Returns:
            Dict[str, Any]: Recommendations for all layers
        """
        if not self._current_insights:
            return {}
        
        return self._current_insights.get('recommendations', {})
    
    def apply_feedback(self, auto: bool = False) -> Dict[str, Any]:
        """
        Apply recommendations to layers.
        
        Args:
            auto (bool): Whether to apply automatically
            
        Returns:
            Dict[str, Any]: Application results
        """
        try:
            if not self._current_insights:
                return {'error': 'No recommendations available'}
            
            recommendations = self.get_recommendations()
            
            if auto and self.config['params']['auto_update']:
                # Apply real-time updates
                layers = {}  # Would need actual layer instances
                results = self.feedback_generator.apply_realtime_updates(layers)
                return results
            else:
                # Recommendations are already saved to file
                return {
                    'status': 'recommendations_saved',
                    'file_path': recommendations.get('recommendations_file'),
                    'message': 'Recommendations saved to file. Apply manually or enable auto_update.'
                }
            
        except Exception as e:
            self.logger.error(f"Failed to apply feedback: {e}")
            raise
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get processing statistics.
        
        Returns:
            Dict[str, Any]: Processing statistics
        """
        stats = self._stats.copy()
        
        # Add component statistics
        if self.archive_processor:
            stats['archive_processor'] = self.archive_processor.get_statistics()
        if self.pattern_miner:
            stats['pattern_miner'] = self.pattern_miner.get_statistics()
        if self.behavior_detector:
            stats['behavior_detector'] = self.behavior_detector.get_statistics()
        if self.knowledge_graph:
            stats['knowledge_graph'] = self.knowledge_graph.get_statistics()
        if self.feedback_generator:
            stats['feedback_generator'] = self.feedback_generator.get_statistics()
        
        return stats
    
    def get_knowledge_graph_statistics(self) -> Dict[str, Any]:
        """
        Get knowledge graph statistics.
        
        Returns:
            Dict[str, Any]: Knowledge graph statistics
        """
        if not self.knowledge_graph:
            return {}
        
        return self.knowledge_graph.get_insight_statistics()
    
    def query_insights(self, category: Optional[str] = None, 
                      min_confidence: float = 0.0,
                      limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Query insights from the knowledge graph.
        
        Args:
            category (str, optional): Filter by category
            min_confidence (float): Minimum confidence threshold
            limit (int, optional): Maximum number of results
            
        Returns:
            List[Dict[str, Any]]: List of insights
        """
        if not self.knowledge_graph:
            return []
        
        return self.knowledge_graph.query_insights(category, min_confidence, limit)
    
    def cleanup(self):
        """Cleanup resources."""
        try:
            if self.knowledge_graph:
                self.knowledge_graph.close()
            
            if self.archive_processor:
                self.archive_processor.cleanup()
            
            self.logger.info("Cleaned up Layer 7 resources")
            
        except Exception as e:
            self.logger.error(f"Failed to cleanup: {e}")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.cleanup()
