# Testing Framework Research - Strategic Analysis

**Date**: 2025-01-19
**Question**: Should we build custom benchmark OR use existing testing frameworks?

---

## Executive Summary

**Recommendation**: **Two-track approach**

1. **For users/publication** (credibility): Document how to use industry-standard benchmarks (SWE-bench, Aider, EvalPlus) with MaxClaude
2. **For development** (velocity): Keep lightweight custom benchmark for rapid iteration on MaxClaude features

**Why not full integration?** Existing frameworks (SWE-Agent, Aider) are designed to evaluate *their own* agentic systems, not arbitrary CLI tools. Claude Code CLI is a black box we can't inject into. Full integration would require rewriting their agent loops.

---

## Industry-Standard Testing Frameworks

### 1. SWE-Agent (Princeton/Stanford)
**What**: Autonomous agent that fixes GitHub issues
**Scale**: Tests against SWE-bench (2,294 real GitHub issues)
**Performance**: Claude Sonnet 4: 65% solve rate

**How it works**:
```bash
sweagent run \
  --agent.model.name=claude-sonnet-4-20250514 \
  --env.repo.path=test-repo \
  --problem_statement.path=problem.md
```

**Key insight**: SWE-Agent IS the agent. It has its own tool loop, prompts, commands. It uses Claude as the LLM, but controls the agentic behavior.

**Can we use it?**
- ✅ YES: Run SWE-Agent with Claude Sonnet, get baseline score
- ❌ NO: Can't run it "with MaxClaude" - SWE-Agent IS the agent framework
- 🤔 MAYBE: Could compare SWE-Agent vs Claude Code+MaxClaude on same tasks (manual)

---

### 2. Aider Benchmarks
**What**: AI pair programming CLI tool with built-in benchmarks
**Benchmarks**:
- Exercism (133 Python coding exercises)
- Polyglot (225 hard exercises across 6 languages)
- Refactoring benchmark

**How it works**:
```bash
./benchmark/benchmark.py run-name \
  --model gpt-4 \
  --edit-format whole \
  --threads 10
```

**Key insight**: Aider harness expects to run Aider. It calls `aider` command with problems, collects predictions in specific JSON format.

**Can we use it?**
- ✅ YES: Run Aider benchmarks to understand problem format
- ❌ NO: Harness is tightly coupled to Aider's CLI interface
- 🤔 MAYBE: Could adapt problems, run manually with Claude Code, compare results

---

### 3. EvalPlus (HumanEval+ / MBPP+)
**What**: Rigorous function-level code evaluation
**Scale**: HumanEval with 80x more tests, MBPP with 35x more tests

**How it works**:
```bash
pip install evalplus
evalplus.evaluate --dataset humaneval --samples samples.jsonl
```

**Format**: Expects JSONL with generated code samples

**Key insight**: Function-level testing, not workflow testing. Focuses on correctness with extensive test cases.

**Can we use it?**
- ✅ YES: For function-level code quality testing
- ⚠️ LIMITED: Doesn't test agentic workflows (tool use, multi-file, etc.)
- 🤔 USE CASE: Could test RAG-enhanced code generation quality

---

### 4. LM Evaluation Harness (EleutherAI)
**What**: General LLM evaluation framework (backend for HuggingFace leaderboard)
**Scale**: 60+ benchmarks, hundreds of tasks
**Extensibility**: ⭐⭐⭐⭐⭐ (YAML-based task definitions)

**How it works**:
```bash
lm_eval --model hf \
  --model_args pretrained=EleutherAI/gpt-j-6B \
  --tasks hellaswag,arc_easy \
  --device cuda:0
```

**Key insight**: Evaluates LLM outputs, not agentic behavior. Can add custom tasks via YAML.

**Can we use it?**
- ✅ YES: For general LLM capability testing
- ❌ NO: Not designed for code agent workflows
- 🤔 MAYBE: Could create custom YAML tasks for code generation

---

## Reality Check: Integration Challenges

### Why Full Integration is Hard

**Problem**: These frameworks control the agent loop

```
┌─────────────────────────────────────┐
│   SWE-Agent / Aider Framework       │
│   ┌─────────────────────────────┐   │
│   │  Agent Loop                 │   │
│   │  - Problem → Prompt         │   │
│   │  - LLM Call                 │   │  ← We control this
│   │  - Tool Execution           │   │
│   │  - Validation               │   │
│   └─────────────────────────────┘   │
└─────────────────────────────────────┘
```

**Claude Code CLI**:
```
┌─────────────────────────────────────┐
│   Claude Code (Black Box)          │
│   ┌─────────────────────────────┐   │
│   │  Anthropic's Agent Loop     │   │  ← We can't modify this
│   │  - Prompt processing        │   │
│   │  - Tool selection           │   │
│   │  - Execution                │   │
│   └─────────────────────────────┘   │
└─────────────────────────────────────┘
     ↓
   MaxClaude plugins hook in
   (but we don't control the loop)
```

