#!/bin/bash
# Debug hook to log execution environment
echo "PWD: $(pwd)" > /c/Users/wuser/.claude/plugins/maxclaude/logs/hook_env.log
echo "Args: $@" >> /c/Users/wuser/.claude/plugins/maxclaude/logs/hook_env.log
echo "PATH: $PATH" >> /c/Users/wuser/.claude/plugins/maxclaude/logs/hook_env.log
exit 0
