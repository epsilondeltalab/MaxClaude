#!/usr/bin/env python3
"""
UserPromptSubmit Hook Dispatcher

Loads mod system and dispatches to all enabled mods.
Each mod can inject context, modify prompts, etc.
"""

import sys
import json
from pathlib import Path
import time

# Add plugin root to path
plugin_root = Path(__file__).parent.parent
sys.path.insert(0, str(plugin_root))

# Log file for debugging
log_file = plugin_root / "logs" / "hook_debug.log"
log_file.parent.mkdir(exist_ok=True)

def log(msg):
    """Write debug log."""
    with open(log_file, 'a') as f:
        f.write(f"[{time.time():.3f}] {msg}\n")
    sys.stderr.write(f"[HOOK] {msg}\n")

try:
    log("=== Hook started ===")

    from core.mod_loader import ModLoader
    log("ModLoader imported")

    # Read stdin
    stdin_data = json.load(sys.stdin)
    log(f"Stdin read: {list(stdin_data.keys())}")

    # Initialize mod loader
    config_path = plugin_root / "config.json"
    log(f"Config path: {config_path}")

    loader = ModLoader(plugin_root=plugin_root, config_path=config_path)
    log(f"ModLoader initialized: {len(loader.mods)} mods loaded")

    # Execute hook
    log("Executing on_user_prompt_submit...")
    output = loader.on_user_prompt_submit(stdin_data)
    log(f"Hook executed, output length: {len(output) if output else 0}")

    # Output to stdout (Claude will see this)
    if output:
        print(output, end='')

    log("=== Hook completed successfully ===")
    sys.exit(0)

except Exception as e:
    # Log error but don't block user
    log(f"ERROR: {e}")
    sys.stderr.write(f"[UserPromptSubmit] Error: {e}\n")
    import traceback
    traceback.print_exc(file=sys.stderr)
    log("=== Hook failed but exiting 0 ===")
    sys.exit(0)  # Always exit 0 to never block user
