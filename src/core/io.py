"""IO helpers for loading tasks.jsonl and packaging submission.zip archives."""

from __future__ import annotations

import json
import os
import shutil
import zipfile
from pathlib import Path
from typing import Any

from src.core.constants import CACHE_DIR, DATA_DIR, REQUIRED_ROOT_FILE, SUBMISSIONS_DIR


def download_competition_data(target_dir: Path | None = None) -> list[Path]:
    """Download official competition data into data/ using D:-drive cache."""
    dst = (target_dir or DATA_DIR).resolve()
    dst.mkdir(parents=True, exist_ok=True)
    cache_dir = (CACHE_DIR / "kagglehub").resolve()
    cache_dir.mkdir(parents=True, exist_ok=True)
    os.environ["KAGGLEHUB_CACHE"] = str(cache_dir)

    import kagglehub

    src_path = Path(kagglehub.competition_download("gemma-4-developer-agent"))
    copied: list[Path] = []
    for item in sorted(src_path.iterdir()):
        out_item = dst / item.name
        if item.is_file():
            shutil.copy2(item, out_item)
            copied.append(out_item)
    return copied


def load_tasks_jsonl(path: Path | None = None) -> list[dict[str, Any]]:
    """Load tasks from a JSONL file (defaults to data/tasks.jsonl)."""
    target = path or (DATA_DIR / "tasks.jsonl")
    if not target.exists():
        raise FileNotFoundError(
            f"Tasks file not found: {target}. "
            "Accept competition rules on Kaggle and place tasks.jsonl in data/."
        )

    tasks: list[dict[str, Any]] = []
    with target.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, start=1):
            stripped = raw.strip()
            if not stripped:
                continue
            try:
                tasks.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON at {target}:{line_no}: {exc}") from exc
    return tasks


def package_submission(
    source_dir: Path,
    output_zip: Path | None = None,
    *,
    exclude_names: tuple[str, ...] = ("__pycache__", ".git", ".DS_Store"),
) -> Path:
    """Package an agent directory into a submission.zip archive.

    The source_dir must contain agent.yaml directly at its root.
    """
    source_dir = source_dir.resolve()
    if not (source_dir / REQUIRED_ROOT_FILE).is_file():
        raise FileNotFoundError(
            f"Missing {REQUIRED_ROOT_FILE} at root of {source_dir}"
        )

    dest = (output_zip or (SUBMISSIONS_DIR / "submission.zip")).resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in sorted(source_dir.rglob("*")):
            if not item.is_file():
                continue
            rel = item.relative_to(source_dir)
            if any(part in exclude_names for part in rel.parts):
                continue
            zf.write(item, arcname=rel.as_posix())

    return dest
