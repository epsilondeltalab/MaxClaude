#!/usr/bin/env python3
"""SessionStart hook - Define token compaction variables"""
import sys
from pathlib import Path
import io

# Force UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

project_root = Path.cwd()
project_name = project_root.name

# Define common abbreviations
variables = {
    "$R": str(project_root).replace("\\", "/"),
    "$P": project_name,
    "$S": "src/",
    "$T": "tests/",
    "$B": "benchmarks/",
    "$C": ".claude/plugins/maxclaude/",
    "$M": "mods/",
}

# Output variable definitions
output = f"""
<token_compaction>
Active for session. Use these abbreviations in ALL responses:

{chr(10).join(f'{k} = {v}' for k, v in variables.items())}

Compaction rules:
- Paths: Use variables ($R/$S/file.py not full path)
- Lists >5: Tree format or "N items"
- Code: Modified sections only, not full files
- Output >10 lines: Truncate + "show more?"
- Repeated strings: Define inline vars

Example:
BAD: {variables['$R']}/src/auth.py ({len(str(variables['$R']))+13} tokens)
GOOD: $R/$S/auth.py (13 tokens)
Savings: {len(str(variables['$R']))} tokens/occurrence × future messages = cumulative gain

Every output token costs × remaining messages. Compress ruthlessly.
</token_compaction>
"""

print(output)
sys.exit(0)
