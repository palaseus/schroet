# observation/__init__.py
"""
Layer 5: Observation & Meta-Metrics Package

This package provides comprehensive observation and meta-metrics capabilities
for the Meta Automation AI system, including:

- SystemObserver: Real-time metrics collection from Layers 1-4
- MetricsDatabase: SQLite persistence and querying
- MetaMetricsAnalyzer: Higher-order metrics computation
- AnomalyDetector: Statistical anomaly detection
- ObservationEngine: Main API integrating all components

Key Features:
- Real-time and periodic metrics collection
- SQLite-based persistence with configurable retention
- Statistical anomaly detection with configurable thresholds
- Meta-metrics analysis for system insights
- Configurable passive/active feedback modes
- Integration with Layers 1-4 for comprehensive monitoring
"""

from .metrics_database import MetricsDatabase
from .system_observer import SystemObserver
from .meta_metrics_analyzer import MetaMetricsAnalyzer
from .anomaly_detector import AnomalyDetector
from .observation_engine import ObservationEngine

__all__ = [
    'MetricsDatabase',
    'SystemObserver', 
    'MetaMetricsAnalyzer',
    'AnomalyDetector',
    'ObservationEngine'
]
