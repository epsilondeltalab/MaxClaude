# MaxClaude Benchmark System - Index

## Quick Links

| Document | Purpose | Start Here If... |
|----------|---------|------------------|
| [QUICKSTART.md](QUICKSTART.md) | Get started in 5 minutes | You want to run benchmarks now |
| [README.md](README.md) | Overview and usage guide | You want to understand the system |
| [BENCHMARK_DESIGN.md](BENCHMARK_DESIGN.md) | Design specification | You want to understand the architecture |
| [RUNNER_DOCS.md](runner/RUNNER_DOCS.md) | Complete API documentation | You want to use the runner programmatically |
| [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) | Implementation status | You want to see what's complete |

## File Organization

### Documentation
```
QUICKSTART.md              - Quick start guide (5-min test run)
README.md                  - User guide and overview
BENCHMARK_DESIGN.md        - Design specification (481 lines)
IMPLEMENTATION_SUMMARY.md  - Implementation status report
INDEX.md                   - This file
```

### Code
```
runner/
  ├── benchmark_runner.py  - Main runner implementation (520 lines)
  ├── __init__.py         - Package initialization
  └── RUNNER_DOCS.md      - Comprehensive API docs (530 lines)

check_setup.py            - Setup validation script (280 lines)
test_runner.py            - Test suite (170 lines)
example_usage.py          - Usage examples (150 lines)
```

### Data
```
scenarios/
  └── scenarios.json      - 16 scenario definitions

projects/                 - Test project templates
  ├── simple-python/
  ├── rest-api/
  └── microservices/

results/                  - Benchmark results (JSON)
  ├── baseline/
  └── maxclaude/
```

## Common Tasks

### First Time Setup

1. **Check prerequisites**:
   ```bash
   python check_setup.py
   ```

2. **Read quick start**:
   ```bash
   cat QUICKSTART.md
   ```

3. **Run test**:
   ```bash
   python -m runner.benchmark_runner baseline -r 1 -s s01
   ```

### Running Benchmarks

**Quick test** (5 minutes):
```bash
python -m runner.benchmark_runner baseline -r 1 -s s01
```

**Subset** (1 hour):
```bash
python -m runner.benchmark_runner both -s s01 s02 s03 s04
```

**Full suite** (9-10 hours):
```bash
python -m runner.benchmark_runner both
```

### Analyzing Results

**View results**:
```bash
cat results/baseline/s01_run1.json
```

**Count successes**:
```bash
grep -l '"success": true' results/baseline/*.json | wc -l
```

**Compare tokens**:
```bash
python -c "
import json, glob
baseline = [json.load(open(f)) for f in glob.glob('results/baseline/*.json')]
maxclaude = [json.load(open(f)) for f in glob.glob('results/maxclaude/*.json')]
print(f'Baseline avg tokens: {sum(r[\"tokens\"][\"total\"] for r in baseline) / len(baseline):.0f}')
print(f'MaxClaude avg tokens: {sum(r[\"tokens\"][\"total\"] for r in maxclaude) / len(maxclaude):.0f}')
"
```

### Development

**Run tests**:
```bash
python test_runner.py
```

**See examples**:
```bash
python example_usage.py
```

**Import in Python**:
```python
from benchmarks.runner import BenchmarkRunner
runner = BenchmarkRunner()
result = runner.run_scenario("s01", "baseline", 1)
```

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    BenchmarkRunner                          │
│  Main orchestrator for executing benchmark scenarios        │
└────────────┬────────────────────────────────────────────────┘
             │
             ├─ Load scenarios from scenarios.json
             │
             ├─ For each scenario:
             │  ├─ Create temporary workspace
             │  ├─ Copy project template
             │  ├─ Configure environment (baseline/maxclaude)
             │  ├─ Execute Claude Code with prompt
             │  ├─ Capture output and metrics
             │  ├─ Validate success criteria
             │  ├─ Save results JSON
             │  └─ Cleanup workspace
             │
             └─ Aggregate results for analysis
