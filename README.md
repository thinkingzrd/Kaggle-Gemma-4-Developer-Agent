# Gemma 4 Developer Agent

Kaggle 竞赛 **[Google - The Gemma 4 Developer Agent](https://www.kaggle.com/competitions/gemma-4-developer-agent)**（基于开源 Gemma 4 模型的本地自主软件工程编程 Agent 挑战赛）求解与实验工程。  
工程目录结构与验证规范参考 `Santa-2026` 与 `Name-That-LLM` 标准体系构建。

---

## 最终成绩与演进概览

> 评测约束：`gemma-4-31b-it-qat-w4a16-ct` · `4 × NVIDIA L4 (96 GB VRAM)` · `32,768 tokens` · 离线双容器沙盒（终榜 Private LB 第 1 名 `0.34`，第 2–4 名 `0.22`，第 5–20+ 名 `0.20`，`0.15` 距 `0.18–0.20` 银铜奖牌区仅差 1–2 题）。

| 版本 | 架构与核心策略 | Public Score | Private Score | 备注 |
| --- | --- | --- | --- | --- |
| **`s05_public_022`** | 单根 `LlmAgent` + `git grep` + 12 步必改里程碑（`40 calls / 8m`） | **`0.15`** | **`0.15`** | **最终最佳成绩（Public/Private 零退化）** |
| **`s07_light_flex`** | 轻量单根 `LlmAgent` + 批处理 `sed` + `python3` heredoc 兜底（`30 calls / 6m`） | `0.15` | `0.12` | 融合 4 仓库目录提示与防死循环策略 |
| `s04_direct_agent` | 单根 `LlmAgent` + `agent_tool`（`28 calls / 6m`） | `0.13` | `0.10` | 首次完整跑通出分 |
| `s03_repo_skills` | `SequentialAgent` + `skills/` + `{localization_report}` | `0.00` | `0.00` | 多阶段状态传递与路径兼容性问题 |
| `s02_sequential_loop` / `s06_scout_flex` | 多智能体串联 / 全库 AST 定位脚本 | Timeout | - | 触发 9 小时全局超时上限 |

![Gemma 4 Developer Agent Private 终榜 Top 10 截图](docs/assets/private_lb_top10.png)

> 注：终榜第 1 名以 `0.34` 断层领先，第 2–5 名在 Private 榜普遍出现 `▲ 2,779` 至 `▲ 4,745` 名的剧烈跃升（如第 2 名上升 `2,779`、第 3 名上升 `4,378`），体现出小样本代码评测的高随机方差特征。

## 系统架构与单题执行流程

### 1. 整体工程与双容器沙盒评测架构
![Gemma 4 Developer Agent 系统架构图](.archify/architecture-gemma4-agent-flow-20261203-124420/gemma4-agent-flow.svg)

### 2. 单题内部 1–40 步决策与容错恢复流程
![Gemma 4 Agent 单题内部执行流程图](.archify/workflow-gemma4-agent-detail-20261203-125530/gemma4-agent-detail-workflow.svg)

## 核心工程亮点

- **数据驱动的仓库先验**：对官方 `tasks.jsonl`（129 题）进行补丁定量分析（FastAPI 51.9%、Rich 37.2%、Requests 10.1%，约 30% 为跨文件联动修改），针对性优化多文件检查与 FastAPI `docs_src/` 修改规范。
- **Budget-Aware 防超时调度**：在 32K 上下文与 14K 事件压缩机制下，收敛至 `30–40 calls / 6–8 min / thinking_budget 2048–4096`，兼顾推理深度与全局吞吐。
- **`edit_file` 三层容错恢复**：针对本地量化模型常见的字符串匹配死循环，采用“改前重读原文 + 缩小唯一锚点 + 两次失败转 `python3` heredoc 断言唯一性替换”机制。
- **权威打包校验闭环**：内置 [verifier.py](src/core/verifier.py)（校验根目录 `agent.yaml`、YAML `!include`、路径安全、单基座模型约束与 3 GiB 解压上限）及全量单元测试。

## 目录结构

```text
Gemma-4-Developer-Agent/
├── docs/
│   ├── PROBLEM.md          # 赛题概述、评测方式、硬件与模型约束
│   └── DEV_RULES.md        # 开发规范、实验里程碑看板与参考索引
├── solutions/              # s01 ~ s08 各代 Agent YAML 配置与 Prompts
├── src/
│   ├── core/               # constants.py, io.py (打包/下载), verifier.py (权威校验)
│   └── analysis/eda.py     # tasks.jsonl 仓库与补丁结构统计
├── notebooks/              # Kaggle Kernel 打包提交脚本
└── tests/test_core.py      # 核心模块与打包校验单元测试
```

## 快速开始与复现

1. **下载竞赛数据（约 20.4 GB，需先在 Kaggle 接受过规则并配置 `kaggle.json`）**：
   - 数据来源：[Kaggle Data 页面](https://www.kaggle.com/competitions/gemma-4-developer-agent/data)
   - 一键拉取到本工程目录（自动缓存在 `cache/kagglehub` 并同步至 `data/`，不占用 C 盘，已加入 `.gitignore`）：
     ```powershell
     python -c "from src.core.io import download_competition_data; download_competition_data()"
     ```

2. **运行全量单元测试与 EDA**：
   ```powershell
   python -m unittest discover -s tests -v
   python -m src.analysis.eda
   ```

3. **一键复现打包并校验 `submission.zip`**（以最佳版本 `s05_public_022` 或 `s07_light_flex` 为例）：
   ```powershell
   python -c "from pathlib import Path; from src.core.io import package_submission; package_submission(Path('solutions/s05_public_022'), Path('submissions/submission.zip'))"
   python -m src.core.verifier submissions/submission.zip
   ```

## 核心文档
- 赛题概述、评测规则、硬件与模型约束、时间线与奖金：[docs/PROBLEM.md](docs/PROBLEM.md)
- 赛题调研、提交包红线规范与实验里程碑：[docs/DEV_RULES.md](docs/DEV_RULES.md)
