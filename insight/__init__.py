"""
Layer 7: Emergent Insight Engine

This module provides the Emergent Insight Engine that analyzes experiment archives,
detects patterns, and provides cognitive feedback to improve the entire Meta Automation AI system.

Key Features:
- Cross-experiment pattern mining using hybrid statistical + ML clustering
- Emergent behavior detection and analysis
- Knowledge graph with SQLite + NetworkX hybrid storage
- Cognitive feedback loop for system improvement
- Configurable explainability and execution modes

Main Components:
- InsightEngine: Main API for Layer 7
- ArchiveProcessor: Extract and parse Layer 6 archives
- PatternMiner: Statistical correlation + ML clustering analysis
- BehaviorDetector: Emergent behavior detection
- KnowledgeGraph: Persistent knowledge storage and reasoning
- FeedbackGenerator: Actionable recommendation generation

Usage:
    from insight import InsightEngine
    
    config = {
        "pattern_mining": "hybrid",
        "knowledge_graph": "hybrid",
        "feedback_integration": "hybrid",
        "explainability": "configurable",
        "execution_trigger": "configurable",
        "params": {
            "correlation_threshold": 0.7,
            "cluster_algorithm": "DBSCAN",
            "min_cluster_size": 3,
            "auto_update": True,
            "recommendation_path": "./insights/recommendations.json",
            "insight_cache": "./insight_cache.db",
            "min_experiments_for_analysis": 10,
            "explainability_level": "basic"
        }
    }
    
    engine = InsightEngine(config)
    insights = engine.analyze_archives(['layer6_run_*.tar.gz'])
    recommendations = engine.get_recommendations()
"""

__version__ = "1.0.0"
__author__ = "Meta Automation AI System"

from .insight_engine import InsightEngine
from .archive_processor import ArchiveProcessor
from .pattern_miner import PatternMiner
from .behavior_detector import BehaviorDetector
from .knowledge_graph import KnowledgeGraph
from .feedback_generator import FeedbackGenerator

__all__ = [
    'InsightEngine',
    'ArchiveProcessor', 
    'PatternMiner',
    'BehaviorDetector',
    'KnowledgeGraph',
    'FeedbackGenerator'
]
