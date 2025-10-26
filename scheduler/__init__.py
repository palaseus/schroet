"""
Scheduler Package for Layer 4 Scheduler & Orchestrator

This package provides the scheduling and orchestration capabilities for the Meta Automation AI system.
It manages experiment execution lifecycle, prioritization, and resource allocation.

Modules:
- JobQueueManager: Track experiment jobs, status, and persistence
- PriorityScheduler: Prioritize experiments based on fitness/novelty/resources
- ParallelExecutor: Execute experiments sequentially or in parallel
- OrchestratorEngine: Main API integrating all components
"""

# Import all modules for easy access
try:
    from .job_queue_manager import JobQueueManager
except ImportError:
    JobQueueManager = None

try:
    from .priority_scheduler import PriorityScheduler
except ImportError:
    PriorityScheduler = None

try:
    from .parallel_executor import ParallelExecutor
except ImportError:
    ParallelExecutor = None

try:
    from .orchestrator_engine import OrchestratorEngine
except ImportError:
    OrchestratorEngine = None

__all__ = [
    'JobQueueManager',
    'PriorityScheduler', 
    'ParallelExecutor',
    'OrchestratorEngine'
]
