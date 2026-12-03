# Gemma 4 Developer Agent — 开发规则与工程规范（DEV_RULES）

> 文档状态：Active（随项目进度持续更新）  
> 最后更新：2026-11-23  
> 本地开发与验证环境：**Windows 11 + Python 3.12.7 + NVIDIA GeForce RTX 4060 Laptop GPU (8 GB VRAM)**  
> 线上提交运行环境：**Kaggle 评测沙盒 (`swegemma`) · 4 × NVIDIA L4 GPUs (96 GB VRAM) · 离线模式 · 32,768 Context**

本文档定义本项目的目录结构、提交包校验红线（`submission.zip` / `agent.yaml`）、本地/线上协同策略、Git 存储边界以及分阶段冲榜路线图与实验看板。

---

## 1. 项目目录结构（参考 Santa-2026 & Name-That-LLM 标准架构）

```text
Gemma-4-Developer-Agent/
├── docs/
│   ├── PROBLEM.md              # 赛题概述、评测方式、硬件与模型约束、时间线与奖金
│   └── DEV_RULES.md            # 本开发规则、校验规范与实验进度看板（Living Document）
├── data/                       # [GIT IGNORED] Kaggle 原始数据（tasks.jsonl、仓库快照、代码图等）
├── solutions/                  # 实验配置、prompts/、configs/、LoRA 适配器配置与轻量元数据
├── submissions/                # [GIT IGNORED] 打包导出的 submission_*.zip 归档
├── cache/                      # [GIT IGNORED] 本地沙盒运行轨迹、评估日志与特征缓存
├── notebooks/                  # Kaggle 官方 Notebook、微调/评估脚本与 kernel-metadata.json
├── src/
│   ├── core/
│   │   ├── constants.py        # 允许的 Gemma 4 基座模型规格、4×L4 硬件约束、提交包限制常量
│   │   ├── io.py               # tasks.jsonl 加载、Agent 目录打包为 submission.zip 与解包读回
│   │   └── verifier.py         # 权威提交包校验器（agent.yaml 存在性、YAML 合法性、单基座模型检查等）
│   ├── agent/                  # Agent 编排逻辑、System Prompt、自定义工具与技能封装
│   └── analysis/
│       └── eda.py              # tasks.jsonl 任务面板统计（仓库分布、任务长度、难度与依赖分析）
├── tests/
│   └── test_core.py            # 常量、JSONL 加载、ZIP 打包与 verifier.py 权威校验单元测试
├── .gitignore
├── .gitattributes
└── README.md
```

---

## 2. 权威校验红线规则（Verifier Spec）

`src/core/verifier.py` 为本地提交前唯一权威格式校验入口，所有准备提交至 Kaggle 的 `submission.zip` **必须**通过以下检查：

1. **归档格式红线**：
   - 提交文件必须为合法的 `.zip` 归档（推荐命名为 `submission.zip`）。
   - 压缩包**根目录**必须直接存在 `agent.yaml`（禁止多套一层外层目录，例如 `my_sub/agent.yaml` 是非法的）。
2. **配置文件合法性**：
   - `agent.yaml` 必须为合法非空 YAML（若环境安装有 `PyYAML` 则解析校验，否则进行基础键值结构校验）。
3. **单基座模型约束（Single Base Model Rule）**：
   - 若在配置中声明了基座模型，必须严格属于官方允许的 Gemma 4 系列（`31B`、`12B`、`E4B`、`E2B` 及其官方 QAT 量化标识），严禁在同一次提交中混用多个不同尺寸的基座模型。
   - 多个 Subagent 可分别挂载不同的 LoRA 适配器（位于 `adapters/` 下），但共享同一个基座模型。
4. **沙盒与离线安全约束**：
   - 严禁在配置、自定义工具或提示词中依赖任何需要外网访问的 API 或在线下载链接；所有权重与依赖必须自包含在 `submission.zip` 或官方预置环境中。
5. **数据安全红线**：
   - `data/`、`submissions/`、`cache/` 及大体积权重文件（`*.safetensors`, `*.pt`, `*.bin`, `*.gguf`）已加入 `.gitignore`，严禁提交到 Git。
