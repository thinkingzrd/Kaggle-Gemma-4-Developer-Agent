# Gemma 4 Developer Agent

Kaggle 竞赛 **[Google - The Gemma 4 Developer Agent](https://www.kaggle.com/competitions/gemma-4-developer-agent)**（基于开源 Gemma 4 模型的本地自主软件工程编程 Agent 挑战赛）求解与实验工程。  
工程目录结构与验证规范参考 `Santa-2026` 与 `Name-That-LLM` 标准体系构建。

## 核心文档
- 赛题概述、评测规则、硬件与模型约束、时间线与奖金：[docs/PROBLEM.md](docs/PROBLEM.md)
- 赛题调研、提交包红线规范（`submission.zip` / `agent.yaml`）与开发规范：[docs/DEV_RULES.md](docs/DEV_RULES.md)

## 快速开始

1. **下载竞赛数据（约 20.4 GB，比赛结束后仍可通过已参赛 Kaggle 账号随时下载）**：
   - 数据来源：[Kaggle Data 页面](https://www.kaggle.com/competitions/gemma-4-developer-agent/data)（需先在 [Rules 页面](https://www.kaggle.com/competitions/gemma-4-developer-agent/rules) 接受过规则并配置 `~/.kaggle/kaggle.json`）。
   - 一键拉取到本工程目录（自动缓存在 `cache/kagglehub` 并同步至 `data/`，不占用 C 盘，已加入 `.gitignore` 严禁提交到 Git）：
     ```powershell
     python -c "from src.core.io import download_competition_data; download_competition_data()"
     ```

2. **运行全量单元测试**（基座模型约束、`agent.yaml` 与 `submission.zip` 打包/校验器端到端测试）：
   ```powershell
   python -m unittest discover -s tests -v
   ```

3. **运行赛题探索性数据分析（EDA）**（`data/tasks.jsonl` 任务分布与仓库统计）：
   ```powershell
   python -m src.analysis.eda
   ```

4. **校验并打包 `submission.zip`**（检查根目录 `agent.yaml`、单基座模型约束与归档完整性）：
   ```powershell
   python -m src.core.verifier submissions/submission_latest.zip
   ```
