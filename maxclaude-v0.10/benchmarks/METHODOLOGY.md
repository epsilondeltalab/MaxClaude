# Benchmarking Methodology - MaxClaude Evaluation

**Created**: 2025-01-19
**Purpose**: Document benchmarking approach for MaxClaude v0.10 based on 2025 best practices

---

## Research Summary

### Industry Standards (2025)

**Gold Standard**: SWE-bench
- Real-world GitHub issues from popular open-source repos
- Isolated Docker containers per task
- 500 tasks testing real software engineering workflows
- Anthropic's Claude Sonnet 4.5: 77.2% accuracy (SOTA)

**Key Benchmarks**:
1. **HumanEval**: 164 function-level tasks (pass@k metric)
2. **SWE-bench**: Real GitHub issues (patch generation)
3. **EffiBench**: Execution time + memory usage
4. **EvalPlus**: Extended test cases (80x HumanEval, 35x MBPP)
5. **TheAgentCompany**: Real-world consequential tasks

### Critical Metrics (2025 Best Practices)

#### 1. Functional Correctness
- **pass@k**: Code passes all defined tests
- **Success Rate (SR)**: Task completion rate
- **Task Goal Completion (TGC)**: Partial vs complete success

#### 2. Efficiency Metrics
- **Execution Time (ET)**: Runtime of generated code
- **Memory Usage (MU)**: Peak memory consumption
- **Token Usage**: Input/output tokens (critical for cost)
- **Latency**: Time from task start to completion

#### 3. Code Quality
- **BLEU/CodeBLEU**: Similarity to reference implementations
- **Cyclomatic Complexity**: Code maintainability
- **Static Analysis**: Lint errors, security vulnerabilities
- **Coverage**: Test coverage percentage

#### 4. Agent-Specific Metrics (NEW for 2025)
- **Multi-step Reasoning**: Planning quality, decision points
- **Tool Use Patterns**: Edit efficiency, read/write ratio
- **Context Management**: Information retention over time
- **Self-Correction**: Recovery from errors
- **Cost Efficiency**: USD per successful task

---

## MaxClaude Benchmarking Approach

### Philosophy: E2E Workflow Benchmarking

Unlike function-level tests (HumanEval), we focus on **complete development workflows**:
- Multi-file changes
- Test writing + implementation
- Debugging + fixing
- Architecture changes
- Real-world complexity

This aligns with SWE-bench philosophy but on smaller, controlled scenarios.

### Benchmark Tiers

**Tier 1: Quick Test** (~5 minutes)
- 2 scenarios (S01, S05)
- 1 repetition per config
- Purpose: Smoke test, rapid iteration
- **Total**: 2 × 3 configs × 1 rep = 6 runs

**Tier 2: Medium Test** (~1 hour)
- 6 scenarios (Simple, Medium, Complex, Specialized samples)
- 2 repetitions per scenario
- Purpose: Representative data, development validation
- **Total**: 6 × 3 configs × 2 reps = 36 runs

**Tier 3: Full Test** (~8 hours)
- All 16 scenarios
- 3 repetitions (statistical significance)
- Purpose: Publication-quality research data
- **Total**: 16 × 3 configs × 3 reps = 144 runs

### Test Configurations

1. **Stock**: Vanilla Claude Code (no .claude directory)
2. **v0.09**: MaxClaude wrapper architecture (development version)
3. **v0.10**: MaxClaude native plugin (publication version)

### Metrics Collected

#### Core Metrics (Currently Implemented)
- ✅ Token usage (input/output/total)
- ✅ Duration (seconds)
- ✅ Success rate (validation criteria)
- ✅ Exit code

#### Missing Metrics (To Add)
- ❌ **Cost USD**: `(input_tokens / 1M) * $3 + (output_tokens / 1M) * $15`
- ❌ **Tool use counts**: Edits, reads, bash commands, etc.
- ❌ **Tool efficiency**: Edits per file, read/write ratio
- ❌ **Error recovery**: Permission denials, retries
- ❌ **Self-correction**: Failed edits, re-reads
- ❌ **Code quality**: Lint score, complexity (if testable)

#### Validation Criteria (Needs Fix)
Current implementation only checks:
- `tests_pass`
- `min_test_count`
- `min_coverage`

