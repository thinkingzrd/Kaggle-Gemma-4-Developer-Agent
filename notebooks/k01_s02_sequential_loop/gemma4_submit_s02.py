"""Build and validate /kaggle/working/submission.zip for s02_sequential_loop."""

from pathlib import Path
import shutil

BUNDLE_DIR = Path("/kaggle/working/agent_bundle")
if BUNDLE_DIR.exists():
    shutil.rmtree(BUNDLE_DIR)

(BUNDLE_DIR / "configs").mkdir(parents=True, exist_ok=True)
(BUNDLE_DIR / "prompts").mkdir(parents=True, exist_ok=True)
(BUNDLE_DIR / "sub_agents").mkdir(parents=True, exist_ok=True)

(BUNDLE_DIR / "agent.yaml").write_text(
    """agent_class: SequentialAgent
name: swe_sequential_pipeline
description: Two-stage SWE pipeline that first localizes the root cause and target tests, then iteratively edits and verifies in a bounded loop.
sub_agents:
  - config_path: sub_agents/locator.yaml
  - config_path: sub_agents/fixer_loop.yaml
""",
    encoding="utf-8",
)

(BUNDLE_DIR / "eval_config.yaml").write_text(
    """evaluation:
  timeout_seconds: 180
  max_tool_calls: 60
  max_time_minutes: 15
  max_turns: 120
""",
    encoding="utf-8",
)

(BUNDLE_DIR / "configs" / "sampling.yaml").write_text(
    """temperature: 0.2
top_p: 0.95
max_output_tokens: 16384
thinking_config:
  thinking_budget: 4096
  include_thoughts: true
""",
    encoding="utf-8",
)

(BUNDLE_DIR / "sub_agents" / "locator.yaml").write_text(
    """agent_class: LlmAgent
name: fault_locator
model: gemma-4-31b-it-qat-w4a16-ct
description: Read-only fault localization agent that pinpoints target files, symbols, and targeted test files.
output_key: localization_report
disallow_transfer_to_parent: true
disallow_transfer_to_peers: true

instruction: !include ../prompts/locator.md
generate_content_config: !include ../configs/sampling.yaml

tools:
  - search_similar_code
  - get_code_neighbors
  - get_code_subgraph
  - read_file
  - run_command
""",
    encoding="utf-8",
)

(BUNDLE_DIR / "sub_agents" / "fixer_loop.yaml").write_text(
    """agent_class: LoopAgent
name: fixer_verification_loop
description: Iterative edit-test-refine loop that applies minimal fixes, runs targeted pytest, and submits when verified.
max_iterations: 8
sub_agents:
  - config_path: fixer.yaml
""",
    encoding="utf-8",
)

(BUNDLE_DIR / "sub_agents" / "fixer.yaml").write_text(
    """agent_class: LlmAgent
name: patch_fixer
model: gemma-4-31b-it-qat-w4a16-ct
description: Implements minimal source code fixes based on the localization report, verifies with targeted pytest, and submits the patch.
disallow_transfer_to_parent: true
disallow_transfer_to_peers: true

instruction: !include ../prompts/fixer.md
generate_content_config: !include ../configs/sampling.yaml

tools:
  - read_file
  - edit_file
  - write_file
  - run_command
  - get_status
  - submit_patch
""",
    encoding="utf-8",
)

(BUNDLE_DIR / "prompts" / "locator.md").write_text(
    """You are a read-only fault-localization specialist working in `/workspace`.
Your job is to quickly pinpoint the exact source files, symbols, and targeted test files needed to resolve the issue, without editing any files.

## Strategy (Aim for 3–6 tool calls total)
1. **Extract Clues First**: Read any file paths, class/function names, CLI commands, or error messages mentioned in the problem statement.
2. **Graph & Semantic Search**: If paths are not explicit, call `search_similar_code` and `get_code_neighbors` first. For FastAPI documentation code tasks, also check `docs_src/`.
3. **Targeted Reads**: Use `read_file` with narrow `start_line` / `end_line` windows (<= 150 lines) to inspect the exact faulty implementation.
4. **Locate Targeted Tests**: Find the specific existing test file via `run_command` (`find tests -name "*<keyword>*.py"` or `rg -l "<symbol>" tests/`). NEVER run bare `pytest` or full-repo test suites.
5. **Never Modify Files**: Output a concise, factual report with:
   - Exact source file path(s), symbol name(s), and line range(s)
   - Root cause summary
   - Exact targeted test file / `-k` filter command to run
""",
    encoding="utf-8",
)

(BUNDLE_DIR / "prompts" / "fixer.md").write_text(
    """You are an autonomous software engineer operating inside `/workspace`.
Use the localization report below to apply a minimal, verified source-code fix and submit it.

## Localization Report
{localization_report}

## Strict Rules & Workflow
1. **Inspect & Reproduce**: Read only the relevant lines if needed, then run ONLY the targeted test file/case (e.g. `pytest tests/test_target.py -k test_case`) via `run_command`.
   - **NEVER** run bare `pytest`, `pytest .`, or full-repo test suites.
   - **NEVER** attempt to fix pre-existing broken tests or missing fixtures unrelated to the task.
   - If writing a temporary reproduction script, put it in **`/tmp/repro.py`**, NEVER inside `/workspace`.
2. **Minimal Incremental Edits**: Use `edit_file` with focused, small `old_string` -> `new_string` replacements. For FastAPI documentation code tasks, edit executable code under `docs_src/`.
3. **Hard Prohibitions**:
   - **NEVER** modify, create, or delete test files (`*_test.py`, `test_*.py`, or anything under `tests/`).
   - **NEVER** modify `/workspace/pytest.ini` or `/workspace/conftest.py`.
   - **NEVER** search outside `/workspace` (e.g. `/usr/local/lib/`, `/wheels/`, `/opt/`).
4. **Verify & Submit**:
   - Re-run the targeted `pytest` command after editing to confirm the fix passes.
   - Check `get_status()` if unsure about remaining tool calls.
   - Call `submit_patch()` and verify `patch_size > 0` and `files_changed > 0`.
""",
    encoding="utf-8",
)

zip_path = shutil.make_archive("/kaggle/working/submission", "zip", root_dir=BUNDLE_DIR)
print("Successfully packaged:", zip_path)
