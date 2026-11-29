# Google - The Gemma 4 Developer Agent — 赛题概述与规则摘要

> 来源：[Google - The Gemma 4 Developer Agent | Kaggle](https://www.kaggle.com/competitions/gemma-4-developer-agent)  
> 整理时间：2026-11-23  
> 说明：本文档整理自 Kaggle 竞赛公开信息（Overview / Evaluation / Data / Timeline & Prizes）。正式开发前请务必在 Kaggle 官方页面接受规则并下载官方 `tasks.jsonl` 与 `swegemma` 评测脚手架核对最新细节。

---

## 一、竞赛概述（Overview）

- **比赛标题**：Google - The Gemma 4 Developer Agent
- **主办方**：Google DeepMind（Kaggle Featured Competition）
- **核心目标**：对开源权重 **Gemma 4** 基座模型（支持 `31B`、`12B`、`E4B`、`E2B` 变体，含 4-bit QAT 量化格式如 `gemma-4-31b-it-qat-w4a16-ct`）进行后训练（Post-training / LoRA 微调）与 Agent 工作流编排，构建能够在消费级/本地硬件上离线运行的自主软件工程编程 Agent。
- **任务形式**：类似 SWE-bench 的真实代码库开发任务（主要是 Python 仓库的 Bug 修复与 Feature Request）。Agent 需要自主浏览复杂代码库、定位问题并生成代码补丁（Patch），随后在隔离容器中运行隐藏单元测试进行通过/失败（Pass/Fail）判定。

---

## 二、评测方式与提交格式（Evaluation & Submission）

### 1. 评测指标
- **Pass Rate（通过率）**：提交的 Agent 在隐藏测试集每道开发任务上生成补丁后，在独立沙盒容器中运行隐藏单元测试；最终得分为**成功通过全部测试的任务比例**。

### 2. 提交格式（`submission.zip`）
不同于传统预测 CSV/Parquet 的比赛，本赛题提交的是一个名为 **`submission.zip`** 的压缩包（Agent Config + 提示词/工具/技能 + 可选 LoRA 适配器），由官方 `swegemma` 沙盒评测框架加载执行：

```text
submission.zip
├── agent.yaml               # 【强制】必须位于压缩包根目录的 Agent 配置文件
├── configs/
│   └── sampling.yaml        # 可选：采样参数配置
├── prompts/
│   └── system.md            # 可选：系统提示词 / 指令模板
└── adapters/                # 可选：LoRA 适配器权重目录
    └── ...
```

### 3. 核心运行与模型约束
- **单基座模型铁律**：每次提交只能指定**唯一一个** Gemma 4 基座模型变体（`31B` / `12B` / `E4B` / `E2B`），不允许在同一份提交中混用不同尺寸的基座模型；但不同 Subagent 可以挂载各自独立的 LoRA 适配器。
- **线上评测硬件**：**4 × NVIDIA L4 GPUs**（合计 **96 GB VRAM**）。
- **上下文窗口**：最高支持 **32,768 tokens**。
- **推理服务栈**：离线环境下通常通过 `vLLM` + `LiteLLM` 路由提供推理服务，配合官方预置依赖包（如 `google-adk`、`swegemma` 等）。

---

## 三、数据说明（Data）

- **`tasks.jsonl`**：按行存储的 JSON 任务列表，包含公开开发集任务（真实 Python 代码库的 Bug 修复与功能需求）。
- **代码库导航增强资源**：为帮助本地小模型克服上下文长度限制，官方数据集与工具链提供了：
  - **Code Graphs（代码图）与 Node Embeddings（节点嵌入）**：用于表示代码依赖关系与语义检索。
  - **专用图检索工具与标准文件读写工具**。
- **验证集与测试集**：本地使用公开开发任务集进行研发与验证；线上最终评分使用同管线构建的隐藏测试集。

---

## 四、赛程时间线与奖金池（Timeline & Prizes）

### 关键时间节点（UTC）
- **开赛时间**：2026-09-23
- **Paper Track 截止**：2026-11-12（已结束）
- **入赛 / 规则接受截止（Entry / Rule Acceptance Deadline）**：**2026-11-25** ⚠️
- **主赛道最终提交截止（Final Submission Deadline）**：**2026-12-02 23:59 UTC**

### 奖金分布（总计 $110,000）
- **Main Leaderboard Track（主榜，共 $65,000）**：
  - 1st Place：$37,000
  - 2nd Place：$18,000
  - 3rd Place：$10,000
- **Small Model Development Bonus（小模型专项奖，$10,000）**：
  - 授予使用高效小模型基座（**Gemma E2B** 或 **Gemma E4B**）取得最高排名的参赛队伍。
- **Research Paper Track（论文赛道，共 $35,000，已截止）**：
  - Overall Best Paper ($15,000)、Best New Resource ($10,000)、Best New Application ($10,000)。
