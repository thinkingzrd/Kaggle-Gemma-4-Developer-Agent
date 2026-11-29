---
name: repo_playbook
description: Repository-specific directory layouts, multi-file patch checklists, and targeted pytest patterns for Python repositories.
---

# Repository Playbook

## 1. Multi-File Fix Discipline (~30% of tasks touch 2+ files)
- Always check whether a change in one file requires matching updates in:
  - Re-exports (`__init__.py`), type stubs/overloads, or sibling variants
  - `docs_src/` tutorials when modifying FastAPI documentation examples
- Before calling `submit_patch()`, run `git status -s` and `git diff --stat` to verify every intended file is included and no scratch files exist in `/workspace`.

## 2. Repository Layouts & Targeted Test Patterns
- **FastAPI (`fastapi/fastapi`)**:
  - Core library code: `fastapi/` (e.g., `fastapi/routing.py`, `fastapi/dependencies/`, `fastapi/params.py`, `fastapi/openapi/`).
  - Executable doc examples: `docs_src/` (many tasks modify multiple `py39`/`py310` variants or `docs_src/` + `fastapi/` together).
  - Targeted tests: `pytest tests/test_<topic>.py -k <case>` (e.g., `find tests -name "*<keyword>*"`).
- **Rich (`Textualize/rich`)**:
  - Core library code: `rich/` (e.g., `rich/console.py`, `rich/table.py`, `rich/markup.py`, `rich/traceback.py`).
  - Targeted tests: `pytest tests/test_<module>.py -k <case>`.
- **Requests (`psf/requests`)**:
  - Core library code is under **`src/requests/`** (NOT top-level `requests/`).
  - Fixes are typically small and surgical (1–2 files); run `pytest tests/test_requests.py -k <case>`.
- **HTTPX (`encode/httpx`)**:
  - Core library code is under `httpx/` (or `src/httpx/` depending on commit).
  - Targeted tests: `pytest tests/ -k <case>` on a specific test file under `tests/`.
