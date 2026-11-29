"""Competition constants, hardware limits, and Gemma 4 model specifications."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
SOLUTIONS_DIR = PROJECT_ROOT / "solutions"
SUBMISSIONS_DIR = PROJECT_ROOT / "submissions"
CACHE_DIR = PROJECT_ROOT / "cache"

# Official Kaggle evaluation hardware & context limits (HARNESS_README.md)
NUM_GPUS = 4
GPU_TYPE = "NVIDIA L4"
TOTAL_VRAM_GB = 96
MAX_CONTEXT_TOKENS = 32_768
MAX_UNPACKED_BYTES = 3 * 1024 * 1024 * 1024  # 3 GiB (3,221,225,472 bytes)

# Supported Gemma 4 base model size families (single base model per submission)
GEMMA4_MODEL_FAMILIES: tuple[str, ...] = ("31b", "12b", "e4b", "e2b")
SMALL_MODEL_BONUS_FAMILIES: tuple[str, ...] = ("e4b", "e2b")

# Official quantized models permitted in Kaggle competition submissions
ALLOWED_MODEL_NAMES: tuple[str, ...] = (
    "gemma-4-31b-it-qat-w4a16-ct",
    "gemma-4-12b-it-qat-w4a16-ct",
    "gemma-4-e4b-it-qat-w4a16-ct",
    "gemma-4-e2b-it-qat-w4a16-ct",
)

# All 9 built-in tools registered by swegemma.tools
BUILTIN_TOOLS: tuple[str, ...] = (
    "run_command",
    "submit_patch",
    "get_status",
    "read_file",
    "edit_file",
    "write_file",
    "get_code_neighbors",
    "search_similar_code",
    "get_code_subgraph",
)

ALLOWED_ROOT_CONFIGS: tuple[str, ...] = (
    "agent.yaml",
    "agent.yml",
    "root_agent.yaml",
    "root_agent.yml",
)

ALLOWED_FILE_EXTENSIONS: tuple[str, ...] = (
    ".yaml",
    ".yml",
    ".md",
    ".txt",
    ".py",
    ".json",
    ".safetensors",
)

REQUIRED_ROOT_FILE = "agent.yaml"
DEFAULT_SUBMISSION_NAME = "submission.zip"
