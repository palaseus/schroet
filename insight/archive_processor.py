"""
ArchiveProcessor Module for Layer 7 Emergent Insight Engine

This module provides functionality to extract and parse Layer 6 experiment archives,
aggregating data from multiple runs for cross-experiment analysis.

Key Features:
- Extract tar.gz archives from Layer 6 runs
- Parse experiments.json, evaluations.json, and summary.json files
- Aggregate metrics across multiple experiment runs
- Handle corrupted or incomplete archives gracefully
- Return structured data for pattern mining and analysis
"""

import os
import json
import tarfile
import tempfile
import shutil
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import logging


class ArchiveProcessor:
    """
    Processes Layer 6 experiment archives for cross-experiment analysis.
    
    Extracts tar.gz archives, parses JSON files, and aggregates data
    from multiple experiment runs for pattern mining and insight generation.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the ArchiveProcessor.
        
        Args:
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.default_config = {
            'temp_dir': None,  # Use system temp if None
            'cleanup_temp': True,
            'max_archive_size_mb': 100,
            'supported_formats': ['.tar.gz', '.tar'],
            'required_files': ['experiments.json', 'evaluations.json', 'summary.json'],
            'optional_files': ['execution_logs.json', 'surprises.json']
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Statistics
        self._stats = {
            'archives_processed': 0,
            'experiments_extracted': 0,
            'evaluations_extracted': 0,
            'errors_encountered': 0
        }
    
    def load_archive(self, tar_path: str) -> Optional[str]:
        """
        Extract a tar.gz archive to a temporary directory.
        
        Args:
            tar_path (str): Path to the tar.gz archive file
            
        Returns:
            Optional[str]: Path to extracted directory, or None if failed
        """
        try:
            # Validate archive exists and is readable
            if not os.path.exists(tar_path):
                self.logger.error(f"Archive not found: {tar_path}")
                return None
            
            # Check file size
            file_size_mb = os.path.getsize(tar_path) / (1024 * 1024)
            if file_size_mb > self.config['max_archive_size_mb']:
                self.logger.error(f"Archive too large: {file_size_mb:.1f}MB > {self.config['max_archive_size_mb']}MB")
                return None
            
            # Create temporary directory
            if self.config['temp_dir']:
                temp_dir = tempfile.mkdtemp(dir=self.config['temp_dir'])
            else:
                temp_dir = tempfile.mkdtemp()
            
            # Extract archive
            with tarfile.open(tar_path, 'r:gz') as tar:
                tar.extractall(temp_dir)
            
            self.logger.info(f"Successfully extracted archive: {tar_path} -> {temp_dir}")
            self._stats['archives_processed'] += 1
            
            return temp_dir
            
        except Exception as e:
            self.logger.error(f"Failed to extract archive {tar_path}: {e}")
            self._stats['errors_encountered'] += 1
            return None
    
    def parse_experiments(self, archive_dir: str) -> List[Dict[str, Any]]:
        """
        Parse experiments.json from extracted archive.
        
        Args:
            archive_dir (str): Path to extracted archive directory
            
        Returns:
            List[Dict[str, Any]]: List of experiment data
        """
        # Try multiple possible paths for experiments.json
        possible_paths = [
            os.path.join(archive_dir, 'artifacts', 'experiments.json'),
            os.path.join(archive_dir, 'experiments.json')
        ]
        
        # Also try subdirectories that match layer6_run_* pattern
        try:
            for item in os.listdir(archive_dir):
                if os.path.isdir(os.path.join(archive_dir, item)) and item.startswith('layer6_run_'):
                    possible_paths.append(os.path.join(archive_dir, item, 'artifacts', 'experiments.json'))
        except OSError:
            pass  # Directory doesn't exist or can't be listed
        
        experiments_file = None
        for path in possible_paths:
            if os.path.exists(path):
                experiments_file = path
                break
        
        if not experiments_file:
            self.logger.warning(f"Experiments file not found in any of: {possible_paths}")
            return []
        
        try:
            with open(experiments_file, 'r') as f:
                experiments = json.load(f)
            
            if not isinstance(experiments, list):
                self.logger.error(f"Invalid experiments format: expected list, got {type(experiments)}")
                return []
            
            self.logger.info(f"Parsed {len(experiments)} experiments from {experiments_file}")
            self._stats['experiments_extracted'] += len(experiments)
            
            return experiments
            
        except Exception as e:
            self.logger.error(f"Failed to parse experiments from {experiments_file}: {e}")
            self._stats['errors_encountered'] += 1
            return []
    
    def parse_evaluations(self, archive_dir: str) -> List[Dict[str, Any]]:
        """
        Parse evaluations.json from extracted archive.
        
        Args:
            archive_dir (str): Path to extracted archive directory
            
        Returns:
            List[Dict[str, Any]]: List of evaluation data
        """
        # Try multiple possible paths for evaluations.json
        possible_paths = [
            os.path.join(archive_dir, 'artifacts', 'evaluations.json'),
            os.path.join(archive_dir, 'evaluations.json')
        ]
        
        # Also try subdirectories that match layer6_run_* pattern
        try:
            for item in os.listdir(archive_dir):
                if os.path.isdir(os.path.join(archive_dir, item)) and item.startswith('layer6_run_'):
                    possible_paths.append(os.path.join(archive_dir, item, 'artifacts', 'evaluations.json'))
        except OSError:
            pass  # Directory doesn't exist or can't be listed
        
        evaluations_file = None
        for path in possible_paths:
            if os.path.exists(path):
                evaluations_file = path
                break
        
        if not evaluations_file:
            self.logger.warning(f"Evaluations file not found in any of: {possible_paths}")
            return []
        
        try:
            
            with open(evaluations_file, 'r') as f:
                evaluations = json.load(f)
            
            if not isinstance(evaluations, list):
                self.logger.error(f"Invalid evaluations format: expected list, got {type(evaluations)}")
                return []
            
            self.logger.info(f"Parsed {len(evaluations)} evaluations from {evaluations_file}")
            self._stats['evaluations_extracted'] += len(evaluations)
            
            return evaluations
            
        except Exception as e:
            self.logger.error(f"Failed to parse evaluations from {evaluations_file}: {e}")
            self._stats['errors_encountered'] += 1
            return []
    
    def parse_summary(self, archive_dir: str) -> Dict[str, Any]:
        """
        Parse summary.json from extracted archive.
        
        Args:
            archive_dir (str): Path to extracted archive directory
            
        Returns:
            Dict[str, Any]: Summary data
        """
        # Try multiple possible paths for summary.json
        possible_paths = [
            os.path.join(archive_dir, 'artifacts', 'summary.json'),
            os.path.join(archive_dir, 'summary.json')
        ]
        
        # Also try subdirectories that match layer6_run_* pattern
        try:
            for item in os.listdir(archive_dir):
                if os.path.isdir(os.path.join(archive_dir, item)) and item.startswith('layer6_run_'):
                    possible_paths.append(os.path.join(archive_dir, item, 'artifacts', 'summary.json'))
        except OSError:
            pass  # Directory doesn't exist or can't be listed
        
        summary_file = None
        for path in possible_paths:
            if os.path.exists(path):
                summary_file = path
                break
        
        if not summary_file:
            self.logger.warning(f"Summary file not found in any of: {possible_paths}")
            return {}
        
        try:
            
            with open(summary_file, 'r') as f:
                summary = json.load(f)
            
            if not isinstance(summary, dict):
                self.logger.error(f"Invalid summary format: expected dict, got {type(summary)}")
                return {}
            
            self.logger.info(f"Parsed summary from {summary_file}")
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Failed to parse summary from {summary_file}: {e}")
            self._stats['errors_encountered'] += 1
            return {}
    
    def parse_execution_logs(self, archive_dir: str) -> List[Dict[str, Any]]:
        """
        Parse execution_logs.json from extracted archive (optional).
        
        Args:
            archive_dir (str): Path to extracted archive directory
            
        Returns:
            List[Dict[str, Any]]: List of execution log data
        """
        logs_file = os.path.join(archive_dir, 'artifacts', 'execution_logs.json')
        
        try:
            if not os.path.exists(logs_file):
                self.logger.debug(f"Execution logs file not found: {logs_file}")
                return []
            
            with open(logs_file, 'r') as f:
                logs = json.load(f)
            
            if not isinstance(logs, list):
                self.logger.error(f"Invalid logs format: expected list, got {type(logs)}")
                return []
            
            self.logger.info(f"Parsed {len(logs)} execution logs from {logs_file}")
            
            return logs
            
        except Exception as e:
            self.logger.error(f"Failed to parse execution logs from {logs_file}: {e}")
            self._stats['errors_encountered'] += 1
            return []
    
    def parse_surprises(self, archive_dir: str) -> Dict[str, Any]:
        """
        Parse surprises.json from extracted archive (optional).
        
        Args:
            archive_dir (str): Path to extracted archive directory
            
        Returns:
            Dict[str, Any]: Surprises data
        """
        surprises_file = os.path.join(archive_dir, 'artifacts', 'surprises.json')
        
        try:
            if not os.path.exists(surprises_file):
                self.logger.debug(f"Surprises file not found: {surprises_file}")
                return {}
            
            with open(surprises_file, 'r') as f:
                surprises = json.load(f)
            
            if not isinstance(surprises, dict):
                self.logger.error(f"Invalid surprises format: expected dict, got {type(surprises)}")
                return {}
            
            self.logger.info(f"Parsed surprises from {surprises_file}")
            
            return surprises
            
        except Exception as e:
            self.logger.error(f"Failed to parse surprises from {surprises_file}: {e}")
            self._stats['errors_encountered'] += 1
            return {}
    
    def aggregate_metrics(self, archives_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate metrics from multiple archive extractions.
        
        Args:
            archives_data (List[Dict[str, Any]]): List of archive data dictionaries
            
        Returns:
            Dict[str, Any]: Aggregated metrics and metadata
        """
        try:
            aggregated = {
                'total_runs': len(archives_data),
                'total_experiments': 0,
                'total_evaluations': 0,
                'successful_runs': 0,
                'failed_runs': 0,
                'experiments_by_type': {},
                'frameworks_used': set(),
                'time_range': {'start': None, 'end': None},
                'parameter_ranges': {},
                'performance_metrics': {
                    'avg_success_rate': 0.0,
                    'avg_execution_time': 0.0,
                    'avg_fitness': 0.0,
                    'avg_novelty': 0.0
                },
                'run_metadata': []
            }
            
            total_success_rate = 0.0
            total_execution_time = 0.0
            total_fitness = 0.0
            total_novelty = 0.0
            valid_runs = 0
            
            for archive_data in archives_data:
                if not archive_data:
                    continue
                
                # Extract run metadata
                summary = archive_data.get('summary', {})
                run_metadata = summary.get('run_metadata', {})
                
                # Track time range
                if run_metadata.get('start_time'):
                    if not aggregated['time_range']['start'] or run_metadata['start_time'] < aggregated['time_range']['start']:
                        aggregated['time_range']['start'] = run_metadata['start_time']
                    if not aggregated['time_range']['end'] or run_metadata['end_time'] > aggregated['time_range']['end']:
                        aggregated['time_range']['end'] = run_metadata['end_time']
                
                # Count experiments by type
                experiments = archive_data.get('experiments', [])
                for exp in experiments:
                    exp_type = exp.get('experiment_type', 'unknown')
                    aggregated['experiments_by_type'][exp_type] = aggregated['experiments_by_type'].get(exp_type, 0) + 1
                    
                    # Track frameworks
                    params = exp.get('parameters', {})
                    if 'framework' in params:
                        aggregated['frameworks_used'].add(params['framework'])
                
                # Aggregate performance metrics
                exec_stats = summary.get('execution_statistics', {})
                if exec_stats:
                    success_rate = exec_stats.get('success_rate', 0.0)
                    if success_rate > 0:
                        total_success_rate += success_rate
                        valid_runs += 1
                
                # Count experiments and evaluations
                aggregated['total_experiments'] += len(experiments)
                aggregated['total_evaluations'] += len(archive_data.get('evaluations', []))
                
                # Track run success
                if exec_stats.get('success_rate', 0) > 0:
                    aggregated['successful_runs'] += 1
                else:
                    aggregated['failed_runs'] += 1
                
                # Store run metadata
                aggregated['run_metadata'].append({
                    'run_id': run_metadata.get('run_id', 'unknown'),
                    'start_time': run_metadata.get('start_time'),
                    'end_time': run_metadata.get('end_time'),
                    'duration_seconds': run_metadata.get('duration_seconds', 0),
                    'total_experiments': exec_stats.get('total_experiments', 0),
                    'success_rate': exec_stats.get('success_rate', 0.0)
                })
            
            # Calculate averages
            if valid_runs > 0:
                aggregated['performance_metrics']['avg_success_rate'] = total_success_rate / valid_runs
            
            # Convert set to list for JSON serialization
            aggregated['frameworks_used'] = list(aggregated['frameworks_used'])
            
            self.logger.info(f"Aggregated metrics from {len(archives_data)} archives:")
            self.logger.info(f"  Total experiments: {aggregated['total_experiments']}")
            self.logger.info(f"  Total evaluations: {aggregated['total_evaluations']}")
            self.logger.info(f"  Successful runs: {aggregated['successful_runs']}")
            self.logger.info(f"  Average success rate: {aggregated['performance_metrics']['avg_success_rate']:.2f}%")
            
            return aggregated
            
        except Exception as e:
            self.logger.error(f"Failed to aggregate metrics: {e}")
            self._stats['errors_encountered'] += 1
            return {}
    
    def process_archive(self, tar_path: str) -> Optional[Dict[str, Any]]:
        """
        Process a single archive and return structured data.
        
        Args:
            tar_path (str): Path to the tar.gz archive file
            
        Returns:
            Optional[Dict[str, Any]]: Structured archive data, or None if failed
        """
        try:
            # Extract archive
            archive_dir = self.load_archive(tar_path)
            if not archive_dir:
                return None
            
            # Parse all files
            experiments = self.parse_experiments(archive_dir)
            evaluations = self.parse_evaluations(archive_dir)
            summary = self.parse_summary(archive_dir)
            execution_logs = self.parse_execution_logs(archive_dir)
            surprises = self.parse_surprises(archive_dir)
            
            # Create structured data
            archive_data = {
                'archive_path': tar_path,
                'experiments': experiments,
                'evaluations': evaluations,
                'summary': summary,
                'execution_logs': execution_logs,
                'surprises': surprises,
                'extraction_timestamp': str(Path(tar_path).stat().st_mtime)
            }
            
            # Cleanup temporary directory
            if self.config['cleanup_temp'] and archive_dir:
                try:
                    shutil.rmtree(archive_dir)
                except Exception as e:
                    self.logger.warning(f"Failed to cleanup temp directory {archive_dir}: {e}")
            
            return archive_data
            
        except Exception as e:
            self.logger.error(f"Failed to process archive {tar_path}: {e}")
            self._stats['errors_encountered'] += 1
            return None
    
    def process_multiple_archives(self, archive_paths: List[str]) -> List[Dict[str, Any]]:
        """
        Process multiple archives and return list of structured data.
        
        Args:
            archive_paths (List[str]): List of paths to tar.gz archive files
            
        Returns:
            List[Dict[str, Any]]: List of structured archive data
        """
        processed_archives = []
        
        for archive_path in archive_paths:
            self.logger.info(f"Processing archive: {archive_path}")
            archive_data = self.process_archive(archive_path)
            if archive_data:
                processed_archives.append(archive_data)
            else:
                self.logger.warning(f"Failed to process archive: {archive_path}")
        
        self.logger.info(f"Successfully processed {len(processed_archives)}/{len(archive_paths)} archives")
        
        return processed_archives
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get processing statistics.
        
        Returns:
            Dict[str, Any]: Processing statistics
        """
        return self._stats.copy()
    
    def cleanup(self):
        """Cleanup any temporary resources."""
        # This method can be extended if needed for cleanup
        pass
