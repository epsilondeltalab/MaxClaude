#!/bin/bash
# Set up automatic plugin sync using Windows junctions
# Run this once to enable auto-sync (no manual updates needed)

echo "Setting up automatic plugin sync..."
echo ""

# Remove existing installed plugin
if [ -d "$HOME/.claude/plugins/maxclaude" ]; then
    echo "Removing existing plugin installation..."
    cmd //c "rmdir /s /q C:\\Users\\wuser\\.claude\\plugins\\maxclaude"
fi

# Create junction to v0.10 source
echo "Creating junction to v0.10 source..."
cmd //c "mklink /J C:\\Users\\wuser\\.claude\\plugins\\maxclaude C:\\Users\\wuser\\MaxClaude\\maxclaude-v0.10\\.claude\\plugins\\maxclaude"

# Clear Python cache
echo ""
echo "Clearing Python cache..."
find "$HOME/.claude/plugins/maxclaude" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null

echo ""
echo "✅ Auto-sync enabled!"
echo ""
echo "Changes to MaxClaude/maxclaude-v0.10/ will now automatically"
echo "sync to the installed plugin - no manual updates needed!"
echo ""
echo "Next step: Restart Claude Code to reload the plugin"
