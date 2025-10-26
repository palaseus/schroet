# Autonomous Experimentation Framework

A research framework for autonomous experimentation and adaptive system optimization.

## Overview

This framework implements a multi-component system for autonomous experimentation, performance monitoring, and adaptive optimization. The system is designed for research into self-improving computational systems and automated experimental design.

## Key Components

### Core Execution Engine
- **Location**: `core/engine.py`
- **Purpose**: Provides secure code execution with resource monitoring and timeout handling
- **Features**: 
  - Sandboxed execution environment
  - Resource usage tracking
  - Automatic timeout management
  - Comprehensive logging

### Experiment Management
- **Location**: `experiment_generator/`
- **Purpose**: Generates and manages experimental configurations
- **Components**:
  - Template-based experiment generation
  - Parameter randomization
  - Mutation-based variation
  - Batch processing capabilities

### Performance Evaluation
- **Location**: `evaluation/`
- **Purpose**: Evaluates experimental outcomes and calculates fitness metrics
- **Features**:
  - Multi-objective fitness calculation
  - Novelty detection and tracking
  - Performance metrics analysis
  - Statistical evaluation methods

### Observation and Monitoring
- **Location**: `observation/`
- **Purpose**: Monitors system performance and detects anomalies
- **Capabilities**:
  - Real-time metrics collection
  - Anomaly detection algorithms
  - Performance trend analysis
  - System health monitoring

### Insight Generation
- **Location**: `insight/`
- **Purpose**: Analyzes experimental data to generate actionable insights
- **Features**:
  - Pattern mining algorithms
  - Knowledge graph construction
  - Behavioral analysis
  - Feedback generation

### Strategic Synthesis
- **Location**: `strategy/`
- **Purpose**: Synthesizes insights into strategic recommendations
- **Components**:
  - Multi-objective decision analysis
  - Outcome simulation
  - Policy management
  - Strategic reasoning

### Architectural Evolution
- **Location**: `meta_arch/`
- **Purpose**: Manages architectural changes and system evolution
- **Features**:
  - Performance monitoring
  - Evolution simulation
  - Sandbox environments
  - Rollback capabilities

### Governance Framework
- **Location**: `governance/`
- **Purpose**: Ensures system coherence and compliance
- **Components**:
  - Constitutional validation
  - Cross-component auditing
  - Decision arbitration
  - Coherence monitoring

### Self-Improvement Engine
- **Location**: `self_improvement/`
- **Purpose**: Enables autonomous system optimization
- **Capabilities**:
  - Performance monitoring
  - Improvement proposal generation
  - Stress testing
  - Risk assessment

## Configuration

The system uses a unified configuration approach:

- **Main Config**: `meta_automation_config.json` - Central configuration file
- **Policy Files**: Various JSON files defining system policies and constraints
- **Database Files**: SQLite databases for persistent storage

## Usage

### Quick Start

```bash
# Run the complete system
python meta_automation_runner.py --full-system

# Get system status
python meta_automation_runner.py --status
```

### Individual Components

Each component can be run independently:

```bash
# Experiment management
python experiment_loop_manager.py

# Individual component testing
python -m unittest tests.test_core_engine -v
python -m unittest tests.evaluation.test_fitness_calculator -v
```

## Testing

The framework includes comprehensive testing:

- **Unit Tests**: Individual component testing
- **Integration Tests**: Cross-component functionality
- **System Tests**: End-to-end scenarios

Run tests with:
```bash
python -m unittest discover tests/ -v
```

## Research Applications

This framework is designed for research in:

- Autonomous experimental design
- Self-improving systems
- Adaptive optimization
- Multi-objective decision making
- System coherence and governance
- Performance monitoring and analysis

## Documentation

- [Architecture Overview](docs/architecture.md)
- [Component Details](docs/components.md)
- [Configuration Guide](docs/configuration.md)
- [API Reference](docs/api.md)
- [Research Applications](docs/research.md)
- [Testing Guide](docs/testing.md)
- [Troubleshooting](docs/troubleshooting.md)

## Contributing

This is a research framework. For contributions or questions, please refer to the documentation in the `docs/` directory.

## License

Research use only.