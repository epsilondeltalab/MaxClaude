#!/usr/bin/env python3
"""
MaxClaude Mod System Loader

Loads and manages mods dynamically. Each mod can hook into any lifecycle event.

Architecture:
- Mods live in mods/ directory
- Each mod implements hooks it needs (on_user_prompt_submit, on_pre_compact, etc.)
- ModLoader orchestrates mod execution in pipeline
- Context shared between mods for collaboration

Design principles:
- Maximum flexibility: mods can modify anything
- Zero coupling: mods don't know about each other
- Easy extension: drop new mod in mods/, add to config
"""

import sys
import json
import importlib.util
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ModContext:
    """Shared context passed through mod pipeline

    Mods can read/modify any field. Changes propagate to next mod in pipeline.
    """
    # Event-specific data
    prompt: Optional[str] = None
    response: Optional[str] = None
    tool_calls: List[dict] = field(default_factory=list)

    # Conversation state
    history: List[dict] = field(default_factory=list)
    session_id: str = "unknown"
    turn_count: int = 0

    # Project context
    cwd: Path = Path(".")
    project_files: List[str] = field(default_factory=list)

    # Shared state (mods can write/read across turns)
    shared_state: Dict[str, Any] = field(default_factory=dict)

    # Metadata
    timestamp: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    # Control flags
    block: bool = False  # Set to True to block execution
    skip_remaining_mods: bool = False  # Skip rest of pipeline

    def to_dict(self) -> dict:
        """Convert to dict for JSON serialization"""
        return {
            "prompt": self.prompt,
            "response": self.response,
            "tool_calls": self.tool_calls,
            "history": self.history,
            "session_id": self.session_id,
            "turn_count": self.turn_count,
            "cwd": str(self.cwd),
            "project_files": self.project_files,
            "shared_state": self.shared_state,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
            "block": self.block,
            "skip_remaining_mods": self.skip_remaining_mods
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'ModContext':
        """Create from dict"""
        return cls(
            prompt=data.get("prompt"),
            response=data.get("response"),
            tool_calls=data.get("tool_calls", []),
            history=data.get("history", []),
            session_id=data.get("session_id", "unknown"),
            turn_count=data.get("turn_count", 0),
            cwd=Path(data.get("cwd", ".")),
            project_files=data.get("project_files", []),
            shared_state=data.get("shared_state", {}),
            timestamp=data.get("timestamp", 0.0),
            metadata=data.get("metadata", {}),
            block=data.get("block", False),
            skip_remaining_mods=data.get("skip_remaining_mods", False)
        )


class ModLoader:
    """Loads and manages mods

    Responsibilities:
    - Load mods from mods/ directory
    - Track enabled/disabled mods
    - Execute mod pipeline for each hook event
    - Handle mod errors gracefully
    """

    def __init__(self, plugin_root: Path, config_path: Path):
        """Initialize mod loader

        Args:
            plugin_root: Path to plugin root (.claude/plugins/maxclaude/)
            config_path: Path to config.json
        """
        self.plugin_root = plugin_root
        self.mods_dir = plugin_root / "mods"
        self.config_path = config_path

        # Loaded mods
        self.mods: Dict[str, Any] = {}
        self.enabled_mods: List[str] = []

        # Session state
        self.session_id = f"session_{int(datetime.now().timestamp())}"
        self.turn_count = 0

        # Load configuration
        self._load_config()

        # Load enabled mods
        self._load_mods()

    def _load_config(self):
        """Load config.json"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                self.enabled_mods = config.get("enabled_mods", [])
                self.debug_mode = config.get("debug_mode", False)
                if self.debug_mode:
                    sys.stderr.write(f"[ModLoader] Enabled mods: {', '.join(self.enabled_mods)}\n")
        except FileNotFoundError:
            self.debug_mode = False
            if self.debug_mode:
                sys.stderr.write(f"[ModLoader] Warning: config.json not found, no mods enabled\n")
            self.enabled_mods = []
        except Exception as e:
            self.debug_mode = False
            sys.stderr.write(f"[ModLoader] Error loading config: {e}\n")
            self.enabled_mods = []

    def _load_mods(self):
        """Load all enabled mods from mods/ directory"""
        if not self.mods_dir.exists():
            if self.debug_mode:
                sys.stderr.write(f"[ModLoader] Mods directory not found: {self.mods_dir}\n")
            return

        for mod_name in self.enabled_mods:
            try:
                mod_path = self.mods_dir / mod_name / "mod.py"

                if not mod_path.exists():
                    if self.debug_mode:
                        sys.stderr.write(f"[ModLoader] Mod not found: {mod_name} (expected {mod_path})\n")
                    continue

                # Load mod module
                spec = importlib.util.spec_from_file_location(f"mods.{mod_name}", mod_path)
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)

                    # Instantiate mod (expects Mod class with __init__(mod_path: Path))
                    if hasattr(module, 'Mod'):
                        mod_instance = module.Mod(self.mods_dir / mod_name)
                        self.mods[mod_name] = mod_instance
                        if self.debug_mode:
                            sys.stderr.write(f"[ModLoader] Loaded: {mod_name}\n")
                    else:
                        if self.debug_mode:
                            sys.stderr.write(f"[ModLoader] Warning: {mod_name} has no Mod class\n")

            except Exception as e:
                if self.debug_mode:
                    sys.stderr.write(f"[ModLoader] Error loading mod {mod_name}: {e}\n")
                    import traceback
                    traceback.print_exc(file=sys.stderr)

    def execute_hook(self, hook_name: str, context: ModContext) -> ModContext:
        """Execute a hook across all mods

        Mods are executed in order. Each mod can modify context,
        and changes propagate to next mod.

        Args:
            hook_name: Hook to execute (e.g., "on_user_prompt_submit")
            context: Shared context

        Returns:
            Modified context after all mods processed
        """
        for mod_name in self.enabled_mods:
            # Skip if flagged
            if context.skip_remaining_mods:
                break

            mod = self.mods.get(mod_name)
            if not mod:
                continue

            # Check if mod implements this hook
            if not hasattr(mod, hook_name):
                continue

            try:
                # Execute mod hook
                hook_func: Callable = getattr(mod, hook_name)
                context = hook_func(context)

            except Exception as e:
                if self.debug_mode:
                    sys.stderr.write(f"[ModLoader] Error in {mod_name}.{hook_name}: {e}\n")
                    import traceback
                    traceback.print_exc(file=sys.stderr)
                # Continue to next mod (graceful degradation)

        return context

    def on_user_prompt_submit(self, stdin_data: dict) -> str:
        """UserPromptSubmit hook - called before user prompt sent to Claude

        Args:
            stdin_data: Hook input from Claude Code

        Returns:
            Context to inject (stdout)
        """
        # Build context
        context = ModContext(
            prompt=stdin_data.get("prompt", ""),
            session_id=self.session_id,
            turn_count=self.turn_count,
            cwd=Path(stdin_data.get("cwd", ".")),
            timestamp=datetime.now().timestamp(),
            metadata=stdin_data
        )

        # Execute hook pipeline
        context = self.execute_hook("on_user_prompt_submit", context)

        self.turn_count += 1

        # Return injected context (if any)
        return context.response or ""

    def on_pre_compact(self, stdin_data: dict) -> str:
        """PreCompact hook - called before context compaction

        Args:
            stdin_data: Hook input from Claude Code

        Returns:
            Message to display (stdout)
        """
        context = ModContext(
            session_id=self.session_id,
            turn_count=self.turn_count,
            cwd=Path(stdin_data.get("cwd", ".")),
            timestamp=datetime.now().timestamp(),
            metadata=stdin_data
        )

        context = self.execute_hook("on_pre_compact", context)

        return context.response or ""

    def on_session_start(self, stdin_data: dict) -> str:
        """SessionStart hook - called when session starts

        Args:
            stdin_data: Hook input from Claude Code

        Returns:
            Initialization message (stdout)
        """
        context = ModContext(
            session_id=self.session_id,
            cwd=Path(stdin_data.get("cwd", ".")),
            timestamp=datetime.now().timestamp(),
            metadata=stdin_data
        )

        context = self.execute_hook("on_session_start", context)

        return context.response or ""
