# MaxClaude Plugin

Complete Claude Code enhancement system with modular capabilities.

## What It Does

MaxClaude is a unified plugin with multiple mods:
- **local-rag**: Automatic code context injection using semantic search
- **budget-protector**: Token budget tracking and warnings
- **error-compactor**: Intelligent error message compression
- More mods coming soon...

## Installation

### Option 1: Local Install (for development)
```bash
# Copy plugin to Claude Code plugins directory
cp -r maxclaude ~/.claude/plugins/

# Install dependencies
cd ~/.claude/plugins/maxclaude
pip install -r requirements.txt

# Enable in Claude Code
claude --continue
/plugins
# Select maxclaude, enable
```

### Option 2: Marketplace (future)
```bash
/plugin install maxclaude
```

## First Use

On first use in a new project:

```bash
claude --continue

You: "Build RAG index"
Claude: [Indexes your project using MaxClaude RAG]

# Now RAG works automatically
You: "Where is authentication handled?"
Claude: "Based on the code in src/auth/handler.ts..." # Context auto-injected
```

## Configuration

Edit `~/.claude/plugins/maxclaude-rag/hooks/hooks.json` to customize:

```json
{
  "UserPromptSubmit": [{
    "matcher": "",
    "hooks": [{
      "type": "command",
      "command": "python hooks/userPromptSubmit_rag.py",
      "timeout": 5000
    }]
  }]
}
```

Options:
- `timeout`: Max search time in ms (default: 5000)
- `matcher`: Filter which prompts trigger RAG (default: all)

## Troubleshooting

**RAG not working?**
```bash
# Check if index exists
ls ~/.claude/plugins/maxclaude-rag/rag_data/

# Rebuild index
claude --continue
You: "Rebuild RAG index"
```

**Search too slow?**
- Reduce timeout in hooks.json
- Use faster model (future feature)
- Exclude large directories in .ragignore (future)

**Dependencies missing?**
```bash
cd ~/.claude/plugins/maxclaude-rag
pip install -r requirements.txt
```

## How It Works

1. **UserPromptSubmit hook fires** when you type a message
2. **RAG searches** your codebase using semantic similarity
3. **Top 3 results** are formatted as context
4. **Context prepended** to your prompt automatically
5. **Claude sees** both context and your question

All automatic. No commands needed.
