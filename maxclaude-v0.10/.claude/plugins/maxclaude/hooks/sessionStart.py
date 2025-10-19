#!/usr/bin/env python3
import sys, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

root = Path.cwd()
vars = {f"${k}": v for k, v in [("R", str(root).replace("\\","/")), ("P", root.name), ("S", "src/"), ("T", "tests/"), ("B", "benchmarks/"), ("C", ".claude/plugins/maxclaude/"), ("M", "mods/")]}

prompt_locs = [root/"SYSTEM_PROMPT_V5_1.md", root.parent/"SYSTEM_PROMPT_V5_1.md", Path(__file__).parent.parent/"SYSTEM_PROMPT_V5_1.md"]
prompt = next((l.read_text(encoding='utf-8') for l in prompt_locs if l.exists()), None)

print(f"<tc>\n{chr(10).join(f'{k}={v}' for k,v in vars.items())}\nUse vars|Lists>5:tree|Code:snippets|Out>10:truncate\n</tc>\n")
if prompt: print(prompt)
sys.exit(0)
