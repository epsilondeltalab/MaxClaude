# MaxClaude Benchmark System

Automated benchmarking system to measure MaxClaude performance vs vanilla Claude Code.

## Quick Start

### Run All Benchmarks

```bash
# Run both baseline and MaxClaude configurations (3 repetitions each)
cd benchmarks
python -m runner.benchmark_runner both

# Run only baseline
python -m runner.benchmark_runner baseline

# Run only MaxClaude
python -m runner.benchmark_runner maxclaude
```

### Run Specific Scenarios

```bash
# Run specific scenarios with custom repetitions
python -m runner.benchmark_runner both -r 5 -s s01 s02 s03

# Run single scenario once
python -m runner.benchmark_runner baseline -r 1 -s s01_add_function
```

## Usage from Python

```python
from benchmarks.runner import BenchmarkRunner

# Initialize runner
runner = BenchmarkRunner()

# Run single scenario
result = runner.run_scenario(
    scenario_id="s01",
    config="baseline",
    run_number=1
)

# Run all baseline scenarios (3 repetitions)
results = runner.run_baseline(repetitions=3)

# Run all MaxClaude scenarios
results = runner.run_maxclaude(repetitions=3)

# Run specific scenarios only
results = runner.run_all(
    config="baseline",
    repetitions=3,
    scenario_filter=["s01", "s02", "s03"]
)
```

## Directory Structure

```
benchmarks/
├── runner/
│   ├── benchmark_runner.py    # Main orchestrator
│   └── __init__.py
├── scenarios/
│   └── scenarios.json         # Scenario definitions
├── projects/                  # Test project templates
│   ├── simple-python/
│   ├── rest-api/
│   ├── ecommerce/
│   └── microservices/
├── results/
│   ├── baseline/             # Baseline results (JSON)
│   └── maxclaude/            # MaxClaude results (JSON)
└── analysis/                 # Analysis tools (TBD)
```

## Results Format

Each run produces a JSON file with comprehensive metrics:

```json
{
  "scenario_id": "s01",
  "scenario_name": "Add Function with Tests",
  "run_number": 1,
  "configuration": "baseline",
  "timestamp": "2025-01-18T15:30:00Z",

  "execution": {
    "duration_seconds": 127.5,
    "turn_count": 5,
    "success": true
  },

  "tokens": {
    "total_input": 12500,
    "total_output": 8300,
    "total": 20800,
    "cost_usd": 0.17,
    "by_turn": [...]
  },

  "quality": {
    "tests_passing": true,
    "test_count": 12,
    "coverage_percent": 94.2
  },

  "behavior": {
    "files_read": 5,
    "files_written": 2,
    "tool_calls": {
      "Read": 8,
      "Write": 2,
      "Edit": 3
    }
  },

  "maxclaude": {
    "mods_triggered": ["local-rag", "tdd-enforcer"],
    "rag_injections": 3
  }
}
```

## Next Steps

1. Create test project templates in `projects/`
2. Implement scenario validation scripts
3. Run baseline benchmarks
4. Run MaxClaude benchmarks
5. Analyze results

## Configuration

The runner automatically detects:
- **Baseline**: Ensures no `.claude/` directory exists
- **MaxClaude**: Copies `.claude/` from MaxClaude root to workspace

Each scenario runs in an isolated temporary workspace to prevent interference.

## Execution Parameters

- **Max Turns**: 30 (configurable)
- **Timeout**: 30 minutes per scenario (configurable)
- **Repetitions**: 3 by default (configurable)
- **Total Scenarios**: 16

## Metrics Collected

### Execution Metrics
- Total time (wall-clock)
- Turn count
- Token usage (input/output)
- Cost estimate
- Success/failure

### Quality Metrics
- Test pass/fail
- Test coverage percentage
- Test count
- Linting score (if available)

### Behavioral Metrics
- Files read/written/edited
- Tool call counts
- Errors encountered
- Self-corrections

### MaxClaude Metrics
- Mods triggered
- RAG context injections
- Budget alerts
- Error compactions
- Context snapshots

## See Also

- [BENCHMARK_DESIGN.md](BENCHMARK_DESIGN.md) - Full design document
- [scenarios/scenarios.json](scenarios/scenarios.json) - Scenario definitions
