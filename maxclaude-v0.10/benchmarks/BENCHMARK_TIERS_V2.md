# Benchmark Test Tiers (Revised for Token Budget)

**Purpose**: Progressive benchmark suites optimized for development velocity
**Updated**: 2025-01-19 based on token budget constraints

---

## Design Philosophy

**User needs**:
1. **Quick**: "Did I break anything?" smoke test
2. **Medium**: Development iteration without burning tokens
3. **Full**: Publication-quality "initial measurements"

**Token awareness**: Development tests must be cheap enough to run frequently

---

## Tier 1: Quick Smoke Test (~2 minutes)

**Purpose**: Rapid validation that nothing is badly broken
**Duration**: ~2 minutes total
**Token usage**: ~10,000 tokens
**Cost**: ~$0.50

### Configuration
- **Scenarios**: 1 (S01: Add function with tests)
- **Configs**: 3 (stock, v0.09, v0.10)
- **Repetitions**: 1
- **Total runs**: 1 × 3 × 1 = **3 runs**

### Command
```bash
python -m runner.benchmark_runner stock --tier quick
python -m runner.benchmark_runner v009 --tier quick
python -m runner.benchmark_runner v010 --tier quick
```

### Expected outcome
- ✅ All 3 configs complete successfully
- ✅ ~30 seconds per run
- ✅ Basic functionality verified
- ⚠️ Not statistically significant (n=1)
- ⚠️ Only tests simple scenarios

---

## Tier 2: Development Test (~15 minutes)

**Purpose**: Representative feedback during active development
**Duration**: ~15 minutes total
**Token usage**: ~50,000 tokens
**Cost**: ~$2.50

### Configuration
- **Scenarios**: 4 representative samples
  - S01: Simple (add function)
  - S05: Medium (feature implementation)
  - S10: Complex (debug distributed issue)
  - S13: Specialized (TDD test writing)
- **Configs**: 3 (stock, v0.09, v0.10)
- **Repetitions**: 1
- **Total runs**: 4 × 3 × 1 = **12 runs**

### Command
```bash
python -m runner.benchmark_runner stock --tier dev
python -m runner.benchmark_runner v009 --tier dev
python -m runner.benchmark_runner v010 --tier dev
```

### Expected outcome
- ✅ Coverage of all difficulty levels
- ✅ Reasonable cost for frequent use
- ✅ ~1-2 minutes per run average
- ⚠️ Still not statistically significant (n=1)
- ✅ Good enough for development iteration

---

## Tier 3: Publication Test (~8 hours)

**Purpose**: Research-quality data for "initial measurements"
**Duration**: ~8 hours (480 minutes)
**Token usage**: ~500,000 tokens
**Cost**: ~$25

### Configuration
- **Scenarios**: All 16
  - **Simple** (4): S01-S04
  - **Medium** (4): S05-S08
  - **Complex** (4): S09-S12
  - **Specialized** (4): S13-S16
- **Configs**: 3 (stock, v0.09, v0.10)
- **Repetitions**: 3 (for statistical validity)
- **Total runs**: 16 × 3 × 3 = **144 runs**

### Command
```bash
python -m runner.benchmark_runner stock --tier full
python -m runner.benchmark_runner v009 --tier full
python -m runner.benchmark_runner v010 --tier full
```

### Expected outcome
- ✅ Publishable research data
- ✅ Statistical significance (n=3)
- ✅ Comprehensive task coverage
- ✅ Demonstrates real-world performance
- ⚠️ Expensive (~$25 in API costs)
- ⚠️ Time-intensive (~8 hours)

---

## Tier Comparison

| Tier | Scenarios | Runs | Duration | Tokens | Cost | Use Case |
|------|-----------|------|----------|--------|------|----------|
| **Quick** | 1 | 3 | 2 min | 10K | $0.50 | Smoke test |
| **Dev** | 4 | 12 | 15 min | 50K | $2.50 | Active development |
| **Full** | 16 | 144 | 8 hrs | 500K | $25 | Publication |

---

## Alternative: Ultra-Quick Test (30 seconds)

For absolute minimum validation:

**Configuration**:
- **Scenarios**: 1 (S01)
- **Configs**: 1 (current only)
- **Repetitions**: 1
- **Total runs**: 1
- **Duration**: ~30 seconds
- **Cost**: ~$0.15

