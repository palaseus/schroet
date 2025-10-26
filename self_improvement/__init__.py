"""
Layer 11: Continuous Self-Improvement & Stress-Testing Engine

This module provides autonomous orchestration, stress-testing, and optimization
for Layers 5-10 while maintaining full safety and governance compliance.

Key Components:
- PerformanceMonitor: Monitors Layers 5-10 for performance plateaus and anomalies
- ImprovementGenerator: Generates actionable improvement proposals
- StressTestSuite: Executes comprehensive stress tests
- SandboxManager: Manages hybrid sandbox environments
- RiskAssessor: Evaluates risk and applies Pareto optimization
- ImprovementLedger: Tracks all Layer 11 activities
- Layer11Interface: Unified API for all Layer 11 functions
"""

from .improvement_ledger import ImprovementLedger
from .performance_monitor import PerformanceMonitor
from .improvement_generator import ImprovementGenerator
from .stress_test_suite import StressTestSuite
from .sandbox_manager import SandboxManager
from .risk_assessor import RiskAssessor
from .layer11_interface import Layer11Interface

__version__ = "1.0.0"
__all__ = [
    "ImprovementLedger",
    "PerformanceMonitor", 
    "ImprovementGenerator",
    "StressTestSuite",
    "SandboxManager",
    "RiskAssessor",
    "Layer11Interface"
]
