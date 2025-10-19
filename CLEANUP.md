# Technical Debt & Cleanup Tasks

## Critical Issues

### 1. Duplicate Scripts Everywhere
**Problem**: `fix_emojis.py` duplicated in every mod folder (14 copies!)
**Location**: `maxclaude-v0.09/*/fix_emojis.py`
**Fix**: Move to shared `/bin/` or `/tools/` directory, reference from mods
**Impact**: Wasting disk space, maintenance nightmare
**Priority**: High

### 2. Wrong Directory Names
**Problem**: Mod directories have "mod-" prefix when they shouldn't
**Current**: `maxclaude-mod-auto-restart`, `maxclaude-mod-budget-protector`, etc.
**Should be**: `maxclaude-auto-restart`, `maxclaude-budget-protector`, etc.
**Location**: All 14 directories in `C:\Users\wuser\MaxClaude-v0.09\`
**Fix**: Rename all directories (remove "mod-" prefix)
**Impact**: Confusing naming, inconsistent with user's specs
**Priority**: Medium

### 3. Hook Blocking Bug (ACTIVE - v0.10/v0.11 only)
**Problem**: Plugin hooks cause "Operation stopped by hook" error
**Status**: Debugging - even minimal `sys.exit(0)` blocks
**Affected**: v0.10, v0.11 (plugin architecture)
**Not affected**: v0.09 (system prompt approach - works)
**Theories**: Plugin hooks work differently than global/project hooks
**Priority**: Critical (blocks all v0.10/v0.11 plugin functionality)

### 4. System Prompt Not Loading (v0.10/v0.11)
**Problem**: SYSTEM_PROMPT_V5_1.md not being injected in plugin versions
**Fix**: Created SessionStart hook but blocked by bug #3
**Workaround**: Use v0.09 with `--system-prompt` flag for now
**Priority**: Critical (Claude doesn't know MaxClaude features in v0.10/v0.11)

---

## Future Enhancements

### Token Compaction System
**Goal**: Reduce tokens in Claude's responses (cumulative savings)

**Strategy**:
```
Define variables at top:
$R = /c/Users/wuser/MaxClaude/maxclaude-v0.09/
$P = maxclaude
$F = fix_emojis.py

Then use in output:
$R$F
$R$P-mod-auto-restart/$F
...
```

**Or tree format for file lists**:
```
maxclaude-v0.09/
├─ fix_emojis.py
└─ mods/
   ├─ auto-restart/fix_emojis.py
   ├─ budget-protector/fix_emojis.py
   └─ [11 more...]
```

**Impact**: Every token saved is seen on every subsequent message

### Error-Compactor + JIT Tool Help
**Current**: error-compactor just compresses errors
**Enhancement**: Detect error patterns + inject relevant tool suggestions
**Example**:
- See `UnicodeEncodeError charmap`
- Auto-inject: "Tool available: fix_emojis.py at ~/MaxClaude/bin/"
**Benefit**: Claude knows what tools exist without searching

---

## Process Improvements

### Tool Discovery
**Problem**: Claude doesn't know what scripts/tools exist
**Solutions**:
1. Tools manifest in system prompt
2. JIT injection on error patterns
3. `/tools` command to list available scripts

### Cleanup Workflow
1. Add to this file when tech debt identified
2. Review before each version release
3. Prioritize by impact × frequency

---

## Version-Specific Notes

### v0.09 (archived)
- Has all the duplicate fix_emojis.py files
- Don't fix here - copy clean version to v0.10

### v0.10 (current stable)
- Fix duplicates before declaring stable
- Ensure hooks work before enabling any mods

### v0.11 (active dev)
- Start clean - no duplicate scripts
- Centralize all utilities in /bin/ or /tools/
