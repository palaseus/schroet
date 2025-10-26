"""
Test suite for KnowledgeGraph module

Tests SQLite + NetworkX hybrid knowledge storage and graph operations.
"""

import unittest
import tempfile
import os
import json
import sqlite3

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from insight.knowledge_graph import KnowledgeGraph


class TestKnowledgeGraph(unittest.TestCase):
    """Test cases for KnowledgeGraph."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary database
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test_knowledge.db')
        
        self.config = {
            'auto_create_tables': True,
            'backup_on_start': False,
            'max_relations_per_insight': 50,
            'graph_cache_size': 1000,
            'enable_graph_traversal': True
        }
        
        self.kg = KnowledgeGraph(self.db_path, self.config)
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.kg.close()
        # Clean up temporary files
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test KnowledgeGraph initialization."""
        self.assertIsNotNone(self.kg)
        self.assertTrue(os.path.exists(self.db_path))
        
        # Check that tables were created
        cursor = self.kg.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        self.assertIn('insights', tables)
        self.assertIn('relations', tables)
        self.assertIn('experiment_metrics', tables)
    
    def test_add_insight(self):
        """Test adding insights."""
        insight_id = self.kg.add_insight(
            description="Test insight",
            confidence=0.8,
            category="test",
            evidence={"test": "data"},
            metadata={"source": "test"}
        )
        
        self.assertIsInstance(insight_id, int)
        self.assertGreater(insight_id, 0)
        
        # Verify insight was stored
        insights = self.kg.query_insights()
        self.assertEqual(len(insights), 1)
        self.assertEqual(insights[0]['description'], "Test insight")
        self.assertEqual(insights[0]['confidence'], 0.8)
        self.assertEqual(insights[0]['category'], "test")
    
    def test_add_relation(self):
        """Test adding relations between insights."""
        # Add two insights
        insight1_id = self.kg.add_insight("First insight", 0.8, "test")
        insight2_id = self.kg.add_insight("Second insight", 0.7, "test")
        
        # Add relation
        relation_id = self.kg.add_relation(
            source_id=insight1_id,
            target_id=insight2_id,
            relation_type="relates_to",
            weight=0.9,
            metadata={"strength": "strong"}
        )
        
        self.assertIsInstance(relation_id, int)
        self.assertGreater(relation_id, 0)
    
    def test_add_experiment_metrics(self):
        """Test adding experiment metrics."""
        self.kg.add_experiment_metrics(
            experiment_id="exp_001",
            run_id="run_001",
            experiment_type="neural_network",
            parameters={"learning_rate": 0.01, "batch_size": 32},
            fitness=0.85,
            novelty=0.6,
            success=True,
            execution_time=5.2,
            metadata={"framework": "tensorflow"}
        )
        
        # Verify metrics were stored
        cursor = self.kg.conn.cursor()
        cursor.execute("SELECT * FROM experiment_metrics WHERE experiment_id = ?", ("exp_001",))
        row = cursor.fetchone()
        
        self.assertIsNotNone(row)
        self.assertEqual(row['experiment_id'], "exp_001")
        self.assertEqual(row['run_id'], "run_001")
        self.assertEqual(row['fitness'], 0.85)
        self.assertEqual(row['novelty'], 0.6)
        self.assertEqual(row['success'], True)
    
    def test_query_insights(self):
        """Test querying insights."""
        # Add multiple insights
        self.kg.add_insight("High confidence insight", 0.9, "important")
        self.kg.add_insight("Medium confidence insight", 0.6, "important")
        self.kg.add_insight("Low confidence insight", 0.3, "minor")
        
        # Test query by category
        important_insights = self.kg.query_insights(category="important")
        self.assertEqual(len(important_insights), 2)
        
        # Test query by minimum confidence
        high_conf_insights = self.kg.query_insights(min_confidence=0.7)
        self.assertEqual(len(high_conf_insights), 1)
        
        # Test query with limit
        limited_insights = self.kg.query_insights(limit=2)
        self.assertEqual(len(limited_insights), 2)
    
    def test_build_graph(self):
        """Test NetworkX graph building."""
        # Add insights and relations
        insight1_id = self.kg.add_insight("Node 1", 0.8, "test")
        insight2_id = self.kg.add_insight("Node 2", 0.7, "test")
        insight3_id = self.kg.add_insight("Node 3", 0.6, "test")
        
        self.kg.add_relation(insight1_id, insight2_id, "connects_to", 0.9)
        self.kg.add_relation(insight2_id, insight3_id, "connects_to", 0.8)
        
        # Build graph
        graph = self.kg.build_graph()
        
        self.assertEqual(graph.number_of_nodes(), 3)
        self.assertEqual(graph.number_of_edges(), 2)
        
        # Check node attributes
        self.assertIn(insight1_id, graph.nodes)
        self.assertEqual(graph.nodes[insight1_id]['description'], "Node 1")
        self.assertEqual(graph.nodes[insight1_id]['confidence'], 0.8)
        
        # Check edge attributes
        self.assertTrue(graph.has_edge(insight1_id, insight2_id))
        self.assertEqual(graph.edges[insight1_id, insight2_id]['relation_type'], "connects_to")
        self.assertEqual(graph.edges[insight1_id, insight2_id]['weight'], 0.9)
    
    def test_find_related_insights(self):
        """Test finding related insights through graph traversal."""
        # Create a chain of insights
        insight1_id = self.kg.add_insight("Root", 0.8, "test")
        insight2_id = self.kg.add_insight("Level 1", 0.7, "test")
        insight3_id = self.kg.add_insight("Level 2", 0.6, "test")
        
        self.kg.add_relation(insight1_id, insight2_id, "leads_to", 0.9)
        self.kg.add_relation(insight2_id, insight3_id, "leads_to", 0.8)
        
        # Find related insights
        related = self.kg.find_related_insights(insight1_id, max_depth=2)
        
        self.assertEqual(len(related), 2)  # Level 1 and Level 2
        
        # Check that insights are found
        related_ids = [r['id'] for r in related]
        self.assertIn(insight2_id, related_ids)
        self.assertIn(insight3_id, related_ids)
    
    def test_get_insight_statistics(self):
        """Test getting insight statistics."""
        # Add insights and relations
        self.kg.add_insight("Insight 1", 0.8, "category1")
        self.kg.add_insight("Insight 2", 0.7, "category1")
        self.kg.add_insight("Insight 3", 0.6, "category2")
        
        self.kg.add_experiment_metrics("exp_001", "run_001", "neural_network", {}, 0.8, 0.6, True, 5.0)
        self.kg.add_experiment_metrics("exp_002", "run_001", "neural_network", {}, 0.7, 0.5, False, 3.0)
        
        stats = self.kg.get_insight_statistics()
        
        self.assertEqual(stats['total_insights'], 3)
        self.assertEqual(stats['insights_by_category']['category1'], 2)
        self.assertEqual(stats['insights_by_category']['category2'], 1)
        self.assertEqual(stats['total_experiments'], 2)
        self.assertGreater(stats['confidence_stats']['average'], 0.6)
    
    def test_export_to_json(self):
        """Test exporting knowledge graph to JSON."""
        # Add test data
        insight_id = self.kg.add_insight("Test insight", 0.8, "test", {"evidence": "data"})
        self.kg.add_experiment_metrics("exp_001", "run_001", "neural_network", {"lr": 0.01}, 0.8, 0.6, True, 5.0)
        
        # Export to JSON
        export_path = os.path.join(self.temp_dir, "export.json")
        self.kg.export_to_json(export_path)
        
        # Verify export
        self.assertTrue(os.path.exists(export_path))
        
        with open(export_path, 'r') as f:
            export_data = json.load(f)
        
        self.assertIn('metadata', export_data)
        self.assertIn('insights', export_data)
        self.assertIn('relations', export_data)
        self.assertIn('experiment_metrics', export_data)
        
        self.assertEqual(len(export_data['insights']), 1)
        self.assertEqual(export_data['insights'][0]['description'], "Test insight")
    
    def test_error_handling(self):
        """Test error handling."""
        # Test invalid confidence
        with self.assertRaises(ValueError):
            self.kg.add_insight("Test", 1.5, "test")  # Invalid confidence > 1.0
        
        # Test invalid weight
        insight_id = self.kg.add_insight("Test", 0.8, "test")
        with self.assertRaises(ValueError):
            self.kg.add_relation(insight_id, insight_id, "test", 1.5)  # Invalid weight > 1.0
        
        # Test non-existent insight relation
        with self.assertRaises(ValueError):
            self.kg.add_relation(999, insight_id, "test", 0.5)  # Non-existent source
    
    def test_context_manager(self):
        """Test context manager usage."""
        with KnowledgeGraph(self.db_path, self.config) as kg:
            insight_id = kg.add_insight("Context test", 0.8, "test")
            self.assertIsNotNone(insight_id)
        
        # Database should be closed after context exit
        # (This is hard to test directly, but the context manager should work)


if __name__ == '__main__':
    unittest.main()