**Problem**: Most scenario criteria (like `function_exists`, `edge_cases_covered`) fall through to "return False" default.

**Fix needed**: Implement scenario-specific validation scripts or generic validators for common patterns.

---

## Comparison: MaxClaude vs Industry Standards

| Aspect | SWE-bench | HumanEval | MaxClaude Benchmark |
|--------|-----------|-----------|---------------------|
| **Task type** | Real GitHub issues | Function generation | Complete workflows |
| **Scale** | 500 tasks | 164 tasks | 16 scenarios × 3 reps |
| **Isolation** | Docker containers | N/A | Temp directories |
| **Repetitions** | 1 | N/A | 3 (for significance) |
| **Metrics** | Pass rate | pass@k | Multi-dimensional |
| **Cost tracking** | Yes | No | **Adding now** |
| **Tool analysis** | Via SWE-Agent | N/A | **Adding now** |
| **Duration** | ~8 hours | ~1 hour | 5min / 1hr / 8hr tiers |

---

## What We're Doing Well

1. ✅ **Real workflows**: Not toy problems - actual dev tasks
2. ✅ **Multiple configs**: Comparing stock vs enhanced versions
3. ✅ **Tiered approach**: Fast iteration + rigorous validation
4. ✅ **Token tracking**: Critical for cost-efficiency evaluation
5. ✅ **Statistical rigor**: 3 reps for full test (n=3 borderline, n=5 would be better)

---

## Gaps to Address

### Critical
1. **Validation implementation**: Most criteria not checked (returns False by default)
2. **Tool use metrics**: No tracking of edit efficiency, read patterns
3. **Cost calculation**: Token costs tracked but not converted to USD

### Important
4. **Error recovery metrics**: Permission denials, failed edits not analyzed
5. **Code quality**: No static analysis, lint scoring, complexity measurement
6. **Isolation**: Using temp dirs but not containers (good enough for now)

### Nice to Have
7. **Pass@k**: Multiple samples per scenario (costly, but more rigorous)
8. **Human evaluation**: Code quality ratings (time-intensive)
9. **Memory profiling**: Track memory usage of generated code

---

## Immediate Action Items

### Before Running Benchmarks

1. **Fix validation** (CRITICAL)
   - Implement validators for: `function_exists`, `edge_cases_covered`, `handles_negatives`, etc.
   - Or: Create validation scripts per scenario (as designed in scenarios.json)
   - Or: Simplify to generic validators (file exists, tests pass, function callable)

2. **Add cost metrics**
   - USD calculation: Already in code (line 500-504) ✅
   - Just needs to be included in results JSON

3. **Add tool use tracking**
   - Parse output JSON for tool calls
   - Count: edits, reads, bash, grep, glob
   - Calculate ratios: edits/file, reads/edit, etc.

### After First Benchmark Run

4. **Analyze results**
   - Which config performs best?
   - Where does each fail?
   - Tool use patterns: Is MaxClaude more efficient?

5. **Iterate**
   - Fix issues in lower-performing configs
   - Re-run quick tier to validate improvements
   - Build feedback loop for optimization

---

## Publication Data Requirements

For research paper quality:
- ✅ n ≥ 3 repetitions (statistical validity)
- ✅ Multiple task types (simple/medium/complex/specialized)
- ✅ Clear success criteria (needs fixing)
- ✅ Comparable baseline (stock Claude Code)
- ✅ Comprehensive metrics (adding tool use, cost)
- ⚠️ Significance testing (need to implement: t-test, effect size)

**Recommendation**: Full tier (144 runs) provides publication-quality data if validation is fixed.

---

## Next Steps

1. Fix validation implementation
2. Add missing metrics (cost, tool use)
3. Run quick tier (6 runs, ~5 min)
4. Validate metrics are collected correctly
5. Run medium tier if quick tier looks good
6. Analyze, iterate, improve
7. Run full tier for publication data

---

## References

- SWE-bench: https://www.vals.ai/benchmarks/swebench
- Anthropic's SWE-bench results: https://www.anthropic.com/engineering/swe-bench-sonnet
- EffiBench: https://arxiv.org/html/2402.02037v1
- Agent evaluation survey: https://arxiv.org/html/2507.21504v1
- Code generation metrics: https://arxiv.org/html/2406.12655v1