```

## Scenario Categories

### Simple (5 min each)
- s01: Add Function with Tests
- s02: Fix Simple Bug
- s03: Add Logging
- s04: Refactor for Readability

### Medium (15 min each)
- s05: Implement Feature with Tests
- s06: Refactor Module Structure
- s07: Add Error Handling
- s08: Update API + Client

### Complex (30 min each)
- s09: Multi-File Feature
- s10: Debug Distributed Issue
- s11: Performance Optimization
- s12: Architecture Change

### Specialized (20 min each)
- s13: Write Tests (TDD)
- s14: Generate Documentation
- s15: Code Review
- s16: Merge Conflict

## Metrics Collected

### Execution
- Duration, turn count, success/failure
- Timeouts, errors

### Tokens
- Input/output breakdown
- Per-turn usage
- Cost estimate

### Quality
- Test results
- Coverage
- Success criteria

### Behavior
- File operations
- Tool usage
- Error patterns

### MaxClaude
- Mods triggered
- RAG injections
- Budget alerts

## Configuration Comparison

| Aspect | Baseline | MaxClaude |
|--------|----------|-----------|
| .claude/ | Not present | Full configuration |
| Mods | None | All 13 mods active |
| RAG | No | Yes |
| Budget tracking | No | Yes |
| Error compaction | No | Yes |
| Purpose | Performance baseline | Enhanced system |

## Estimated Resources

### Time
- Simple scenario: ~5 min
- Medium scenario: ~15 min
- Complex scenario: ~30 min
- **Full suite**: ~9-10 hours

### Cost (API)
- Simple scenario: ~$0.10-0.30
- Medium scenario: ~$0.30-0.80
- Complex scenario: ~$0.80-2.00
- **Full suite**: ~$40-80

### Disk Space
- Per workspace: ~50-200MB
- Full suite: <10GB
- Results: <10MB

## Support & Troubleshooting

### Common Issues

**"Scenario not found"**
- Check scenario ID in scenarios.json
- Try both short (s01) and full (s01_add_function) forms

**"claude-code not found"**
- Install: `npm install -g @anthropic/claude-code`
- Verify: `claude-code --version`

**"ANTHROPIC_API_KEY not set"**
- Set: `export ANTHROPIC_API_KEY=your-key-here`
- Verify: `echo $ANTHROPIC_API_KEY`

**Test failures**
- Install pytest: `pip install pytest pytest-cov`
- Check project templates have valid tests

### Getting Help

1. Check [QUICKSTART.md](QUICKSTART.md) for common patterns
2. Read [RUNNER_DOCS.md](runner/RUNNER_DOCS.md) for API details
3. Review [BENCHMARK_DESIGN.md](BENCHMARK_DESIGN.md) for architecture
4. Run `python check_setup.py` to validate environment

## Next Steps

### For First-Time Users
1. Run `python check_setup.py` - Validate environment
2. Read [QUICKSTART.md](QUICKSTART.md) - Learn basics
3. Run test scenario - `python -m runner.benchmark_runner baseline -r 1 -s s01`
4. Run subset - Try simple scenarios first
5. Run full suite - When ready for complete benchmark

### For Developers
1. Read [BENCHMARK_DESIGN.md](BENCHMARK_DESIGN.md) - Understand design
2. Read [RUNNER_DOCS.md](runner/RUNNER_DOCS.md) - Learn API
3. Review `benchmark_runner.py` - Study implementation
4. Run `python test_runner.py` - Verify tests pass
5. Extend - Add new scenarios, metrics, or analysis tools

### For Analysts
1. Run benchmarks - Get baseline and MaxClaude results
2. Collect results - JSON files in `results/`
3. Build analysis tools - Statistical comparison (TBD)
4. Generate visualizations - Charts and graphs (TBD)
5. Report findings - Comprehensive analysis report

## Project Status

✓ **Design**: Complete (BENCHMARK_DESIGN.md)
✓ **Implementation**: Complete (benchmark_runner.py)
✓ **Testing**: Complete (test_runner.py, check_setup.py)
✓ **Documentation**: Complete (5 documents, ~2,000 lines)
⏳ **Execution**: Ready to run
⏳ **Analysis**: Tools TBD
⏳ **Results**: Awaiting benchmark runs

**Status**: Ready for production use

---

**Last Updated**: 2025-01-18
**Version**: 1.0
**License**: Same as MaxClaude
