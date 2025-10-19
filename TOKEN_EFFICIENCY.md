# Token Efficiency Guidelines

## Core Principle
**Every token Claude outputs is seen on every subsequent message.**
Reducing output tokens has cumulative savings throughout the conversation.

## Compaction Strategies

### 1. Variable Substitution
For repeated strings (paths, names):
```
$R = /long/repeated/path/
$F = frequently_used_filename.py

Output: $R$F instead of /long/repeated/path/frequently_used_filename.py
```

### 2. Tree Format for File Lists
Instead of:
```
/path/to/project/file1.py
/path/to/project/mod-a/file1.py
/path/to/project/mod-b/file1.py
```

Use:
```
project/
├─ file1.py
└─ mods/
   ├─ a/file1.py
   └─ b/file1.py
```

### 3. Abbreviated Tool Output
```
BAD:
● Bash(command)
  ⎿  Long output line 1
     Long output line 2
     Long output line 3
     ... (47 more lines)

GOOD:
● Bash(command) → 50 lines (show key lines? y/n)
  ⎿  [First 3 lines if critical, otherwise: "50 lines, grep for 'keyword' if needed"]
```

### 4. Error Compaction
Already implemented in error-compactor mod:
- Stack trace → essential info only
- Location + error + context + fix suggestion
- ~40% token savings proven

### 5. Code Blocks
Only show relevant sections:
```
BAD:
[300 lines of file]

GOOD:
Lines 45-67 (modified section):
[22 lines]
```

## When NOT to Compact

1. **First occurrence** - Define clearly, compact later
2. **User-facing critical info** - Readability > tokens
3. **Debugging** - Full context may be needed
4. **Legal/security** - Never abbreviate

## Measurement

Track token savings:
- Baseline: Current conversation tokens
- Compacted: Estimated with compaction
- Savings %: (Baseline - Compacted) / Baseline

Goal: 10-15% reduction in average conversation length

## Implementation

### Phase 1 (Immediate)
- Use variable substitution for paths
- Tree format for file lists >5 files
- Truncate tool output >10 lines

### Phase 2 (After v0.10 stable)
- Build compaction into error-compactor mod
- Auto-detect repetitive strings
- Suggest compaction to user if >20% savings

### Phase 3 (Future)
- Universal compactor that works on all output
- User preference for verbosity level
- Context-aware (verbose when debugging, compact when building)
