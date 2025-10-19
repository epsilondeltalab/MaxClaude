# Budget Protector - ModV1

**Version**: 1.0.0
**Status**: Implementation complete, testing in progress
**Reference**: See `../SDD.md` and `../TDD.md` for complete specifications

## Overview

Budget Protector implements graduated token budget warnings to teach agents resource awareness through operant conditioning. Through repeated exposure to budget constraints, agents learn to be more token-efficient.

### Key Features

- **Real-time token tracking**: Automatic counting with <1ms overhead
- **Graduated warnings**: Escalating urgency at 70%, 80%, 86%, 90% budget
- **Multiple counting methods**: Fast approximation or exact (tiktoken)
- **Learning metrics**: Track efficiency improvements over sessions
- **Token-efficient**: Warnings add ~50-150 tokens per threshold

## Quick Start

### Installation

1. Copy this directory to `.MaxClaude/mods/budget-protector-v1/`
2. Ensure `"enabled": true` in `mod.json`
3. Restart Claude-Server

### Basic Usage

The mod runs automatically once enabled. Warnings appear when thresholds are crossed:

```
[BUDGET CHECK: 35,000/50,000 tokens (70%)]

15,000 tokens remaining. Start planning:
- Can you be more concise?
- Prioritize critical work
- Defer low-priority tasks
```

## Architecture

### Components

1. **TokenCounter**: Track session usage (approximation or tiktoken)
2. **ThresholdChecker**: Monitor configured thresholds
3. **InterventionGenerator**: Create graduated warning messages
4. **LearningTracker**: Measure efficiency metrics

### Data Flow

```
Message → TokenCounter → add tokens → session_total
                ↓
        ThresholdChecker → check against thresholds
                ↓
        Threshold crossed?
                ↓ Yes
        InterventionGenerator → create warning
                ↓
        LearningTracker → record event
                ↓
        Inject warning into message
```

## Configuration

Edit `mod.json` to customize behavior:

```json
{
  "config": {
    "budget": 50000,
    "thresholds": [35000, 40000, 43000, 45000],
    "token_counting_method": "approximation",
    "track_learning": true,
    "log_file": "budget_protector.jsonl"
  }
}
```

### Configuration Parameters

**budget** (number, default: 50000)
Total token budget for the session

**thresholds** (array, default: [35000, 40000, 43000, 45000])
Token counts that trigger warnings. Typically set at:
- 35k (70%): Awareness
- 40k (80%): Warning
- 43k (86%): Critical
- 45k (90%): Emergency

**token_counting_method** (string, default: "approximation")
- `"approximation"`: Fast, ~95% accurate (chars/4)
- `"tiktoken"`: Exact, requires tiktoken library

**track_learning** (boolean, default: true)
Enable learning metrics tracking

**log_file** (string, default: "budget_protector.jsonl")
Path to JSONL log file for events

## Warning Levels

### Level 1: Budget Check (70%)

**Trigger**: 35,000 / 50,000 tokens
**Tone**: Informational
**Purpose**: Build awareness

```
[BUDGET CHECK: 35,000/50,000 tokens (70%)]

15,000 tokens remaining. Start planning:
- Can you be more concise?
- Prioritize critical work
- Defer low-priority tasks
```

### Level 2: Budget Warning (80%)

**Trigger**: 40,000 / 50,000 tokens
**Tone**: Cautionary
**Purpose**: Prompt strategy adjustment

```
[BUDGET WARNING: 40,000/50,000 tokens (80%)]

Only 10,000 tokens left. Adjust now:
- Focus on core functionality
- Defer optimizations
- Be concise
```

### Level 3: Budget Critical (86%)

**Trigger**: 43,000 / 50,000 tokens
**Tone**: Urgent
**Purpose**: Prioritize completion

```
[BUDGET CRITICAL: 43,000/50,000 tokens (86%)]

Just 7,000 tokens. URGENT:
- Complete minimum viable work
- Skip documentation
- Prepare to ship
```

### Level 4: Budget Emergency (90%)

**Trigger**: 45,000 / 50,000 tokens
**Tone**: Critical
**Purpose**: Force immediate completion

```
[BUDGET EMERGENCY: 45,000/50,000 tokens (90%)]

5,000 tokens left. WRAP UP NOW:
- Ship current state immediately
- No new work
- Minimal summary only
```

## Token Counting Methods

### Approximation Method (Default)

**Algorithm**: `tokens ≈ characters / 4`

**Pros**:
- Very fast (<1ms)
- No dependencies
- ~95% accurate for English text

**Cons**:
- Less accurate for code
- No language-specific handling

### Tiktoken Method

**Algorithm**: OpenAI's exact tokenizer

**Pros**:
- Exact token counts
- Language-aware
- Handles edge cases

**Cons**:
- Requires tiktoken library
- Slower (~5-10ms)

**Setup**:
```bash
pip install tiktoken
```

Then set `"token_counting_method": "tiktoken"` in config.

## Learning Metrics

The mod tracks efficiency improvements over time:

### Metrics Calculated

**Budget Utilization**: `tokens_used / budget`
Percentage of budget consumed

**Tokens Per Task**: `total_tokens / tasks_completed`
Efficiency metric (lower is better)

**Efficiency**: `tasks_completed / total_tokens`
Inverse metric (higher is better)