**To truly integrate**: Would need to rewrite agent loop in SWE-Agent/Aider to call `claude` CLI instead of their internal logic. Possible but heavy lift.

---

## What's Actually Feasible

### Option A: Manual Comparison Studies
**Approach**: Run same tasks through different systems, compare results

```
Task Set: SWE-bench Verified (500 tasks)

┌─────────────────┐
│  Run 1          │  SWE-Agent + Claude Sonnet 4
│  Score: 65%     │
└─────────────────┘

┌─────────────────┐
│  Run 2          │  Claude Code CLI (stock) + same tasks
│  Score: ???     │
└─────────────────┘

┌─────────────────┐
│  Run 3          │  Claude Code CLI + MaxClaude v0.10
│  Score: ???     │
└─────────────────┘
```

**Pros**:
- ✅ Industry-standard tasks (credibility)
- ✅ Real comparison data
- ✅ Shows MaxClaude impact

**Cons**:
- ⏱️ Manual process (extract tasks, run separately, compile results)
- 🔄 Not automated
- 📊 Different agent frameworks (not perfectly comparable)

**Effort**: Medium (scripting to extract tasks, run Claude Code, aggregate)

---

### Option B: Lightweight Custom Benchmark (What We Built)
**Approach**: Purpose-built for MaxClaude evaluation

**Pros**:
- ✅ Fast iteration during development
- ✅ Tests MaxClaude-specific features
- ✅ Automated end-to-end
- ✅ Controlled environment

**Cons**:
- ❌ Not industry-standard (less credibility)
- ❌ Limited scenarios (16 vs 2,294)
- ❌ Requires maintenance

**Effort**: Low (mostly done, needs validation fixes)

**Best for**: Development feedback loop

---

### Option C: Hybrid - Custom Tasks, Standard Format
**Approach**: Create our scenarios in formats compatible with existing frameworks

**Example**: Make our 16 scenarios work with:
- EvalPlus format (for function-level tasks)
- LM Eval Harness YAML (for general evaluation)
- SWE-bench format (for workflow tasks)

**Pros**:
- ✅ Industry credibility (uses standard tools)
- ✅ Tests MaxClaude-specific scenarios
- ✅ Can be run by others

**Cons**:
- 🔧 Requires reformatting scenarios
- 📝 Still manual execution with Claude Code
- 🤔 Medium effort

**Effort**: Medium (reformat + document)

---

## Strategic Recommendation

### Two-Track Approach

#### Track 1: For Publication & Users
**Goal**: Demonstrate MaxClaude improves performance on industry-standard benchmarks

**Deliverable**: Documentation + results

```markdown
# Benchmarking MaxClaude

## Recommended Approaches

### Option 1: SWE-bench Verified Tasks
1. Download SWE-bench Verified dataset
2. Run with stock Claude Code:
   `claude --print --problem "<task>" --max-turns 50`
3. Run with MaxClaude enabled
4. Compare success rates

See: full guide in `/docs/benchmarking/swe-bench.md`

### Option 2: Aider's Exercism Benchmark
1. Clone Aider's benchmark repo
2. Extract problem statements
3. Run with Claude Code + MaxClaude
4. Compare to published Aider results

See: full guide in `/docs/benchmarking/exercism.md`

### Option 3: EvalPlus for Code Quality
1. Install: `pip install evalplus`
2. Generate code with Claude Code + MaxClaude
3. Evaluate: `evalplus.evaluate --dataset humaneval`

See: full guide in `/docs/benchmarking/evalplus.md`
```

**Effort**: 2-3 days to create guides, run initial benchmarks, document

**Value**: High credibility, publishable results, user guidance

---

#### Track 2: For Development Velocity
**Goal**: Fast feedback on MaxClaude changes

**Deliverable**: Working custom benchmark (what we started)

**Status**:
- ✅ Runner implemented
- ✅ 16 scenarios defined
- ❌ Validation broken (needs fix)
- ❌ Missing metrics (tool use, cost)

**Next steps**:
1. Fix validation (2-3 hours)
2. Add tool use tracking (1 hour)
3. Run quick tier baseline (5 min)
4. Use for iteration

**Effort**: 4-5 hours to make production-ready

**Value**: Fast iteration, MaxClaude-specific insights, development confidence

---

## Detailed Comparison Matrix

