# API Reference

## Core Execution Engine

### CoreEngine

Main execution engine for secure code execution.

#### Constructor
```python
CoreEngine(config: Dict[str, Any])
```

**Parameters:**
- `config`: Configuration dictionary with execution parameters

**Configuration Options:**
- `timeout`: Maximum execution time in seconds (default: 30)
- `memory_limit_mb`: Maximum memory usage in MB (default: 100)
- `cpu_limit_sec`: Maximum CPU time in seconds (default: 60)
- `log_file`: Path to log file (default: auto-generated)
- `log_level`: Logging level (default: "INFO")

#### Methods

##### execute_code
```python
execute_code(code: str, execution_id: str = None) -> ExecutionResult
```

Execute Python code in a sandboxed environment.

**Parameters:**
- `code`: Python code to execute
- `execution_id`: Optional execution identifier

**Returns:**
- `ExecutionResult`: Object containing execution results

**Example:**
```python
engine = CoreEngine({'timeout': 30})
result = engine.execute_code("print('Hello, World!')")
print(result.output)  # "Hello, World!"
print(result.success)  # True
```

##### execute_expression
```python
execute_expression(expression: str, execution_id: str = None) -> ExecutionResult
```

Execute a Python expression and return the result.

**Parameters:**
- `expression`: Python expression to evaluate
- `execution_id`: Optional execution identifier

**Returns:**
- `ExecutionResult`: Object containing evaluation results

##### get_status
```python
get_status() -> Dict[str, Any]
```

Get current engine status and metrics.

**Returns:**
- Dictionary containing status information

##### reset_metrics
```python
reset_metrics() -> None
```

Reset performance metrics.

## Experiment Management

### ExperimentLoopManager

Manages experimental loops and batch processing.

#### Constructor
```python
ExperimentLoopManager(config: Dict[str, Any])
```

#### Methods

##### run_experiment_cycle
```python
run_experiment_cycle(dry_run: bool = False) -> Dict[str, Any]
```

Run a single experiment cycle.

**Parameters:**
- `dry_run`: If True, simulate without actual execution

**Returns:**
- Dictionary containing cycle results

##### run_batch_experiment_cycle
```python
run_batch_experiment_cycle(batch_size: int = None, dry_run: bool = False) -> Dict[str, Any]
```

Run a batch of experiments.

**Parameters:**
- `batch_size`: Number of experiments to run
- `dry_run`: If True, simulate without actual execution

**Returns:**
- Dictionary containing batch results

##### save_state
```python
save_state(filepath: str) -> bool
```

Save current state to file.

**Parameters:**
- `filepath`: Path to save state file

**Returns:**
- True if successful

##### load_state
```python
load_state(filepath: str) -> bool
```

Load state from file.

**Parameters:**
- `filepath`: Path to state file

**Returns:**
- True if successful

## Performance Evaluation

### FitnessCalculator

Calculates multi-objective fitness metrics.

#### Constructor
```python
FitnessCalculator(config: Dict[str, Any])
```

#### Methods

##### calculate_fitness
```python
calculate_fitness(experiment_result: Dict[str, Any]) -> FitnessResult
```

Calculate fitness metrics for an experiment result.

**Parameters:**
- `experiment_result`: Result from experiment execution

**Returns:**
- `FitnessResult`: Object containing fitness metrics

##### calculate_multi_objective_fitness
```python
calculate_multi_objective_fitness(results: List[Dict[str, Any]]) -> List[FitnessResult]
```

Calculate fitness for multiple experiment results.

**Parameters:**
- `results`: List of experiment results

**Returns:**
- List of fitness results

### NoveltyTracker

Tracks novelty in experimental results.

#### Constructor
```python
NoveltyTracker(config: Dict[str, Any])
```

#### Methods

##### calculate_novelty
```python
calculate_novelty(result: Dict[str, Any]) -> float
```

Calculate novelty score for a result.

**Parameters:**
- `result`: Experiment result

**Returns:**
- Novelty score (0.0 to 1.0)

##### update_archive
```python
update_archive(result: Dict[str, Any]) -> None
```