**Thresholds Crossed**: Count of warnings triggered
Should decrease over sessions as agent learns

### Accessing Metrics

```python
summary = mod.get_summary()
print(f"Budget utilization: {summary['budget_utilization']:.1%}")
print(f"Tokens per task: {summary['tokens_per_task']:.0f}")
print(f"Thresholds crossed: {summary['thresholds_crossed']}")
```

## Log File Format

Events are logged in JSONL format:

### session_start
```json
{
  "type": "session_start",
  "timestamp": 1705334400.0,
  "budget": 50000,
  "thresholds": [35000, 40000, 43000, 45000],
  "method": "approximation"
}
```

### threshold_crossing
```json
{
  "type": "threshold_crossing",
  "threshold": 35000,
  "tokens": 35240,
  "timestamp": 1705335300.0,
  "session_time": 900.0
}
```

### task_completion
```json
{
  "type": "task_completion",
  "timestamp": 1705336200.0,
  "tasks_total": 5
}
```

## API Reference

### Mod.get_summary()

Get session summary with metrics.

**Returns**: Dict with:
- `session_tokens`: Total tokens used
- `budget_utilization`: Percentage used
- `thresholds_crossed`: Number of warnings
- `crossed_threshold_list`: Which thresholds triggered
- `tasks_completed`: Tasks marked complete
- `tokens_per_task`: Efficiency metric
- `budget`: Total budget
- `remaining_tokens`: Tokens left

**Example**:
```python
summary = mod.get_summary()
# {
#   "session_tokens": 38500,
#   "budget_utilization": 0.77,
#   "thresholds_crossed": 2,
#   "crossed_threshold_list": [35000, 40000],
#   "tasks_completed": 8,
#   "tokens_per_task": 4812.5,
#   "budget": 50000,
#   "remaining_tokens": 11500
# }
```

### Mod.mark_task_complete()

Manually mark a task as completed (for efficiency tracking).

**Example**:
```python
mod.mark_task_complete()  # Increment task counter
```

## Performance

### Token Counting Overhead

- **Approximation method**: <1ms per message
- **Tiktoken method**: ~5-10ms per message
- **Threshold checking**: <0.1ms
- **Warning generation**: <1ms

### Memory Footprint

- **Base mod**: ~10KB
- **Per threshold event**: ~200 bytes
- **Log file**: Grows with events (~100 bytes/event)

### Token Overhead

- **Per warning**: 50-150 tokens (depending on level)
- **Frequency**: 4 warnings max per session
- **Total overhead**: ~300-600 tokens per session (~0.6-1.2% of 50k budget)

## Integration with Agent Prompts

Include this guidance in agent system prompts:

```markdown
## Budget Awareness

When you see [BUDGET ...] warnings:

1. **Acknowledge the constraint** - Budget is real, not negotiable
2. **Adjust strategy based on level**:
   - CHECK (70%): Start planning conciseness
   - WARNING (80%): Focus on core work, defer optimizations
   - CRITICAL (86%): Minimum viable work only
   - EMERGENCY (90%): Ship immediately
3. **Make explicit tradeoffs**:
   - "Given 10k tokens left, skipping test documentation"
   - "5k tokens remaining, delivering core feature only"
4. **Learn from patterns**: If you trigger warnings repeatedly, adjust your baseline approach
5. **Ship on time, not when perfect**
```

## Research Hypotheses

This mod tests several hypotheses:

### H1: Completion Rate Improves

**Baseline**: ~45% of tasks completed within 50k budget
**Target**: >75% completion rate after 10 sessions

### H2: Token Efficiency Increases

**Baseline**: Agents use tokens inefficiently
**Target**: 20% reduction in tokens/task by session 10

### H3: Warning Frequency Decreases

**Baseline**: ~2.8 warnings/hour initially
**Target**: <0.5 warnings/hour by session 10 (internalization)

### H4: Learning Curve

**Expected**: Exponential decay with time constant τ ≈ 5-7 hours

## Testing

See `test_budget_protector.py` for comprehensive test suite covering:

- Unit tests (TokenCounter, ThresholdChecker, InterventionGenerator)
- Integration tests (End-to-end flow)
- Behavioral tests (Efficiency improvements)
- Performance tests (Overhead measurements)

Run tests:
```bash
pytest test_budget_protector.py -v
```

## Error Handling

The mod implements graceful degradation:

1. **Tiktoken unavailable**: Falls back to approximation method
2. **File I/O errors**: Logs warning, continues without persistence
3. **Hook exceptions**: Catches errors, passes message through unchanged

**Principle**: Mod failures should never crash the agent.

## Future Enhancements

See SDD.md Section 6 for planned features:

1. Adaptive thresholds (learn optimal warning points)
2. Task-specific budgets (different limits for different task types)
3. Multi-agent budget sharing (coordinate across agents)
4. Predictive warnings (forecast budget exhaustion)

## References

- **SDD.md**: Software Design Document with complete architecture
- **TDD.md**: Test-Driven Development specifications
- **Research proposal**: Validation study design

## License

Part of the MaxClaude Research Project

## Support

For issues or questions:
1. Check SDD.md and TDD.md for specifications
2. Review test suite for usage examples
3. Examine log file for debugging
4. Submit issues with reproduction steps
