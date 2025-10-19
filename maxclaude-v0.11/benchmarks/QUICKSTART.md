# Benchmark Runner Quick Start

## Prerequisites

1. **Claude Code installed**:
   ```bash
   npm install -g @anthropic/claude-code
   ```

2. **Python 3.10+** with dependencies:
   ```bash
   pip install pytest pytest-cov
   ```

3. **Anthropic API key** configured:
   ```bash
   export ANTHROPIC_API_KEY=your-key-here
   ```

## 5-Minute Test Run

Run a quick test with a single simple scenario:

```bash
cd benchmarks
python -m runner.benchmark_runner baseline -r 1 -s s01
```

This will:
- Run the "Add Function with Tests" scenario
- Use baseline (vanilla Claude Code) configuration
- Execute 1 time (instead of default 3)
- Take approximately 5 minutes
- Save results to `results/baseline/s01_run1.json`

## Full Benchmark Suite

### Run Baseline Configuration

```bash
# All 16 scenarios, 3 repetitions each
python -m runner.benchmark_runner baseline

# Estimated time: ~4-5 hours
# Total runs: 48 (16 scenarios × 3 reps)
```

### Run MaxClaude Configuration

```bash
# All 16 scenarios, 3 repetitions each
python -m runner.benchmark_runner maxclaude

# Estimated time: ~4-5 hours
# Total runs: 48 (16 scenarios × 3 reps)
```

### Run Both Configurations

```bash
# Run complete benchmark suite
python -m runner.benchmark_runner both

# Estimated time: ~8-10 hours
# Total runs: 96 (16 scenarios × 2 configs × 3 reps)
```

## Subset Testing

### Run Simple Scenarios Only

```bash
# Just the 4 simple scenarios (5 min each)
python -m runner.benchmark_runner both -s s01 s02 s03 s04

# Estimated time: ~1 hour
# Total runs: 24 (4 scenarios × 2 configs × 3 reps)
```

### Run Complex Scenarios Only

```bash
# Just the 4 complex scenarios (30 min each)
python -m runner.benchmark_runner both -s s09 s10 s11 s12

# Estimated time: ~6 hours
# Total runs: 24 (4 scenarios × 2 configs × 3 reps)
```

### Custom Selection

```bash
# Pick specific scenarios
python -m runner.benchmark_runner baseline -r 2 -s s01 s05 s09

# 3 scenarios × 2 reps = 6 runs
```

## Monitoring Progress

The runner outputs real-time progress:

```
================================================================================
# Running benchmark suite: baseline
# Scenarios: 16
# Repetitions: 3
# Total runs: 48
================================================================================

================================================================================
Running: Add Function with Tests (s01)
Config: baseline, Run: 1
================================================================================

Workspace created: /tmp/benchmark_s01_xyz123
Executing: claude-code --prompt "..." --max-turns 30 --output-format stream-json
...

SUCCESS: s01 run 1 (127.5s)

Results saved: .../results/baseline/s01_run1.json
Workspace cleaned up: /tmp/benchmark_s01_xyz123
```

## Checking Results

Results are saved as JSON files:

```bash
# View a result file
cat results/baseline/s01_run1.json

# Count successful runs
grep -l '"success": true' results/baseline/*.json | wc -l

# See token usage for all runs
python -c "
import json, glob
for f in glob.glob('results/baseline/*.json'):
    with open(f) as r:
        data = json.load(r)
        print(f\"{data['scenario_id']}: {data['tokens']['total']:,} tokens\")
"
```

## Common Options

```bash
# More/fewer repetitions
python -m runner.benchmark_runner baseline -r 5     # 5 reps
python -m runner.benchmark_runner maxclaude -r 1    # 1 rep (quick test)

# Specific scenarios (space-separated)
python -m runner.benchmark_runner both -s s01 s02 s03

# Custom benchmark directory
python -m runner.benchmark_runner baseline --benchmark-dir /path/to/benchmarks
```

## Programmatic Usage

```python
from benchmarks.runner import BenchmarkRunner

runner = BenchmarkRunner()

# Run single scenario
result = runner.run_scenario(
    scenario_id="s01",
    config="baseline",
    run_number=1
)

print(f"Success: {result['success']}")
print(f"Duration: {result['execution']['duration_seconds']:.1f}s")
print(f"Tokens: {result['tokens']['total']:,}")
print(f"Cost: ${result['tokens']['cost_usd']:.4f}")
```

## Troubleshooting

### "command not found: claude-code"

Install Claude Code:
```bash
npm install -g @anthropic/claude-code
```

### "Scenario not found"

Check scenario ID in `scenarios/scenarios.json`. Use either:
- Short form: `s01`, `s02`, etc.
- Full key: `s01_add_function`, `s02_fix_bug`, etc.

### Timeouts

Scenarios have a 30-minute timeout by default. If scenarios consistently timeout:

```python
# Increase timeout programmatically
result = runner.run_scenario(
    scenario_id="s12",
    config="maxclaude",
    run_number=1,
    timeout_minutes=60  # 1 hour
)
```

### Out of disk space

Each workspace is ~50-200MB. Ensure at least 10GB free disk space for full suite.

## Next Steps

1. **Run test**: `python -m runner.benchmark_runner baseline -r 1 -s s01`
2. **Run subset**: Choose a category (simple/medium/complex/specialized)
3. **Run full suite**: `python -m runner.benchmark_runner both`
4. **Analyze results**: Use analysis tools (TBD) or manual JSON inspection

## Tips

- Start with simple scenarios to verify setup
- Run baseline first to establish baseline performance
- Use `-r 1` for quick testing, `-r 3+` for statistical validity
- Monitor first run closely to catch configuration issues
- Full suite best run overnight or on dedicated machine
- Save results to git for historical tracking

## Estimated Costs

Rough API cost estimates (Sonnet 4.5 pricing):

- Simple scenario: ~$0.10-0.30 per run
- Medium scenario: ~$0.30-0.80 per run
- Complex scenario: ~$0.80-2.00 per run

**Full suite (96 runs)**: ~$40-80 in API costs

Test with small subsets first to estimate costs for your specific scenarios.