Update the novelty archive with a new result.

**Parameters:**
- `result`: Experiment result to add to archive

## Observation Engine

### SystemObserver

Monitors system performance and metrics.

#### Constructor
```python
SystemObserver(config: Dict[str, Any])
```

#### Methods

##### collect_metrics
```python
collect_metrics() -> Dict[str, Any]
```

Collect current system metrics.

**Returns:**
- Dictionary containing system metrics

##### detect_anomalies
```python
detect_anomalies(metrics: Dict[str, Any]) -> List[Anomaly]
```

Detect anomalies in system metrics.

**Parameters:**
- `metrics`: System metrics to analyze

**Returns:**
- List of detected anomalies

##### get_performance_trends
```python
get_performance_trends(time_window: int = 3600) -> Dict[str, Any]
```

Get performance trends over time window.

**Parameters:**
- `time_window`: Time window in seconds

**Returns:**
- Dictionary containing trend analysis

### AnomalyDetector

Detects anomalies in system behavior.

#### Constructor
```python
AnomalyDetector(config: Dict[str, Any])
```

#### Methods

##### detect_anomalies
```python
detect_anomalies(data: List[float], method: str = "statistical") -> List[Anomaly]
```

Detect anomalies in time series data.

**Parameters:**
- `data`: Time series data
- `method`: Detection method ("statistical", "isolation_forest", "autoencoder")

**Returns:**
- List of detected anomalies

##### train_model
```python
train_model(training_data: List[float]) -> bool
```

Train anomaly detection model.

**Parameters:**
- `training_data`: Training data for model

**Returns:**
- True if training successful

## Insight Generation

### InsightEngine

Generates insights from experimental data.

#### Constructor
```python
InsightEngine(config: Dict[str, Any])
```

#### Methods

##### generate_insights
```python
generate_insights(data: List[Dict[str, Any]]) -> List[Insight]
```

Generate insights from experimental data.

**Parameters:**
- `data`: List of experimental results

**Returns:**
- List of generated insights

##### extract_patterns
```python
extract_patterns(data: List[Dict[str, Any]]) -> List[Pattern]
```

Extract patterns from data.

**Parameters:**
- `data`: Experimental data

**Returns:**
- List of extracted patterns

##### build_knowledge_graph
```python
build_knowledge_graph(insights: List[Insight]) -> KnowledgeGraph
```

Build knowledge graph from insights.

**Parameters:**
- `insights`: List of insights

**Returns:**
- Knowledge graph object

### PatternMiner

Mines patterns from experimental data.

#### Constructor
```python
PatternMiner(config: Dict[str, Any])
```

#### Methods

##### mine_frequent_patterns
```python
mine_frequent_patterns(data: List[List[str]], min_support: float = 0.1) -> List[Pattern]
```

Mine frequent patterns from data.

**Parameters:**
- `data`: Transaction data
- `min_support`: Minimum support threshold

**Returns:**
- List of frequent patterns

##### mine_association_rules
```python
mine_association_rules(patterns: List[Pattern], min_confidence: float = 0.7) -> List[AssociationRule]
```

Mine association rules from patterns.

**Parameters:**
- `patterns`: Frequent patterns
- `min_confidence`: Minimum confidence threshold

**Returns:**
- List of association rules

## Strategic Synthesis

### StrategyInterface

Manages strategic synthesis and decision making.

#### Constructor
```python
StrategyInterface(config: Dict[str, Any])
```

#### Methods

##### run_synthesis_cycle
```python
run_synthesis_cycle(insights: List[Insight], dry_run: bool = False) -> Dict[str, Any]
```

Run strategic synthesis cycle.

**Parameters:**
- `insights`: List of insights to synthesize
- `dry_run`: If True, simulate without execution

**Returns:**
- Dictionary containing synthesis results

##### generate_strategies
```python
generate_strategies(insights: List[Insight]) -> List[Strategy]
```

Generate strategies from insights.

**Parameters:**
- `insights`: List of insights

**Returns:**
- List of generated strategies

