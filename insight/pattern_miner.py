"""
PatternMiner Module for Layer 7 Emergent Insight Engine

This module implements hybrid pattern mining using statistical correlation analysis
combined with machine learning clustering to discover patterns in experiment data.

Key Features:
- Statistical correlation analysis (Pearson/Spearman) between parameters and outcomes
- Machine learning clustering (DBSCAN/K-means) for behavioral similarity detection
- Feature engineering and normalization for experiment data
- Pattern extraction combining statistical and clustering insights
- Recurring structure detection in experiment code
"""

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
from sklearn.cluster import DBSCAN, KMeans
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import silhouette_score
from typing import Dict, List, Any, Optional, Tuple, Union
import logging
import json
import re
from collections import Counter


class PatternMiner:
    """
    Hybrid pattern mining using statistical correlation + ML clustering.
    
    Discovers patterns in experiment data through statistical analysis
    and machine learning clustering techniques.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the PatternMiner.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.default_config = {
            'correlation_method': 'pearson',  # 'pearson' or 'spearman'
            'correlation_threshold': 0.7,
            'min_correlation_samples': 10,
            'cluster_algorithm': 'DBSCAN',  # 'DBSCAN' or 'KMeans'
            'min_cluster_size': 3,
            'max_clusters': 10,
            'feature_scaling': True,
            'categorical_encoding': 'label',  # 'label' or 'onehot'
            'pattern_min_support': 0.1,
            'code_pattern_min_length': 3
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Initialize components
        self.scaler = StandardScaler() if self.config['feature_scaling'] else None
        self.label_encoders = {}
        
        # Statistics
        self._stats = {
            'experiments_analyzed': 0,
            'correlations_computed': 0,
            'clusters_found': 0,
            'patterns_extracted': 0
        }
    
    def _extract_features(self, experiments: List[Dict[str, Any]]) -> Tuple[np.ndarray, List[str]]:
        """
        Extract numerical features from experiment data.
        
        Args:
            experiments (List[Dict[str, Any]]): List of experiment data
            
        Returns:
            Tuple[np.ndarray, List[str]]: Feature matrix and feature names
        """
        try:
            features = []
            feature_names = []
            
            for exp in experiments:
                feature_vector = []
                
                # Extract parameters
                params = exp.get('parameters', {})
                
                # Numerical parameters
                numerical_params = [
                    'learning_rate', 'batch_size', 'epochs', 'dataset_size',
                    'num_features', 'layers', 'hidden_units', 'dropout_rate',
                    'weight_decay', 'momentum'
                ]
                
                for param in numerical_params:
                    if param in params:
                        value = params[param]
                        if isinstance(value, (int, float)):
                            feature_vector.append(float(value))
                        elif isinstance(value, list) and param == 'layers':
                            # Handle layer architecture as sum of layer sizes
                            feature_vector.append(sum(value) if value else 0)
                        else:
                            feature_vector.append(0.0)
                    else:
                        feature_vector.append(0.0)
                
                # Categorical parameters (encoded)
                categorical_params = ['activation', 'optimizer', 'loss_function', 'framework']
                
                for param in categorical_params:
                    if param in params:
                        value = str(params[param])
                        # Simple hash encoding for categorical values
                        encoded_value = hash(value) % 1000
                        feature_vector.append(float(encoded_value))
                    else:
                        feature_vector.append(0.0)
                
                # Execution metrics
                exec_result = exp.get('execution_result', {})
                metrics = exec_result.get('metrics', {})
                
                # Add execution metrics as features
                metric_features = [
                    'training_time', 'final_train_accuracy', 'test_accuracy',
                    'final_train_loss', 'total_parameters', 'epochs_completed'
                ]
                
                for metric in metric_features:
                    if metric in metrics:
                        value = metrics[metric]
                        if isinstance(value, (int, float)):
                            feature_vector.append(float(value))
                        else:
                            feature_vector.append(0.0)
                    else:
                        feature_vector.append(0.0)
                
                features.append(feature_vector)
            
            # Create feature names
            feature_names = (
                numerical_params + 
                categorical_params + 
                metric_features
            )
            
            feature_matrix = np.array(features)
            
            self.logger.info(f"Extracted {feature_matrix.shape[1]} features from {len(experiments)} experiments")
            
            return feature_matrix, feature_names
            
        except Exception as e:
            self.logger.error(f"Failed to extract features: {e}")
            raise
    
    def _extract_outcomes(self, experiments: List[Dict[str, Any]]) -> Dict[str, np.ndarray]:
        """
        Extract outcome variables from experiment data.
        
        Args:
            experiments (List[Dict[str, Any]]): List of experiment data
            
        Returns:
            Dict[str, np.ndarray]: Dictionary of outcome arrays
        """
        try:
            outcomes = {
                'fitness': [],
                'novelty': [],
                'success': [],
                'execution_time': [],
                'accuracy': []
            }
            
            for exp in experiments:
                exec_result = exp.get('execution_result', {})
                metrics = exec_result.get('metrics', {})
                
                # Extract fitness and novelty from evaluations if available
                evaluations = exp.get('evaluations', [])
                if evaluations:
                    eval_data = evaluations[0] if isinstance(evaluations, list) else evaluations
                    fitness = eval_data.get('fitness_score', 0.0)
                    novelty = eval_data.get('novelty_score', 0.0)
                else:
                    fitness = 0.0
                    novelty = 0.0
                
                # Extract other outcomes
                success = exec_result.get('success', False)
                execution_time = exec_result.get('execution_time', 0.0)
                accuracy = metrics.get('final_train_accuracy', 0.0)
                
                outcomes['fitness'].append(float(fitness))
                outcomes['novelty'].append(float(novelty))
                outcomes['success'].append(int(success))
                outcomes['execution_time'].append(float(execution_time))
                outcomes['accuracy'].append(float(accuracy))
            
            # Convert to numpy arrays
            for key in outcomes:
                outcomes[key] = np.array(outcomes[key])
            
            self.logger.info(f"Extracted outcomes for {len(experiments)} experiments")
            
            return outcomes
            
        except Exception as e:
            self.logger.error(f"Failed to extract outcomes: {e}")
            raise
    
    def compute_correlations(self, experiments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Compute statistical correlations between parameters and outcomes.
        
        Args:
            experiments (List[Dict[str, Any]]): List of experiment data
            
        Returns:
            Dict[str, Any]: Correlation analysis results
        """
        try:
            if len(experiments) < self.config['min_correlation_samples']:
                self.logger.warning(f"Insufficient samples for correlation analysis: {len(experiments)} < {self.config['min_correlation_samples']}")
                return {'correlations': [], 'summary': 'Insufficient data'}
            
            # Extract features and outcomes
            feature_matrix, feature_names = self._extract_features(experiments)
            outcomes = self._extract_outcomes(experiments)
            
            # Scale features if configured
            if self.scaler:
                feature_matrix = self.scaler.fit_transform(feature_matrix)
            
            correlations = []
            
            # Compute correlations for each outcome
            for outcome_name, outcome_values in outcomes.items():
                if len(np.unique(outcome_values)) < 2:
                    continue  # Skip if outcome has no variation
                
                for i, feature_name in enumerate(feature_names):
                    feature_values = feature_matrix[:, i]
                    
                    if len(np.unique(feature_values)) < 2:
                        continue  # Skip if feature has no variation
                    
                    # Choose correlation method
                    if self.config['correlation_method'] == 'pearson':
                        corr_coef, p_value = pearsonr(feature_values, outcome_values)
                    else:  # spearman
                        corr_coef, p_value = spearmanr(feature_values, outcome_values)
                    
                    # Filter by threshold
                    if abs(corr_coef) >= self.config['correlation_threshold']:
                        correlations.append({
                            'feature': feature_name,
                            'outcome': outcome_name,
                            'correlation': corr_coef,
                            'p_value': p_value,
                            'strength': abs(corr_coef),
                            'direction': 'positive' if corr_coef > 0 else 'negative'
                        })
            
            # Sort by correlation strength
            correlations.sort(key=lambda x: x['strength'], reverse=True)
            
            self._stats['correlations_computed'] += len(correlations)
            self._stats['experiments_analyzed'] += len(experiments)
            
            self.logger.info(f"Found {len(correlations)} significant correlations")
            
            return {
                'correlations': correlations,
                'summary': {
                    'total_correlations': len(correlations),
                    'experiments_analyzed': len(experiments),
                    'features_analyzed': len(feature_names),
                    'outcomes_analyzed': len(outcomes)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Failed to compute correlations: {e}")
            raise
    
    def cluster_experiments(self, experiments: List[Dict[str, Any]], 
                          algorithm: str = None) -> Dict[str, Any]:
        """
        Cluster experiments by behavioral similarity.
        
        Args:
            experiments (List[Dict[str, Any]]): List of experiment data
            algorithm (str, optional): Clustering algorithm to use
            
        Returns:
            Dict[str, Any]: Clustering results
        """
        try:
            if len(experiments) < self.config['min_cluster_size']:
                self.logger.warning(f"Insufficient samples for clustering: {len(experiments)} < {self.config['min_cluster_size']}")
                return {'clusters': [], 'summary': 'Insufficient data'}
            
            # Extract features
            feature_matrix, feature_names = self._extract_features(experiments)
            
            # Scale features if configured
            if self.scaler:
                feature_matrix = self.scaler.fit_transform(feature_matrix)
            
            # Choose algorithm
            algo = algorithm or self.config['cluster_algorithm']
            
            if algo == 'DBSCAN':
                # DBSCAN clustering
                clustering = DBSCAN(
                    eps=0.5,
                    min_samples=self.config['min_cluster_size']
                )
                cluster_labels = clustering.fit_predict(feature_matrix)
                
            elif algo == 'KMeans':
                # K-means clustering
                n_clusters = min(self.config['max_clusters'], len(experiments) // self.config['min_cluster_size'])
                if n_clusters < 2:
                    n_clusters = 2
                
                clustering = KMeans(n_clusters=n_clusters, random_state=42)
                cluster_labels = clustering.fit_predict(feature_matrix)
                
            else:
                raise ValueError(f"Unknown clustering algorithm: {algo}")
            
            # Analyze clusters
            unique_labels = np.unique(cluster_labels)
            clusters = []
            
            for label in unique_labels:
                if label == -1:  # Noise points in DBSCAN
                    continue
                
                cluster_mask = cluster_labels == label
                cluster_experiments = [exp for i, exp in enumerate(experiments) if cluster_mask[i]]
                
                # Compute cluster statistics
                cluster_features = feature_matrix[cluster_mask]
                cluster_center = np.mean(cluster_features, axis=0)
                
                # Extract cluster characteristics
                cluster_info = {
                    'cluster_id': int(label),
                    'size': len(cluster_experiments),
                    'experiment_ids': [exp.get('experiment_id', f'exp_{i}') for i, exp in enumerate(experiments) if cluster_mask[i]],
                    'center_features': dict(zip(feature_names, cluster_center)),
                    'characteristics': self._analyze_cluster_characteristics(cluster_experiments)
                }
                
                clusters.append(cluster_info)
            
            # Compute silhouette score if possible
            silhouette_avg = None
            if len(unique_labels) > 1 and len(unique_labels) < len(experiments):
                try:
                    silhouette_avg = silhouette_score(feature_matrix, cluster_labels)
                except:
                    pass
            
            self._stats['clusters_found'] += len(clusters)
            
            self.logger.info(f"Found {len(clusters)} clusters using {algo}")
            
            return {
                'clusters': clusters,
                'algorithm': algo,
                'silhouette_score': silhouette_avg,
                'summary': {
                    'total_clusters': len(clusters),
                    'experiments_clustered': len(experiments),
                    'noise_points': np.sum(cluster_labels == -1) if algo == 'DBSCAN' else 0
                }
            }
            
        except Exception as e:
            self.logger.error(f"Failed to cluster experiments: {e}")
            raise
    
    def _analyze_cluster_characteristics(self, cluster_experiments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze characteristics of a cluster of experiments.
        
        Args:
            cluster_experiments (List[Dict[str, Any]]): Experiments in the cluster
            
        Returns:
            Dict[str, Any]: Cluster characteristics
        """
        try:
            characteristics = {
                'common_parameters': {},
                'common_frameworks': [],
                'performance_profile': {},
                'success_rate': 0.0
            }
            
            # Analyze parameters
            param_counts = Counter()
            framework_counts = Counter()
            success_count = 0
            
            for exp in cluster_experiments:
                params = exp.get('parameters', {})
                for param, value in params.items():
                    param_counts[f"{param}:{value}"] += 1
                
                framework = params.get('framework', 'unknown')
                framework_counts[framework] += 1
                
                if exp.get('execution_result', {}).get('success', False):
                    success_count += 1
            
            # Find common parameters (appearing in >50% of experiments)
            threshold = len(cluster_experiments) * 0.5
            for param_value, count in param_counts.items():
                if count >= threshold:
                    characteristics['common_parameters'][param_value] = count
            
            # Find common frameworks
            for framework, count in framework_counts.items():
                if count >= threshold:
                    characteristics['common_frameworks'].append(framework)
            
            # Compute success rate
            characteristics['success_rate'] = success_count / len(cluster_experiments) if cluster_experiments else 0.0
            
            # Analyze performance metrics
            execution_times = []
            accuracies = []
            
            for exp in cluster_experiments:
                exec_result = exp.get('execution_result', {})
                metrics = exec_result.get('metrics', {})
                
                if exec_result.get('execution_time'):
                    execution_times.append(exec_result['execution_time'])
                if metrics.get('final_train_accuracy'):
                    accuracies.append(metrics['final_train_accuracy'])
            
            if execution_times:
                characteristics['performance_profile']['avg_execution_time'] = np.mean(execution_times)
                characteristics['performance_profile']['std_execution_time'] = np.std(execution_times)
            
            if accuracies:
                characteristics['performance_profile']['avg_accuracy'] = np.mean(accuracies)
                characteristics['performance_profile']['std_accuracy'] = np.std(accuracies)
            
            return characteristics
            
        except Exception as e:
            self.logger.error(f"Failed to analyze cluster characteristics: {e}")
            return {}
    
    def extract_patterns(self, experiments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Extract patterns combining statistical and clustering insights.
        
        Args:
            experiments (List[Dict[str, Any]]): List of experiment data
            
        Returns:
            Dict[str, Any]: Combined pattern analysis results
        """
        try:
            # Run correlation analysis
            correlation_results = self.compute_correlations(experiments)
            
            # Run clustering analysis
            clustering_results = self.cluster_experiments(experiments)
            
            # Extract recurring structures
            code_patterns = self.identify_recurring_structures(experiments)
            
            # Combine insights
            patterns = {
                'correlation_patterns': correlation_results,
                'clustering_patterns': clustering_results,
                'code_patterns': code_patterns,
                'summary': {
                    'total_experiments': len(experiments),
                    'significant_correlations': len(correlation_results.get('correlations', [])),
                    'behavioral_clusters': len(clustering_results.get('clusters', [])),
                    'code_patterns_found': len(code_patterns.get('patterns', []))
                }
            }
            
            self._stats['patterns_extracted'] += 1
            
            self.logger.info(f"Extracted patterns from {len(experiments)} experiments")
            
            return patterns
            
        except Exception as e:
            self.logger.error(f"Failed to extract patterns: {e}")
            raise
    
    def identify_recurring_structures(self, experiments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Identify recurring code structures and patterns.
        
        Args:
            experiments (List[Dict[str, Any]]): List of experiment data
            
        Returns:
            Dict[str, Any]: Code pattern analysis results
        """
        try:
            patterns = {
                'import_patterns': Counter(),
                'class_patterns': Counter(),
                'function_patterns': Counter(),
                'architecture_patterns': Counter(),
                'parameter_patterns': Counter()
            }
            
            for exp in experiments:
                code = exp.get('code', '')
                params = exp.get('parameters', {})
                
                # Extract import patterns
                import_matches = re.findall(r'import\s+(\w+)', code)
                for imp in import_matches:
                    patterns['import_patterns'][imp] += 1
                
                # Extract class patterns
                class_matches = re.findall(r'class\s+(\w+)', code)
                for cls in class_matches:
                    patterns['class_patterns'][cls] += 1
                
                # Extract function patterns
                func_matches = re.findall(r'def\s+(\w+)', code)
                for func in func_matches:
                    patterns['function_patterns'][func] += 1
                
                # Extract architecture patterns
                if 'layers' in params:
                    layers = params['layers']
                    if isinstance(layers, list):
                        arch_pattern = f"{len(layers)}_layers_{'-'.join(map(str, layers))}"
                        patterns['architecture_patterns'][arch_pattern] += 1
                
                # Extract parameter patterns
                for param, value in params.items():
                    if isinstance(value, (int, float)):
                        param_pattern = f"{param}:{type(value).__name__}"
                        patterns['parameter_patterns'][param_pattern] += 1
            
            # Filter patterns by minimum support
            min_support = max(1, int(len(experiments) * self.config['pattern_min_support']))
            
            filtered_patterns = {}
            for pattern_type, counter in patterns.items():
                filtered_patterns[pattern_type] = {
                    pattern: count for pattern, count in counter.items() 
                    if count >= min_support
                }
            
            self.logger.info(f"Identified recurring code structures in {len(experiments)} experiments")
            
            return {
                'patterns': filtered_patterns,
                'summary': {
                    'total_experiments': len(experiments),
                    'min_support': min_support,
                    'pattern_types': len(filtered_patterns)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Failed to identify recurring structures: {e}")
            raise
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get processing statistics.
        
        Returns:
            Dict[str, Any]: Processing statistics
        """
        return self._stats.copy()
