# Benchmark Test Tiers

**Purpose**: Progressive benchmark suites for MaxClaude v0.10 plugin evaluation

---

## Tier 1: Quick Test (~5 minutes)

**Purpose**: Smoke test to verify system works
**Duration**: ~5 minutes total
**Configurations**: Stock + v0.10
**Repetitions**: 1 per scenario

**Scenarios** (2):
- S01: Add function with tests (simple)
- S05: Implement feature with tests (medium)

**Total runs**: 2 scenarios × 2 configs × 1 rep = **4 runs**
**Use case**: Development testing, quick validation

---

## Tier 2: Medium Test (~1 hour)

**Purpose**: Representative sample across difficulty levels
**Duration**: ~60 minutes total
**Configurations**: Stock + v0.10
**Repetitions**: 2 per scenario

**Scenarios** (6):
- **Simple** (2): S01, S02
- **Medium** (2): S05, S07
- **Complex** (1): S10
- **Specialized** (1): S13

**Total runs**: 6 scenarios × 2 configs × 2 reps = **24 runs**
**Use case**: Pre-publication validation, iterative development

---

## Tier 3: Full Test (~8 hours)

**Purpose**: Comprehensive evaluation for publication
**Duration**: ~480 minutes (8 hours)
**Configurations**: Stock + v0.10 (+ v0.09 if applicable)
**Repetitions**: 3 per scenario (for statistical significance)

**Scenarios** (all 16):
- **Simple** (4): S01-S04
- **Medium** (4): S05-S08
- **Complex** (4): S09-S12
- **Specialized** (4): S13-S16

**Total runs**: 16 scenarios × 2 configs × 3 reps = **96 runs**
*With v0.09*: 16 × 3 × 3 = **144 runs**

**Use case**: Final pre-publication data collection, research paper

---

## Commands

```bash
# Quick test (5 min)
python -m runner.benchmark_runner stock --tier quick
python -m runner.benchmark_runner v010 --tier quick

# Medium test (1 hour)
python -m runner.benchmark_runner stock --tier medium
python -m runner.benchmark_runner v010 --tier medium

# Full test (8 hours)
python -m runner.benchmark_runner stock --tier full
python -m runner.benchmark_runner v010 --tier full
```

---

## Expected Outcomes

### Tier 1 (Quick)
- ✅ System works end-to-end
- ✅ Both configurations run successfully
- ⚠️ Not statistically significant (n=1)

### Tier 2 (Medium)
- ✅ Representative data across task types
- ✅ Statistical validity (n=2, borderline)
- ✅ Good for iteration and development

### Tier 3 (Full)
- ✅ Publishable research data
- ✅ Statistical significance (n=3)
- ✅ Covers all task types and difficulties
- ✅ Demonstrates comprehensive evaluation

---

## Scenario Mapping

| ID | Name | Category | Tier | Est. Time |
|----|------|----------|------|-----------|
| S01 | Add function + tests | Simple | 1, 2, 3 | 5 min |
| S02 | Fix bug | Simple | 2, 3 | 3 min |
| S03 | Add logging | Simple | 3 | 4 min |
| S04 | Refactor | Simple | 3 | 5 min |
| S05 | Feature + tests | Medium | 1, 2, 3 | 15 min |
| S06 | Refactor module | Medium | 3 | 12 min |
| S07 | Add error handling | Medium | 2, 3 | 10 min |
| S08 | Update API + client | Medium | 3 | 15 min |
| S09 | Multi-file feature | Complex | 3 | 30 min |
| S10 | Debug race condition | Complex | 2, 3 | 25 min |
| S11 | Performance optimization | Complex | 3 | 35 min |
| S12 | Architecture change | Complex | 3 | 40 min |
| S13 | Write tests (TDD) | Specialized | 2, 3 | 20 min |
| S14 | Generate docs | Specialized | 3 | 15 min |
| S15 | Code review | Specialized | 3 | 18 min |
| S16 | Merge conflict | Specialized | 3 | 12 min |

---

## Tier Selection Logic

```python
TIER_SCENARIOS = {
    "quick": ["s01", "s05"],
    "medium": ["s01", "s02", "s05", "s07", "s10", "s13"],
    "full": [f"s{i:02d}" for i in range(1, 17)]  # All scenarios
}

TIER_REPS = {
    "quick": 1,
    "medium": 2,
    "full": 3
}
```