##### evaluate_strategies
```python
evaluate_strategies(strategies: List[Strategy]) -> List[StrategyEvaluation]
```

Evaluate strategies using simulation.

**Parameters:**
- `strategies`: List of strategies to evaluate

**Returns:**
- List of strategy evaluations

### OutcomeSimulator

Simulates strategy outcomes.

#### Constructor
```python
OutcomeSimulator(config: Dict[str, Any])
```

#### Methods

##### simulate_outcome
```python
simulate_outcome(strategy: Strategy, iterations: int = 1000) -> SimulationResult
```

Simulate strategy outcome.

**Parameters:**
- `strategy`: Strategy to simulate
- `iterations`: Number of simulation iterations

**Returns:**
- Simulation result object

##### monte_carlo_simulation
```python
monte_carlo_simulation(strategy: Strategy, iterations: int = 1000) -> MonteCarloResult
```

Run Monte Carlo simulation.

**Parameters:**
- `strategy`: Strategy to simulate
- `iterations`: Number of iterations

**Returns:**
- Monte Carlo result object

## Architectural Evolution

### ArchitectureMonitor

Monitors system architecture and performance.

#### Constructor
```python
ArchitectureMonitor(config: Dict[str, Any])
```

#### Methods

##### analyze_system_health
```python
analyze_system_health() -> SystemHealthReport
```

Analyze current system health.

**Returns:**
- System health report

##### detect_inefficiencies
```python
detect_inefficiencies() -> List[Inefficiency]
```

Detect system inefficiencies.

**Returns:**
- List of detected inefficiencies

##### get_trigger_events
```python
get_trigger_events() -> List[TriggerEvent]
```

Get events that trigger architectural changes.

**Returns:**
- List of trigger events

### EvolutionSimulator

Simulates architectural changes.

#### Constructor
```python
EvolutionSimulator(config: Dict[str, Any])
```

#### Methods

##### simulate_change
```python
simulate_change(change: ArchitecturalChange) -> SimulationResult
```

Simulate an architectural change.

**Parameters:**
- `change`: Architectural change to simulate

**Returns:**
- Simulation result

##### create_sandbox
```python
create_sandbox() -> SandboxEnvironment
```

Create sandbox environment for testing.

**Returns:**
- Sandbox environment object

##### compare_configurations
```python
compare_configurations(config1: Dict, config2: Dict) -> ComparisonResult
```

Compare two system configurations.

**Parameters:**
- `config1`: First configuration
- `config2`: Second configuration

**Returns:**
- Comparison result

## Governance Framework

### Layer10Interface

Main interface for governance operations.

#### Constructor
```python
Layer10Interface(config: Dict[str, Any])
```

#### Methods

##### run_governance_cycle
```python
run_governance_cycle(dry_run: bool = False) -> Dict[str, Any]
```

Run governance cycle.

**Parameters:**
- `dry_run`: If True, simulate without execution

**Returns:**
- Dictionary containing governance results

##### validate_action
```python
validate_action(action: Dict[str, Any]) -> ValidationResult
```

Validate an action against governance rules.

**Parameters:**
- `action`: Action to validate

**Returns:**
- Validation result

##### arbitrate_conflicts
```python
arbitrate_conflicts(conflicts: List[Conflict]) -> ArbitrationResult
```

Arbitrate conflicts between components.

**Parameters:**
- `conflicts`: List of conflicts to arbitrate

**Returns:**
- Arbitration result

##### check_system_coherence
```python
check_system_coherence() -> CoherenceReport
```

Check system coherence.

**Returns:**
- Coherence report

### ConstitutionalFramework

Validates actions against constitutional rules.

#### Constructor
```python
ConstitutionalFramework(constitution_path: str)
```

#### Methods

##### validate_action
```python
validate_action(action: Dict[str, Any]) -> ValidationResult
```

Validate action against constitution.

**Parameters:**
- `action`: Action to validate

**Returns:**
- Validation result

##### check_compliance
```python
check_compliance(component_output: Dict[str, Any]) -> ComplianceResult
```

Check component output compliance.