| Framework | Integration Effort | Credibility | Automation | MaxClaude-Specific | Code Agent Focus |
|-----------|-------------------|-------------|------------|-------------------|------------------|
| **SWE-Agent** | High (manual) | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐ | ⭐⭐⭐⭐⭐ |
| **Aider Bench** | High (adapt harness) | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐ | ⭐⭐⭐⭐⭐ |
| **EvalPlus** | Medium (format) | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐ (function-level) |
| **LM Eval Harness** | Medium (YAML) | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐ (general LLM) |
| **Custom (ours)** | Low (mostly done) | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

---

## Concrete Action Plan

### Phase 1: Quick Wins (This Week)
1. **Fix custom benchmark** (4-5 hours)
   - Validation logic
   - Tool use metrics
   - Run baseline tests

2. **Document SWE-bench approach** (2 hours)
   - How to extract tasks
   - How to run with Claude Code
   - How to score results

### Phase 2: Publication Data (Next Week)
3. **Run SWE-bench sample** (manual, ~1 day)
   - Pick 50 tasks from SWE-bench Verified
   - Run with stock Claude Code
   - Run with MaxClaude v0.10
   - Compare results

4. **Run Exercism sample** (manual, ~1 day)
   - Pick 25 Exercism problems
   - Run with Claude Code + MaxClaude
   - Compare to published baselines

### Phase 3: Long-term (Future)
5. **Full automation** (if needed, 1-2 weeks)
   - Adapt Aider harness for Claude Code
   - Or build SWE-bench runner for Claude Code
   - Automated scoring and reporting

---

## Key Insights

### What We Learned

1. **No silver bullet**: Existing frameworks aren't drop-in solutions for evaluating Claude Code CLI tools

2. **Manual comparison is valid**: Running same tasks through different systems and comparing is legitimate research methodology

3. **Custom tools have value**: For development velocity, custom benchmarks are often better than heavyweight frameworks

4. **Industry benchmarks matter**: For publication and credibility, need to show results on SWE-bench, HumanEval, etc.

5. **Different focuses**:
   - SWE-bench: Real-world issue solving
   - EvalPlus: Code correctness
   - Our custom: MaxClaude feature validation

### What This Means for MaxClaude

**Short term**:
- Use custom benchmark for development iteration
- Document how users can run standard benchmarks

**Medium term**:
- Generate publication data using SWE-bench tasks (manual is fine)
- Show MaxClaude improves scores on industry benchmarks

**Long term** (if successful):
- Consider building adapters for popular frameworks
- Or contribute MaxClaude integration to those projects

---

## Recommended Next Steps

1. ✅ Complete custom benchmark (fix validation, add metrics)
2. ✅ Run quick baseline tests (stock vs v0.09 vs v0.10)
3. 📝 Document "How to benchmark MaxClaude" guide
4. 📊 Run manual SWE-bench sample for publication data
5. 🚀 Iterate based on custom benchmark feedback
6. 📄 Write research paper with industry benchmark results

---

## References

- **SWE-Agent**: https://github.com/SWE-agent/SWE-agent
- **SWE-bench**: https://www.vals.ai/benchmarks/swebench
- **Aider benchmarks**: https://github.com/Aider-AI/aider/tree/main/benchmark
- **EvalPlus**: https://github.com/evalplus/evalplus
- **LM Eval Harness**: https://github.com/EleutherAI/lm-evaluation-harness
- **Anthropic SWE-bench results**: https://www.anthropic.com/engineering/swe-bench-sonnet

---

## Appendix: Framework Details

### SWE-Agent Model Configuration
```bash
# Using Claude Sonnet 4
sweagent run \
  --agent.model.name=claude-sonnet-4-20250514 \
  --agent.model.api_key=$ANTHROPIC_API_KEY \
  --env.repo.path=./test-repo \
  --problem_statement.path=./problem.md
```

### Aider Benchmark Execution
```bash
# Inside Docker container
./benchmark/benchmark.py run-name \
  --model anthropic/claude-sonnet-4 \
  --edit-format whole \
  --threads 10 \
  --exercises-dir polyglot-benchmark
```

### EvalPlus Integration
```python
# Generate samples with Claude Code
samples = []
for problem in humaneval_problems:
    code = run_claude_code(problem['prompt'])
    samples.append({
        'task_id': problem['task_id'],
        'completion': code
    })

# Evaluate
evalplus.evaluate(
    dataset='humaneval',
    samples=samples
)
```

### LM Eval Harness Custom Task
```yaml
# tasks/maxclaude_code_gen.yaml
task: maxclaude_code_gen
dataset_path: local
dataset_kwargs:
  data_files: scenarios.jsonl
output_type: generate_until
doc_to_text: "{{prompt}}"
doc_to_target: "{{solution}}"
metrics:
  - pass@1
  - pass@10
generation_kwargs:
  max_tokens: 2048
  temperature: 0.2
```
