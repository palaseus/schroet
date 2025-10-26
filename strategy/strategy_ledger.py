"""
Strategy Ledger Module for Layer 8: Strategic Meta-Synthesis Engine

This module provides persistent audit trail functionality for strategic decisions,
enabling traceability, rollback capabilities, and historical analysis of meta-policy
evolution.

Key Features:
- SQLite-based persistence for reliability and querying
- Complete audit trail from insight → strategy → outcome
- Version control for strategy evolution tracking
- Rollback capability with before/after snapshots
- Query interface for historical analysis
"""

import os
import json
import sqlite3
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from pathlib import Path


class StrategyLedger:
    """
    SQLite-based ledger for tracking strategic decisions and their outcomes.
    
    Provides persistent storage, versioning, and rollback capabilities for
    all strategic decisions made by Layer 8.
    """
    
    def __init__(self, db_path: str = "./strategy_ledger.db"):
        """
        Initialize the Strategy Ledger.
        
        Args:
            db_path (str): Path to SQLite database file
        """
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        
        # Initialize database
        self._initialize_database()
        
        self.logger.info(f"StrategyLedger initialized with database: {db_path}")
    
    def _initialize_database(self):
        """Initialize SQLite database with required tables."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Strategies table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS strategies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    description TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    evidence_json TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'proposed',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Simulations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS simulations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    strategy_id INTEGER NOT NULL,
                    simulation_type TEXT NOT NULL,
                    predicted_outcomes_json TEXT NOT NULL,
                    confidence_interval_json TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (strategy_id) REFERENCES strategies (id)
                )
            """)
            
            # Policy changes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS policy_changes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    strategy_id INTEGER NOT NULL,
                    layer TEXT NOT NULL,
                    parameter TEXT NOT NULL,
                    old_value TEXT NOT NULL,
                    new_value TEXT NOT NULL,
                    rationale TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (strategy_id) REFERENCES strategies (id)
                )
            """)
            
            # Outcomes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS outcomes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    strategy_id INTEGER NOT NULL,
                    actual_performance_json TEXT NOT NULL,
                    evaluation_timestamp TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (strategy_id) REFERENCES strategies (id)
                )
            """)
            
            # Versions table for rollback capability
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS versions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    strategy_id INTEGER NOT NULL,
                    version_number INTEGER NOT NULL,
                    config_snapshot_json TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (strategy_id) REFERENCES strategies (id)
                )
            """)
            
            # Create indexes for better query performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_strategies_timestamp ON strategies (timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_strategies_status ON strategies (status)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_simulations_strategy_id ON simulations (strategy_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_policy_changes_strategy_id ON policy_changes (strategy_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_outcomes_strategy_id ON outcomes (strategy_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_versions_strategy_id ON versions (strategy_id)")
            
            conn.commit()
    
    def record_strategy(self, description: str, confidence: float, 
                       evidence: Dict[str, Any], status: str = "proposed") -> int:
        """
        Record a strategic decision in the ledger.
        
        Args:
            description (str): Human-readable description of the strategy
            confidence (float): Confidence score (0.0-1.0)
            evidence (Dict[str, Any]): Supporting evidence for the strategy
            status (str): Strategy status (proposed, approved, applied, rejected)
            
        Returns:
            int: Strategy ID for future reference
        """
        timestamp = datetime.now().isoformat()
        evidence_json = json.dumps(evidence)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO strategies (timestamp, description, confidence, evidence_json, status)
                VALUES (?, ?, ?, ?, ?)
            """, (timestamp, description, confidence, evidence_json, status))
            
            strategy_id = cursor.lastrowid
            conn.commit()
        
        self.logger.info(f"Recorded strategy {strategy_id}: {description} (confidence: {confidence:.3f})")
        return strategy_id
    
    def record_simulation(self, strategy_id: int, simulation_type: str,
                         predicted_outcomes: Dict[str, Any],
                         confidence_interval: Dict[str, Any]) -> int:
        """
        Record simulation results for a strategy.
        
        Args:
            strategy_id (int): ID of the strategy being simulated
            simulation_type (str): Type of simulation (heuristic, monte_carlo)
            predicted_outcomes (Dict[str, Any]): Predicted performance outcomes
            confidence_interval (Dict[str, Any]): Confidence interval data
            
        Returns:
            int: Simulation ID
        """
        predicted_json = json.dumps(predicted_outcomes)
        confidence_json = json.dumps(confidence_interval)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO simulations (strategy_id, simulation_type, predicted_outcomes_json, confidence_interval_json)
                VALUES (?, ?, ?, ?)
            """, (strategy_id, simulation_type, predicted_json, confidence_json))
            
            simulation_id = cursor.lastrowid
            conn.commit()
        
        self.logger.info(f"Recorded simulation {simulation_id} for strategy {strategy_id}")
        return simulation_id
    
    def record_policy_change(self, strategy_id: int, layer: str, parameter: str,
                            old_value: Any, new_value: Any, rationale: str) -> int:
        """
        Record a policy change made by a strategy.
        
        Args:
            strategy_id (int): ID of the strategy making the change
            layer (str): Layer being modified (layer2, layer3, layer5, etc.)
            parameter (str): Parameter being changed
            old_value (Any): Previous value
            new_value (Any): New value
            rationale (str): Explanation for the change
            
        Returns:
            int: Policy change ID
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO policy_changes (strategy_id, layer, parameter, old_value, new_value, rationale)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (strategy_id, layer, parameter, str(old_value), str(new_value), rationale))
            
            change_id = cursor.lastrowid
            conn.commit()
        
        self.logger.info(f"Recorded policy change {change_id}: {layer}.{parameter} = {new_value}")
        return change_id
    
    def record_outcome(self, strategy_id: int, actual_performance: Dict[str, Any],
                      evaluation_timestamp: str) -> int:
        """
        Record actual performance outcomes for a strategy.
        
        Args:
            strategy_id (int): ID of the strategy
            actual_performance (Dict[str, Any]): Actual performance metrics
            evaluation_timestamp (str): When the evaluation was performed
            
        Returns:
            int: Outcome ID
        """
        performance_json = json.dumps(actual_performance)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO outcomes (strategy_id, actual_performance_json, evaluation_timestamp)
                VALUES (?, ?, ?)
            """, (strategy_id, performance_json, evaluation_timestamp))
            
            outcome_id = cursor.lastrowid
            conn.commit()
        
        self.logger.info(f"Recorded outcome {outcome_id} for strategy {strategy_id}")
        return outcome_id
    
    def save_config_snapshot(self, strategy_id: int, config_snapshot: Dict[str, Any]) -> int:
        """
        Save a configuration snapshot for rollback purposes.
        
        Args:
            strategy_id (int): ID of the strategy
            config_snapshot (Dict[str, Any]): Complete configuration state
            
        Returns:
            int: Version ID
        """
        config_json = json.dumps(config_snapshot)
        
        # Get next version number for this strategy
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COALESCE(MAX(version_number), 0) + 1 
                FROM versions 
                WHERE strategy_id = ?
            """, (strategy_id,))
            
            version_number = cursor.fetchone()[0]
            
            cursor.execute("""
                INSERT INTO versions (strategy_id, version_number, config_snapshot_json)
                VALUES (?, ?, ?)
            """, (strategy_id, version_number, config_json))
            
            version_id = cursor.lastrowid
            conn.commit()
        
        self.logger.info(f"Saved config snapshot version {version_number} for strategy {strategy_id}")
        return version_id
    
    def query_strategies(self, status: Optional[str] = None, 
                        min_confidence: Optional[float] = None,
                        limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Query strategies from the ledger.
        
        Args:
            status (str, optional): Filter by status
            min_confidence (float, optional): Minimum confidence threshold
            limit (int, optional): Maximum number of results
            
        Returns:
            List[Dict[str, Any]]: List of strategy records
        """
        query = "SELECT * FROM strategies WHERE 1=1"
        params = []
        
        if status:
            query += " AND status = ?"
            params.append(status)
        
        if min_confidence is not None:
            query += " AND confidence >= ?"
            params.append(min_confidence)
        
        query += " ORDER BY timestamp DESC"
        
        if limit:
            query += " LIMIT ?"
            params.append(limit)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            
            strategies = []
            for row in cursor.fetchall():
                strategy = dict(row)
                strategy['evidence'] = json.loads(strategy['evidence_json'])
                del strategy['evidence_json']
                strategies.append(strategy)
        
        return strategies
    
    def get_strategy_outcomes(self, strategy_id: int) -> Dict[str, Any]:
        """
        Get all outcomes for a specific strategy.
        
        Args:
            strategy_id (int): Strategy ID
            
        Returns:
            Dict[str, Any]: Strategy with all related data
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get strategy
            cursor.execute("SELECT * FROM strategies WHERE id = ?", (strategy_id,))
            strategy_row = cursor.fetchone()
            
            if not strategy_row:
                return {}
            
            strategy = dict(strategy_row)
            strategy['evidence'] = json.loads(strategy['evidence_json'])
            del strategy['evidence_json']
            
            # Get simulations
            cursor.execute("SELECT * FROM simulations WHERE strategy_id = ?", (strategy_id,))
            simulations = []
            for row in cursor.fetchall():
                sim = dict(row)
                sim['predicted_outcomes'] = json.loads(sim['predicted_outcomes_json'])
                sim['confidence_interval'] = json.loads(sim['confidence_interval_json'])
                del sim['predicted_outcomes_json']
                del sim['confidence_interval_json']
                simulations.append(sim)
            
            strategy['simulations'] = simulations
            
            # Get policy changes
            cursor.execute("SELECT * FROM policy_changes WHERE strategy_id = ?", (strategy_id,))
            policy_changes = [dict(row) for row in cursor.fetchall()]
            strategy['policy_changes'] = policy_changes
            
            # Get outcomes
            cursor.execute("SELECT * FROM outcomes WHERE strategy_id = ?", (strategy_id,))
            outcomes = []
            for row in cursor.fetchall():
                outcome = dict(row)
                outcome['actual_performance'] = json.loads(outcome['actual_performance_json'])
                del outcome['actual_performance_json']
                outcomes.append(outcome)
            
            strategy['outcomes'] = outcomes
            
            # Get versions
            cursor.execute("SELECT * FROM versions WHERE strategy_id = ? ORDER BY version_number", (strategy_id,))
            versions = []
            for row in cursor.fetchall():
                version = dict(row)
                version['config_snapshot'] = json.loads(version['config_snapshot_json'])
                del version['config_snapshot_json']
                versions.append(version)
            
            strategy['versions'] = versions
        
        return strategy
    
    def rollback_to_version(self, strategy_id: int, version_number: int) -> Dict[str, Any]:
        """
        Rollback to a specific version of a strategy.
        
        Args:
            strategy_id (int): Strategy ID
            version_number (int): Version number to rollback to
            
        Returns:
            Dict[str, Any]: Configuration snapshot for the version
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT config_snapshot_json FROM versions 
                WHERE strategy_id = ? AND version_number = ?
            """, (strategy_id, version_number))
            
            row = cursor.fetchone()
            if not row:
                raise ValueError(f"Version {version_number} not found for strategy {strategy_id}")
            
            config_snapshot = json.loads(row['config_snapshot_json'])
        
        self.logger.info(f"Rolled back strategy {strategy_id} to version {version_number}")
        return config_snapshot
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get ledger statistics.
        
        Returns:
            Dict[str, Any]: Statistics about the ledger
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Count strategies by status
            cursor.execute("SELECT status, COUNT(*) FROM strategies GROUP BY status")
            status_counts = dict(cursor.fetchall())
            
            # Count total strategies
            cursor.execute("SELECT COUNT(*) FROM strategies")
            total_strategies = cursor.fetchone()[0]
            
            # Count simulations
            cursor.execute("SELECT COUNT(*) FROM simulations")
            total_simulations = cursor.fetchone()[0]
            
            # Count policy changes
            cursor.execute("SELECT COUNT(*) FROM policy_changes")
            total_policy_changes = cursor.fetchone()[0]
            
            # Count outcomes
            cursor.execute("SELECT COUNT(*) FROM outcomes")
            total_outcomes = cursor.fetchone()[0]
            
            # Average confidence
            cursor.execute("SELECT AVG(confidence) FROM strategies")
            avg_confidence = cursor.fetchone()[0] or 0.0
            
            # Recent activity (last 7 days)
            cursor.execute("""
                SELECT COUNT(*) FROM strategies 
                WHERE datetime(timestamp) > datetime('now', '-7 days')
            """)
            recent_strategies = cursor.fetchone()[0]
        
        return {
            'total_strategies': total_strategies,
            'status_counts': status_counts,
            'total_simulations': total_simulations,
            'total_policy_changes': total_policy_changes,
            'total_outcomes': total_outcomes,
            'average_confidence': avg_confidence,
            'recent_strategies_7_days': recent_strategies
        }
    
    def close(self):
        """Close the database connection."""
        # SQLite connections are automatically closed when the context exits
        self.logger.info("StrategyLedger closed")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
