"""
Meta-Evolution Ledger Module for Layer 9: Meta-Architectural Evolution Engine

This module provides persistent audit trail functionality for architectural
decisions, enabling traceability, rollback capabilities, and historical analysis
of architectural evolution.

Key Features:
- SQLite-based persistence for reliability and querying
- Complete audit trail from proposal → simulation → outcome
- Version control for architectural evolution tracking
- Rollback capability with before/after snapshots
- Query interface for historical analysis
- Integration with Layer 7 and Layer 8 data sources
"""

import os
import json
import sqlite3
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from pathlib import Path


class MetaEvolutionLedger:
    """
    SQLite-based ledger for tracking architectural evolution decisions.
    
    Provides persistent storage, versioning, and rollback capabilities for
    all architectural decisions made by Layer 9.
    """
    
    def __init__(self, db_path: str = "./meta_evolution_ledger.db"):
        """
        Initialize the Meta-Evolution Ledger.
        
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
        
        self.logger.info(f"MetaEvolutionLedger initialized with database: {db_path}")
    
    def _initialize_database(self):
        """Initialize SQLite database with required tables."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Architectural proposals table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS architectural_proposals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    proposal_type TEXT NOT NULL,
                    target_layers TEXT NOT NULL,
                    change_specification TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    evidence_json TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'proposed',
                    risk_assessment TEXT,
                    implementation_complexity TEXT,
                    expected_impact TEXT,
                    rollback_plan TEXT,
                    dependency_check TEXT,
                    safety_validation TEXT,
                    approval_requirements TEXT,
                    overall_risk_score REAL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Evolution simulations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS evolution_simulations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    proposal_id INTEGER NOT NULL,
                    simulation_type TEXT NOT NULL,
                    predicted_metrics TEXT NOT NULL,
                    confidence_intervals TEXT NOT NULL,
                    simulation_duration_sec REAL,
                    sandbox_id TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (proposal_id) REFERENCES architectural_proposals(id)
                )
            """)
            
            # Applied changes and outcomes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS evolution_outcomes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    proposal_id INTEGER NOT NULL,
                    applied_at TEXT,
                    actual_metrics_before TEXT,
                    actual_metrics_after TEXT,
                    improvement_percentage REAL,
                    validation_status TEXT,
                    rolled_back BOOLEAN DEFAULT FALSE,
                    rollback_reason TEXT,
                    rollback_timestamp TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (proposal_id) REFERENCES architectural_proposals(id)
                )
            """)
            
            # Configuration versions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS configuration_versions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version_tag TEXT UNIQUE,
                    configuration_snapshot TEXT NOT NULL,
                    proposal_id INTEGER,
                    description TEXT,
                    is_active BOOLEAN DEFAULT FALSE,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (proposal_id) REFERENCES architectural_proposals(id)
                )
            """)
            
            # Evolution triggers table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS evolution_triggers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trigger_type TEXT NOT NULL,
                    trigger_data TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    detected_at TEXT NOT NULL,
                    resolved_at TEXT,
                    proposal_id INTEGER,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (proposal_id) REFERENCES architectural_proposals(id)
                )
            """)
            
            # Create indexes for better query performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposals_timestamp ON architectural_proposals(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposals_status ON architectural_proposals(status)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposals_type ON architectural_proposals(proposal_type)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_simulations_proposal ON evolution_simulations(proposal_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_outcomes_proposal ON evolution_outcomes(proposal_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_versions_active ON configuration_versions(is_active)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_triggers_type ON evolution_triggers(trigger_type)")
            
            conn.commit()
    
    def _create_tables(self, conn):
        """Create tables in the given connection (for in-memory databases)."""
        cursor = conn.cursor()
        
        # Architectural proposals table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS architectural_proposals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                proposal_type TEXT NOT NULL,
                target_layers TEXT NOT NULL,
                change_specification TEXT NOT NULL,
                confidence REAL NOT NULL,
                evidence_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'proposed',
                risk_assessment TEXT,
                implementation_complexity TEXT,
                expected_impact TEXT,
                rollback_plan TEXT,
                dependency_check TEXT,
                safety_validation TEXT,
                approval_requirements TEXT,
                overall_risk_score REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Evolution simulations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS evolution_simulations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                proposal_id INTEGER NOT NULL,
                simulation_type TEXT NOT NULL,
                predicted_metrics TEXT NOT NULL,
                confidence_intervals TEXT NOT NULL,
                simulation_duration_sec REAL,
                sandbox_id TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (proposal_id) REFERENCES architectural_proposals(id)
            )
        """)
        
        # Applied changes and outcomes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS evolution_outcomes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                proposal_id INTEGER NOT NULL,
                applied_at TEXT,
                actual_metrics_before TEXT,
                actual_metrics_after TEXT,
                improvement_percentage REAL,
                validation_status TEXT,
                rolled_back BOOLEAN DEFAULT FALSE,
                rollback_reason TEXT,
                rollback_timestamp TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (proposal_id) REFERENCES architectural_proposals(id)
            )
        """)
        
        # Configuration versions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS configuration_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                version_id TEXT UNIQUE NOT NULL,
                timestamp TEXT NOT NULL,
                configuration_snapshot TEXT NOT NULL,
                is_active INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Evolution triggers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS evolution_triggers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                trigger_type TEXT NOT NULL,
                trigger_data TEXT NOT NULL,
                processed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
    
    def _ensure_tables_exist(self, conn):
        """Ensure tables exist in the given connection (for in-memory databases)."""
        if self.db_path == ':memory:':
            self._create_tables(conn)
    
    def record_proposal(self, proposal: Dict[str, Any]) -> int:
        """
        Record architectural proposal in ledger.
        
        Args:
            proposal (Dict[str, Any]): Proposal to record
            
        Returns:
            int: Proposal ID
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                self._ensure_tables_exist(conn)
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO architectural_proposals (
                        timestamp, proposal_type, target_layers, change_specification,
                        confidence, evidence_json, status, risk_assessment,
                        implementation_complexity, expected_impact, rollback_plan,
                        dependency_check, safety_validation, approval_requirements,
                        overall_risk_score
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    proposal.get('timestamp', datetime.now().isoformat()),
                    proposal.get('proposal_type', 'unknown'),
                    json.dumps(proposal.get('target_layers', [])),
                    json.dumps(proposal.get('change_specification', {})),
                    proposal.get('confidence', 0.0),
                    json.dumps(proposal.get('evidence', {})),
                    proposal.get('status', 'proposed'),
                    json.dumps(proposal.get('risk_assessment', {})),
                    json.dumps(proposal.get('implementation_complexity', {})),
                    json.dumps(proposal.get('expected_impact', {})),
                    json.dumps(proposal.get('rollback_plan', {})),
                    json.dumps(proposal.get('dependency_check', {})),
                    json.dumps(proposal.get('safety_validation', {})),
                    json.dumps(proposal.get('approval_requirements', {})),
                    proposal.get('overall_risk_score', 0.0)
                ))
                
                proposal_id = cursor.lastrowid
                conn.commit()
                
                self.logger.info(f"Recorded proposal {proposal_id}: {proposal.get('proposal_id', 'unknown')}")
                return proposal_id
                
        except Exception as e:
            self.logger.error(f"Error recording proposal: {e}")
            raise
    
    def record_simulation(self, proposal_id: int, simulation_results: Dict[str, Any]) -> int:
        """
        Record simulation results for proposal.
        
        Args:
            proposal_id (int): Associated proposal ID
            simulation_results (Dict[str, Any]): Simulation results
            
        Returns:
            int: Simulation ID
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                self._ensure_tables_exist(conn)
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO evolution_simulations (
                        proposal_id, simulation_type, predicted_metrics,
                        confidence_intervals, simulation_duration_sec, sandbox_id
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    proposal_id,
                    simulation_results.get('simulation_type', 'unknown'),
                    json.dumps(simulation_results.get('predicted_metrics', {})),
                    json.dumps(simulation_results.get('confidence_intervals', {})),
                    simulation_results.get('simulation_duration_sec', 0.0),
                    simulation_results.get('sandbox_id', '')
                ))
                
                simulation_id = cursor.lastrowid
                conn.commit()
                
                self.logger.info(f"Recorded simulation {simulation_id} for proposal {proposal_id}")
                return simulation_id
                
        except Exception as e:
            self.logger.error(f"Error recording simulation: {e}")
            raise
    
    def record_outcome(self, proposal_id: int, actual_metrics: Dict[str, Any],
                       validation_status: str = 'success') -> int:
        """
        Record actual outcome of applied proposal.
        
        Args:
            proposal_id (int): Associated proposal ID
            actual_metrics (Dict[str, Any]): Actual performance metrics
            validation_status (str): Validation status ('success', 'degradation', 'neutral')
            
        Returns:
            int: Outcome ID
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                self._ensure_tables_exist(conn)
                cursor = conn.cursor()
                
                # Get baseline metrics from simulation
                cursor.execute("""
                    SELECT predicted_metrics FROM evolution_simulations 
                    WHERE proposal_id = ? ORDER BY created_at DESC LIMIT 1
                """, (proposal_id,))
                
                baseline_row = cursor.fetchone()
                baseline_metrics = {}
                if baseline_row:
                    baseline_metrics = json.loads(baseline_row[0])
                
                # Calculate improvement percentage
                improvement_percentage = 0.0
                if baseline_metrics and actual_metrics:
                    # Simple improvement calculation (can be enhanced)
                    baseline_score = sum(baseline_metrics.values()) / len(baseline_metrics)
                    actual_score = sum(actual_metrics.values()) / len(actual_metrics)
                    if baseline_score > 0:
                        improvement_percentage = ((actual_score - baseline_score) / baseline_score) * 100
                
                cursor.execute("""
                    INSERT INTO evolution_outcomes (
                        proposal_id, applied_at, actual_metrics_before,
                        actual_metrics_after, improvement_percentage, validation_status
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    proposal_id,
                    datetime.now().isoformat(),
                    json.dumps(baseline_metrics),
                    json.dumps(actual_metrics),
                    improvement_percentage,
                    validation_status
                ))
                
                outcome_id = cursor.lastrowid
                conn.commit()
                
                self.logger.info(f"Recorded outcome {outcome_id} for proposal {proposal_id}")
                return outcome_id
                
        except Exception as e:
            self.logger.error(f"Error recording outcome: {e}")
            raise
    
    def create_version_snapshot(self, config: Dict[str, Any], proposal_id: Optional[int] = None,
                               description: str = "") -> str:
        """
        Create configuration version snapshot.
        
        Args:
            config (Dict[str, Any]): Configuration to snapshot
            proposal_id (Optional[int]): Associated proposal ID
            description (str): Description of version
            
        Returns:
            str: Version tag
        """
        try:
            version_tag = f"v{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Deactivate current active version
                cursor.execute("UPDATE configuration_versions SET is_active = FALSE WHERE is_active = TRUE")
                
                # Create new version
                cursor.execute("""
                    INSERT INTO configuration_versions (
                        version_tag, configuration_snapshot, proposal_id, description, is_active
                    ) VALUES (?, ?, ?, ?, ?)
                """, (
                    version_tag,
                    json.dumps(config),
                    proposal_id,
                    description,
                    True
                ))
                
                conn.commit()
                
                self.logger.info(f"Created version snapshot: {version_tag}")
                return version_tag
                
        except Exception as e:
            self.logger.error(f"Error creating version snapshot: {e}")
            raise
    
    def record_trigger(self, trigger_type: str, trigger_data: Dict[str, Any],
                       severity: str, proposal_id: Optional[int] = None) -> int:
        """
        Record evolution trigger event.
        
        Args:
            trigger_type (str): Type of trigger
            trigger_data (Dict[str, Any]): Trigger data
            severity (str): Severity level
            proposal_id (Optional[int]): Associated proposal ID
            
        Returns:
            int: Trigger ID
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                self._ensure_tables_exist(conn)
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO evolution_triggers (
                        trigger_type, trigger_data, severity, detected_at, proposal_id
                    ) VALUES (?, ?, ?, ?, ?)
                """, (
                    trigger_type,
                    json.dumps(trigger_data),
                    severity,
                    datetime.now().isoformat(),
                    proposal_id
                ))
                
                trigger_id = cursor.lastrowid
                conn.commit()
                
                self.logger.info(f"Recorded trigger {trigger_id}: {trigger_type}")
                return trigger_id
                
        except Exception as e:
            self.logger.error(f"Error recording trigger: {e}")
            raise
    
    def query_proposals(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Query proposals with optional filters.
        
        Args:
            filters (Optional[Dict[str, Any]]): Query filters
            
        Returns:
            List[Dict[str, Any]]: Matching proposals
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Build query
                query = "SELECT * FROM architectural_proposals"
                params = []
                
                if filters:
                    conditions = []
                    
                    if 'status' in filters:
                        conditions.append("status = ?")
                        params.append(filters['status'])
                    
                    if 'proposal_type' in filters:
                        conditions.append("proposal_type = ?")
                        params.append(filters['proposal_type'])
                    
                    if 'min_confidence' in filters:
                        conditions.append("confidence >= ?")
                        params.append(filters['min_confidence'])
                    
                    if 'max_risk_score' in filters:
                        conditions.append("overall_risk_score <= ?")
                        params.append(filters['max_risk_score'])
                    
                    if 'since_timestamp' in filters:
                        conditions.append("timestamp >= ?")
                        params.append(filters['since_timestamp'])
                    
                    if conditions:
                        query += " WHERE " + " AND ".join(conditions)
                
                query += " ORDER BY timestamp DESC"
                
                if 'limit' in filters:
                    query += f" LIMIT {filters['limit']}"
                
                cursor.execute(query, params)
                
                proposals = []
                for row in cursor.fetchall():
                    proposal = dict(row)
                    
                    # Parse JSON fields
                    proposal['target_layers'] = json.loads(proposal['target_layers'])
                    proposal['change_specification'] = json.loads(proposal['change_specification'])
                    proposal['evidence_json'] = json.loads(proposal['evidence_json'])
                    proposal['risk_assessment'] = json.loads(proposal['risk_assessment'])
                    proposal['implementation_complexity'] = json.loads(proposal['implementation_complexity'])
                    proposal['expected_impact'] = json.loads(proposal['expected_impact'])
                    proposal['rollback_plan'] = json.loads(proposal['rollback_plan'])
                    proposal['dependency_check'] = json.loads(proposal['dependency_check'])
                    proposal['safety_validation'] = json.loads(proposal['safety_validation'])
                    proposal['approval_requirements'] = json.loads(proposal['approval_requirements'])
                    
                    proposals.append(proposal)
                
                return proposals
                
        except Exception as e:
            self.logger.error(f"Error querying proposals: {e}")
            return []
    
    def get_evolution_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get chronological evolution history.
        
        Args:
            limit (int): Maximum number of entries
            
        Returns:
            List[Dict[str, Any]]: Evolution history
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT p.*, s.predicted_metrics, o.actual_metrics_after, o.improvement_percentage
                    FROM architectural_proposals p
                    LEFT JOIN evolution_simulations s ON p.id = s.proposal_id
                    LEFT JOIN evolution_outcomes o ON p.id = o.proposal_id
                    ORDER BY p.timestamp DESC
                    LIMIT ?
                """, (limit,))
                
                history = []
                for row in cursor.fetchall():
                    entry = dict(row)
                    
                    # Parse JSON fields
                    entry['target_layers'] = json.loads(entry['target_layers'])
                    entry['change_specification'] = json.loads(entry['change_specification'])
                    entry['evidence_json'] = json.loads(entry['evidence_json'])
                    
                    if entry['predicted_metrics']:
                        entry['predicted_metrics'] = json.loads(entry['predicted_metrics'])
                    if entry['actual_metrics_after']:
                        entry['actual_metrics_after'] = json.loads(entry['actual_metrics_after'])
                    
                    history.append(entry)
                
                return history
                
        except Exception as e:
            self.logger.error(f"Error getting evolution history: {e}")
            return []
    
    def get_rollback_candidates(self) -> List[Dict[str, Any]]:
        """
        Get proposals that can be rolled back.
        
        Returns:
            List[Dict[str, Any]]: Rollback candidates
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT p.*, o.actual_metrics_after, o.improvement_percentage
                    FROM architectural_proposals p
                    JOIN evolution_outcomes o ON p.id = o.proposal_id
                    WHERE p.status = 'applied' AND o.rolled_back = FALSE
                    ORDER BY p.timestamp DESC
                """)
                
                candidates = []
                for row in cursor.fetchall():
                    candidate = dict(row)
                    
                    # Parse JSON fields
                    candidate['target_layers'] = json.loads(candidate['target_layers'])
                    candidate['change_specification'] = json.loads(candidate['change_specification'])
                    candidate['rollback_plan'] = json.loads(candidate['rollback_plan'])
                    
                    if candidate['actual_metrics_after']:
                        candidate['actual_metrics_after'] = json.loads(candidate['actual_metrics_after'])
                    
                    candidates.append(candidate)
                
                return candidates
                
        except Exception as e:
            self.logger.error(f"Error getting rollback candidates: {e}")
            return []
    
    def mark_proposal_rolled_back(self, proposal_id: int, reason: str = "") -> bool:
        """
        Mark proposal as rolled back.
        
        Args:
            proposal_id (int): Proposal ID to mark as rolled back
            reason (str): Rollback reason
            
        Returns:
            bool: Success status
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                self._ensure_tables_exist(conn)
                cursor = conn.cursor()
                
                # Update proposal status
                cursor.execute("""
                    UPDATE architectural_proposals 
                    SET status = 'rolled_back' 
                    WHERE id = ?
                """, (proposal_id,))
                
                # Update outcome record
                cursor.execute("""
                    UPDATE evolution_outcomes 
                    SET rolled_back = TRUE, rollback_reason = ?, rollback_timestamp = ?
                    WHERE proposal_id = ?
                """, (reason, datetime.now().isoformat(), proposal_id))
                
                conn.commit()
                
                self.logger.info(f"Marked proposal {proposal_id} as rolled back")
                return True
                
        except Exception as e:
            self.logger.error(f"Error marking proposal as rolled back: {e}")
            return False
    
    def get_strategy_outcomes(self, proposal_id: int) -> Dict[str, Any]:
        """
        Get comprehensive outcomes for a specific proposal.
        
        Args:
            proposal_id (int): Proposal ID
            
        Returns:
            Dict[str, Any]: Comprehensive outcomes
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                self._ensure_tables_exist(conn)
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Get proposal details
                cursor.execute("SELECT * FROM architectural_proposals WHERE id = ?", (proposal_id,))
                proposal_row = cursor.fetchone()
                
                if not proposal_row:
                    return {'error': 'Proposal not found'}
                
                proposal = dict(proposal_row)
                
                # Get simulations
                cursor.execute("SELECT * FROM evolution_simulations WHERE proposal_id = ?", (proposal_id,))
                simulations = [dict(row) for row in cursor.fetchall()]
                
                # Get outcomes
                cursor.execute("SELECT * FROM evolution_outcomes WHERE proposal_id = ?", (proposal_id,))
                outcomes = [dict(row) for row in cursor.fetchall()]
                
                # Get triggers
                cursor.execute("SELECT * FROM evolution_triggers WHERE proposal_id = ?", (proposal_id,))
                triggers = [dict(row) for row in cursor.fetchall()]
                
                # Parse JSON fields
                proposal['target_layers'] = json.loads(proposal['target_layers'])
                proposal['change_specification'] = json.loads(proposal['change_specification'])
                proposal['evidence_json'] = json.loads(proposal['evidence_json'])
                proposal['rollback_plan'] = json.loads(proposal['rollback_plan'])
                
                for sim in simulations:
                    sim['predicted_metrics'] = json.loads(sim['predicted_metrics'])
                    sim['confidence_intervals'] = json.loads(sim['confidence_intervals'])
                
                for outcome in outcomes:
                    if outcome['actual_metrics_before']:
                        outcome['actual_metrics_before'] = json.loads(outcome['actual_metrics_before'])
                    if outcome['actual_metrics_after']:
                        outcome['actual_metrics_after'] = json.loads(outcome['actual_metrics_after'])
                
                for trigger in triggers:
                    trigger['trigger_data'] = json.loads(trigger['trigger_data'])
                
                return {
                    'proposal': proposal,
                    'simulations': simulations,
                    'outcomes': outcomes,
                    'triggers': triggers
                }
                
        except Exception as e:
            self.logger.error(f"Error getting strategy outcomes: {e}")
            return {'error': str(e)}
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get ledger statistics.
        
        Returns:
            Dict[str, Any]: Statistics
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                self._ensure_tables_exist(conn)
                cursor = conn.cursor()
                
                # Count proposals by status
                cursor.execute("""
                    SELECT status, COUNT(*) as count 
                    FROM architectural_proposals 
                    GROUP BY status
                """)
                status_counts = dict(cursor.fetchall())
                
                # Count proposals by type
                cursor.execute("""
                    SELECT proposal_type, COUNT(*) as count 
                    FROM architectural_proposals 
                    GROUP BY proposal_type
                """)
                type_counts = dict(cursor.fetchall())
                
                # Average confidence
                cursor.execute("SELECT AVG(confidence) FROM architectural_proposals")
                avg_confidence = cursor.fetchone()[0] or 0.0
                
                # Average risk score
                cursor.execute("SELECT AVG(overall_risk_score) FROM architectural_proposals")
                avg_risk_score = cursor.fetchone()[0] or 0.0
                
                # Total simulations
                cursor.execute("SELECT COUNT(*) FROM evolution_simulations")
                total_simulations = cursor.fetchone()[0]
                
                # Total outcomes
                cursor.execute("SELECT COUNT(*) FROM evolution_outcomes")
                total_outcomes = cursor.fetchone()[0]
                
                # Rollback statistics
                cursor.execute("SELECT COUNT(*) FROM evolution_outcomes WHERE rolled_back = TRUE")
                total_rollbacks = cursor.fetchone()[0]
                
                # Recent activity (last 7 days)
                cursor.execute("""
                    SELECT COUNT(*) FROM architectural_proposals 
                    WHERE timestamp >= datetime('now', '-7 days')
                """)
                recent_activity = cursor.fetchone()[0]
                
                return {
                    'total_proposals': sum(status_counts.values()),
                    'proposals_by_status': status_counts,
                    'proposals_by_type': type_counts,
                    'average_confidence': avg_confidence,
                    'average_risk_score': avg_risk_score,
                    'total_simulations': total_simulations,
                    'total_outcomes': total_outcomes,
                    'total_rollbacks': total_rollbacks,
                    'recent_activity_7_days': recent_activity
                }
                
        except Exception as e:
            self.logger.error(f"Error getting statistics: {e}")
            return {'error': str(e)}
    
    def close(self):
        """Close database connection."""
        # SQLite connections are automatically closed, but this is for consistency
        pass


if __name__ == "__main__":
    # Test the MetaEvolutionLedger
    ledger = MetaEvolutionLedger(":memory:")  # In-memory database for testing
    
    # Test proposal recording
    test_proposal = {
        'proposal_id': 'test_proposal_001',
        'timestamp': datetime.now().isoformat(),
        'proposal_type': 'parameter_adjustment',
        'target_layers': ['layer2'],
        'change_specification': {'type': 'parameter_adjustment', 'parameters': {'mutation_rate': 0.2}},
        'confidence': 0.85,
        'evidence': {'performance_plateau': True},
        'status': 'proposed',
        'risk_assessment': {'risk_level': 'low'},
        'implementation_complexity': {'complexity_level': 'low'},
        'expected_impact': {'performance_change': 0.1},
        'rollback_plan': {'rollback_steps': []},
        'dependency_check': {'valid': True},
        'safety_validation': {'valid': True},
        'approval_requirements': {'requires_manual_approval': False},
        'overall_risk_score': 0.2
    }
    
    proposal_id = ledger.record_proposal(test_proposal)
    print(f"Recorded proposal with ID: {proposal_id}")
    
    # Test simulation recording
    simulation_results = {
        'simulation_type': 'heuristic',
        'predicted_metrics': {'throughput': 0.8, 'latency': 0.2},
        'confidence_intervals': {'throughput': {'lower': 0.75, 'upper': 0.85}},
        'simulation_duration_sec': 0.5,
        'sandbox_id': 'sandbox_001'
    }
    
    simulation_id = ledger.record_simulation(proposal_id, simulation_results)
    print(f"Recorded simulation with ID: {simulation_id}")
    
    # Test outcome recording
    actual_metrics = {'throughput': 0.82, 'latency': 0.18}
    outcome_id = ledger.record_outcome(proposal_id, actual_metrics, 'success')
    print(f"Recorded outcome with ID: {outcome_id}")
    
    # Test version snapshot
    config = {'layer1': {'enabled': True}, 'layer2': {'mutation_rate': 0.2}}
    version_tag = ledger.create_version_snapshot(config, proposal_id, "Test version")
    print(f"Created version snapshot: {version_tag}")
    
    # Test trigger recording
    trigger_id = ledger.record_trigger('performance_plateau', {'plateau_duration': 10}, 'medium', proposal_id)
    print(f"Recorded trigger with ID: {trigger_id}")
    
    # Test querying
    proposals = ledger.query_proposals({'status': 'proposed'})
    print(f"Found {len(proposals)} proposed proposals")
    
    # Test statistics
    stats = ledger.get_statistics()
    print(f"Statistics: {stats}")
    
    # Test evolution history
    history = ledger.get_evolution_history(10)
    print(f"Evolution history: {len(history)} entries")
    
    # Test rollback candidates
    candidates = ledger.get_rollback_candidates()
    print(f"Rollback candidates: {len(candidates)}")
    
    # Test comprehensive outcomes
    outcomes = ledger.get_strategy_outcomes(proposal_id)
    print(f"Strategy outcomes: {len(outcomes.get('simulations', []))} simulations")
    
    print("Test completed successfully")
