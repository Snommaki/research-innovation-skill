# Research Innovation Skill (`research-innovation`)

[English](README.md) | **简体中文**

**面向 Antigravity、Claude Code、Codex 与 Cursor 的本地优先科研工作流与实验前审计 AgentSkill。**  
它协助研究者把本地文献与只读数据转化为可追溯的知识矩阵、可证伪的科学问题与经得起审稿拷问的研究方案——**研究判断始终由人掌控**，技能本身则把“零文献幻觉、防数据泄漏、反空洞套壳与跨会话接力”固化为可执行工程规范。

[![CI](https://github.com/Snommaki/research-innovation-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/Snommaki/research-innovation-skill/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+ Stdlib](https://img.shields.io/badge/Python-3.10%2B%20Stdlib-3776AB.svg)](https://www.python.org/)
[![AgentSkills Open Spec](https://img.shields.io/badge/Spec-AgentSkills%20Open-10B981.svg)](skills/research-innovation/SKILL.md)

---

## 与普通“问大模型找选题”相比，核心差异在哪？

大多数科研提示词只停留在单轮头脑风暴；`research-innovation` 把选题调研与可行性审计做成了一套**带状态管理与脚手架工具的工程流水线**：

1. **自带可运行的本地标准库工具，不只是空提示词**：纯 Python 3.10+ 标准库脚本负责 `%PDF-` 文件头真伪校验（拦截假 HTML 付费墙）、SHA-256 防重复归档、BibTeX / Zotero / JSON / 本地目录四源增量同步，并默认剥离本机绝对路径（`C:\...`、`/Users/...`、`file://`）且永久保留人工标注列与用户自定义列。
2. **证据可溯源与阅读深度诚实纪律**：强制区分 `[Fact]` / `[Inference]` / `[Hypothesis]`，强制标注核验深度 **`L0`–`L3`**（`L0` 摘要题录 → `L1` 定向章节 → `L2` 正式全文 → `L3` 代码数据复现），不把摘要或网页预览充当精读全文。
3. **写代码/做实验前的四重前置防翻车审计**：在投入数周训练模型或进实验室之前，先过 **四元组查重边界**、**三道硬科学闸门**（可辨识性、因果与防泄漏、同输入强简单基线对比）、**八维量化打分** 与 **Reviewer #2 五维红队压测**。
4. **跨对话、多智能体无缝接力**：所有文献原件保持只读，状态全部落盘于隔离工作区 [`STATUS.md`](skills/research-innovation/templates/STATUS.md) 与 `matrix_index.csv`，换新对话或切换 Antigravity / Claude Code / Codex / Cursor 都能直接接着往下跑。

---

## 常见翻车点 vs. `research-innovation` 应对机制

| 普通 AI 科研对话常见痛点 | `research-innovation` 的处理方式 |
| :--- | :--- |
| **编造参考文献，或拿摘要/HTML 冒充全文精读** | 强制隔离 `[Fact]` / `[Inference]` / `[Hypothesis]`，绑定 `L0–L3` 深度标记，并用 `%PDF-` 魔数拦截付费墙页面。 |
| **堆砌“AI + X”时髦词的套壳创新** | 强制执行**四元组拆解 + 反套壳检验**（剥离复杂网络后，同因果特征与切分预算下的简单强基线是否已取得相近增益）。 |
| **隐蔽未来泄漏与不公平基线对比** | 内置**三道硬科学闸门**：参数可辨识性剥离、严格时间/分组防泄漏（真实化验延迟、禁用 `.bfill()`/未来阈值）与同输入对齐基线。 |
| **把观测相关性直接包装成因果干预结论** | 借助可插拔 [`domain-packs/`](skills/research-innovation/domain-packs/README.md) 检查单，区分经验支撑域内的模型敏感性与现场因果效应。 |
| **长任务换会话就失忆，人工整理的表格被覆盖** | 通过 [`STATUS.md`](skills/research-innovation/templates/STATUS.md) 交接进度；增量同步时永久保留人工提炼列、用户自定义额外列及 `L2`/`L3` 深度。 |

---

## 清晰的五阶段端到端工作流

每个阶段都有明确输入、必须通过的检查规则以及独立的落盘文件（默认保存在隔离目录 `research_innovation/`，不修改你的原始文献或数据）：

```mermaid
flowchart TD
    S0["Stage 0 · 研究画像与本地入库 (profile.md + ingest_paper.py)"]
    S1["Stage 1 · 增量文献知识矩阵 (sync_matrix_delta.py -> matrix_index.csv)"]
    S2["Stage 2 · 五路协同挖掘 (六维空白 / 问题导向 / 交叉迁移 / 只读EDA / 七大跃迁)"]
    S3["Stage 3 · 严苛审计与红队压测 (四元组查重 -> 三道硬闸门 -> 八维打分 -> Reviewer #2)"]
    S4["Stage 4 · MVP 实验设计与跨端交接 (验证清单 + STATUS.md 更新)"]
    H(["研究者拍板与下一轮迭代"])

    S0 --> S1 --> S2 --> S3 --> S4 --> H
    H -. "新增文献 / 新消融结果 / 负结果复盘" .-> S1
```

### 各阶段输入、动作与产出清单

| 阶段 | 输入资产 | 核心动作与防翻车检查 | 落盘产出（`research_innovation/`） |
| :--- | :--- | :--- | :--- |
| **Stage 0：画像绑定与本地入库** | 本地 PDF、DOI 或现有文献库目录 | 绑定研究方向、算力/实验限制与已知先例红线；校验 `%PDF-` 与 SHA-256 去重，不篡改原始文件。 | `01_research_profile/profile.md`、`library_index.json` |
| **Stage 1：增量知识矩阵** | `library_index.json`、`.bib`、Zotero CSV 或本地目录 | 增量更新文献表并永久保留人工列、用户额外列与 `L0–L3` 深度；梳理近三年代表作局限性。 | `02_knowledge_matrix/matrix_index.csv`、`delta_sync_log.md`、`knowledge_graph_and_matrix.md` |
| **Stage 2：五路协同挖掘** | 同步后的矩阵 + 只读原始数据 | 组合 **六维空白**、**问题导向机理**、**跨学科迁移**、**只读 EDA 残差诊断** 与 **七大技术跃迁**，产出候选卡片。 | `03_gaps_and_mining/*.md`、`04_ideas_and_novelty/IDEA-xx.md` |
| **Stage 3：硬科学审计与压测** | 候选 `IDEA-xx` + 内外部先例 | 划分“不可宣称区 vs 增量边界”，逐项过**三道硬闸门**与 `domain-packs/`，完成 **8 维评分**、论文簇防撞车与 **Reviewer #2 红队压测**。 | `prior_art_audit.md`、`reviewer2_attack.md`、`05_evaluation_and_proposals/portfolio_roadmap.md` |
| **Stage 4：MVP 方案与跨端交接** | 研究者选定的 Top 1–2 IDEA | 明确自变量/因变量/控制变量/同输入强基线/无情消融与 MVP 核验表，并刷新 `STATUS.md`。 | `06_eda_and_pre_experiments/`、`STATUS.md` |

---

## 日常对话中怎么用？（3 个典型指令示例）

1. **起步建库（Stage 0–1）**：
   > “使用科研创新点 skill，只读扫描我的 `refs.bib` 和 `./papers` 目录，生成增量知识矩阵 `research_innovation/02_knowledge_matrix/matrix_index.csv`，并按 L0–L3 整理已有论文的核心局限性。”
2. **动手写代码前先做压测（Stage 2–3）**：
   > “以只读方式对 `./data/sample.csv` 做一次探索性数据分析，提出 3 个可证伪的候选研究问题，按三道硬科学闸门和 `empirical-ml` 扩展包检查后，先给出 Reviewer #2 红队压测表再写训练代码。”
3. **新开对话继续干活（Stage 4 循环）**：
   > “读取 `research_innovation/STATUS.md` 和 `reviewer2_attack_IDEA01.md`，补充仅用目标历史变量的消融对照实验，完成后同步更新 `STATUS.md`。”

---

## 可扩展模块与独立性设计

- **三道通用硬科学闸门**（[`scientific-gates-and-portfolio.md`](skills/research-innovation/references/scientific-gates-and-portfolio.md)）：参数可辨识性与失配剥离、严格时间/分组防泄漏与延迟校准、同输入强简单基线对比；附多篇论文/学位论文防撞车规划表。
- **可插拔学科扩展包（`domain-packs/`）**：首批包含 [`ai4science`](skills/research-innovation/domain-packs/ai4science.md)、[`empirical-ml`](skills/research-innovation/domain-packs/empirical-ml.md)、[`systems-and-engineering`](skills/research-innovation/domain-packs/systems-and-engineering.md) 与 [`environmental-and-bioprocess`](skills/research-innovation/domain-packs/environmental-and-bioprocess.md)。
- **无第三方技能强依赖**：可独立完整运行；如宿主已安装文献搜索或矢量科研绘图等工具，可按需自动配合。

---

## 安装方式

### 方式 A：`npx skills` 一键安装
```bash
npx skills add Snommaki/research-innovation-skill
```

### 方式 B：手动复制（支持 Antigravity / Claude Code / Codex / Cursor）
```bash
git clone https://github.com/Snommaki/research-innovation-skill.git
```
将 `skills/research-innovation` 复制到对应客户端目录：
- **Antigravity**：`~/.gemini/config/skills/research-innovation`（或 `~/.agents/skills/research-innovation`）
- **Claude Code**：`~/.claude/skills/research-innovation`
- **Codex**：`~/.codex/skills/research-innovation`
- **项目级局部启用**：`<你的项目>/.agents/skills/research-innovation`

> 在对话中直接说 `“使用科研创新点skill”` 或 `“use research-innovation skill”` 即可激活。

---

## 命令行工具快速上手（纯 Python 3.10+ 标准库）

```bash
# 1. 从 BibTeX / Zotero CSV / JSON 索引或本地 PDF 目录增量同步知识矩阵
python skills/research-innovation/scripts/sync_matrix_delta.py \
  --bibtex path/to/refs.bib \
  --matrix ./research_innovation/02_knowledge_matrix/matrix_index.csv \
  --sync-report ./research_innovation/02_knowledge_matrix/delta_sync_log.md

# 2. 校验并归档一篇本地 PDF（拦截假 HTML、按 SHA-256 去重并刷新矩阵）
python skills/research-innovation/scripts/ingest_paper.py \
  --library-dir ./papers \
  --pdf ./downloads/new_paper.pdf \
  --doi "10.xxxx/xxxxx" \
  --category "forecasting" \
  --matrix ./research_innovation/02_knowledge_matrix/matrix_index.csv

# 3. 批量扫描下载目录并自动挂接到已有“欠档”文献条目
python skills/research-innovation/scripts/ingest_paper.py \
  --library-dir ./papers \
  --attach-dir ./downloads \
  --matrix ./research_innovation/02_knowledge_matrix/matrix_index.csv
```

*注：`.gitignore` 已默认屏蔽 `papers/`、`downloads/`、`research_innovation/` 及本地 `.pdf`/`.bib`；附件路径默认自动剥离本机绝对前缀仅保留文件名（如需保留原路径可显式传入 `--keep-abs-paths`）。*

---

## 脱敏实战样例预览（`examples/demo_workspace/`）

仓库自带一套完整、完全脱敏的合成样例工作区（主题：**延迟检测约束下的锂电池健康状态预测**），可直接点开查看各阶段产出形态：
- 跨端交接看板：[`examples/demo_workspace/STATUS.md`](examples/demo_workspace/STATUS.md)
- 增量知识矩阵样本：[`examples/demo_workspace/02_knowledge_matrix/matrix_index.csv`](examples/demo_workspace/02_knowledge_matrix/matrix_index.csv)
- 结构化创新点卡片：[`examples/demo_workspace/04_ideas_and_novelty/IDEA-01_causal_physics_battery_soh.md`](examples/demo_workspace/04_ideas_and_novelty/IDEA-01_causal_physics_battery_soh.md)
- 审稿人红队压测表：[`examples/demo_workspace/04_ideas_and_novelty/reviewer2_attack_IDEA01.md`](examples/demo_workspace/04_ideas_and_novelty/reviewer2_attack_IDEA01.md)

---

## 本地运行单元测试

```bash
python -m unittest discover -s tests -v
```

---

## 参与贡献与开源协议

欢迎提交 PR 贡献更多学科的 **`domain-packs/`**（生医临床、计量经济、机器人、化学材料等）、文献适配器或脱敏示范工作区，详见 [CONTRIBUTING.md](CONTRIBUTING.md)。本项目采用 [MIT License](LICENSE) 开源。
