"""Unit tests for core constants, IO, and submission verifier."""

from __future__ import annotations

import tempfile
import unittest
import zipfile
from pathlib import Path

from src.core.constants import (
    GEMMA4_MODEL_FAMILIES,
    MAX_CONTEXT_TOKENS,
    NUM_GPUS,
    TOTAL_VRAM_GB,
)
from src.core.io import load_tasks_jsonl, package_submission
from src.core.verifier import verify_submission_zip


class TestConstants(unittest.TestCase):
    def test_hardware_and_model_constants(self) -> None:
        self.assertEqual(NUM_GPUS, 4)
        self.assertEqual(TOTAL_VRAM_GB, 96)
        self.assertEqual(MAX_CONTEXT_TOKENS, 32_768)
        self.assertEqual(GEMMA4_MODEL_FAMILIES, ("31b", "12b", "e4b", "e2b"))


class TestIOAndVerifier(unittest.TestCase):
    def test_load_tasks_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "tasks.jsonl"
            p.write_text('{"id": "t1", "repo": "a/b"}\n\n{"id": "t2"}\n', encoding="utf-8")
            tasks = load_tasks_jsonl(p)
            self.assertEqual(len(tasks), 2)
            self.assertEqual(tasks[0]["id"], "t1")

    def test_load_tasks_jsonl_invalid_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "tasks.jsonl"
            p.write_text("{bad json}\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_tasks_jsonl(p)

    def test_package_and_verify_valid_submission(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agent_dir = root / "agent"
            (agent_dir / "prompts").mkdir(parents=True)
            (agent_dir / "agent.yaml").write_text(
                "name: gemma4-dev-agent\nmodel: gemma-4-31b-it-qat-w4a16-ct\n",
                encoding="utf-8",
            )
            (agent_dir / "prompts" / "system.md").write_text(
                "You are an autonomous coding agent.",
                encoding="utf-8",
            )

            out_zip = package_submission(agent_dir, root / "submission.zip")
            res = verify_submission_zip(out_zip)
            self.assertTrue(res.ok, msg=f"Unexpected errors: {res.errors}")
            self.assertEqual(res.detected_models, ["31b"])
            self.assertEqual(res.file_count, 2)

    def test_verify_rejects_nested_agent_yaml(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "nested.zip"
            with zipfile.ZipFile(zpath, "w") as zf:
                zf.writestr("sub/agent.yaml", "model: gemma-4-12b-it\n")
            res = verify_submission_zip(zpath)
            self.assertFalse(res.ok)
            self.assertTrue(any("agent.yaml" in e for e in res.errors))

    def test_verify_rejects_multiple_base_models(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agent_dir = root / "agent"
            (agent_dir / "configs").mkdir(parents=True)
            (agent_dir / "agent.yaml").write_text(
                "model: gemma-4-31b-it-qat-w4a16-ct\n",
                encoding="utf-8",
            )
            (agent_dir / "configs" / "sub.yaml").write_text(
                "model: gemma-4-e4b-it\n",
                encoding="utf-8",
            )
            out_zip = package_submission(agent_dir, root / "multi.zip")
            res = verify_submission_zip(out_zip)
            self.assertFalse(res.ok)
            self.assertTrue(any("Multiple Gemma 4 base model" in e for e in res.errors))

    def test_verify_rejects_empty_agent_yaml(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "empty.zip"
            with zipfile.ZipFile(zpath, "w") as zf:
                zf.writestr("agent.yaml", "   \n")
            res = verify_submission_zip(zpath)
            self.assertFalse(res.ok)


if __name__ == "__main__":
    unittest.main()