6. **上传前清理铁律**：
   - 每次向 GitHub 提交/推送（`git push`）前，**必须先检查并删除本地本题可删去的多余代码、废弃脚本与临时缓存/历史产物**（如一次性调试脚本、无效实验残留、`cache/` 中过期缓存及历史多余 `submissions/` 压缩包等），保持工作区与仓库整洁。
7. **上传完整与可复现铁律**：
   - 每次向 GitHub 提交/推送时，**必须确保仓库内已追踪的代码、Agent 配置（`agent.yaml`/提示词/工具）、文档及评测/打包入口完整且自洽**：拉取仓库并按规则放置 `data/`（及指定基座/适配器）后，必须能够完整复现当前最优 `submission.zip` 与本地基准表现。

---

## 3. 双环境工程与冲榜路线图（Roadmap）

结合本地 **RTX 4060 (8 GB VRAM)** 与线上 **4 × NVIDIA L4 (96 GB VRAM)** 的算力差异，以及 **2026-12-02** 截止的紧凑时间窗口（当前距截止约 9 天）：

### Stage 0：基础工程、规则确认与最小可提交闭环（当前阶段）
- 搭建标准工程目录、`docs/PROBLEM.md`、`docs/DEV_RULES.md`、`.gitignore`、`.gitattributes`。
- 实现 `src/core/`（`constants.py`, `io.py`, `verifier.py`）、`src/analysis/eda.py` 与 `tests/test_core.py` 单元测试。
- **前置紧急动作（2026-11-25 截止前）**：在 Kaggle 竞赛页面点击接受规则（Accept Rules），下载官方 `tasks.jsonl` 与 Starter 资源至 `data/`，核对 `agent.yaml` 官方完整 Schema 与 `swegemma` 本地评测命令。

### Stage 1：官方 Baseline 复现与快速提交验证（1 天内完成）
- 基于官方 Starter `agent.yaml` 跑通最小可用提交包 `submissions/sub_001_baseline.zip`，通过 `src/core/verifier.py` 并提交 Kaggle 验证线上评测链路正常跑通。
- 运行 `python -m src.analysis.eda` 摸清公开开发任务集的仓库构成、任务类型与常见失败模式。

### Stage 2：Agent 工作流、Prompt 工程与上下文导航优化（零训练高杠杆）
- 针对 **32,768 tokens** 上下文与 **Gemma 4** 特性优化：
  - 精简高效的 **System Prompt** 与 **多轮工具调用纪律**（先检索/看 Code Graph -> 精准读片段 -> 修改后必跑单测验证 -> 避免盲目重写大文件）。
  - 利用官方提供的 **Code Graphs / Node Embeddings** 减少无效目录遍历造成的上下文浪费。
  - 优化 **Sampling 参数**（低温度稳定输出 Patch，结合多轮自检/回滚机制）。

### Stage 3：轨迹蒸馏 / LoRA 专项微调与多 Subagent 协同（冲刺提分）
- 决定主攻方向（**31B QAT 主榜极限能力** vs **E4B/E2B 小模型专项奖 + 高吞吐多轮试错**）。
- 利用 `E4B`/`12B`/`31B` 在云端（Kaggle Notebook / 云 GPU）进行高质量软件工程轨迹 SFT / LoRA 微调，或拆分为定位（Locator）+ 修复（Editor/Tester）不同 LoRA 适配器。

---

## 4. 进度追踪与实验看板（Living Document）

### 当前任务清单
- [x] Stage 0：完成赛题公开信息调研，搭建 `Gemma-4-Developer-Agent` 标准目录、`docs/PROBLEM.md`、`docs/DEV_RULES.md`
- [x] Stage 0：实现 `src/core/`（`constants.py`, `io.py`, `verifier.py`）、`src/analysis/eda.py` 与 `tests/test_core.py` 全量单元测试
- [x] Stage 0：接受 Kaggle 竞赛规则，拉取完整 20.4 GB 官方数据集与 `HARNESS_README.md`、`tasks.jsonl`（129 题）至 D 盘
- [x] Stage 1：完成 `eda.py` 数据摸底（FastAPI 67 / Rich 48 / Requests 13 / HTTPX 1），跑通单根 `LlmAgent` 提交链路（`s04`: `0.13`, `s05`: `0.15`）
- [x] Stage 2：构建并提交 `s07_light_flex`（纯轻量单根 `LlmAgent` + `flexonafft` + 4 仓库提示，安全出分 **`0.15`** `ref=59161845`）
- [x] Stage 3：完成最终提交与终榜结算（最佳成绩：`s05_public_022` Public **`0.15`** / Private **`0.15`**，`s07_light_flex` Public **`0.15`** / Private **`0.12`**）

