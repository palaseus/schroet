# meta_arch/__init__.py
"""
Meta-Architectural Evolution Engine (Layer 9)

This package provides the self-reflexive layer that continuously analyzes
the performance, stability, and inter-layer interactions of the entire
Meta Automation AI system, enabling architectural evolution.

Key Components:
- ArchitectureMonitor: Observes cross-layer performance and detects inefficiencies
- EvolutionSimulator: Safely simulates architectural changes in sandbox
- EvolutionController: Manages architectural change proposals
- MetaEvolutionLedger: Persistent audit trail for architectural decisions
- ArchitecturalPolicyEngine: Defines and enforces safety rules
- Layer9Interface: Unified API for Layer 9 operations
"""

from .architecture_monitor import ArchitectureMonitor
from .evolution_simulator import EvolutionSimulator
from .evolution_controller import EvolutionController
from .meta_evolution_ledger import MetaEvolutionLedger
from .architectural_policy_engine import ArchitecturalPolicyEngine
from .layer9_interface import Layer9Interface

__all__ = [
    'ArchitectureMonitor',
    'EvolutionSimulator', 
    'EvolutionController',
    'MetaEvolutionLedger',
    'ArchitecturalPolicyEngine',
    'Layer9Interface'
]

__version__ = '1.0.0'
