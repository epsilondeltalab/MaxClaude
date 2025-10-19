#!/usr/bin/env python3
"""
UserPromptSubmit Hook Dispatcher

Loads mod system and dispatches to all enabled mods.
Each mod can inject context, modify prompts, etc.
"""

import sys
import json
from pathlib import Path

# Add plugin root to path
plugin_root = Path(__file__).parent.parent
sys.path.insert(0, str(plugin_root))

try:
    from core.mod_loader import ModLoader

    # Read stdin
    stdin_data = json.load(sys.stdin)

    # Initialize mod loader
    config_path = plugin_root / "config.json"
    loader = ModLoader(plugin_root=plugin_root, config_path=config_path)

    # Execute hook
    output = loader.on_user_prompt_submit(stdin_data)

    # Output to stdout (Claude will see this)
    if output:
        print(output, end='')

    sys.exit(0)

except Exception as e:
    # Log error but don't block user
    sys.stderr.write(f"[UserPromptSubmit] Error: {e}\n")
    import traceback
    traceback.print_exc(file=sys.stderr)
    sys.exit(0)  # Always exit 0 to never block user
