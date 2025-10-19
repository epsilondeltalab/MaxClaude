#!/usr/bin/env python3
"""
PreCompact Hook Dispatcher

Loads mod system and dispatches to all enabled mods before context compaction.
Includes scrolling bug mitigation.
"""

import sys
import json
import os
from pathlib import Path
from datetime import datetime

# Add plugin root to path
plugin_root = Path(__file__).parent.parent
sys.path.insert(0, str(plugin_root))

def clear_terminal():
    """Clear terminal screen (Windows and Unix)"""
    if sys.platform == 'win32':
        os.system('cls')
    else:
        os.system('clear')

try:
    from core.mod_loader import ModLoader

    # Read stdin
    stdin_data = json.load(sys.stdin)

    # Clear terminal FIRST to prevent scrolling bug (GitHub #826, #1422, #2551)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sys.stderr.write(f"[PreCompact] Clearing terminal buffer at {timestamp}\n")
    clear_terminal()

    # Initialize mod loader
    config_path = plugin_root / "config.json"
    loader = ModLoader(plugin_root=plugin_root, config_path=config_path)

    # Execute hook
    output = loader.on_pre_compact(stdin_data)

    # Output from mods
    if output:
        print(output, end='')
    else:
        # Default message if no mods produced output
        print(f"""
================================================================
  TERMINAL BUFFER CLEARED - Context Compaction in Progress
================================================================

Time: {timestamp}
Reason: Prevent infinite scrolling bug (GitHub issues #826, #1422, #2551)

Your conversation history is preserved in Claude's context.
Recent messages will appear below.
""".strip())

    sys.exit(0)

except Exception as e:
    # Log error but don't block compaction
    sys.stderr.write(f"[PreCompact] Error: {e}\n")
    import traceback
    traceback.print_exc(file=sys.stderr)
    sys.exit(0)  # Always exit 0
