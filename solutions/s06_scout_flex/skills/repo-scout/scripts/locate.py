"""Fast AST + identifier locator for Python repositories in /workspace."""

from __future__ import annotations

import argparse
import ast
import math
import os
import re
from collections import Counter
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "venv", "build", "dist", "node_modules"}
IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{2,}")


def tokenize(text: str) -> list[str]:
    parts: list[str] = []
    for tok in IDENT_RE.findall(text):
        parts.append(tok.lower())
        for sub in re.split(r"_|(?<=[a-z])(?=[A-Z])", tok):
            if len(sub) >= 3:
                parts.append(sub.lower())
    return parts


def iter_py_files(root: Path) -> list[Path]:
    out: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            if fn.endswith(".py"):
                out.append(Path(dirpath) / fn)
    return out


def extract_symbols(path: Path, rel: str) -> list[dict]:
    try:
        src = path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(src)
    except Exception:
        return []
    lines = src.splitlines()
    entries: list[dict] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            start = getattr(node, "lineno", 1)
            end = getattr(node, "end_lineno", start)
            snippet = "\n".join(lines[max(0, start - 1) : min(len(lines), start + 6)])
            entries.append({
                "rel": rel,
                "name": node.name,
                "start": start,
                "end": end,
                "text": f"{rel} {node.name} " + "\n".join(lines[max(0, start - 1) : min(len(lines), end)]),
                "preview": snippet,
            })
    if not entries:
        entries.append({
            "rel": rel,
            "name": "<module>",
            "start": 1,
            "end": len(lines),
            "text": f"{rel} " + src[:4000],
            "preview": "\n".join(lines[:6]),
        })
    return entries


def rank_entries(entries: list[dict], query: str, limit: int = 10) -> list[tuple[float, dict]]:
    q_tokens = Counter(tokenize(query))
    exact_idents = set(IDENT_RE.findall(query))
    if not q_tokens or not entries:
        return []

    df: Counter[str] = Counter()
    doc_tfs: list[Counter[str]] = []
    for e in entries:
        tf = Counter(tokenize(e["text"]))
        doc_tfs.append(tf)
        for t in tf:
            if t in q_tokens:
                df[t] += 1

    n_docs = len(entries)
    scored: list[tuple[float, dict]] = []
    for e, tf in zip(entries, doc_tfs):
        score = 0.0
        for tok, qf in q_tokens.items():
            if tok not in tf:
                continue
            idf = math.log(1.0 + (n_docs - df[tok] + 0.5) / (df[tok] + 0.5))
            score += idf * (1.0 + math.log(tf[tok])) * min(qf, 3)
        if e["name"] in exact_idents:
            score *= 1.6
        if e["rel"] in query:
            score *= 1.8
        if score > 0:
            scored.append((score, e))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:limit]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True)
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    all_files = iter_py_files(root)
    src_entries: list[dict] = []
    test_entries: list[dict] = []
    for p in all_files:
        rel = p.relative_to(root).as_posix()
        target = test_entries if (rel.startswith("tests/") or "/tests/" in rel or p.name.startswith("test_")) else src_entries
        target.extend(extract_symbols(p, rel))

    print("=== TOP SOURCE LOCATIONS ===")
    for score, e in rank_entries(src_entries, args.query, limit=10):
        print(f"[{score:.2f}] {e['rel']}:{e['start']}-{e['end']} ({e['name']})")
    print("\n=== TOP TEST FILES ===")
    seen_tests: set[str] = set()
    for score, e in rank_entries(test_entries, args.query, limit=12):
        if e["rel"] not in seen_tests:
            seen_tests.add(e["rel"])
            print(f"[{score:.2f}] {e['rel']}:{e['start']}-{e['end']} ({e['name']})")
            if len(seen_tests) >= 5:
                break


if __name__ == "__main__":
    main()
