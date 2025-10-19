# IMPORTANT: Claude CLI Command Name

## The Confusion

**Package name**: `@anthropic/claude-code` (what you `npm install`)
**Command name**: `claude` (what you actually run)

NOT `claude-code` ❌
YES `claude` ✅

## Installation
```bash
npm install -g @anthropic/claude-code
```

## Usage
```bash
claude --help
claude --prompt "your task" --max-turns 10
```

## Why This Matters for Benchmarks

The benchmark runner MUST use `claude` command, not `claude-code`.

Fixed in commit: 2025-01-18
