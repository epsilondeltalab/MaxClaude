#!/usr/bin/env python3
"""
SessionStart hook - inject system prompt at session start
"""
import sys
import json
from pathlib import Path

# Find the system prompt file
plugin_root = Path(__file__).parent.parent
project_root = Path.cwd()

# Try to find SYSTEM_PROMPT_V5_1.md
system_prompt_locations = [
    project_root / "SYSTEM_PROMPT_V5_1.md",
    project_root.parent / "SYSTEM_PROMPT_V5_1.md",
    plugin_root / "SYSTEM_PROMPT_V5_1.md",
]

system_prompt_content = None
for location in system_prompt_locations:
    if location.exists():
        system_prompt_content = location.read_text(encoding='utf-8')
        sys.stderr.write(f"[SessionStart] Loaded system prompt from: {location}\n")
        break

if system_prompt_content:
    # Output the system prompt content to be prepended to session
    print(system_prompt_content)
else:
    sys.stderr.write("[SessionStart] Warning: SYSTEM_PROMPT_V5_1.md not found\n")

sys.exit(0)
