"""
Test suite for ArchiveProcessor module

Tests archive extraction, parsing, and data aggregation functionality.
"""

import unittest
import tempfile
import os
import json
import tarfile
from unittest.mock import patch, MagicMock

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from insight.archive_processor import ArchiveProcessor


class TestArchiveProcessor(unittest.TestCase):
    """Test cases for ArchiveProcessor."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'temp_dir': None,
            'cleanup_temp': True,
            'max_archive_size_mb': 100,
            'supported_formats': ['.tar.gz', '.tar'],
            'required_files': ['experiments.json', 'evaluations.json', 'summary.json'],
            'optional_files': ['execution_logs.json', 'surprises.json']
        }
        self.processor = ArchiveProcessor(self.config)
        
        # Create test data
        self.test_experiments = [
            {
                'experiment_id': 'exp_001',
                'experiment_type': 'neural_network',
                'parameters': {
                    'learning_rate': 0.01,
                    'batch_size': 32,
                    'epochs': 10,
                    'framework': 'tensorflow'
                },
                'code': 'import tensorflow as tf\nmodel = tf.keras.Sequential()',
                'execution_result': {
                    'success': True,
                    'execution_time': 5.2,
                    'metrics': {
                        'final_train_accuracy': 0.85,
                        'final_train_loss': 0.3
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
                    'framework': 'pytorch'
                },
                'code': 'import torch\nmodel = torch.nn.Sequential()',
                'execution_result': {
                    'success': False,
                    'execution_time': 2.1,
                    'error': 'CUDA out of memory'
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
                'total_experiments': 2,
                'successful_experiments': 1,
                'failed_experiments': 1,
                'success_rate': 50.0
            }
        }
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.processor.cleanup()
    
    def test_initialization(self):
        """Test ArchiveProcessor initialization."""
        self.assertIsNotNone(self.processor)
        self.assertEqual(self.processor.config['max_archive_size_mb'], 100)
        self.assertEqual(self.processor._stats['archives_processed'], 0)
    
    def test_create_test_archive(self):
        """Test creating a test archive."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create archive structure
            archive_dir = os.path.join(temp_dir, 'test_archive')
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
            archive_path = os.path.join(temp_dir, 'test_archive.tar.gz')
            with tarfile.open(archive_path, 'w:gz') as tar:
                tar.add(archive_dir, arcname=os.path.basename(archive_dir))
            
            self.assertTrue(os.path.exists(archive_path))
            return archive_path
    
    def test_load_archive(self):
        """Test archive loading."""
        with tempfile.TemporaryDirectory() as temp_dir:
            archive_path = self.test_create_test_archive()
            
            # Test successful loading
            extracted_dir = self.processor.load_archive(archive_path)
            self.assertIsNotNone(extracted_dir)
            self.assertTrue(os.path.exists(extracted_dir))
            
            # Test non-existent archive
            non_existent = os.path.join(temp_dir, 'non_existent.tar.gz')
            result = self.processor.load_archive(non_existent)
            self.assertIsNone(result)
    
    def test_parse_experiments(self):
        """Test experiments parsing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            archive_path = self.test_create_test_archive()
            extracted_dir = self.processor.load_archive(archive_path)
            
            experiments = self.processor.parse_experiments(extracted_dir)
            
            self.assertEqual(len(experiments), 2)
            self.assertEqual(experiments[0]['experiment_id'], 'exp_001')
            self.assertEqual(experiments[1]['experiment_id'], 'exp_002')
    
    def test_parse_evaluations(self):
        """Test evaluations parsing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            archive_path = self.test_create_test_archive()
            extracted_dir = self.processor.load_archive(archive_path)
            
            evaluations = self.processor.parse_evaluations(extracted_dir)
            
            self.assertEqual(len(evaluations), 2)
            self.assertEqual(evaluations[0]['experiment_id'], 'exp_001')
            self.assertEqual(evaluations[1]['experiment_id'], 'exp_002')
    
    def test_parse_summary(self):
        """Test summary parsing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            archive_path = self.test_create_test_archive()
            extracted_dir = self.processor.load_archive(archive_path)
            
            summary = self.processor.parse_summary(extracted_dir)
            
            self.assertEqual(summary['run_id'], 'test_run_001')
            self.assertEqual(summary['execution_statistics']['total_experiments'], 2)
    
    def test_process_archive(self):
        """Test complete archive processing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            archive_path = self.test_create_test_archive()
            
            archive_data = self.processor.process_archive(archive_path)
            
            self.assertIsNotNone(archive_data)
            self.assertEqual(len(archive_data['experiments']), 2)
            self.assertEqual(len(archive_data['evaluations']), 2)
            self.assertEqual(archive_data['summary']['run_id'], 'test_run_001')
    
    def test_process_multiple_archives(self):
        """Test processing multiple archives."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create two test archives
            archive1_path = self.test_create_test_archive()
            
            # Modify test data for second archive
            test_summary2 = self.test_summary.copy()
            test_summary2['run_id'] = 'test_run_002'
            
            # Create second archive
            archive_dir2 = os.path.join(temp_dir, 'test_archive2')
            artifacts_dir2 = os.path.join(archive_dir2, 'artifacts')
            os.makedirs(artifacts_dir2)
            
            with open(os.path.join(artifacts_dir2, 'experiments.json'), 'w') as f:
                json.dump(self.test_experiments, f)
            
            with open(os.path.join(artifacts_dir2, 'evaluations.json'), 'w') as f:
                json.dump(self.test_evaluations, f)
            
            with open(os.path.join(artifacts_dir2, 'summary.json'), 'w') as f:
                json.dump(test_summary2, f)
            
            archive2_path = os.path.join(temp_dir, 'test_archive2.tar.gz')
            with tarfile.open(archive2_path, 'w:gz') as tar:
                tar.add(archive_dir2, arcname=os.path.basename(archive_dir2))
            
            # Process both archives
            archives = [archive1_path, archive2_path]
            processed_archives = self.processor.process_multiple_archives(archives)
            
            self.assertEqual(len(processed_archives), 2)
            self.assertEqual(processed_archives[0]['summary']['run_id'], 'test_run_001')
            self.assertEqual(processed_archives[1]['summary']['run_id'], 'test_run_002')
    
    def test_aggregate_metrics(self):
        """Test metrics aggregation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test archives data
            archives_data = [
                {
                    'experiments': self.test_experiments,
                    'evaluations': self.test_evaluations,
                    'summary': self.test_summary
                },
                {
                    'experiments': self.test_experiments,
                    'evaluations': self.test_evaluations,
                    'summary': {
                        **self.test_summary,
                        'run_id': 'test_run_002',
                        'run_metadata': {
                            **self.test_summary['run_metadata'],
                            'run_id': 'test_run_002'
                        }
                    }
                }
            ]
            
            aggregated = self.processor.aggregate_metrics(archives_data)
            
            self.assertEqual(aggregated['total_runs'], 2)
            self.assertEqual(aggregated['total_experiments'], 4)
            self.assertEqual(aggregated['total_evaluations'], 4)
            self.assertEqual(aggregated['successful_runs'], 2)
            self.assertEqual(aggregated['failed_runs'], 0)
    
    def test_get_statistics(self):
        """Test statistics retrieval."""
        stats = self.processor.get_statistics()
        
        self.assertIn('archives_processed', stats)
        self.assertIn('experiments_extracted', stats)
        self.assertIn('evaluations_extracted', stats)
        self.assertIn('errors_encountered', stats)
    
    def test_error_handling(self):
        """Test error handling for corrupted archives."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create corrupted archive
            corrupted_path = os.path.join(temp_dir, 'corrupted.tar.gz')
            with open(corrupted_path, 'w') as f:
                f.write('This is not a valid tar.gz file')
            
            # Test processing corrupted archive
            result = self.processor.process_archive(corrupted_path)
            self.assertIsNone(result)
            
            # Check error statistics
            stats = self.processor.get_statistics()
            self.assertGreater(stats['errors_encountered'], 0)


if __name__ == '__main__':
    unittest.main()
