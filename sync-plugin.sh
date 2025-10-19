#!/bin/bash
# Sync plugin changes from source to installed location
# Run this after making changes to the plugin code

SOURCE="C:/Users/wuser/MaxClaude/maxclaude-v0.10/.claude/plugins/maxclaude"
INSTALLED="C:/Users/wuser/.claude/plugins/maxclaude"

echo "Syncing plugin from source to installed location..."
echo "Source: $SOURCE"
echo "Installed: $INSTALLED"
echo ""

# Sync all files
rsync -av --delete "$SOURCE/" "$INSTALLED/"

# Clear Python cache
echo ""
echo "Clearing Python cache..."
find "$INSTALLED" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null

echo ""
echo "✅ Sync complete!"
echo ""
echo "Next step: Restart Claude Code to reload the plugin"
