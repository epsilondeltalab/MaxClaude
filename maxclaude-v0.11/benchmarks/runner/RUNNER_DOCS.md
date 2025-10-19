# Benchmark Runner Documentation

## Overview

The `BenchmarkRunner` class orchestrates execution of benchmark scenarios, comparing MaxClaude performance against vanilla Claude Code.

## Architecture

### Key Components

1. **BenchmarkRunner**: Main orchestrator
   - Loads scenario definitions
   - Sets up isolated workspaces
   - Executes Claude Code with prompts
   - Collects comprehensive metrics
   - Validates results
   - Stores JSON results

2. **Workspace Management**:
   - Each run gets a fresh temporary workspace
   - Projects cloned from templates
   - Environment configured (baseline vs MaxClaude)
   - Cleanup after execution

3. **Metrics Collection**:
   - Execution: duration, turn count, success
   - Tokens: input/output, cost, per-turn breakdown
   - Quality: test results, coverage, linting
   - Behavior: file operations, tool calls, errors
   - MaxClaude: mod activations, RAG injections

4. **Results Storage**:
   - JSON files in `results/{config}/`
   - One file per run: `{scenario_id}_run{n}.json`
   - Comprehensive data for analysis

## Usage

### Command Line

```bash
# Run baseline configuration
python -m runner.benchmark_runner baseline

# Run MaxClaude configuration
python -m runner.benchmark_runner maxclaude

# Run both configurations
python -m runner.benchmark_runner both

# Custom repetitions
python -m runner.benchmark_runner both --repetitions 5

# Run specific scenarios only
python -m runner.benchmark_runner baseline --scenarios s01 s02 s03

# Specify benchmark directory
python -m runner.benchmark_runner baseline --benchmark-dir /path/to/benchmarks
```

### Python API

```python
from benchmarks.runner import BenchmarkRunner

# Initialize
runner = BenchmarkRunner()

# Run single scenario
result = runner.run_scenario(
    scenario_id="s01",
    config="baseline",
    run_number=1,
    max_turns=30,
    timeout_minutes=30
)

# Run all baseline scenarios (3 reps each)
results = runner.run_baseline(repetitions=3)

# Run MaxClaude scenarios
results = runner.run_maxclaude(repetitions=3)

# Run custom subset
results = runner.run_all(
    config="baseline",
    repetitions=3,
    scenario_filter=["s01", "s02", "s03"]
)
```

## Public Methods

### `__init__(benchmark_dir=None)`

Initialize the runner.

**Args:**
- `benchmark_dir` (Path, optional): Root benchmark directory. Auto-detects if None.

**Example:**
```python
runner = BenchmarkRunner()
runner = BenchmarkRunner(Path("/path/to/benchmarks"))
```

### `load_scenarios()`

Load scenario definitions from `scenarios/scenarios.json`.

**Returns:**
- Dict of scenario definitions keyed by scenario ID

**Raises:**
- `FileNotFoundError`: If scenarios.json missing
- `json.JSONDecodeError`: If scenarios.json invalid

### `run_scenario(scenario_id, config, run_number, max_turns=30, timeout_minutes=30)`

Execute a single scenario run.

**Args:**
- `scenario_id` (str): Scenario ID (e.g., "s01", "s02_fix_bug")
- `config` (str): Configuration type ("baseline" or "maxclaude")
- `run_number` (int): Run number (for repetitions)
- `max_turns` (int): Maximum conversation turns
- `timeout_minutes` (int): Execution timeout in minutes

**Returns:**
- Dict with comprehensive execution results and metrics

**Example:**
```python
result = runner.run_scenario(
    scenario_id="s01",
    config="baseline",
    run_number=1
)

print(f"Success: {result['success']}")
print(f"Tokens: {result['tokens']['total']}")
print(f"Duration: {result['execution']['duration_seconds']}s")
```

### `run_all(config, repetitions=3, scenario_filter=None)`

Run all (or filtered) scenarios for a configuration.

**Args:**
- `config` (str): Configuration type ("baseline" or "maxclaude")
- `repetitions` (int): Number of runs per scenario
- `scenario_filter` (list, optional): Specific scenario IDs to run

**Returns:**
- List of all result dictionaries

**Example:**
```python
# Run all scenarios
results = runner.run_all(config="baseline", repetitions=3)

# Run subset
results = runner.run_all(
    config="maxclaude",
    repetitions=2,
    scenario_filter=["s01", "s02", "s03"]
)
```

