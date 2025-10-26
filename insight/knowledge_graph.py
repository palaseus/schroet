"""
KnowledgeGraph Module for Layer 7 Emergent Insight Engine

This module provides a hybrid knowledge storage system using SQLite for persistence
and NetworkX for semantic reasoning and graph traversal.

Key Features:
- SQLite database for persistent storage of insights and relationships
- NetworkX graph for semantic reasoning and traversal
- Support for insights, relations, and experiment metrics
- Graph-based querying and relationship discovery
- Export capabilities for knowledge base analysis
"""

import sqlite3
import json
import networkx as nx
from typing import Dict, List, Any, Optional, Tuple, Set
from datetime import datetime
import logging
import os


class KnowledgeGraph:
    """
    Hybrid knowledge storage system using SQLite + NetworkX.
    
    Provides persistent storage of insights and relationships with
    graph-based querying and semantic reasoning capabilities.
    """
    
    def __init__(self, db_path: str, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the KnowledgeGraph.
        
        Args:
            db_path (str): Path to SQLite database file
            config (Dict[str, Any], optional): Configuration parameters
        """
        self.db_path = db_path
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.default_config = {
            'auto_create_tables': True,
            'backup_on_start': False,
            'max_relations_per_insight': 50,
            'graph_cache_size': 1000,
            'enable_graph_traversal': True
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.config}
        
        # Initialize database connection
        self.conn = None
        self.graph = None
        self._graph_cache_valid = False
        
        # Statistics
        self._stats = {
            'insights_stored': 0,
            'relations_stored': 0,
            'experiments_stored': 0,
            'queries_executed': 0
        }
        
        # Initialize database
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize SQLite database and create tables if needed."""
        try:
            # Create database directory if it doesn't exist
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            
            # Connect to database
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row  # Enable dict-like access
            
            # Create tables if auto-create is enabled
            if self.config['auto_create_tables']:
                self._create_tables()
            
            self.logger.info(f"Initialized knowledge graph database: {self.db_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize database: {e}")
            raise
    
    def _create_tables(self):
        """Create database tables for insights, relations, and experiment metrics."""
        try:
            cursor = self.conn.cursor()
            
            # Create insights table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS insights (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    confidence REAL NOT NULL CHECK (confidence >= 0.0 AND confidence <= 1.0),
                    category TEXT NOT NULL,
                    evidence TEXT,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create relations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS relations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_id INTEGER NOT NULL,
                    target_id INTEGER NOT NULL,
                    relation_type TEXT NOT NULL,
                    weight REAL NOT NULL DEFAULT 1.0 CHECK (weight >= 0.0 AND weight <= 1.0),
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (source_id) REFERENCES insights (id),
                    FOREIGN KEY (target_id) REFERENCES insights (id),
                    UNIQUE (source_id, target_id, relation_type)
                )
            ''')
            
            # Create experiment_metrics table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS experiment_metrics (
                    experiment_id TEXT PRIMARY KEY,
                    run_id TEXT NOT NULL,
                    experiment_type TEXT,
                    parameters TEXT,
                    fitness REAL,
                    novelty REAL,
                    success BOOLEAN,
                    execution_time REAL,
                    metadata TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_insights_category ON insights (category)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_insights_confidence ON insights (confidence)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_relations_source ON relations (source_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_relations_target ON relations (target_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_experiment_run_id ON experiment_metrics (run_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_experiment_type ON experiment_metrics (experiment_type)')
            
            self.conn.commit()
            self.logger.info("Created database tables and indexes")
            
        except Exception as e:
            self.logger.error(f"Failed to create tables: {e}")
            raise
    
    def add_insight(self, description: str, confidence: float, category: str, 
                   evidence: Optional[Dict[str, Any]] = None, 
                   metadata: Optional[Dict[str, Any]] = None) -> int:
        """
        Add a new insight to the knowledge graph.
        
        Args:
            description (str): Description of the insight
            confidence (float): Confidence score (0.0 to 1.0)
            category (str): Category of the insight
            evidence (Dict[str, Any], optional): Supporting evidence
            metadata (Dict[str, Any], optional): Additional metadata
            
        Returns:
            int: ID of the created insight
        """
        try:
            cursor = self.conn.cursor()
            
            # Validate inputs
            if not (0.0 <= confidence <= 1.0):
                raise ValueError(f"Confidence must be between 0.0 and 1.0, got {confidence}")
            
            # Serialize evidence and metadata
            evidence_json = json.dumps(evidence) if evidence else None
            metadata_json = json.dumps(metadata) if metadata else None
            
            # Insert insight
            cursor.execute('''
                INSERT INTO insights (description, confidence, category, evidence, metadata)
                VALUES (?, ?, ?, ?, ?)
            ''', (description, confidence, category, evidence_json, metadata_json))
            
            insight_id = cursor.lastrowid
            self.conn.commit()
            
            self._stats['insights_stored'] += 1
            self._graph_cache_valid = False  # Invalidate graph cache
            
            self.logger.info(f"Added insight {insight_id}: {description[:50]}...")
            
            return insight_id
            
        except Exception as e:
            self.logger.error(f"Failed to add insight: {e}")
            raise
    
    def add_relation(self, source_id: int, target_id: int, relation_type: str,
                    weight: float = 1.0, metadata: Optional[Dict[str, Any]] = None) -> int:
        """
        Add a relation between two insights.
        
        Args:
            source_id (int): ID of source insight
            target_id (int): ID of target insight
            relation_type (str): Type of relation
            weight (float): Weight of the relation (0.0 to 1.0)
            metadata (Dict[str, Any], optional): Additional metadata
            
        Returns:
            int: ID of the created relation
        """
        try:
            cursor = self.conn.cursor()
            
            # Validate inputs
            if not (0.0 <= weight <= 1.0):
                raise ValueError(f"Weight must be between 0.0 and 1.0, got {weight}")
            
            # Check if insights exist
            cursor.execute('SELECT id FROM insights WHERE id IN (?, ?)', (source_id, target_id))
            existing_ids = {row['id'] for row in cursor.fetchall()}
            
            if source_id not in existing_ids:
                raise ValueError(f"Source insight {source_id} does not exist")
            if target_id not in existing_ids:
                raise ValueError(f"Target insight {target_id} does not exist")
            
            # Serialize metadata
            metadata_json = json.dumps(metadata) if metadata else None
            
            # Insert relation (or update if exists)
            cursor.execute('''
                INSERT OR REPLACE INTO relations (source_id, target_id, relation_type, weight, metadata)
                VALUES (?, ?, ?, ?, ?)
            ''', (source_id, target_id, relation_type, weight, metadata_json))
            
            relation_id = cursor.lastrowid
            self.conn.commit()
            
            self._stats['relations_stored'] += 1
            self._graph_cache_valid = False  # Invalidate graph cache
            
            self.logger.info(f"Added relation {relation_id}: {source_id} -> {target_id} ({relation_type})")
            
            return relation_id
            
        except Exception as e:
            self.logger.error(f"Failed to add relation: {e}")
            raise
    
    def add_experiment_metrics(self, experiment_id: str, run_id: str, 
                             experiment_type: str, parameters: Dict[str, Any],
                             fitness: Optional[float] = None, novelty: Optional[float] = None,
                             success: Optional[bool] = None, execution_time: Optional[float] = None,
                             metadata: Optional[Dict[str, Any]] = None):
        """
        Add experiment metrics to the knowledge graph.
        
        Args:
            experiment_id (str): Unique experiment identifier
            run_id (str): Run identifier
            experiment_type (str): Type of experiment
            parameters (Dict[str, Any]): Experiment parameters
            fitness (float, optional): Fitness score
            novelty (float, optional): Novelty score
            success (bool, optional): Success status
            execution_time (float, optional): Execution time in seconds
            metadata (Dict[str, Any], optional): Additional metadata
        """
        try:
            cursor = self.conn.cursor()
            
            # Serialize parameters and metadata
            parameters_json = json.dumps(parameters)
            metadata_json = json.dumps(metadata) if metadata else None
            
            # Insert or update experiment metrics
            cursor.execute('''
                INSERT OR REPLACE INTO experiment_metrics 
                (experiment_id, run_id, experiment_type, parameters, fitness, novelty, 
                 success, execution_time, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (experiment_id, run_id, experiment_type, parameters_json, 
                  fitness, novelty, success, execution_time, metadata_json))
            
            self.conn.commit()
            
            self._stats['experiments_stored'] += 1
            
            self.logger.debug(f"Added experiment metrics: {experiment_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to add experiment metrics: {e}")
            raise
    
    def query_insights(self, category: Optional[str] = None, 
                      min_confidence: float = 0.0,
                      limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Query insights from the knowledge graph.
        
        Args:
            category (str, optional): Filter by category
            min_confidence (float): Minimum confidence threshold
            limit (int, optional): Maximum number of results
            
        Returns:
            List[Dict[str, Any]]: List of insight dictionaries
        """
        try:
            cursor = self.conn.cursor()
            
            # Build query
            query = '''
                SELECT id, description, confidence, category, evidence, metadata, created_at
                FROM insights
                WHERE confidence >= ?
            '''
            params = [min_confidence]
            
            if category:
                query += ' AND category = ?'
                params.append(category)
            
            query += ' ORDER BY confidence DESC, created_at DESC'
            
            if limit:
                query += ' LIMIT ?'
                params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            # Convert to dictionaries
            insights = []
            for row in rows:
                insight = {
                    'id': row['id'],
                    'description': row['description'],
                    'confidence': row['confidence'],
                    'category': row['category'],
                    'evidence': json.loads(row['evidence']) if row['evidence'] else None,
                    'metadata': json.loads(row['metadata']) if row['metadata'] else None,
                    'created_at': row['created_at']
                }
                insights.append(insight)
            
            self._stats['queries_executed'] += 1
            
            self.logger.debug(f"Queried {len(insights)} insights")
            
            return insights
            
        except Exception as e:
            self.logger.error(f"Failed to query insights: {e}")
            raise
    
    def build_graph(self) -> nx.DiGraph:
        """
        Build NetworkX graph from SQLite data.
        
        Returns:
            nx.DiGraph: NetworkX directed graph
        """
        try:
            if self.graph is not None and self._graph_cache_valid:
                return self.graph
            
            cursor = self.conn.cursor()
            
            # Create directed graph
            self.graph = nx.DiGraph()
            
            # Add insights as nodes
            cursor.execute('SELECT id, description, confidence, category FROM insights')
            for row in cursor.fetchall():
                self.graph.add_node(
                    row['id'],
                    description=row['description'],
                    confidence=row['confidence'],
                    category=row['category'],
                    node_type='insight'
                )
            
            # Add relations as edges
            cursor.execute('SELECT source_id, target_id, relation_type, weight FROM relations')
            for row in cursor.fetchall():
                self.graph.add_edge(
                    row['source_id'],
                    row['target_id'],
                    relation_type=row['relation_type'],
                    weight=row['weight']
                )
            
            self._graph_cache_valid = True
            
            self.logger.info(f"Built graph with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges")
            
            return self.graph
            
        except Exception as e:
            self.logger.error(f"Failed to build graph: {e}")
            raise
    
    def find_related_insights(self, insight_id: int, max_depth: int = 2) -> List[Dict[str, Any]]:
        """
        Find insights related to a given insight through graph traversal.
        
        Args:
            insight_id (int): ID of the source insight
            max_depth (int): Maximum traversal depth
            
        Returns:
            List[Dict[str, Any]]: List of related insights with relationship info
        """
        try:
            graph = self.build_graph()
            
            if insight_id not in graph:
                self.logger.warning(f"Insight {insight_id} not found in graph")
                return []
            
            # Find all nodes within max_depth
            related_nodes = set()
            
            # BFS traversal
            queue = [(insight_id, 0)]
            visited = {insight_id}
            
            while queue:
                node, depth = queue.pop(0)
                
                if depth >= max_depth:
                    continue
                
                # Add neighbors
                for neighbor in graph.neighbors(node):
                    if neighbor not in visited:
                        visited.add(neighbor)
                        related_nodes.add(neighbor)
                        queue.append((neighbor, depth + 1))
            
            # Get insight details
            related_insights = []
            for node_id in related_nodes:
                node_data = graph.nodes[node_id]
                related_insights.append({
                    'id': node_id,
                    'description': node_data['description'],
                    'confidence': node_data['confidence'],
                    'category': node_data['category']
                })
            
            self.logger.debug(f"Found {len(related_insights)} related insights for {insight_id}")
            
            return related_insights
            
        except Exception as e:
            self.logger.error(f"Failed to find related insights: {e}")
            raise
    
    def get_insight_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about insights in the knowledge graph.
        
        Returns:
            Dict[str, Any]: Statistics dictionary
        """
        try:
            cursor = self.conn.cursor()
            
            # Count insights by category
            cursor.execute('SELECT category, COUNT(*) as count FROM insights GROUP BY category')
            categories = {row['category']: row['count'] for row in cursor.fetchall()}
            
            # Get confidence statistics
            cursor.execute('SELECT AVG(confidence) as avg_confidence, MIN(confidence) as min_confidence, MAX(confidence) as max_confidence FROM insights')
            conf_stats = cursor.fetchone()
            
            # Count relations
            cursor.execute('SELECT COUNT(*) as relation_count FROM relations')
            relation_count = cursor.fetchone()['relation_count']
            
            # Count experiments
            cursor.execute('SELECT COUNT(*) as experiment_count FROM experiment_metrics')
            experiment_count = cursor.fetchone()['experiment_count']
            
            stats = {
                'total_insights': sum(categories.values()),
                'insights_by_category': categories,
                'confidence_stats': {
                    'average': conf_stats['avg_confidence'],
                    'minimum': conf_stats['min_confidence'],
                    'maximum': conf_stats['max_confidence']
                },
                'total_relations': relation_count,
                'total_experiments': experiment_count,
                'graph_nodes': self.graph.number_of_nodes() if self.graph else 0,
                'graph_edges': self.graph.number_of_edges() if self.graph else 0
            }
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Failed to get insight statistics: {e}")
            raise
    
    def export_to_json(self, filepath: str):
        """
        Export knowledge graph to JSON format.
        
        Args:
            filepath (str): Path to output JSON file
        """
        try:
            export_data = {
                'metadata': {
                    'export_timestamp': datetime.now().isoformat(),
                    'database_path': self.db_path,
                    'statistics': self.get_insight_statistics()
                },
                'insights': self.query_insights(),
                'relations': [],
                'experiment_metrics': []
            }
            
            # Export relations
            cursor = self.conn.cursor()
            cursor.execute('SELECT * FROM relations')
            for row in cursor.fetchall():
                relation = {
                    'id': row['id'],
                    'source_id': row['source_id'],
                    'target_id': row['target_id'],
                    'relation_type': row['relation_type'],
                    'weight': row['weight'],
                    'metadata': json.loads(row['metadata']) if row['metadata'] else None,
                    'created_at': row['created_at']
                }
                export_data['relations'].append(relation)
            
            # Export experiment metrics
            cursor.execute('SELECT * FROM experiment_metrics LIMIT 1000')  # Limit for size
            for row in cursor.fetchall():
                experiment = {
                    'experiment_id': row['experiment_id'],
                    'run_id': row['run_id'],
                    'experiment_type': row['experiment_type'],
                    'parameters': json.loads(row['parameters']) if row['parameters'] else None,
                    'fitness': row['fitness'],
                    'novelty': row['novelty'],
                    'success': row['success'],
                    'execution_time': row['execution_time'],
                    'metadata': json.loads(row['metadata']) if row['metadata'] else None,
                    'timestamp': row['timestamp']
                }
                export_data['experiment_metrics'].append(experiment)
            
            # Write to file
            with open(filepath, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
            
            self.logger.info(f"Exported knowledge graph to {filepath}")
            
        except Exception as e:
            self.logger.error(f"Failed to export knowledge graph: {e}")
            raise
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get processing statistics.
        
        Returns:
            Dict[str, Any]: Processing statistics
        """
        return self._stats.copy()
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.logger.info("Closed knowledge graph database connection")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
