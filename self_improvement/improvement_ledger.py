"""
Improvement Ledger for Layer 11

Tracks all Layer 11 activities including improvement proposals, stress tests,
applied improvements, and system health snapshots.
"""

import sqlite3
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path


class ImprovementLedger:
    """SQLite database for tracking Layer 11 activities and audit trail."""
    
    def __init__(self, db_path: str = "./improvement_ledger.db"):
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        self._init_database()
    
    def _init_database(self):
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Improvement proposals table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS improvement_proposals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    proposal_type TEXT NOT NULL,
                    target_layer INTEGER NOT NULL,
                    proposal_data TEXT NOT NULL,
                    risk_score REAL NOT NULL,
                    confidence REAL NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    rationale TEXT,
                    expected_outcome TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Stress tests table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS stress_tests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    test_type TEXT NOT NULL,
                    parameters TEXT NOT NULL,
                    outcome TEXT NOT NULL,
                    metrics_before TEXT,
                    metrics_after TEXT,
                    rollback_snapshot TEXT,
                    duration_seconds REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Applied improvements table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS applied_improvements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    proposal_id INTEGER NOT NULL,
                    applied_timestamp TEXT NOT NULL,
                    outcome TEXT NOT NULL,
                    rollback_snapshot TEXT,
                    metrics_before TEXT,
                    metrics_after TEXT,
                    governance_approval TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (proposal_id) REFERENCES improvement_proposals (id)
                )
            """)
            
            # System health snapshots table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS system_health_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    coherence_score REAL NOT NULL,
                    performance_metrics TEXT NOT NULL,
                    violation_count INTEGER DEFAULT 0,
                    layer_health TEXT NOT NULL,
                    overall_health_score REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Layer 11 activity log
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS layer11_activity_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    activity_type TEXT NOT NULL,
                    activity_data TEXT NOT NULL,
                    outcome TEXT,
                    error_message TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            self.logger.info(f"Improvement ledger initialized at {self.db_path}")
    
    def log_proposal(self, proposal_type: str, target_layer: int, 
                    proposal_data: Dict[str, Any], risk_score: float,
                    confidence: float, rationale: str = "",
                    expected_outcome: str = "") -> int:
        """Log an improvement proposal."""
        timestamp = datetime.now().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO improvement_proposals 
                (timestamp, proposal_type, target_layer, proposal_data, 
                 risk_score, confidence, rationale, expected_outcome)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (timestamp, proposal_type, target_layer, 
                  json.dumps(proposal_data), risk_score, confidence,
                  rationale, expected_outcome))
            
            proposal_id = cursor.lastrowid
            conn.commit()
            
        self.logger.info(f"Logged proposal {proposal_id}: {proposal_type} for Layer {target_layer}")
        return proposal_id
    
    def log_stress_test(self, test_type: str, parameters: Dict[str, Any],
                       outcome: str, metrics_before: Dict[str, Any] = None,
                       metrics_after: Dict[str, Any] = None,
                       rollback_snapshot: str = None,
                       duration_seconds: float = 0.0) -> int:
        """Log a stress test execution."""
        timestamp = datetime.now().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO stress_tests 
                (timestamp, test_type, parameters, outcome, metrics_before,
                 metrics_after, rollback_snapshot, duration_seconds)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (timestamp, test_type, json.dumps(parameters), outcome,
                  json.dumps(metrics_before) if metrics_before else None,
                  json.dumps(metrics_after) if metrics_after else None,
                  rollback_snapshot, duration_seconds))
            
            test_id = cursor.lastrowid
            conn.commit()
            
        self.logger.info(f"Logged stress test {test_id}: {test_type}")
        return test_id
    
    def log_applied_improvement(self, proposal_id: int, outcome: str,
                               rollback_snapshot: str = None,
                               metrics_before: Dict[str, Any] = None,
                               metrics_after: Dict[str, Any] = None,
                               governance_approval: str = None) -> int:
        """Log an applied improvement."""
        timestamp = datetime.now().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO applied_improvements 
                (proposal_id, applied_timestamp, outcome, rollback_snapshot,
                 metrics_before, metrics_after, governance_approval)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (proposal_id, timestamp, outcome, rollback_snapshot,
                  json.dumps(metrics_before) if metrics_before else None,
                  json.dumps(metrics_after) if metrics_after else None,
                  governance_approval))
            
            improvement_id = cursor.lastrowid
            conn.commit()
            
        self.logger.info(f"Logged applied improvement {improvement_id} for proposal {proposal_id}")
        return improvement_id
    
    def log_health_snapshot(self, coherence_score: float,
                           performance_metrics: Dict[str, Any],
                           violation_count: int = 0,
                           layer_health: Dict[str, Any] = None,
                           overall_health_score: float = 0.0) -> int:
        """Log a system health snapshot."""
        timestamp = datetime.now().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO system_health_snapshots 
                (timestamp, coherence_score, performance_metrics, violation_count,
                 layer_health, overall_health_score)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (timestamp, coherence_score, json.dumps(performance_metrics),
                  violation_count, json.dumps(layer_health) if layer_health else "{}",
                  overall_health_score))
            
            snapshot_id = cursor.lastrowid
            conn.commit()
            
        self.logger.info(f"Logged health snapshot {snapshot_id}")
        return snapshot_id
    
    def log_activity(self, activity_type: str, activity_data: Dict[str, Any],
                    outcome: str = None, error_message: str = None) -> int:
        """Log general Layer 11 activity."""
        timestamp = datetime.now().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO layer11_activity_log 
                (timestamp, activity_type, activity_data, outcome, error_message)
                VALUES (?, ?, ?, ?, ?)
            """, (timestamp, activity_type, json.dumps(activity_data),
                  outcome, error_message))
            
            log_id = cursor.lastrowid
            conn.commit()
            
        return log_id
    
    def get_proposals(self, status: str = None, target_layer: int = None,
                     limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve improvement proposals."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = "SELECT * FROM improvement_proposals WHERE 1=1"
            params = []
            
            if status:
                query += " AND status = ?"
                params.append(status)
            
            if target_layer:
                query += " AND target_layer = ?"
                params.append(target_layer)
            
            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            proposals = []
            for row in rows:
                proposal = dict(row)
                proposal['proposal_data'] = json.loads(proposal['proposal_data'])
                proposals.append(proposal)
            
            return proposals
    
    def get_stress_tests(self, test_type: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve stress test records."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = "SELECT * FROM stress_tests WHERE 1=1"
            params = []
            
            if test_type:
                query += " AND test_type = ?"
                params.append(test_type)
            
            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            tests = []
            for row in rows:
                test = dict(row)
                test['parameters'] = json.loads(test['parameters'])
                if test['metrics_before']:
                    test['metrics_before'] = json.loads(test['metrics_before'])
                if test['metrics_after']:
                    test['metrics_after'] = json.loads(test['metrics_after'])
                tests.append(test)
            
            return tests
    
    def get_health_snapshots(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve system health snapshots."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM system_health_snapshots 
                ORDER BY created_at DESC LIMIT ?
            """, (limit,))
            
            rows = cursor.fetchall()
            
            snapshots = []
            for row in rows:
                snapshot = dict(row)
                snapshot['performance_metrics'] = json.loads(snapshot['performance_metrics'])
                snapshot['layer_health'] = json.loads(snapshot['layer_health'])
                snapshots.append(snapshot)
            
            return snapshots
    
    def update_proposal_status(self, proposal_id: int, status: str):
        """Update proposal status."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE improvement_proposals 
                SET status = ? 
                WHERE id = ?
            """, (status, proposal_id))
            conn.commit()
            
        self.logger.info(f"Updated proposal {proposal_id} status to {status}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get Layer 11 activity statistics."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            stats = {}
            
            # Proposal statistics
            cursor.execute("SELECT COUNT(*) FROM improvement_proposals")
            stats['total_proposals'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM improvement_proposals WHERE status = 'applied'")
            stats['applied_proposals'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM improvement_proposals WHERE status = 'rejected'")
            stats['rejected_proposals'] = cursor.fetchone()[0]
            
            # Stress test statistics
            cursor.execute("SELECT COUNT(*) FROM stress_tests")
            stats['total_stress_tests'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM stress_tests WHERE outcome = 'passed'")
            stats['passed_stress_tests'] = cursor.fetchone()[0]
            
            # Health snapshot statistics
            cursor.execute("SELECT COUNT(*) FROM system_health_snapshots")
            stats['total_health_snapshots'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT AVG(coherence_score) FROM system_health_snapshots")
            avg_coherence = cursor.fetchone()[0]
            stats['avg_coherence_score'] = avg_coherence if avg_coherence else 0.0
            
            return stats
    
    def export_data(self, table_name: str = None, format: str = 'json') -> str:
        """Export ledger data."""
        if table_name:
            tables = [table_name]
        else:
            tables = ['improvement_proposals', 'stress_tests', 'applied_improvements',
                     'system_health_snapshots', 'layer11_activity_log']
        
        export_data = {}
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            for table in tables:
                cursor.execute(f"SELECT * FROM {table}")
                rows = cursor.fetchall()
                
                table_data = []
                for row in rows:
                    row_dict = dict(row)
                    # Parse JSON fields
                    for key, value in row_dict.items():
                        if isinstance(value, str) and value.startswith('{'):
                            try:
                                row_dict[key] = json.loads(value)
                            except json.JSONDecodeError:
                                pass
                    table_data.append(row_dict)
                
                export_data[table] = table_data
        
        if format == 'json':
            return json.dumps(export_data, indent=2, default=str)
        else:
            return str(export_data)
