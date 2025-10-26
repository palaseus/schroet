"""
MetricsDatabase Module for Layer 5 Observation & Meta-Metrics

This module provides SQLite-based persistence for all observation metrics,
including experiments, system metrics, scheduler stats, resource usage,
and detected anomalies. Features configurable retention policies and
efficient time-series queries.

Key Features:
- SQLite database with normalized schema
- Indexed timestamp columns for efficient time-series queries
- JSON columns for flexible context storage
- Configurable retention policies (days/count based)
- Automatic cleanup and maintenance
- Thread-safe operations
"""

import sqlite3
import json
import threading
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple, Union
from pathlib import Path


class MetricsDatabase:
    """
    SQLite-based database for storing and querying observation metrics.
    
    Provides persistent storage for experiments, system metrics, scheduler
    statistics, resource usage, and anomalies with configurable retention
    policies and efficient time-series queries.
    """
    
    def __init__(self, db_path: str = 'observation_metrics.db', config: Optional[Dict[str, Any]] = None):
        """
        Initialize the MetricsDatabase.
        
        Args:
            db_path (str): Path to SQLite database file
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.db_path = db_path
        self.config = config or {}
        
        # Default configuration
        self.default_config = {
            'retention_days': 30,
            'retention_count': 10000,
            'cleanup_interval_hours': 24,
            'enable_cleanup': True,
            'vacuum_on_cleanup': True,
            'connection_timeout': 30.0,
            'journal_mode': 'WAL',  # Write-Ahead Logging for better concurrency
            'synchronous': 'NORMAL'
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Thread safety
        self._lock = threading.RLock()
        self._connection = None
        self._last_cleanup = 0
        
        # Initialize database
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database connection and create tables."""
        try:
            self._connect()
            self._create_tables()
            self._create_indexes()
            
            # Perform initial cleanup if needed
            if self.config['enable_cleanup']:
                self._cleanup_old_data()
                
        except Exception as e:
            raise RuntimeError(f"Failed to initialize metrics database: {e}")
    
    def _connect(self):
        """Establish database connection with proper settings."""
        try:
            self._connection = sqlite3.connect(
                self.db_path,
                timeout=self.config['connection_timeout'],
                check_same_thread=False
            )
            
            # Enable foreign keys
            self._connection.execute("PRAGMA foreign_keys = ON")
            
            # Set journal mode for better concurrency
            self._connection.execute(f"PRAGMA journal_mode = {self.config['journal_mode']}")
            
            # Set synchronous mode
            self._connection.execute(f"PRAGMA synchronous = {self.config['synchronous']}")
            
            # Enable WAL mode for better performance
            self._connection.execute("PRAGMA wal_autocheckpoint = 1000")
            
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to connect to database: {e}")
    
    def _create_tables(self):
        """Create all required tables."""
        with self._lock:
            cursor = self._connection.cursor()
            
            # Experiments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS experiments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    experiment_id TEXT NOT NULL UNIQUE,
                    experiment_type TEXT NOT NULL,
                    timestamp REAL NOT NULL,
                    status TEXT NOT NULL,
                    execution_time REAL,
                    fitness_score REAL,
                    novelty_score REAL,
                    parent_experiment_id TEXT,
                    mutation_type TEXT,
                    parameters TEXT,  -- JSON
                    metadata TEXT,    -- JSON
                    created_at REAL DEFAULT (julianday('now'))
                )
            """)
            
            # System metrics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS system_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    metric_name TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    metric_type TEXT DEFAULT 'gauge',
                    context TEXT,  -- JSON
                    created_at REAL DEFAULT (julianday('now'))
                )
            """)
            
            # Scheduler stats table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS scheduler_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    pending_jobs INTEGER NOT NULL,
                    running_jobs INTEGER NOT NULL,
                    completed_jobs INTEGER NOT NULL,
                    failed_jobs INTEGER NOT NULL,
                    cancelled_jobs INTEGER NOT NULL,
                    avg_execution_time REAL,
                    avg_queue_time REAL,
                    scheduler_runs INTEGER,
                    execution_mode TEXT,
                    priority_strategy TEXT,
                    context TEXT,  -- JSON
                    created_at REAL DEFAULT (julianday('now'))
                )
            """)
            
            # Resource usage table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS resource_usage (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    cpu_percent REAL NOT NULL,
                    memory_mb REAL NOT NULL,
                    active_jobs INTEGER NOT NULL,
                    max_memory_mb REAL,
                    max_cpu_percent REAL,
                    context TEXT,  -- JSON
                    created_at REAL DEFAULT (julianday('now'))
                )
            """)
            
            # Anomalies table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS anomalies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    anomaly_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    description TEXT NOT NULL,
                    metric_name TEXT,
                    metric_value REAL,
                    threshold_value REAL,
                    context TEXT,  -- JSON
                    resolved BOOLEAN DEFAULT FALSE,
                    resolved_at REAL,
                    created_at REAL DEFAULT (julianday('now'))
                )
            """)
            
            # Mutation effectiveness table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS mutation_effectiveness (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    parent_experiment_id TEXT NOT NULL,
                    child_experiment_id TEXT NOT NULL,
                    mutation_type TEXT NOT NULL,
                    parent_fitness REAL,
                    child_fitness REAL,
                    fitness_delta REAL,
                    parent_novelty REAL,
                    child_novelty REAL,
                    novelty_delta REAL,
                    success BOOLEAN NOT NULL,
                    context TEXT,  -- JSON
                    created_at REAL DEFAULT (julianday('now'))
                )
            """)
            
            self._connection.commit()
    
    def _create_indexes(self):
        """Create indexes for efficient queries."""
        with self._lock:
            cursor = self._connection.cursor()
            
            # Timestamp indexes for time-series queries
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_experiments_timestamp ON experiments(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_experiments_type ON experiments(experiment_type)",
                "CREATE INDEX IF NOT EXISTS idx_experiments_status ON experiments(status)",
                "CREATE INDEX IF NOT EXISTS idx_system_metrics_timestamp ON system_metrics(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_system_metrics_name ON system_metrics(metric_name)",
                "CREATE INDEX IF NOT EXISTS idx_scheduler_stats_timestamp ON scheduler_stats(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_resource_usage_timestamp ON resource_usage(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_anomalies_timestamp ON anomalies(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_anomalies_type ON anomalies(anomaly_type)",
                "CREATE INDEX IF NOT EXISTS idx_anomalies_severity ON anomalies(severity)",
                "CREATE INDEX IF NOT EXISTS idx_mutation_effectiveness_timestamp ON mutation_effectiveness(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_mutation_effectiveness_type ON mutation_effectiveness(mutation_type)"
            ]
            
            for index_sql in indexes:
                cursor.execute(index_sql)
            
            self._connection.commit()
    
    def insert_experiment(self, experiment_id: str, experiment_type: str, 
                         timestamp: float, status: str, execution_time: Optional[float] = None,
                         fitness_score: Optional[float] = None, novelty_score: Optional[float] = None,
                         parent_experiment_id: Optional[str] = None, mutation_type: Optional[str] = None,
                         parameters: Optional[Dict[str, Any]] = None, metadata: Optional[Dict[str, Any]] = None):
        """
        Insert experiment data.
        
        Args:
            experiment_id (str): Unique experiment identifier
            experiment_type (str): Type of experiment (neural_network, agent, simulation)
            timestamp (float): Unix timestamp
            status (str): Experiment status (PENDING, RUNNING, COMPLETED, FAILED, CANCELLED)
            execution_time (float, optional): Execution time in seconds
            fitness_score (float, optional): Fitness score from evaluation
            novelty_score (float, optional): Novelty score from evaluation
            parent_experiment_id (str, optional): Parent experiment for mutations
            mutation_type (str, optional): Type of mutation applied
            parameters (Dict[str, Any], optional): Experiment parameters
            metadata (Dict[str, Any], optional): Additional metadata
        """
        with self._lock:
            cursor = self._connection.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO experiments 
                (experiment_id, experiment_type, timestamp, status, execution_time,
                 fitness_score, novelty_score, parent_experiment_id, mutation_type,
                 parameters, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                experiment_id, experiment_type, timestamp, status, execution_time,
                fitness_score, novelty_score, parent_experiment_id, mutation_type,
                json.dumps(parameters) if parameters else None,
                json.dumps(metadata) if metadata else None
            ))
            
            self._connection.commit()
    
    def insert_system_metric(self, timestamp: float, metric_name: str, metric_value: float,
                           metric_type: str = 'gauge', context: Optional[Dict[str, Any]] = None):
        """
        Insert system metric data.
        
        Args:
            timestamp (float): Unix timestamp
            metric_name (str): Name of the metric
            metric_value (float): Metric value
            metric_type (str): Type of metric (gauge, counter, histogram)
            context (Dict[str, Any], optional): Additional context
        """
        with self._lock:
            cursor = self._connection.cursor()
            
            cursor.execute("""
                INSERT INTO system_metrics (timestamp, metric_name, metric_value, metric_type, context)
                VALUES (?, ?, ?, ?, ?)
            """, (
                timestamp, metric_name, metric_value, metric_type,
                json.dumps(context) if context else None
            ))
            
            self._connection.commit()
    
    def insert_scheduler_stats(self, timestamp: float, pending_jobs: int, running_jobs: int,
                             completed_jobs: int, failed_jobs: int, cancelled_jobs: int,
                             avg_execution_time: Optional[float] = None, avg_queue_time: Optional[float] = None,
                             scheduler_runs: Optional[int] = None, execution_mode: Optional[str] = None,
                             priority_strategy: Optional[str] = None, context: Optional[Dict[str, Any]] = None):
        """
        Insert scheduler statistics.
        
        Args:
            timestamp (float): Unix timestamp
            pending_jobs (int): Number of pending jobs
            running_jobs (int): Number of running jobs
            completed_jobs (int): Number of completed jobs
            failed_jobs (int): Number of failed jobs
            cancelled_jobs (int): Number of cancelled jobs
            avg_execution_time (float, optional): Average execution time
            avg_queue_time (float, optional): Average queue time
            scheduler_runs (int, optional): Number of scheduler runs
            execution_mode (str, optional): Execution mode
            priority_strategy (str, optional): Priority strategy
            context (Dict[str, Any], optional): Additional context
        """
        with self._lock:
            cursor = self._connection.cursor()
            
            cursor.execute("""
                INSERT INTO scheduler_stats 
                (timestamp, pending_jobs, running_jobs, completed_jobs, failed_jobs, cancelled_jobs,
                 avg_execution_time, avg_queue_time, scheduler_runs, execution_mode, priority_strategy, context)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                timestamp, pending_jobs, running_jobs, completed_jobs, failed_jobs, cancelled_jobs,
                avg_execution_time, avg_queue_time, scheduler_runs, execution_mode, priority_strategy,
                json.dumps(context) if context else None
            ))
            
            self._connection.commit()
    
    def insert_resource_usage(self, timestamp: float, cpu_percent: float, memory_mb: float,
                            active_jobs: int, max_memory_mb: Optional[float] = None,
                            max_cpu_percent: Optional[float] = None, context: Optional[Dict[str, Any]] = None):
        """
        Insert resource usage data.
        
        Args:
            timestamp (float): Unix timestamp
            cpu_percent (float): CPU usage percentage
            memory_mb (float): Memory usage in MB
            active_jobs (int): Number of active jobs
            max_memory_mb (float, optional): Maximum memory limit
            max_cpu_percent (float, optional): Maximum CPU limit
            context (Dict[str, Any], optional): Additional context
        """
        with self._lock:
            cursor = self._connection.cursor()
            
            cursor.execute("""
                INSERT INTO resource_usage 
                (timestamp, cpu_percent, memory_mb, active_jobs, max_memory_mb, max_cpu_percent, context)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                timestamp, cpu_percent, memory_mb, active_jobs, max_memory_mb, max_cpu_percent,
                json.dumps(context) if context else None
            ))
            
            self._connection.commit()
    
    def insert_anomaly(self, timestamp: float, anomaly_type: str, severity: str,
                      description: str, metric_name: Optional[str] = None,
                      metric_value: Optional[float] = None, threshold_value: Optional[float] = None,
                      context: Optional[Dict[str, Any]] = None):
        """
        Insert detected anomaly.
        
        Args:
            timestamp (float): Unix timestamp
            anomaly_type (str): Type of anomaly
            severity (str): Severity level (LOW, MEDIUM, HIGH, CRITICAL)
            description (str): Description of the anomaly
            metric_name (str, optional): Name of the metric that triggered anomaly
            metric_value (float, optional): Value that triggered anomaly
            threshold_value (float, optional): Threshold that was exceeded
            context (Dict[str, Any], optional): Additional context
        """
        with self._lock:
            cursor = self._connection.cursor()
            
            cursor.execute("""
                INSERT INTO anomalies 
                (timestamp, anomaly_type, severity, description, metric_name, metric_value, threshold_value, context)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                timestamp, anomaly_type, severity, description, metric_name, metric_value, threshold_value,
                json.dumps(context) if context else None
            ))
            
            self._connection.commit()
    
    def insert_mutation_effectiveness(self, timestamp: float, parent_experiment_id: str,
                                   child_experiment_id: str, mutation_type: str,
                                   parent_fitness: Optional[float], child_fitness: Optional[float],
                                   parent_novelty: Optional[float], child_novelty: Optional[float],
                                   success: bool, context: Optional[Dict[str, Any]] = None):
        """
        Insert mutation effectiveness data.
        
        Args:
            timestamp (float): Unix timestamp
            parent_experiment_id (str): Parent experiment ID
            child_experiment_id (str): Child experiment ID
            mutation_type (str): Type of mutation
            parent_fitness (float, optional): Parent fitness score
            child_fitness (float, optional): Child fitness score
            parent_novelty (float, optional): Parent novelty score
            child_novelty (float, optional): Child novelty score
            success (bool): Whether mutation was successful
            context (Dict[str, Any], optional): Additional context
        """
        with self._lock:
            cursor = self._connection.cursor()
            
            fitness_delta = (child_fitness - parent_fitness) if (child_fitness is not None and parent_fitness is not None) else None
            novelty_delta = (child_novelty - parent_novelty) if (child_novelty is not None and parent_novelty is not None) else None
            
            cursor.execute("""
                INSERT INTO mutation_effectiveness 
                (timestamp, parent_experiment_id, child_experiment_id, mutation_type,
                 parent_fitness, child_fitness, fitness_delta, parent_novelty, child_novelty, novelty_delta,
                 success, context)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                timestamp, parent_experiment_id, child_experiment_id, mutation_type,
                parent_fitness, child_fitness, fitness_delta, parent_novelty, child_novelty, novelty_delta,
                success, json.dumps(context) if context else None
            ))
            
            self._connection.commit()
    
    def query_experiments(self, start_time: Optional[float] = None, end_time: Optional[float] = None,
                         experiment_type: Optional[str] = None, status: Optional[str] = None,
                         limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Query experiments with optional filters.
        
        Args:
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            experiment_type (str, optional): Experiment type filter
            status (str, optional): Status filter
            limit (int, optional): Maximum number of results
            
        Returns:
            List[Dict[str, Any]]: List of experiment records
        """
        with self._lock:
            cursor = self._connection.cursor()
            
            query = "SELECT * FROM experiments WHERE 1=1"
            params = []
            
            if start_time is not None:
                query += " AND timestamp >= ?"
                params.append(start_time)
            
            if end_time is not None:
                query += " AND timestamp <= ?"
                params.append(end_time)
            
            if experiment_type is not None:
                query += " AND experiment_type = ?"
                params.append(experiment_type)
            
            if status is not None:
                query += " AND status = ?"
                params.append(status)
            
            query += " ORDER BY timestamp DESC"
            
            if limit is not None:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor.execute(query, params)
            columns = [description[0] for description in cursor.description]
            
            results = []
            for row in cursor.fetchall():
                record = dict(zip(columns, row))
                # Parse JSON fields
                if record['parameters']:
                    record['parameters'] = json.loads(record['parameters'])
                if record['metadata']:
                    record['metadata'] = json.loads(record['metadata'])
                results.append(record)
            
            return results
    
    def query_time_series(self, table: str, metric_name: Optional[str] = None,
                         start_time: Optional[float] = None, end_time: Optional[float] = None,
                         aggregation: str = 'none', window_size: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Query time-series data with optional aggregation.
        
        Args:
            table (str): Table name to query
            metric_name (str, optional): Metric name filter (for system_metrics)
            start_time (float, optional): Start timestamp filter
            end_time (float, optional): End timestamp filter
            aggregation (str): Aggregation type (none, avg, sum, min, max, count)
            window_size (int, optional): Window size for aggregation in seconds
            
        Returns:
            List[Dict[str, Any]]: List of time-series records
        """
        with self._lock:
            cursor = self._connection.cursor()
            
            # Build base query
            if table == 'system_metrics':
                query = "SELECT timestamp, metric_name, metric_value FROM system_metrics WHERE 1=1"
                params = []
                
                if metric_name is not None:
                    query += " AND metric_name = ?"
                    params.append(metric_name)
            else:
                query = f"SELECT timestamp, * FROM {table} WHERE 1=1"
                params = []
            
            if start_time is not None:
                query += " AND timestamp >= ?"
                params.append(start_time)
            
            if end_time is not None:
                query += " AND timestamp <= ?"
                params.append(end_time)
            
            # Apply aggregation if requested
            if aggregation != 'none' and window_size is not None:
                if table == 'system_metrics':
                    query = f"""
                        SELECT 
                            CAST(timestamp / {window_size} AS INTEGER) * {window_size} as window_start,
                            metric_name,
                            {aggregation.upper()}(metric_value) as aggregated_value,
                            COUNT(*) as sample_count
                        FROM system_metrics 
                        WHERE 1=1
                    """
                    params = []  # Reset params for aggregation query
                    if metric_name is not None:
                        query += " AND metric_name = ?"
                        params.append(metric_name)
                    if start_time is not None:
                        query += " AND timestamp >= ?"
                        params.append(start_time)
                    if end_time is not None:
                        query += " AND timestamp <= ?"
                        params.append(end_time)
                    
                    query += f" GROUP BY window_start, metric_name ORDER BY window_start"
                else:
                    # For other tables, use timestamp-based windows
                    query = f"""
                        SELECT 
                            CAST(timestamp / {window_size} AS INTEGER) * {window_size} as window_start,
                            {aggregation.upper()}(*) as aggregated_value,
                            COUNT(*) as sample_count
                        FROM {table} 
                        WHERE 1=1
                    """
                    params = []  # Reset params for aggregation query
                    if start_time is not None:
                        query += " AND timestamp >= ?"
                        params.append(start_time)
                    if end_time is not None:
                        query += " AND timestamp <= ?"
                        params.append(end_time)
                    
                    query += f" GROUP BY window_start ORDER BY window_start"
            else:
                query += " ORDER BY timestamp"
            
            cursor.execute(query, params)
            columns = [description[0] for description in cursor.description]
            
            results = []
            for row in cursor.fetchall():
                record = dict(zip(columns, row))
                results.append(record)
            
            return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get database statistics.
        
        Returns:
            Dict[str, Any]: Database statistics
        """
        with self._lock:
            cursor = self._connection.cursor()
            
            stats = {}
            
            # Table counts
            tables = ['experiments', 'system_metrics', 'scheduler_stats', 'resource_usage', 'anomalies', 'mutation_effectiveness']
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                stats[f'{table}_count'] = cursor.fetchone()[0]
            
            # Database size
            cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
            stats['database_size_bytes'] = cursor.fetchone()[0]
            
            # Time range
            cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM experiments")
            result = cursor.fetchone()
            if result[0] and result[1]:
                stats['time_range'] = {
                    'start': result[0],
                    'end': result[1],
                    'duration_days': (result[1] - result[0]) / 86400
                }
            
            return stats
    
    def _cleanup_old_data(self):
        """Clean up old data based on retention policy."""
        if not self.config['enable_cleanup']:
            return
        
        current_time = time.time()
        
        # Check if cleanup is needed
        if current_time - self._last_cleanup < self.config['cleanup_interval_hours'] * 3600:
            return
        
        with self._lock:
            cursor = self._connection.cursor()
            
            # Calculate cutoff time based on retention policy
            cutoff_days = self.config['retention_days']
            cutoff_time = current_time - (cutoff_days * 86400)
            
            # Clean up old records
            tables_cleanup = [
                ('experiments', 'timestamp'),
                ('system_metrics', 'timestamp'),
                ('scheduler_stats', 'timestamp'),
                ('resource_usage', 'timestamp'),
                ('anomalies', 'timestamp'),
                ('mutation_effectiveness', 'timestamp')
            ]
            
            total_deleted = 0
            for table, timestamp_col in tables_cleanup:
                cursor.execute(f"DELETE FROM {table} WHERE {timestamp_col} < ?", (cutoff_time,))
                deleted_count = cursor.rowcount
                total_deleted += deleted_count
            
            # Also clean up by count if specified
            if self.config['retention_count']:
                for table, _ in tables_cleanup:
                    cursor.execute(f"""
                        DELETE FROM {table} WHERE id IN (
                            SELECT id FROM {table} ORDER BY timestamp DESC 
                            LIMIT -1 OFFSET {self.config['retention_count']}
                        )
                    """)
                    total_deleted += cursor.rowcount
            
            self._connection.commit()
            
            # Vacuum database if requested
            if self.config['vacuum_on_cleanup'] and total_deleted > 0:
                cursor.execute("VACUUM")
                self._connection.commit()
            
            self._last_cleanup = current_time
    
    def close(self):
        """Close database connection."""
        with self._lock:
            if self._connection:
                self._connection.close()
                self._connection = None
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
