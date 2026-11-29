"""Print a Python symbol definition or file:start-end slice with line numbers."""

from __future__ import annotations

import argparse
import ast
import os
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "venv", "build", "dist"}


def print_slice(path: Path, start: int, end: int) -> None:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    s = max(1, start)
    e = min(len(lines), end)
    for idx in range(s, e + 1):
        print(f"{idx:4d}: {lines[idx - 1]}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    target = args.name.strip()

    if ":" in target:
        rel, span = target.split(":", 1)
        p = root / rel
        if p.is_file() and "-" in span:
            s_str, e_str = span.split("-", 1)
            print(f"=== {rel}:{s_str}-{e_str} ===")
            print_slice(p, int(s_str), int(e_str))
            return

    matches = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            p = Path(dirpath) / fn
            try:
                tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
            except Exception:
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == target:
                    rel = p.relative_to(root).as_posix()
                    start = getattr(node, "lineno", 1)
                    end = min(getattr(node, "end_lineno", start), start + 120)
                    print(f"=== {rel}:{start}-{end} ({node.name}) ===")
                    print_slice(p, start, end)
                    matches += 1
                    if matches >= 3:
                        return
    if matches == 0:
        print(f"Symbol or range not found: {target}")


if __name__ == "__main__":
    main()
