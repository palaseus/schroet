"""
Test suite for InsightEngine module

Tests the main Layer 7 API and integration of all components.
"""

import unittest
import tempfile
import os
import json
import tarfile
from unittest.mock import patch, MagicMock

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from insight.insight_engine import InsightEngine


class TestInsightEngine(unittest.TestCase):
    """Test cases for InsightEngine."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create test configuration
        self.config = {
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
                'recommendation_path': os.path.join(self.temp_dir, 'recommendations.json'),
                'insight_cache': os.path.join(self.temp_dir, 'insight_cache.db'),
                'min_experiments_for_analysis': 5,
                'explainability_level': 'basic'
            }
        }
        
        # Create test experiment data
        self.test_experiments = [
            {
                'experiment_id': 'exp_001',
                'experiment_type': 'neural_network',
                'parameters': {
                    'learning_rate': 0.01,
                    'batch_size': 32,
                    'epochs': 10,
                    'framework': 'tensorflow',
                    'layers': [64, 32, 16]
                },
                'code': 'import tensorflow as tf\nmodel = tf.keras.Sequential()',
                'execution_result': {
                    'success': True,
                    'execution_time': 5.2,
                    'metrics': {
                        'final_train_accuracy': 0.85,
                        'final_train_loss': 0.3,
                        'test_accuracy': 0.82,
                        'training_time': 4.5,
                        'total_parameters': 1000
                    }
                }
            },
            {
                'experiment_id': 'exp_002',
                'experiment_type': 'neural_network',
                'parameters': {
                    'learning_rate': 0.001,
                    'batch_size': 64,
                    'epochs': 20,
                    'framework': 'pytorch',
                    'layers': [128, 64, 32]
                },
                'code': 'import torch\nmodel = torch.nn.Sequential()',
                'execution_result': {
                    'success': True,
                    'execution_time': 8.1,
                    'metrics': {
                        'final_train_accuracy': 0.92,
                        'final_train_loss': 0.2,
                        'test_accuracy': 0.88,
                        'training_time': 7.0,
                        'total_parameters': 2000
                    }
                }
            },
            {
                'experiment_id': 'exp_003',
                'experiment_type': 'neural_network',
                'parameters': {
                    'learning_rate': 0.1,
                    'batch_size': 16,
                    'epochs': 5,
                    'framework': 'tensorflow',
                    'layers': [32, 16]
                },
                'code': 'import tensorflow as tf\nmodel = tf.keras.Sequential()',
                'execution_result': {
                    'success': False,
                    'execution_time': 1.5,
                    'error': 'Training diverged'
                }
            }
        ]
        
        self.test_evaluations = [
            {
                'experiment_id': 'exp_001',
                'fitness_score': 0.85,
                'novelty_score': 0.6,
                'evaluation_status': 'success'
            },
            {
                'experiment_id': 'exp_002',
                'fitness_score': 0.92,
                'novelty_score': 0.4,
                'evaluation_status': 'success'
            },
            {
                'experiment_id': 'exp_003',
                'fitness_score': 0.0,
                'novelty_score': 0.0,
                'evaluation_status': 'error'
            }
        ]
        
        self.test_summary = {
            'run_id': 'test_run_001',
            'timestamp': '2024-01-01T12:00:00',
            'run_metadata': {
                'run_id': 'test_run_001',
                'start_time': '2024-01-01T12:00:00',
                'end_time': '2024-01-01T12:05:00',
                'duration_seconds': 300
            },
            'execution_statistics': {
                'total_experiments': 3,
                'successful_experiments': 2,
                'failed_experiments': 1,
                'success_rate': 66.7
            }
        }
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def create_test_archive(self, archive_name: str = "test_archive.tar.gz") -> str:
        """Create a test archive with experiment data."""
        archive_path = os.path.join(self.temp_dir, archive_name)
        
        # Create archive structure
        archive_dir = os.path.join(self.temp_dir, 'archive_content')
        artifacts_dir = os.path.join(archive_dir, 'artifacts')
        os.makedirs(artifacts_dir)
        
        # Write test files
        with open(os.path.join(artifacts_dir, 'experiments.json'), 'w') as f:
            json.dump(self.test_experiments, f)
        
        with open(os.path.join(artifacts_dir, 'evaluations.json'), 'w') as f:
            json.dump(self.test_evaluations, f)
        
        with open(os.path.join(artifacts_dir, 'summary.json'), 'w') as f:
            json.dump(self.test_summary, f)
        
        # Create tar.gz archive
        with tarfile.open(archive_path, 'w:gz') as tar:
            tar.add(archive_dir, arcname=os.path.basename(archive_dir))
        
        return archive_path
    
    def test_initialization(self):
        """Test InsightEngine initialization."""
        with InsightEngine(self.config) as engine:
            self.assertIsNotNone(engine)
            self.assertTrue(engine._initialized)
            self.assertIsNotNone(engine.archive_processor)
            self.assertIsNotNone(engine.pattern_miner)
            self.assertIsNotNone(engine.behavior_detector)
            self.assertIsNotNone(engine.knowledge_graph)
            self.assertIsNotNone(engine.feedback_generator)
    
    def test_analyze_archives(self):
        """Test archive analysis."""
        with InsightEngine(self.config) as engine:
            # Create test archive
            archive_path = self.create_test_archive()
            
            # Analyze archive
            results = engine.analyze_archives([archive_path])
            
            # Verify results structure
            self.assertIn('analysis_timestamp', results)
            self.assertIn('archives_analyzed', results)
            self.assertIn('experiments_analyzed', results)
            self.assertIn('insights', results)
            self.assertIn('recommendations', results)
            
            # Verify analysis results
            self.assertEqual(results['archives_analyzed'], 1)
            self.assertEqual(results['experiments_analyzed'], 3)
            
            # Verify insights were generated
            insights = results['insights']
            self.assertIn('what_we_learned', insights)
            self.assertIn('emergent_behaviors', insights)
            self.assertIn('recommended_adjustments', insights)
            
            # Verify recommendations were generated
            recommendations = results['recommendations']
            self.assertIn('layer2_recommendations', recommendations)
            self.assertIn('layer3_recommendations', recommendations)
            self.assertIn('layer5_recommendations', recommendations)
    
    def test_generate_insights(self):
        """Test insight generation."""
        with InsightEngine(self.config) as engine:
            # Mock pattern and behavior results
            pattern_results = {
                'correlation_patterns': {
                    'correlations': [
                        {
                            'feature': 'learning_rate',
                            'outcome': 'fitness',
                            'correlation': 0.8,
                            'p_value': 0.01,
                            'strength': 0.8,
                            'direction': 'positive'
                        }
                    ]
                },
                'clustering_patterns': {
                    'clusters': [
                        {
                            'cluster_id': 0,
                            'size': 2,
                            'characteristics': {
                                'success_rate': 0.9,
                                'common_frameworks': ['tensorflow']
                            }
                        }
                    ]
                }
            }
            
            behavior_results = {
                'performance_jumps': [
                    {
                        'type': 'performance_jump',
                        'metric': 'fitness',
                        'direction': 'improvement',
                        'z_score': 2.5,
                        'severity': 'high',
                        'evidence': {'test': 'data'}
                    }
                ],
                'feedback_loops': [],
                'degenerative_patterns': [],
                'convergence_patterns': []
            }
            
            aggregated_metrics = {
                'total_experiments': 3,
                'successful_runs': 1,
                'performance_metrics': {
                    'avg_success_rate': 66.7
                }
            }
            
            # Generate insights
            insights = engine.generate_insights(pattern_results, behavior_results, aggregated_metrics)
            
            # Verify insights structure
            self.assertIn('what_we_learned', insights)
            self.assertIn('emergent_behaviors', insights)
            self.assertIn('recommended_adjustments', insights)
            self.assertIn('metadata', insights)
            
            # Verify content
            self.assertGreater(len(insights['what_we_learned']), 0)
            self.assertGreater(len(insights['emergent_behaviors']), 0)
            self.assertGreater(len(insights['recommended_adjustments']), 0)
    
    def test_export_insights(self):
        """Test insights export."""
        with InsightEngine(self.config) as engine:
            # Create test archive and analyze
            archive_path = self.create_test_archive()
            engine.analyze_archives([archive_path])
            
            # Export insights
            export_path = os.path.join(self.temp_dir, 'exported_insights.json')
            result_path = engine.export_insights('json', export_path)
            
            # Verify export
            self.assertEqual(result_path, export_path)
            self.assertTrue(os.path.exists(export_path))
            
            # Verify export content
            with open(export_path, 'r') as f:
                exported_data = json.load(f)
            
            self.assertIn('analysis_timestamp', exported_data)
            self.assertIn('insights', exported_data)
            self.assertIn('recommendations', exported_data)
    
    def test_get_system_learnings(self):
        """Test getting system learnings."""
        with InsightEngine(self.config) as engine:
            # Create test archive and analyze
            archive_path = self.create_test_archive()
            engine.analyze_archives([archive_path])
            
            # Get system learnings
            learnings = engine.get_system_learnings()
            
            self.assertIsInstance(learnings, list)
            # Learnings should be populated after analysis
    
    def test_get_emergent_behaviors(self):
        """Test getting emergent behaviors."""
        with InsightEngine(self.config) as engine:
            # Create test archive and analyze
            archive_path = self.create_test_archive()
            engine.analyze_archives([archive_path])
            
            # Get emergent behaviors
            behaviors = engine.get_emergent_behaviors()
            
            self.assertIsInstance(behaviors, list)
            # Behaviors should be populated after analysis
    
    def test_get_recommendations(self):
        """Test getting recommendations."""
        with InsightEngine(self.config) as engine:
            # Create test archive and analyze
            archive_path = self.create_test_archive()
            engine.analyze_archives([archive_path])
            
            # Get recommendations
            recommendations = engine.get_recommendations()
            
            self.assertIsInstance(recommendations, dict)
            self.assertIn('layer2_recommendations', recommendations)
            self.assertIn('layer3_recommendations', recommendations)
            self.assertIn('layer5_recommendations', recommendations)
    
    def test_apply_feedback(self):
        """Test applying feedback."""
        with InsightEngine(self.config) as engine:
            # Create test archive and analyze
            archive_path = self.create_test_archive()
            engine.analyze_archives([archive_path])
            
            # Apply feedback (should save to file since auto_update is False)
            results = engine.apply_feedback(auto=False)
            
            self.assertIn('status', results)
            self.assertEqual(results['status'], 'recommendations_saved')
            self.assertIn('file_path', results)
    
    def test_get_statistics(self):
        """Test getting statistics."""
        with InsightEngine(self.config) as engine:
            stats = engine.get_statistics()
            
            self.assertIn('archives_analyzed', stats)
            self.assertIn('experiments_processed', stats)
            self.assertIn('insights_generated', stats)
            self.assertIn('recommendations_created', stats)
            self.assertIn('analysis_time_seconds', stats)
    
    def test_query_insights(self):
        """Test querying insights from knowledge graph."""
        with InsightEngine(self.config) as engine:
            # Create test archive and analyze
            archive_path = self.create_test_archive()
            engine.analyze_archives([archive_path])
            
            # Query insights
            insights = engine.query_insights()
            
            self.assertIsInstance(insights, list)
            # Should have insights after analysis
    
    def test_insufficient_experiments(self):
        """Test handling of insufficient experiments."""
        with InsightEngine(self.config) as engine:
            # Create archive with only 1 experiment (less than min_experiments_for_analysis)
            single_experiment = [self.test_experiments[0]]
            
            # Create archive with single experiment
            archive_dir = os.path.join(self.temp_dir, 'single_exp_archive')
            artifacts_dir = os.path.join(archive_dir, 'artifacts')
            os.makedirs(artifacts_dir)
            
            with open(os.path.join(artifacts_dir, 'experiments.json'), 'w') as f:
                json.dump(single_experiment, f)
            
            with open(os.path.join(artifacts_dir, 'evaluations.json'), 'w') as f:
                json.dump([self.test_evaluations[0]], f)
            
            with open(os.path.join(artifacts_dir, 'summary.json'), 'w') as f:
                json.dump(self.test_summary, f)
            
            archive_path = os.path.join(self.temp_dir, 'single_exp.tar.gz')
            with tarfile.open(archive_path, 'w:gz') as tar:
                tar.add(archive_dir, arcname=os.path.basename(archive_dir))
            
            # Analyze archive
            results = engine.analyze_archives([archive_path])
            
            # Should return error for insufficient experiments
            self.assertIn('error', results)
            self.assertEqual(results['error'], 'Insufficient experiments')
    
    def test_context_manager(self):
        """Test context manager usage."""
        with InsightEngine(self.config) as engine:
            self.assertIsNotNone(engine)
            self.assertTrue(engine._initialized)
        
        # Engine should be cleaned up after context exit
        # (This is hard to test directly, but the context manager should work)


if __name__ == '__main__':
    unittest.main()
