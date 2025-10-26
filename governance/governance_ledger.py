"""
Governance Ledger Module for Layer 10: Meta-Cognitive Governance Layer

This module provides immutable append-only audit logging for all governance actions,
including audits, arbitration decisions, coherence snapshots, and constitutional violations.

Key Features:
- SQLite-based persistent storage with immutable audit trail
- Structured logging for all governance operations
- Query interface for audit history and reporting
- Export functionality for external review and analysis
"""

import os
import sqlite3
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime


class GovernanceLedger:
    """
    Immutable append-only audit log for Layer 10 governance operations.
    
    Provides persistent storage for all governance actions including audits,
    arbitration decisions, coherence snapshots, and constitutional violations.
    """
    
    def __init__(self, db_path: str = "./governance_ledger.db"):
        """
        Initialize the Governance Ledger.
        
        Args:
            db_path (str): Path to SQLite database file
        """
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        
        # Ensure directory exists (skip for in-memory databases)
        if db_path != ':memory:':
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        
        # Initialize database
        self._initialize_database()
        
        self.logger.info(f"GovernanceLedger initialized with database: {db_path}")
    
    def _initialize_database(self):
        """Initialize the database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Governance audits table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS governance_audits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                audit_type TEXT NOT NULL,
                layer_id INTEGER,
                audit_data TEXT NOT NULL,
                violations_detected TEXT,
                risk_score REAL,
                enforcement_action TEXT,
                human_notified BOOLEAN DEFAULT FALSE,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Arbitration decisions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS arbitration_decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                conflict_type TEXT NOT NULL,
                involved_layers TEXT NOT NULL,
                proposals TEXT NOT NULL,
                pareto_frontier TEXT,
                selected_proposal_id TEXT,
                criteria_scores TEXT NOT NULL,
                explanation TEXT NOT NULL,
                confidence REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Coherence snapshots table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS coherence_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                coherence_score REAL NOT NULL,
                beliefs_snapshot TEXT NOT NULL,
                contradictions TEXT,
                recommendations TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Constitutional violations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS constitutional_violations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                violation_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                layer_id INTEGER,
                action_blocked BOOLEAN,
                risk_score REAL,
                violation_details TEXT NOT NULL,
                resolution_status TEXT DEFAULT 'pending',
                human_reviewed BOOLEAN DEFAULT FALSE,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def record_audit(self, audit_type: str, layer_id: Optional[int], 
                    data: Dict[str, Any], violations: Optional[List[Dict]] = None,
                    risk_score: Optional[float] = None, 
                    enforcement_action: Optional[str] = None) -> int:
        """
        Record a governance audit entry.
        
        Args:
            audit_type (str): Type of audit ('layer_output', 'arbitration', 'violation', 'coherence')
            layer_id (Optional[int]): ID of the layer being audited
            data (Dict[str, Any]): Audit data
            violations (Optional[List[Dict]]): Detected violations
            risk_score (Optional[float]): Risk score for the audit
            enforcement_action (Optional[str]): Enforcement action taken
            
        Returns:
            int: Audit entry ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO governance_audits 
            (timestamp, audit_type, layer_id, audit_data, violations_detected, 
             risk_score, enforcement_action)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            audit_type,
            layer_id,
            json.dumps(data),
            json.dumps(violations) if violations else None,
            risk_score,
            enforcement_action
        ))
        
        audit_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        self.logger.info(f"Recorded audit {audit_id} for {audit_type} on layer {layer_id}")
        return audit_id
    
    def record_arbitration(self, decision: Dict[str, Any]) -> int:
        """
        Record an arbitration decision.
        
        Args:
            decision (Dict[str, Any]): Arbitration decision data
            
        Returns:
            int: Arbitration entry ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO arbitration_decisions 
            (timestamp, conflict_type, involved_layers, proposals, pareto_frontier,
             selected_proposal_id, criteria_scores, explanation, confidence)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            decision.get('conflict_type', 'unknown'),
            json.dumps(decision.get('involved_layers', [])),
            json.dumps(decision.get('proposals', [])),
            json.dumps(decision.get('pareto_frontier', [])),
            decision.get('selected_proposal_id'),
            json.dumps(decision.get('criteria_scores', {})),
            decision.get('explanation', ''),
            decision.get('confidence', 0.0)
        ))
        
        arbitration_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        self.logger.info(f"Recorded arbitration decision {arbitration_id}")
        return arbitration_id
    
    def record_coherence_snapshot(self, score: float, beliefs: Dict[str, Any],
                                contradictions: Optional[List[Dict]] = None,
                                recommendations: Optional[List[Dict]] = None) -> int:
        """
        Record a coherence snapshot.
        
        Args:
            score (float): Coherence score
            beliefs (Dict[str, Any]): System beliefs snapshot
            contradictions (Optional[List[Dict]]): Detected contradictions
            recommendations (Optional[List[Dict]]): Coherence recommendations
            
        Returns:
            int: Coherence snapshot ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO coherence_snapshots 
            (timestamp, coherence_score, beliefs_snapshot, contradictions, recommendations)
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            score,
            json.dumps(beliefs),
            json.dumps(contradictions) if contradictions else None,
            json.dumps(recommendations) if recommendations else None
        ))
        
        snapshot_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        self.logger.info(f"Recorded coherence snapshot {snapshot_id} with score {score}")
        return snapshot_id
    
    def record_violation(self, violation: Dict[str, Any]) -> int:
        """
        Record a constitutional violation.
        
        Args:
            violation (Dict[str, Any]): Violation details
            
        Returns:
            int: Violation entry ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO constitutional_violations 
            (timestamp, violation_type, severity, layer_id, action_blocked,
             risk_score, violation_details)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            violation.get('violation_type', 'unknown'),
            violation.get('severity', 'info'),
            violation.get('layer_id'),
            violation.get('action_blocked', False),
            violation.get('risk_score', 0.0),
            json.dumps(violation.get('details', {}))
        ))
        
        violation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        self.logger.info(f"Recorded constitutional violation {violation_id}")
        return violation_id
    
    def query_audits(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Query audit entries with optional filters.
        
        Args:
            filters (Optional[Dict[str, Any]]): Query filters
            
        Returns:
            List[Dict[str, Any]]: Audit entries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM governance_audits WHERE 1=1"
        params = []
        
        if filters:
            if 'audit_type' in filters:
                query += " AND audit_type = ?"
                params.append(filters['audit_type'])
            
            if 'layer_id' in filters:
                query += " AND layer_id = ?"
                params.append(filters['layer_id'])
            
            if 'start_date' in filters:
                query += " AND timestamp >= ?"
                params.append(filters['start_date'])
            
            if 'end_date' in filters:
                query += " AND timestamp <= ?"
                params.append(filters['end_date'])
        
        query += " ORDER BY timestamp DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        # Convert to dictionaries
        columns = [description[0] for description in cursor.description]
        audits = []
        for row in rows:
            audit = dict(zip(columns, row))
            # Parse JSON fields
            if audit['audit_data']:
                audit['audit_data'] = json.loads(audit['audit_data'])
            if audit['violations_detected']:
                audit['violations_detected'] = json.loads(audit['violations_detected'])
            audits.append(audit)
        
        conn.close()
        return audits
    
    def get_arbitration_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get arbitration decision history.
        
        Args:
            limit (int): Maximum number of entries to return
            
        Returns:
            List[Dict[str, Any]]: Arbitration decisions
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM arbitration_decisions 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        decisions = []
        for row in rows:
            decision = dict(zip(columns, row))
            # Parse JSON fields
            decision['involved_layers'] = json.loads(decision['involved_layers'])
            decision['proposals'] = json.loads(decision['proposals'])
            if decision['pareto_frontier']:
                decision['pareto_frontier'] = json.loads(decision['pareto_frontier'])
            decision['criteria_scores'] = json.loads(decision['criteria_scores'])
            decisions.append(decision)
        
        conn.close()
        return decisions
    
    def get_coherence_history(self, window: int = 10) -> List[Dict[str, Any]]:
        """
        Get coherence snapshot history.
        
        Args:
            window (int): Number of recent snapshots to return
            
        Returns:
            List[Dict[str, Any]]: Coherence snapshots
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM coherence_snapshots 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (window,))
        
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        
        snapshots = []
        for row in rows:
            snapshot = dict(zip(columns, row))
            # Parse JSON fields
            snapshot['beliefs_snapshot'] = json.loads(snapshot['beliefs_snapshot'])
            if snapshot['contradictions']:
                snapshot['contradictions'] = json.loads(snapshot['contradictions'])
            if snapshot['recommendations']:
                snapshot['recommendations'] = json.loads(snapshot['recommendations'])
            snapshots.append(snapshot)
        
        conn.close()
        return snapshots
    
    def get_violation_summary(self, days: int = 7) -> Dict[str, Any]:
        """
        Get violation summary for the specified period.
        
        Args:
            days (int): Number of days to look back
            
        Returns:
            Dict[str, Any]: Violation summary
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Calculate start date
        start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        start_date = start_date.replace(day=start_date.day - days)
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_violations,
                COUNT(CASE WHEN severity = 'critical' THEN 1 END) as critical_violations,
                COUNT(CASE WHEN severity = 'warning' THEN 1 END) as warning_violations,
                COUNT(CASE WHEN severity = 'info' THEN 1 END) as info_violations,
                COUNT(CASE WHEN action_blocked = 1 THEN 1 END) as blocked_actions,
                AVG(risk_score) as avg_risk_score
            FROM constitutional_violations 
            WHERE timestamp >= ?
        """, (start_date.isoformat(),))
        
        row = cursor.fetchone()
        columns = [description[0] for description in cursor.description]
        summary = dict(zip(columns, row))
        
        conn.close()
        return summary
    
    def export_audit_trail(self, start_date: str, end_date: str) -> Dict[str, Any]:
        """
        Export audit trail for external review.
        
        Args:
            start_date (str): Start date in ISO format
            end_date (str): End date in ISO format
            
        Returns:
            Dict[str, Any]: Complete audit trail
        """
        filters = {
            'start_date': start_date,
            'end_date': end_date
        }
        
        audits = self.query_audits(filters)
        violations = self.get_violation_summary()
        
        return {
            'export_timestamp': datetime.now().isoformat(),
            'period': {
                'start_date': start_date,
                'end_date': end_date
            },
            'audits': audits,
            'violation_summary': violations,
            'total_entries': len(audits)
        }
    
    def mark_violation_reviewed(self, violation_id: int, resolution_status: str = 'resolved'):
        """
        Mark a violation as human reviewed.
        
        Args:
            violation_id (int): Violation ID
            resolution_status (str): Resolution status
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE constitutional_violations 
            SET human_reviewed = 1, resolution_status = ?
            WHERE id = ?
        """, (resolution_status, violation_id))
        
        conn.commit()
        conn.close()
        
        self.logger.info(f"Marked violation {violation_id} as reviewed with status {resolution_status}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get governance ledger statistics.
        
        Returns:
            Dict[str, Any]: Ledger statistics
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Count entries in each table
        cursor.execute("SELECT COUNT(*) FROM governance_audits")
        audit_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM arbitration_decisions")
        arbitration_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM coherence_snapshots")
        coherence_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM constitutional_violations")
        violation_count = cursor.fetchone()[0]
        
        # Get latest entries
        cursor.execute("SELECT MAX(timestamp) FROM governance_audits")
        latest_audit = cursor.fetchone()[0]
        
        cursor.execute("SELECT MAX(timestamp) FROM arbitration_decisions")
        latest_arbitration = cursor.fetchone()[0]
        
        cursor.execute("SELECT MAX(timestamp) FROM coherence_snapshots")
        latest_coherence = cursor.fetchone()[0]
        
        cursor.execute("SELECT MAX(timestamp) FROM constitutional_violations")
        latest_violation = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_audits': audit_count,
            'total_arbitrations': arbitration_count,
            'total_coherence_snapshots': coherence_count,
            'total_violations': violation_count,
            'latest_audit': latest_audit,
            'latest_arbitration': latest_arbitration,
            'latest_coherence': latest_coherence,
            'latest_violation': latest_violation,
            'database_path': self.db_path
        }
