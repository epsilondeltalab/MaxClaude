# MaxClaude Version Management

**Reorganized**: 2025-10-18
**Purpose**: Clean version management for MaxClaude development

---

## Folder Structure

```
C:\Users\wuser\MaxClaude\
├── marketplace.json          # Local dev marketplace (switch versions easily)
├── maxclaude-v0.09\         # Archive (system prompt approach)
├── maxclaude-v0.10\         # Current stable (plugin architecture)
│   ├── .claude\plugins\maxclaude\
│   ├── benchmarks\
│   └── SYSTEM_PROMPT_V5_1.md
└── maxclaude-v0.11\         # Active development
    └── (same structure as v0.10)
```

---

## Testing v0.10 Plugin Features

### Step 1: Install Dependencies

**Run the automated installer**:
```bash
cd C:\Users\wuser\MaxClaude\maxclaude-v0.10\.claude\plugins\maxclaude
python install.py
```

This installs:
- Python dependencies (~500MB): sentence-transformers, faiss-cpu, torch
- Embedding model (~80MB): all-MiniLM-L6-v2
- Optional: index your project

### Step 2: Add Marketplace & Enable Plugin

In Claude Code:
1. **Add marketplace**: Settings → Marketplaces → Add → `~/MaxClaude/marketplace.json`
2. **Enable plugin**: Settings → Plugins → Enable `maxclaude-v0.10`

Or edit `.claude/settings.json`:
```json
{
  "marketplaces": ["~/MaxClaude/marketplace.json"],
  "enabledPlugins": {
    "maxclaude-v0.10@maxclaude-development-marketplace": true
  }
}
```

### Step 3: Verify Plugin Works

Try chatting with Claude - the plugin should work without blocking:

```
You: "test your maxclaude features"
Claude: [Responds normally - budget protector active]
```

**Status**:
- ✅ Budget protector: Active (tracks token usage)
- ⏸️ RAG features: Disabled until you run installer

### Step 4: Install RAG Dependencies

RAG is disabled by default (to avoid slow startup). To enable:

```bash
cd C:\Users\wuser\MaxClaude\maxclaude-v0.10\.claude\plugins\maxclaude
python install.py
```

This will:
- Install Python dependencies (~500MB)
- Download embedding model (~80MB)
- Index your project
- **Automatically enable RAG in config.json**

After install completes, restart Claude Code and RAG will work automatically.

**Test RAG**:
```
You: "Where is the RAG manager implemented?"
Claude: [Sees context from core/rag_manager.py injected automatically]
```

### Step 5: Test Budget Protector
The budget protector should:
- Track token usage
- Warn when approaching limits (config: 350K weekly)
- Show usage in status line

**What to test**:
- ✅ Status line shows usage
- ✅ No crashes or errors
- ✅ Warnings appear near limits

### Step 6: Verify Benchmark System
```bash
cd benchmarks
python -m runner.benchmark_runner maxclaude --tier quick
```

**What to test**:
- ✅ Benchmark runs without errors
- ✅ Results show maxclaude mods triggered
- ✅ Token savings vs baseline

---

## Important: Plugin Installation vs Source

**Auto-sync is now enabled!**

The installed plugin at `~/.claude/plugins/maxclaude` is a Windows junction (like a symlink) pointing to:
`MaxClaude/maxclaude-v0.10/.claude/plugins/maxclaude`

This means:
- ✅ Changes to source are **instantly available** - no sync needed!
- ✅ Edit files in `maxclaude-v0.10/` and just restart Claude Code
- ✅ No manual syncing required

**If junction breaks** (after reinstalling plugin from marketplace):
```bash
cd C:\Users\wuser\MaxClaude
bash setup-auto-sync.sh
# Then restart Claude Code
```

---

## Switching to v0.11 for Development

### Step 1: Confirm v0.10 Works
Before switching, ensure v0.10 passes all tests above.

### Step 2: Launch Claude in v0.11
```bash
cd C:\Users\wuser\MaxClaude\maxclaude-v0.11
claude --dangerously-skip-permissions
```

### Step 3: Enable Plugin
Same as v0.10 - enable `maxclaude-v0.10` in settings or TUI (use v0.10 plugin while working in v0.11 directory).

### Step 4: Start Building v0.11 Features
You're now using v0.10 (stable plugin) to build v0.11 (next features).

**Benefits**:
- RAG auto-injects project context
- Budget protector tracks usage
- 7% token savings proven
- Faster development

**When editing plugin code**:
1. Edit files in `maxclaude-v0.10/` (auto-syncs instantly via junction)
2. Clear Python cache if needed: `rm -rf ~/.claude/plugins/maxclaude/__pycache__`
3. Restart Claude Code to reload

---

## Shared Marketplace (Development Only)

`marketplace.json` lets you switch between versions easily.

**To use**:
1. Add marketplace to Claude settings (or via TUI):
   - In TUI: Settings → Add Marketplace → `~/MaxClaude/marketplace.json`
   - Or in `.claude/settings.json`:
   ```json
   {
     "marketplaces": ["~/MaxClaude/marketplace.json"]
   }
   ```

2. Toggle versions in TUI (Plugins section) or settings:
   ```json
   {
     "enabledPlugins": {
       "maxclaude-v0.10@MaxClaude Development Marketplace": true,
       "maxclaude-v0.11@MaxClaude Development Marketplace": false
     }
   }
   ```
   **Use only ONE version at a time** - enable v0.10 (stable) or v0.11 (dev)

**Note**: This marketplace is for local development only. End users will add our GitHub as a marketplace instead.

---

## Benchmark Results (v0.10)

**Test**: S01 Fibonacci (baseline vs maxclaude)
**Date**: 2025-10-18

| Metric | Baseline | MaxClaude v0.10 | Improvement |
|--------|----------|-----------------|-------------|
| Tokens | 3,635 | 3,367 | **-268 (-7.4%)** |
| Duration | 90.5s | 78.6s | **-11.9s (-13%)** |
| Cost | $0.0535 | $0.0497 | **-$0.0038 (-7%)** |
| Quality | Pass | Pass | **Same** |

**Conclusion**: v0.10 delivers on promise - fewer tokens, faster, cheaper, same quality.

---

## Next Steps

1. ✅ Test v0.10 features (RAG, budget-protector, benchmarks)
2. ✅ Verify stability and no critical bugs
3. ✅ Switch to v0.11 directory for development
4. 🔄 Build v0.11 features using v0.10 as development environment
5. 🔄 Iterate and improve based on dogfooding experience

---

## Cleanup Notes

**Old directories to archive/delete** (after confirming v0.10/v0.11 work):
- `C:\Users\wuser\MaxClaude-v0.09` (copied to `MaxClaude\maxclaude-v0.09`)
- `C:\Users\wuser\.claude\plugins\maxclaude` (copied to v0.10)
- All the test directories: MaxClaude-0.01 through 0.08, test projects, etc.

**Do this after**:
- v0.10 confirmed working
- v0.11 development started
- No need for old references

---

## Questions?

- **Q**: Which version should I use for development?
  **A**: Use v0.11. It's a copy of v0.10 (stable) where you build new features.

- **Q**: How do I test v0.10 vs v0.11?
  **A**: Run benchmarks in each directory, or use shared marketplace to toggle.

- **Q**: Where's the RAG data stored?
  **A**: Per-project in `.claude/plugins/maxclaude/rag_data/`

- **Q**: How do users install this?
  **A**: Eventually via GitHub marketplace, not this local marketplace.json