**Command**:
```bash
python -m runner.benchmark_runner v010 -s s01 -r 1
```

**Use**: Rapid "did it compile" level check

---

## Token Budget Guidelines

### Weekly Development Budget: $50
- **Quick tests**: 100 runs = $50 (one per commit)
- **Dev tests**: 20 runs = $50 (once per feature)
- **Full test**: 2 runs = $50 (pre-release + post-release)

### Conservative Budget: $20/week
- **Quick tests**: 40 runs = $20 (several per day)
- **Dev tests**: 8 runs = $20 (once per major change)
- **Full test**: 1 run = $25 (special occasions only)

### Aggressive Development: $100/week
- **Quick tests**: Unlimited (negligible cost)
- **Dev tests**: 40 runs = $100 (multiple per day)
- **Full test**: 4 runs = $100 (weekly validation)

---

## Scenario Selection by Tier

### Tier 1 (Quick): S01
```python
["s01"]
```
- Simple, fast, representative
- Tests basic file creation + tests
- Low token usage

### Tier 2 (Dev): S01, S05, S10, S13
```python
["s01", "s05", "s10", "s13"]
```
- One per category (simple/medium/complex/specialized)
- Covers different task types
- Reasonable token usage

### Tier 3 (Full): All 16
```python
[f"s{i:02d}" for i in range(1, 17)]
```
- Comprehensive evaluation
- All task types and difficulties
- Publication-quality data

---

## Code Configuration

```python
TIER_SCENARIOS = {
    "quick": ["s01"],
    "dev": ["s01", "s05", "s10", "s13"],
    "medium": ["s01", "s02", "s05", "s07", "s10", "s13"],  # Legacy (1 hour)
    "full": [f"s{i:02d}" for i in range(1, 17)]
}

TIER_REPS = {
    "quick": 1,
    "dev": 1,
    "medium": 2,  # Legacy
    "full": 3
}

TIER_CONFIGS = {
    "quick": ["stock", "v009", "v010"],
    "dev": ["stock", "v009", "v010"],
    "medium": ["stock", "v009", "v010"],
    "full": ["stock", "v009", "v010"]
}
```

---

## Recommended Development Workflow

### Daily Development
```bash
# Quick test after each significant change
python -m runner.benchmark_runner v010 --tier quick

# Dev test before committing
python -m runner.benchmark_runner v010 --tier dev
```

### Feature Completion
```bash
# Full comparison before merge
python -m runner.benchmark_runner stock --tier dev
python -m runner.benchmark_runner v009 --tier dev
python -m runner.benchmark_runner v010 --tier dev
```

### Pre-Release
```bash
# Full benchmark suite
python -m runner.benchmark_runner stock --tier full
python -m runner.benchmark_runner v009 --tier full
python -m runner.benchmark_runner v010 --tier full
```

---

## Cost Optimization Strategies

### 1. Selective Testing
- Run quick tier frequently
- Run dev tier on demand
- Run full tier rarely

### 2. Single Config Testing
During development, test only current version:
```bash
python -m runner.benchmark_runner v010 --tier dev
```
Skip comparison until ready to publish.

### 3. Scenario Filtering
Test specific scenarios:
```bash
python -m runner.benchmark_runner v010 -s s01 -r 1
```

### 4. Cached Baselines
Run stock and v0.09 once, save results:
```bash
# One-time baseline establishment
python -m runner.benchmark_runner stock --tier full
python -m runner.benchmark_runner v009 --tier full
```

Then only test v0.10 during development:
```bash
# Frequent during development
python -m runner.benchmark_runner v010 --tier quick
```

---

## Summary

**New tier structure**:
- **Quick** (2 min, $0.50): Smoke test, use freely
- **Dev** (15 min, $2.50): Development validation, use frequently
- **Full** (8 hrs, $25): Publication data, use sparingly

**Old tier structure** (for reference):
- **Quick** (5 min): 2 scenarios
- **Medium** (1 hour): 6 scenarios × 2 reps
- **Full** (8 hours): 16 scenarios × 3 reps

**Key change**: Added ultra-cheap "dev" tier between quick and medium for active development.