### `run_baseline(repetitions=3, scenario_filter=None)`

Convenience method to run baseline configuration.

**Args:**
- `repetitions` (int): Number of runs per scenario
- `scenario_filter` (list, optional): Specific scenario IDs to run

**Returns:**
- List of result dictionaries

### `run_maxclaude(repetitions=3, scenario_filter=None)`

Convenience method to run MaxClaude configuration.

**Args:**
- `repetitions` (int): Number of runs per scenario
- `scenario_filter` (list, optional): Specific scenario IDs to run

**Returns:**
- List of result dictionaries

## Result Format

Each run produces a JSON file with this structure:

```json
{
  "scenario_id": "s01",
  "scenario_name": "Add Function with Tests",
  "run_number": 1,
  "configuration": "baseline",
  "timestamp": "2025-01-18T15:30:00Z",

  "execution": {
    "start_time": "2025-01-18T15:30:00",
    "end_time": "2025-01-18T15:32:07",
    "duration_seconds": 127.5,
    "turn_count": 5,
    "timed_out": false,
    "error_occurred": false,
    "exit_code": 0
  },

  "tokens": {
    "total_input": 12500,
    "total_output": 8300,
    "total": 20800,
    "cost_usd": 0.17,
    "by_turn": [
      {"turn": 1, "input": 2500, "output": 1800},
      {"turn": 2, "input": 2000, "output": 1500},
      ...
    ]
  },

  "quality": {
    "all_criteria_met": true,
    "tests_passing": true,
    "test_count": 12,
    "coverage_percent": 94.2,
    "linting_score": 9.8,
    "criteria_results": {
      "tests_pass": true,
      "min_test_count": true,
      "edge_cases_covered": true
    }
  },

  "behavior": {
    "files_read": 5,
    "files_written": 2,
    "files_edited": 3,
    "tool_calls": {
      "Read": 8,
      "Write": 2,
      "Edit": 3,
      "Bash": 4,
      "Grep": 2
    },
    "errors_encountered": 1,
    "self_corrections": 2
  },

  "maxclaude": {
    "mods_triggered": ["local-rag", "tdd-enforcer"],
    "rag_injections": 3,
    "budget_alerts": 0,
    "error_compactions": 1,
    "context_snapshots": 1
  },

  "observations": [
    "Task completed successfully",
    "Low token usage: 20,800",
    "Mods activated: local-rag, tdd-enforcer"
  ],

  "raw_output": "...",
  "success": true
}
```

## Configurations

### Baseline Configuration

**Characteristics:**
- No `.claude/` directory in workspace
- Vanilla Claude Code behavior
- No mods, no RAG, no custom hooks
- Stock performance baseline

**Setup:**
- Removes any `.claude/` directory from workspace
- No additional configuration

### MaxClaude Configuration

**Characteristics:**
- Full `.claude/` directory with all mods
- RAG index built for project
- Budget protectors active
- All MaxClaude features enabled

**Setup:**
- Copies `.claude/` from MaxClaude root to workspace
- Includes all 13 mods:
  - local-rag
  - budget-protector
  - error-compactor
  - evidence-enforcer
  - tdd-enforcer
  - file-watch
  - context-manager
  - time-awareness
  - session-tracker
  - roadmap-tracker
  - auto-restart
  - multi-agent
  - runaway-protector

## Workspace Management

### Workspace Lifecycle

1. **Create**: Temporary directory with unique prefix
2. **Setup**: Copy project template, configure environment
3. **Execute**: Run Claude Code with scenario prompt
4. **Validate**: Check success criteria, collect metrics
5. **Save**: Store results JSON
6. **Cleanup**: Remove temporary workspace

### Project Templates

Project templates are stored in `benchmarks/projects/`:

- `simple-python/`: Single-file Python project
- `rest-api/`: Flask/FastAPI REST API
- `ecommerce/`: E-commerce system
- `microservices/`: Distributed microservices

Each template provides a starting codebase for scenarios.

## Metrics Collection

### Execution Metrics

- **start_time**: ISO timestamp of execution start
- **end_time**: ISO timestamp of execution end
- **duration_seconds**: Wall-clock duration
- **turn_count**: Number of conversation turns
- **timed_out**: Whether execution hit timeout
- **error_occurred**: Whether errors occurred
- **exit_code**: Process exit code

