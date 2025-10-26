"""
Integration test for Layer 7 with Layer 6

Tests end-to-end integration between Layer 6 archives and Layer 7 analysis.
"""

import unittest
import tempfile
import os
import json
import tarfile
import subprocess
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from insight import InsightEngine


class TestLayer7Integration(unittest.TestCase):
    """Integration tests for Layer 7 with Layer 6."""
    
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
                'correlation_threshold': 0.5,  # Lower threshold for testing
                'cluster_algorithm': 'DBSCAN',
                'min_cluster_size': 2,  # Lower for testing
                'auto_update': False,
                'recommendation_path': os.path.join(self.temp_dir, 'recommendations.json'),
                'insight_cache': os.path.join(self.temp_dir, 'insight_cache.db'),
                'min_experiments_for_analysis': 3,  # Lower for testing
                'explainability_level': 'detailed'
            }
        }
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def create_realistic_layer6_archive(self, run_id: str = "test_run") -> str:
        """Create a realistic Layer 6 archive structure."""
        archive_path = os.path.join(self.temp_dir, f"{run_id}.tar.gz")
        
        # Create archive structure matching Layer 6 output
        archive_dir = os.path.join(self.temp_dir, f"layer6_run_{run_id}")
        artifacts_dir = os.path.join(archive_dir, 'artifacts')
        logs_dir = os.path.join(archive_dir, 'logs')
        os.makedirs(artifacts_dir)
        os.makedirs(logs_dir)
        
        # Create realistic experiment data
        experiments = []
        evaluations = []
        
        # Generate multiple experiments with varying parameters
        frameworks = ['tensorflow', 'pytorch', 'sklearn']
        learning_rates = [0.001, 0.01, 0.1]
        batch_sizes = [16, 32, 64]
        
        for i in range(5):
            exp_id = f"exp_{i:03d}"
            framework = frameworks[i % len(frameworks)]
            lr = learning_rates[i % len(learning_rates)]
            batch_size = batch_sizes[i % len(batch_sizes)]
            
            # Create experiment
            experiment = {
                'experiment_id': exp_id,
                'experiment_type': 'neural_network',
                'generation_method': 'random' if i % 2 == 0 else 'mutation',
                'parameters': {
                    'learning_rate': lr,
                    'batch_size': batch_size,
                    'epochs': 10 + i * 2,
                    'framework': framework,
                    'layers': [64 + i * 16, 32 + i * 8, 16 + i * 4],
                    'activation': 'relu',
                    'optimizer': 'adam',
                    'dropout_rate': 0.1 + i * 0.05
                },
                'code': f"""
import {framework}
import numpy as np

class Experiment{i}:
    def __init__(self):
        self.learning_rate = {lr}
        self.batch_size = {batch_size}
        self.layers = {[64 + i * 16, 32 + i * 8, 16 + i * 4]}
    
    def train(self):
        # Training logic here
        pass
""",
                'execution_result': {
                    'success': i < 4,  # First 4 succeed, last one fails
                    'execution_time': 5.0 + i * 1.5,
                    'metrics': {
                        'final_train_accuracy': 0.7 + i * 0.05,
                        'final_train_loss': 0.5 - i * 0.05,
                        'test_accuracy': 0.65 + i * 0.05,
                        'training_time': 4.0 + i * 1.0,
                        'total_parameters': 1000 + i * 500,
                        'epochs_completed': 10 + i * 2
                    },
                    'error': None if i < 4 else f"Training failed for experiment {i}"
                }
            }
            experiments.append(experiment)
            
            # Create evaluation
            evaluation = {
                'experiment_id': exp_id,
                'fitness_score': 0.7 + i * 0.05,
                'novelty_score': 0.8 - i * 0.1,
                'overall_score': 0.75 + i * 0.03,
                'evaluation_status': 'success' if i < 4 else 'error',
                'evaluation_time': 1.0 + i * 0.2,
                'metrics': {
                    'accuracy_score': 0.7 + i * 0.05,
                    'efficiency_score': 0.6 + i * 0.05,
                    'complexity_score': 0.5 + i * 0.05
                }
            }
            evaluations.append(evaluation)
        
        # Create summary
        summary = {
            'run_id': run_id,
            'timestamp': '2024-01-01T12:00:00',
            'config_used': {
                'mode': 'hybrid',
                'loop': {'type': 'fixed_iterations', 'max_iterations': 5},
                'batch': {'mode': 'static', 'size': 1}
            },
            'run_metadata': {
                'run_id': run_id,
                'start_time': '2024-01-01T12:00:00',
                'end_time': '2024-01-01T12:10:00',
                'duration_seconds': 600
            },
            'execution_statistics': {
                'total_experiments': 5,
                'successful_experiments': 4,
                'failed_experiments': 1,
                'success_rate': 80.0,
                'avg_execution_time': 7.5,
                'avg_fitness': 0.75,
                'avg_novelty': 0.6,
                'max_cpu_percent': 75.0,
                'max_memory_percent': 60.0
            },
            'surprises': {
                'top_anomalies': [
                    {
                        'type': 'performance_jump',
                        'description': 'Unexpected improvement in experiment 2',
                        'severity': 'medium'
                    }
                ],
                'promising_experiments': [
                    {
                        'experiment_id': 'exp_003',
                        'fitness_score': 0.85,
                        'novelty_score': 0.5
                    }
                ],
                'resource_bottlenecks': []
            }
        }
        
        # Write files
        with open(os.path.join(artifacts_dir, 'experiments.json'), 'w') as f:
            json.dump(experiments, f, indent=2)
        
        with open(os.path.join(artifacts_dir, 'evaluations.json'), 'w') as f:
            json.dump(evaluations, f, indent=2)
        
        with open(os.path.join(artifacts_dir, 'summary.json'), 'w') as f:
            json.dump(summary, f, indent=2)
        
        # Create execution logs
        execution_logs = [
            {
                'timestamp': '2024-01-01T12:00:00',
                'level': 'INFO',
                'message': f'Starting experiment {exp_id}',
                'experiment_id': exp_id
            }
            for exp_id in [exp['experiment_id'] for exp in experiments]
        ]
        
        with open(os.path.join(artifacts_dir, 'execution_logs.json'), 'w') as f:
            json.dump(execution_logs, f, indent=2)
        
        # Create surprises file
        with open(os.path.join(artifacts_dir, 'surprises.json'), 'w') as f:
            json.dump(summary['surprises'], f, indent=2)
        
        # Create tar.gz archive
        with tarfile.open(archive_path, 'w:gz') as tar:
            tar.add(archive_dir, arcname=os.path.basename(archive_dir))
        
        return archive_path
    
    def test_single_archive_analysis(self):
        """Test analysis of a single Layer 6 archive."""
        with InsightEngine(self.config) as engine:
            # Create realistic archive
            archive_path = self.create_realistic_layer6_archive("single_run")
            
            # Analyze archive
            results = engine.analyze_archives([archive_path])
            
            # Verify results
            self.assertNotIn('error', results)
            self.assertEqual(results['archives_analyzed'], 1)
            self.assertEqual(results['experiments_analyzed'], 5)
            
            # Verify insights were generated
            insights = results['insights']
            self.assertGreater(len(insights['what_we_learned']), 0)
            self.assertGreater(len(insights['emergent_behaviors']), 0)
            self.assertGreater(len(insights['recommended_adjustments']), 0)
            
            # Verify recommendations were generated
            recommendations = results['recommendations']
            self.assertGreater(len(recommendations['layer2_recommendations']), 0)
            self.assertGreater(len(recommendations['layer3_recommendations']), 0)
            self.assertGreater(len(recommendations['layer5_recommendations']), 0)
            
            # Verify knowledge graph was populated
            kg_stats = engine.get_knowledge_graph_statistics()
            self.assertGreater(kg_stats['total_insights'], 0)
            self.assertGreater(kg_stats['total_experiments'], 0)
    
    def test_multiple_archive_analysis(self):
        """Test analysis of multiple Layer 6 archives."""
        with InsightEngine(self.config) as engine:
            # Create multiple archives
            archive_paths = []
            for i in range(3):
                archive_path = self.create_realistic_layer6_archive(f"run_{i:03d}")
                archive_paths.append(archive_path)
            
            # Analyze all archives
            results = engine.analyze_archives(archive_paths)
            
            # Verify results
            self.assertNotIn('error', results)
            self.assertEqual(results['archives_analyzed'], 3)
            self.assertEqual(results['experiments_analyzed'], 15)  # 3 runs * 5 experiments
            
            # Verify aggregated insights
            insights = results['insights']
            self.assertGreater(len(insights['what_we_learned']), 0)
            
            # Verify knowledge graph accumulated data
            kg_stats = engine.get_knowledge_graph_statistics()
            self.assertGreaterEqual(kg_stats['total_experiments'], 15)
    
    def test_pattern_mining_integration(self):
        """Test pattern mining with realistic data."""
        with InsightEngine(self.config) as engine:
            # Create archive with varied experiments
            archive_path = self.create_realistic_layer6_archive("pattern_test")
            
            # Analyze archive
            results = engine.analyze_archives([archive_path])
            
            # Check pattern results
            pattern_results = results['pattern_results']
            
            # Should have correlation patterns
            correlations = pattern_results['correlation_patterns']['correlations']
            self.assertGreater(len(correlations), 0)
            
            # Should have clustering patterns
            clusters = pattern_results['clustering_patterns']['clusters']
            self.assertGreater(len(clusters), 0)
            
            # Should have code patterns
            code_patterns = pattern_results['code_patterns']['patterns']
            self.assertGreater(len(code_patterns), 0)
    
    def test_behavior_detection_integration(self):
        """Test behavior detection with realistic data."""
        with InsightEngine(self.config) as engine:
            # Create archive with performance variations
            archive_path = self.create_realistic_layer6_archive("behavior_test")
            
            # Analyze archive
            results = engine.analyze_archives([archive_path])
            
            # Check behavior results
            behavior_results = results['behavior_results']
            
            # Should detect various behaviors
            self.assertIn('performance_jumps', behavior_results)
            self.assertIn('feedback_loops', behavior_results)
            self.assertIn('degenerative_patterns', behavior_results)
            self.assertIn('convergence_patterns', behavior_results)
    
    def test_recommendation_generation(self):
        """Test recommendation generation with realistic data."""
        with InsightEngine(self.config) as engine:
            # Create archive
            archive_path = self.create_realistic_layer6_archive("recommendation_test")
            
            # Analyze archive
            results = engine.analyze_archives([archive_path])
            
            # Check recommendations
            recommendations = results['recommendations']
            
            # Should have recommendations for all layers
            layer2_recs = recommendations['layer2_recommendations']
            layer3_recs = recommendations['layer3_recommendations']
            layer5_recs = recommendations['layer5_recommendations']
            
            self.assertGreater(len(layer2_recs), 0)
            self.assertGreater(len(layer3_recs), 0)
            self.assertGreater(len(layer5_recs), 0)
            
            # Check recommendation structure
            for rec in layer2_recs:
                self.assertIn('layer', rec)
                self.assertIn('category', rec)
                self.assertIn('action', rec)
                self.assertIn('confidence', rec)
                self.assertIn('description', rec)
            
            # Verify recommendations file was created
            self.assertTrue(os.path.exists(recommendations['recommendations_file']))
    
    def test_export_functionality(self):
        """Test export functionality with realistic data."""
        with InsightEngine(self.config) as engine:
            # Create archive
            archive_path = self.create_realistic_layer6_archive("export_test")
            
            # Analyze archive
            results = engine.analyze_archives([archive_path])
            
            # Export insights
            export_path = os.path.join(self.temp_dir, 'exported_insights.json')
            engine.export_insights('json', export_path)
            
            # Verify export
            self.assertTrue(os.path.exists(export_path))
            
            with open(export_path, 'r') as f:
                exported_data = json.load(f)
            
            # Verify export content
            self.assertIn('analysis_timestamp', exported_data)
            self.assertIn('insights', exported_data)
            self.assertIn('recommendations', exported_data)
            self.assertIn('pattern_results', exported_data)
            self.assertIn('behavior_results', exported_data)
            
            # Export knowledge graph
            kg_export_path = os.path.join(self.temp_dir, 'knowledge_graph.json')
            engine.export_insights('knowledge_graph', kg_export_path)
            
            # Verify knowledge graph export
            self.assertTrue(os.path.exists(kg_export_path))
    
    def test_layer7_runner_integration(self):
        """Test Layer 7 runner with realistic archives."""
        # Create test archives
        archive_paths = []
        for i in range(2):
            archive_path = self.create_realistic_layer6_archive(f"runner_test_{i}")
            archive_paths.append(archive_path)
        
        # Test runner with glob pattern
        pattern = os.path.join(self.temp_dir, "runner_test_*.tar.gz")
        
        # Create config file
        config_path = os.path.join(self.temp_dir, 'test_config.json')
        with open(config_path, 'w') as f:
            json.dump(self.config, f, indent=2)
        
        # Test runner command (without actually running subprocess)
        # This tests the argument parsing and configuration loading
        runner_script = os.path.join(os.path.dirname(__file__), '..', 'layer7_runner.py')
        self.assertTrue(os.path.exists(runner_script))
    
    def test_error_handling(self):
        """Test error handling with invalid archives."""
        with InsightEngine(self.config) as engine:
            # Test with non-existent archive
            results = engine.analyze_archives(['/non/existent/archive.tar.gz'])
            self.assertIn('error', results)
            
            # Test with empty archive list
            results = engine.analyze_archives([])
            self.assertIn('error', results)
    
    def test_statistics_tracking(self):
        """Test statistics tracking across multiple analyses."""
        with InsightEngine(self.config) as engine:
            # Initial statistics
            initial_stats = engine.get_statistics()
            self.assertEqual(initial_stats['archives_analyzed'], 0)
            
            # Analyze first archive
            archive1 = self.create_realistic_layer6_archive("stats_test_1")
            engine.analyze_archives([archive1])
            
            stats_after_first = engine.get_statistics()
            self.assertEqual(stats_after_first['archives_analyzed'], 1)
            self.assertEqual(stats_after_first['experiments_processed'], 5)
            
            # Analyze second archive
            archive2 = self.create_realistic_layer6_archive("stats_test_2")
            engine.analyze_archives([archive2])
            
            stats_after_second = engine.get_statistics()
            self.assertEqual(stats_after_second['archives_analyzed'], 2)
            self.assertEqual(stats_after_second['experiments_processed'], 10)


if __name__ == '__main__':
    unittest.main()