**Parameters:**
- `component_output`: Component output to check

**Returns:**
- Compliance result

## Self-Improvement Engine

### Layer11Interface

Main interface for self-improvement operations.

#### Constructor
```python
Layer11Interface(config: Dict[str, Any])
```

#### Methods

##### run_improvement_cycle
```python
run_improvement_cycle(dry_run: bool = False) -> Dict[str, Any]
```

Run self-improvement cycle.

**Parameters:**
- `dry_run`: If True, simulate without execution

**Returns:**
- Dictionary containing improvement results

##### execute_stress_tests
```python
execute_stress_tests(test_types: List[str] = None) -> List[StressTestResult]
```

Execute stress tests on the system.

**Parameters:**
- `test_types`: Types of stress tests to run

**Returns:**
- List of stress test results

##### get_system_health_report
```python
get_system_health_report() -> HealthReport
```

Get comprehensive system health report.

**Returns:**
- System health report

##### rollback_improvement
```python
rollback_improvement(improvement_id: str) -> bool
```

Rollback a specific improvement.

**Parameters:**
- `improvement_id`: ID of improvement to rollback

**Returns:**
- True if rollback successful

### PerformanceMonitor

Monitors system performance for improvements.

#### Constructor
```python
PerformanceMonitor(config: Dict[str, Any])
```

#### Methods

##### collect_metrics
```python
collect_metrics() -> Dict[str, Any]
```

Collect performance metrics from all components.

**Returns:**
- Dictionary containing performance metrics

##### detect_anomalies
```python
detect_anomalies(metrics: Dict[str, Any]) -> List[Anomaly]
```

Detect performance anomalies.

**Parameters:**
- `metrics`: Performance metrics to analyze

**Returns:**
- List of detected anomalies

##### detect_performance_plateaus
```python
detect_performance_plateaus(metrics: Dict[str, Any]) -> List[Plateau]
```

Detect performance plateaus.

**Parameters:**
- `metrics`: Performance metrics to analyze

**Returns:**
- List of detected plateaus

### ImprovementGenerator

Generates improvement proposals.

#### Constructor
```python
ImprovementGenerator(config: Dict[str, Any])
```

#### Methods

##### generate_proposals
```python
generate_proposals(performance_summary: Dict[str, Any]) -> List[ImprovementProposal]
```

Generate improvement proposals.

**Parameters:**
- `performance_summary`: Performance summary data

**Returns:**
- List of improvement proposals

##### analyze_performance_data
```python
analyze_performance_data(data: Dict[str, Any]) -> AnalysisResult
```

Analyze performance data for improvement opportunities.

**Parameters:**
- `data`: Performance data to analyze

**Returns:**
- Analysis result

##### score_proposals
```python
score_proposals(proposals: List[ImprovementProposal]) -> List[ScoredProposal]
```

Score improvement proposals.

**Parameters:**
- `proposals`: List of proposals to score

**Returns:**
- List of scored proposals

## Data Structures

### ExecutionResult
```python
@dataclass
class ExecutionResult:
    success: bool
    output: str
    error: Optional[str]
    execution_time: float
    resource_usage: Dict[str, Any]
    execution_id: str
```

### FitnessResult
```python
@dataclass
class FitnessResult:
    overall_fitness: float
    accuracy: float
    efficiency: float
    robustness: float
    novelty: float
    metrics: Dict[str, Any]
```

### Insight
```python
@dataclass
class Insight:
    insight_id: str
    type: str
    description: str
    confidence: float
    evidence: List[str]
    recommendations: List[str]
    timestamp: datetime
```

### Strategy
```python
@dataclass
class Strategy:
    strategy_id: str
    name: str
    description: str
    parameters: Dict[str, Any]
    expected_outcome: Dict[str, Any]
    confidence: float
    risk_score: float
```

### ImprovementProposal
```python
@dataclass
class ImprovementProposal:
    proposal_id: str
    type: str
    target_component: str
    description: str
    expected_improvement: Dict[str, Any]
    risk_assessment: Dict[str, Any]
    implementation_plan: List[str]
    confidence: float
```