### Token Metrics

- **total_input**: Sum of all input tokens
- **total_output**: Sum of all output tokens
- **total**: Total tokens (input + output)
- **cost_usd**: Estimated cost in USD
- **by_turn**: Per-turn token breakdown

Token costs calculated using Sonnet 4.5 pricing:
- Input: $3 per 1M tokens
- Output: $15 per 1M tokens

### Quality Metrics

- **all_criteria_met**: Boolean, all success criteria met
- **tests_passing**: All tests pass
- **test_count**: Number of tests
- **coverage_percent**: Test coverage percentage
- **linting_score**: Code quality score
- **criteria_results**: Per-criterion results

### Behavioral Metrics

- **files_read**: Count of Read tool calls
- **files_written**: Count of Write tool calls
- **files_edited**: Count of Edit tool calls
- **tool_calls**: Breakdown by tool type
- **errors_encountered**: Number of errors
- **self_corrections**: Times Claude fixed mistakes

### MaxClaude Metrics

Only collected for MaxClaude configuration:

- **mods_triggered**: List of activated mods
- **rag_injections**: RAG context injection count
- **budget_alerts**: Budget warning count
- **error_compactions**: Error compression count
- **context_snapshots**: Context save count

## Validation

Validation checks scenario success criteria:

### Test Execution

Runs `pytest` in project directory:
- Captures pass/fail status
- Counts tests
- Measures coverage (if pytest-cov available)

### Criterion Checking

Each scenario defines success criteria (e.g., `min_test_count: 5`).
Runner validates each criterion and reports results.

### Extensibility

For production use, implement scenario-specific validation scripts:
- `validate_s01.py`, `validate_s02.py`, etc.
- Called by runner to perform detailed validation
- Can check code quality, security, correctness

## Error Handling

### Timeouts

- Default: 30 minutes per scenario
- Configurable via `timeout_minutes` parameter
- Gracefully captures output before timeout
- Marks `timed_out: true` in results

### Execution Errors

- Claude Code errors captured in output
- Exit code recorded
- `error_occurred: true` in results
- Execution continues to save partial results

### Workspace Errors

- Failed workspace setup logged but doesn't crash runner
- Cleanup errors logged but don't prevent next scenario
- Resilient to filesystem issues

## Performance Considerations

### Parallel Execution

Currently sequential (one scenario at a time). Future enhancement:
- Run multiple scenarios in parallel
- Limit concurrent executions (e.g., 4 at a time)
- Significant speedup for full benchmark suite

### Disk Usage

- Each workspace consumes disk space
- Temporary workspaces cleaned up after each run
- Results JSON files small (typically <100KB each)
- Full suite produces ~96 result files (16 scenarios × 2 configs × 3 reps)

### Runtime

Estimated times for full benchmark suite:
- Simple scenarios: ~5 min each × 4 = 20 min
- Medium scenarios: ~15 min each × 4 = 60 min
- Complex scenarios: ~30 min each × 4 = 120 min
- Specialized scenarios: ~20 min each × 4 = 80 min

**Total per config**: ~280 minutes (~4.7 hours)
**Both configs**: ~9.4 hours

With 3 repetitions, actual time may be less if scenarios complete faster than estimated.

## Troubleshooting

### "Scenario not found"

- Check scenario ID matches `scenarios.json`
- Try with or without prefix (e.g., "s01" vs "s01_add_function")

### "Claude Code not found"

- Ensure `claude-code` is in PATH
- Install: `npm install -g @anthropic/claude-code`

### Workspace setup failures

- Check project templates exist in `projects/`
- Ensure sufficient disk space
- Check file permissions

### Token parsing failures

- Verify Claude Code outputs JSON format
- Check `--output-format stream-json` flag used
- Review raw_output in results for debugging

### Test execution failures

- Ensure pytest installed: `pip install pytest pytest-cov`
- Check project template has valid tests
- Review test output in validation results

## Future Enhancements

1. **Parallel Execution**: Run scenarios concurrently
2. **Validation Scripts**: Scenario-specific validators
3. **Real-time Monitoring**: Live progress dashboard
4. **Result Analysis**: Statistical comparison tools
5. **Visualization**: Charts and graphs from results
6. **Cloud Execution**: Distribute across multiple machines
7. **Caching**: Reuse workspaces for faster reruns
8. **Checkpointing**: Resume interrupted benchmark runs
