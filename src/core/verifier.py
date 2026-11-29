"""Authoritative submission.zip and agent.yaml verifier (per HARNESS_README.md)."""

from __future__ import annotations

import re
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from src.core.constants import (
    ALLOWED_FILE_EXTENSIONS,
    ALLOWED_ROOT_CONFIGS,
    GEMMA4_MODEL_FAMILIES,
    MAX_UNPACKED_BYTES,
)

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover - fallback when PyYAML is not installed
    yaml = None


@dataclass
class VerificationResult:
    """Result of verifying a submission.zip archive."""

    ok: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    detected_models: list[str] = field(default_factory=list)
    file_count: int = 0
    total_unpacked_bytes: int = 0


def _extract_model_families(text: str) -> set[str]:
    """Detect referenced Gemma 4 base model size families in config text."""
    lower = text.lower()
    found: set[str] = set()
    for family in GEMMA4_MODEL_FAMILIES:
        if re.search(rf"gemma[-_]?4[-_]{family}\b", lower):
            found.add(family)
    return found


def _parse_yaml_or_validate(raw_text: str) -> tuple[Any, list[str]]:
    """Parse YAML if PyYAML is available, otherwise perform basic sanity checks."""
    errors: list[str] = []
    if not raw_text.strip():
        return None, ["Root agent config is empty."]

    if yaml is not None:
        try:
            # Allow !include tag when validating ADK YAML configs
            loader = yaml.SafeLoader
            loader.add_constructor(
                "!include",
                lambda ldr, node: ldr.construct_scalar(node),
            )
            parsed = yaml.load(raw_text, Loader=loader)
        except Exception as exc:
            return None, [f"Invalid YAML syntax in root config: {exc}"]
        if not isinstance(parsed, dict) or not parsed:
            errors.append("Root agent config must parse to a non-empty YAML mapping.")
        return parsed, errors

    has_kv = any(
        ":" in line and not line.lstrip().startswith("#")
        for line in raw_text.splitlines()
    )
    if not has_kv:
        errors.append("Root agent config does not appear to contain key-value pairs.")
    return None, errors


def verify_submission_zip(zip_path: Path) -> VerificationResult:
    """Verify that a submission.zip meets all swegemma/adk-submission rules."""
    errors: list[str] = []
    warnings: list[str] = []
    detected_models: list[str] = []

    if not zip_path.exists():
        return VerificationResult(ok=False, errors=[f"File not found: {zip_path}"])
    if not zipfile.is_zipfile(zip_path):
        return VerificationResult(ok=False, errors=[f"Not a valid zip archive: {zip_path}"])

    with zipfile.ZipFile(zip_path, "r") as zf:
        bad_member = zf.testzip()
        if bad_member is not None:
            return VerificationResult(
                ok=False,
                errors=[f"Corrupted zip member detected: {bad_member}"],
            )

        infos = [info for info in zf.infolist() if not info.is_dir()]
        names = [info.filename for info in infos]
        total_unpacked = sum(info.file_size for info in infos)

        if total_unpacked > MAX_UNPACKED_BYTES:
            errors.append(
                f"Unpacked size {total_unpacked} bytes exceeds 3 GiB limit ({MAX_UNPACKED_BYTES})."
            )

        for name in names:
            posix = PurePosixPath(name)
            if posix.is_absolute() or ".." in posix.parts:
                errors.append(f"Unsafe archive path detected: {name}")
            if posix.suffix.lower() not in ALLOWED_FILE_EXTENSIONS:
                errors.append(
                    f"Disallowed file extension in '{name}'. "
                    f"Allowed: {', '.join(ALLOWED_FILE_EXTENSIONS)}"
                )

        root_configs = [n for n in names if n in ALLOWED_ROOT_CONFIGS]
        if not root_configs:
            nested = [n for n in names if PurePosixPath(n).name in ALLOWED_ROOT_CONFIGS]
            hint = f" (found nested at {nested[0]})" if nested else ""
            errors.append(
                f"Missing root agent config ({', '.join(ALLOWED_ROOT_CONFIGS)}) at archive root{hint}."
            )
            return VerificationResult(
                ok=False,
                errors=errors,
                warnings=warnings,
                file_count=len(names),
                total_unpacked_bytes=total_unpacked,
            )
        if len(root_configs) > 1:
            errors.append(f"Multiple root configs found: {', '.join(root_configs)}")

        agent_yaml_raw = zf.read(root_configs[0]).decode("utf-8", errors="replace")
        _, yaml_errors = _parse_yaml_or_validate(agent_yaml_raw)
        errors.extend(yaml_errors)

        families: set[str] = set()
        for name in names:
            if name.endswith((".yaml", ".yml", ".json")):
                content = zf.read(name).decode("utf-8", errors="replace")
                families |= _extract_model_families(content)

        detected_models = sorted(families)
        if len(families) > 1:
            errors.append(
                "Multiple Gemma 4 base model families referenced "
                f"({', '.join(detected_models)}). Only ONE base model is allowed per submission."
            )
        elif not families:
            warnings.append(
                "No explicit Gemma 4 model identifier (e.g. gemma-4-31b-it-qat-w4a16-ct) detected."
            )

    return VerificationResult(
        ok=len(errors) == 0,
        errors=errors,
        warnings=warnings,
        detected_models=detected_models,
        file_count=len(names),
        total_unpacked_bytes=total_unpacked,
    )


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if not args:
        print("Usage: python -m src.core.verifier <path/to/submission.zip>")
        return 2

    target = Path(args[0])
    res = verify_submission_zip(target)
    print(
        f"Archive: {target} (files={res.file_count}, "
        f"unpacked={res.total_unpacked_bytes} bytes)"
    )
    if res.detected_models:
        print(f"Detected Gemma 4 families: {', '.join(res.detected_models)}")
    for w in res.warnings:
        print(f"[WARN] {w}")
    for e in res.errors:
        print(f"[FAIL] {e}")
    print("RESULT:", "PASS" if res.ok else "FAIL")
    return 0 if res.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