### 实验得分里程碑记录

| 日期 | 提交编号 (`ref`) | 版本 / 配置说明 | 基座模型 | Public Score | Private Score | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-23 | `init` | 工程脚手架与权威校验器搭建 | - | - | - | 7/7 单元测试通过 |
| 2026-11-23 | `58770166` | `s02_sequential_loop` (`SequentialAgent` + `LoopAgent`, `60 calls / 15m`) | `31b-qat` | Timeout | - | 超出 Kaggle 总运行时限 |
| 2026-11-25 | `58860964` | `s03_repo_skills` (`SequentialAgent` + `skills` + `{localization_report}`) | `31b-qat` | `0.00` | `0.00` | `SequentialAgent` / `output_key` / `skills` 路径兼容性导致空补丁 |
| 2026-11-26 | `58916797` | `s04_direct_agent` (单根 `LlmAgent` + `agent_tool`, `28 calls / 6m`) | `31b-qat` | **`0.13`** | **`0.10`** | 首次完整跑通出分 |
| 2026-11-27 | `58991829` | `s05_public_022` (纯单 `LlmAgent` + `git grep` + 12 步必改, `40 calls / 8m`) | `31b-qat` | **`0.15`** | **`0.15`** | 最终最佳有效成绩（Public/Private 稳定 `0.15`） |
| 2026-11-29 | `59080056` | `s06_scout_flex` (`repo-scout` AST 脚本 + `flexonafft` 节奏, `35 calls / 8m`) | `31b-qat` | Timeout | - | `ast.parse` 全库扫描 + `8m` 预算导致超出 Kaggle 总时限 |
| 2026-11-30 | `59161845` | `s07_light_flex` (纯轻量单根 `LlmAgent` + `flexonafft` + 4 仓库提示, `30 calls / 6m`) | `31b-qat` | **`0.15`** | **`0.12`** | 零超时稳定出分 |
| 2026-12-02 | `59234806` | `s08_final_sprint` (纯轻量单根 `LlmAgent` + `flexonafft`, `temp=0.1, 34 calls / 7m`) | `31b-qat` | `PENDING` | - | 截稿时尚在队列中，未计入终榜 |

---

## 5. 参考公开 Notebook 与开源资料索引

- [LB 0.22 | 3 tweaks, 40 tool calls, no training (`bliverrigpdoge`)](https://www.kaggle.com/code/bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training)：纯单根 `LlmAgent`、`git grep` 替代图工具、12 步必改硬约束（`s05` 1:1 复现参考）。
- [Gemma 4 | Budget - Aware Coding Agent v2 (`flexonafft`)](https://www.kaggle.com/code/flexonafft/gemma-4-budget-aware-coding-agent-v2)：`sed -n` 批处理读片段、`edit_file` 失败后改用 `python3` heredoc 断言替换（`s07`/`s08` 借鉴）。
- [Black Cat SWE Agent | Pack Instinct (`lucifer19`)](https://www.kaggle.com/code/lucifer19/black-cat-swe-agent-pack-instinct)：`skills/repo-scout` Python AST 定位脚本思路（`s06` 参考）。
- [Version 1 added Adaptor (`ayush04barai`)](https://www.kaggle.com/code/ayush04barai/version-1-added-adaptor)：LoRA 挂载与单次评分 `0.12 ~ 0.22` 随机方差分析参考。
- [taruki11/gemma4-developer-agent (GitHub)](https://github.com/taruki11/gemma4-developer-agent)：窄域合成 SFT 避坑结论与 `edit_file` 匹配恢复实验。
