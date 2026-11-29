"""Exploratory data analysis for data/tasks.jsonl."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from src.core.constants import DATA_DIR
from src.core.io import load_tasks_jsonl


def summarize_tasks(path: Path | None = None) -> None:
    """Print summary statistics for the competition tasks.jsonl file."""
    target = path or (DATA_DIR / "tasks.jsonl")
    if not target.exists():
        print(f"[INFO] {target} not found yet.")
        print(
            "Please accept the competition rules on Kaggle before 2026-11-25 "
            "and place tasks.jsonl into data/."
        )
        return

    tasks = load_tasks_jsonl(target)
    print(f"Loaded {len(tasks)} tasks from {target}")
    if not tasks:
        return

    key_counts = Counter(k for t in tasks for k in t.keys())
    print("Top fields:", dict(key_counts.most_common(12)))

    repo_keys = ("repo", "repository", "repo_name", "project")
    for rk in repo_keys:
        if any(rk in t for t in tasks):
            repos = Counter(str(t.get(rk, "<missing>")) for t in tasks)
            print(f"Unique {rk}: {len(repos)} | Top 10: {repos.most_common(10)}")
            break


if __name__ == "__main__":
    summarize_tasks()
