# Gemma 4 Developer Agent

Kaggle 竞赛 **[Google - The Gemma 4 Developer Agent](https://www.kaggle.com/competitions/gemma-4-developer-agent)**（基于开源 Gemma 4 模型的本地自主软件工程编程 Agent 挑战赛）求解与实验工程。  
工程目录结构与验证规范参考 `Santa-2026` 与 `Name-That-LLM` 标准体系构建。

## 核心文档
- 赛题概述、评测规则、硬件与模型约束、时间线与奖金：[docs/PROBLEM.md](docs/PROBLEM.md)
- 赛题调研、提交包红线规范（`submission.zip` / `agent.yaml`）与开发规范：[docs/DEV_RULES.md](docs/DEV_RULES.md)

## 快速开始

1. **接受规则并下载竞赛数据**（首次运行前请先打开 [Kaggle Rules 页面](https://www.kaggle.com/competitions/gemma-4-developer-agent/rules) 点击 *I Understand and Accept*，注意规则接受截止时间为 **2026-11-25**）：
   将官方数据（如 `tasks.jsonl` 等）放入 `data/` 目录（已加入 `.gitignore`，严禁提交到 Git）。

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
