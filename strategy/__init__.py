"""
Strategy Module for Layer 8: Strategic Meta-Synthesis Engine

This module provides the cognitive executive layer that interprets insights from Layer 7
and translates them into system-wide strategy updates. It represents the "thinking about
thinking" stage where the system synthesizes long-term goals, evaluates trade-offs,
and reforms its operational heuristics.

Key Components:
- StrategySynthesizer: Core reasoning engine for strategic directive generation
- OutcomeSimulator: Predictive modeling for strategy change impact assessment
- MetaPolicyEngine: System-level learning parameter adjustment engine
- StrategyLedger: Persistent audit trail for strategic decisions
- StrategyInterface: Unified API for Layer 8 operations

Core Objectives:
- Convert insights and recommendations from Layer 7 into strategic directives
- Simulate potential outcomes of strategic adjustments before implementation
- Prioritize actions based on expected long-term performance and system stability
- Maintain a Meta Strategy Ledger to record all strategic decisions and rationale
- Enable meta-policy evolution: modify how Layers 2–7 learn and adapt
"""

from .strategy_synthesizer import StrategySynthesizer
from .outcome_simulator import OutcomeSimulator, HeuristicSimulator, MonteCarloSimulator
from .meta_policy_engine import MetaPolicyEngine
from .strategy_ledger import StrategyLedger
from .strategy_interface import StrategyInterface

__all__ = [
    'StrategySynthesizer',
    'OutcomeSimulator',
    'HeuristicSimulator', 
    'MonteCarloSimulator',
    'MetaPolicyEngine',
    'StrategyLedger',
    'StrategyInterface'
]

__version__ = '1.0.0'
__author__ = 'Meta Automation AI System'
