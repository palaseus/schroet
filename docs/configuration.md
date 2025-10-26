# Configuration Guide

## Overview

The framework uses a unified configuration system with JSON-based configuration files. The main configuration file is `meta_automation_config.json`, which contains settings for all components.

## Main Configuration File

**Location**: `meta_automation_config.json`

### Structure
```json
{
  "system_name": "Autonomous Experimentation Framework",
  "version": "1.0.0",
  "global_settings": {
    "log_level": "INFO",
    "data_retention_days": 30,
    "backup_enabled": true,
    "monitoring_enabled": true
  },
  "component_configs": {
    "experiment_management": { ... },
    "performance_evaluation": { ... },
    "observation_engine": { ... },
    "insight_generation": { ... },
    "strategic_synthesis": { ... },
    "architectural_evolution": { ... },
    "governance_framework": { ... },
    "self_improvement": { ... }
  },
  "policy_files": { ... },
  "database_files": { ... }
}
```

## Component Configurations

### Experiment Management
```json
{
  "experiment_management": {
    "generation_mode": "manual",
    "simulation_mode": "heuristic",
    "confidence_threshold": 0.75,
    "max_strategic_shift": 0.2,
    "ledger_path": "./strategy_ledger.db",
    "meta_policy_path": "./meta_policy.json",
    "simulation_config": {
      "historical_data_window": 5,
      "monte_carlo_iterations": 1000,
      "confidence_level": 0.95,
      "pattern_threshold": 0.7,
      "trend_weight": 0.3,
      "correlation_weight": 0.7,
      "sampling_method": "bootstrap",
      "outcome_metrics": ["accuracy", "diversity", "stability", "novelty"]
    },
    "safety_config": {
      "require_manual_approval": true,
      "max_performance_degradation": 0.1,
      "enable_automatic_rollback": false,
      "validation_required": true
    }
  }
}
```

### Performance Evaluation
```json
{
  "performance_evaluation": {
    "fitness_weights": {
      "accuracy": 0.4,
      "efficiency": 0.3,
      "robustness": 0.2,
      "novelty": 0.1
    },
    "novelty_config": {
      "archive_size": 1000,
      "novelty_threshold": 0.1,
      "behavioral_dimensions": ["performance", "efficiency", "stability"]
    },
    "metrics_config": {
      "collection_interval": 60,
      "retention_period": 30,
      "aggregation_methods": ["mean", "median", "std", "percentile"]
    }
  }
}
```

### Observation Engine
```json
{
  "observation_engine": {
    "monitoring_config": {
      "collection_interval": 30,
      "anomaly_detection_enabled": true,
      "trend_analysis_enabled": true,
      "alert_threshold": 2.5
    },
    "anomaly_detection": {
      "methods": ["statistical", "isolation_forest", "autoencoder"],
      "sensitivity": 0.1,
      "window_size": 100,
      "min_samples": 10
    },
    "metrics_config": {
      "cpu_usage": true,
      "memory_usage": true,
      "execution_time": true,
      "success_rate": true,
      "error_rate": true
    }
  }
}
```

### Insight Generation
```json
{
  "insight_generation": {
    "pattern_mining": {
      "min_support": 0.1,
      "min_confidence": 0.7,
      "max_pattern_length": 10,
      "algorithms": ["frequent", "association", "sequential"]
    },
    "knowledge_graph": {
      "max_nodes": 10000,
      "max_edges": 50000,
      "similarity_threshold": 0.8,
      "update_frequency": 300
    },
    "behavior_analysis": {
      "clustering_method": "kmeans",
      "max_clusters": 10,
      "feature_selection": true,
      "dimensionality_reduction": "pca"
    }
  }
}
```

### Strategic Synthesis
```json
{
  "strategic_synthesis": {
    "synthesis_mode": "manual",
    "simulation_mode": "heuristic",
    "confidence_threshold": 0.75,
    "max_strategic_shift": 0.2,
    "mcda_weights": {
      "confidence": 0.25,
      "risk": 0.25,
      "coherence_impact": 0.25,
      "strategic_alignment": 0.25
    },
    "outcome_simulation": {
      "monte_carlo_iterations": 1000,
      "confidence_level": 0.95,
      "scenario_count": 100,
      "time_horizon": 30
    }
  }
}
```

### Architectural Evolution
```json
{
  "architectural_evolution": {
    "evolution_mode": "observer",
    "simulation_mode": "heuristic",
    "confidence_threshold": 0.85,
    "max_structural_shift": 0.25,
    "immutable_components": ["core_engine"],
    "monitoring_config": {
      "performance_window": 10,
      "trigger_evaluation_interval": 300,
      "metrics_sources": {
        "performance_db": "./metrics.db",
        "insight_kg": "./insight_cache.db",
        "strategy_ledger": "./strategy_ledger.db"
      }
    },
    "simulation_config": {
      "sandbox_mode": "configuration_clone",
      "monte_carlo_iterations": 500,
      "confidence_level": 0.95,
      "historical_baseline_window": 20
    },
    "safety": {
      "require_simulation": true,
      "require_manual_approval": true,
      "max_performance_degradation": 0.05,
      "enable_automatic_rollback": false
    }
  }
}
```

