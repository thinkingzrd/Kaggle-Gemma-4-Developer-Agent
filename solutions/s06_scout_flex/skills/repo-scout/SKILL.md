---
name: repo-scout
description: Fast Python AST repository locator and symbol viewer. Use locate.py with query to rank top source files, functions, and test files in ~1s, and show.py with name to print a symbol definition with line numbers.
---
# repo-scout

Use `run_skill_script` with `skill_name: "repo-scout"` and `args` mapping option names to values:
- `scripts/locate.py`, `args: {"query": "<issue text or identifiers>"}`: Ranks the top source symbols/files and matching test files in `/workspace` using AST + identifier scoring.
- `scripts/show.py`, `args: {"name": "<symbol or path:start-end>"}`: Prints the exact definition or line range with line numbers.