### Governance Framework
```json
{
  "governance_framework": {
    "governance_mode": "observer_advisory",
    "constitution_path": "./system_constitution.json",
    "ledger_path": "./governance_ledger.db",
    "monitoring_config": {
      "audit_interval_seconds": 300,
      "coherence_check_interval_seconds": 600,
      "monitored_components": ["experiment_management", "strategic_synthesis", "architectural_evolution"],
      "enable_real_time_auditing": true
    },
    "arbitration_config": {
      "mcda_weights": {
        "confidence": 0.25,
        "risk": 0.25,
        "coherence_impact": 0.25,
        "strategic_alignment": 0.25
      },
      "pareto_optimization": true,
      "require_explanation": true
    },
    "coherence_config": {
      "contradiction_penalty": 0.15,
      "inconsistency_penalty": 0.10,
      "drift_penalty": 0.05,
      "min_acceptable_score": 0.70
    },
    "enforcement_config": {
      "conditional_enforcement": true,
      "risk_threshold": 0.6,
      "auto_block_critical_violations": true,
      "human_notification_triggers": [
        "critical_violation",
        "coherence_score_below_threshold",
        "multiple_conflicts_detected"
      ]
    }
  }
}
```

### Self-Improvement Engine
```json
{
  "self_improvement": {
    "autonomy_mode": "advisory_conditional",
    "confidence_threshold_auto_apply": 0.85,
    "risk_threshold_max": 0.4,
    "monitored_components": ["performance_evaluation", "experiment_management", "strategic_synthesis", "architectural_evolution", "governance_framework"],
    "monitoring_config": {
      "performance_window": 20,
      "anomaly_detection_threshold": 2.5,
      "plateau_detection_window": 10,
      "metrics_collection_interval": 300
    },
    "stress_test_config": {
      "high_volume_multiplier": 50,
      "conflict_injection_count": 5,
      "violation_test_severity": ["warning", "critical"],
      "cascade_failure_components": ["experiment_management", "strategic_synthesis", "architectural_evolution"],
      "enable_rollback_snapshots": true
    },
    "sandbox_config": {
      "use_evolution_simulator": true,
      "create_dedicated_sandboxes": true,
      "comparison_validation": true,
      "sandbox_timeout_minutes": 30
    },
    "improvement_config": {
      "max_proposals_per_cycle": 10,
      "proposal_types": ["parameter_tuning", "strategy_refinement", "architectural_optimization", "governance_adjustment"],
      "multi_criteria_weights": {
        "performance": 0.3,
        "safety": 0.3,
        "coherence": 0.2,
        "feasibility": 0.2
      },
      "pareto_optimization": true
    },
    "reporting_config": {
      "export_formats": ["json", "cli"],
      "comprehensive_reports": true,
      "trend_analysis": true,
      "audit_trail": true
    }
  }
}
```

## Policy Files

### Meta Policy
**Location**: `meta_policy.json`

Defines high-level policies for strategic synthesis:
```json
{
  "policies": [
    {
      "name": "performance_optimization",
      "description": "Optimize for performance metrics",
      "conditions": ["performance_degradation > 0.1"],
      "actions": ["increase_experimentation", "adjust_parameters"],
      "priority": "high"
    }
  ]
}
```

### Architectural Policy
**Location**: `architectural_policy.json`

Defines safety rules for architectural changes:
```json
{
  "safety_rules": [
    {
      "name": "core_engine_protection",
      "description": "Protect core engine from modification",
      "target": "core_engine",
      "action": "block",
      "severity": "critical"
    }
  ]
}
```

### System Constitution
**Location**: `system_constitution.json`

Defines fundamental system principles:
```json
{
  "constitution": {
    "principles": [
      {
        "name": "safety_first",
        "description": "Safety takes precedence over performance",
        "enforcement": "mandatory"
      }
    ],
    "violations": [
      {
        "type": "safety_violation",
        "severity": "critical",
        "action": "block_execution"
      }
    ]
  }
}
```

## Database Configuration

### Database Files
- `strategy_ledger.db`: Strategic synthesis data
- `meta_evolution_ledger.db`: Architectural evolution data
- `governance_ledger.db`: Governance audit data
- `improvement_ledger.db`: Self-improvement data
- `metrics.db`: Performance metrics
- `insight_cache.db`: Insight generation cache

### Database Settings
```json
{
  "database_files": {
    "strategy_ledger": "./strategy_ledger.db",
    "meta_evolution_ledger": "./meta_evolution_ledger.db",
    "governance_ledger": "./governance_ledger.db",
    "improvement_ledger": "./improvement_ledger.db",
    "metrics": "./metrics.db",
    "insight_cache": "./insight_cache.db"
  },
  "database_config": {
    "connection_timeout": 30,
    "max_connections": 10,
    "backup_frequency": "daily",
    "retention_period": 90
  }
}
```

## Environment Variables

### Logging
```bash
export LOG_LEVEL=INFO
export LOG_FILE=/path/to/logfile.log
export LOG_FORMAT=json
```

### Database
```bash
export DATABASE_URL=sqlite:///path/to/database.db
export DATABASE_POOL_SIZE=10
```

### Security
```bash
export EXECUTION_TIMEOUT=30
export MEMORY_LIMIT_MB=100
export CPU_LIMIT_SEC=60
```

## Configuration Validation

The framework includes configuration validation:

```python
from core.config_validator import ConfigValidator

validator = ConfigValidator()
is_valid, errors = validator.validate_config("meta_automation_config.json")

if not is_valid:
    for error in errors:
        print(f"Configuration error: {error}")
```

## Dynamic Configuration

Components support runtime configuration updates:

```python
from core.config_manager import ConfigManager

config_manager = ConfigManager()
config_manager.update_component_config("experiment_management", {
    "confidence_threshold": 0.8
})
```

## Best Practices

1. **Version Control**: Keep configuration files in version control
2. **Validation**: Always validate configurations before deployment
3. **Documentation**: Document all configuration changes
4. **Testing**: Test configuration changes in sandbox environments
5. **Backup**: Maintain backups of working configurations
6. **Monitoring**: Monitor configuration impact on system performance
