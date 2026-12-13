# Research Innovation Skill (`research-innovation`)

[English](README.md) | **简体中文**

> **拒绝 AI 幻觉式灌水选题。** 一套本地优先、证据可溯源的科研创新挖掘与审稿人红队压测 AgentSkill：帮助你从零构建可增量演进的文献知识矩阵、开展六维研究空白挖掘、死守三道硬科学闸门，并在真正投入数周写代码/做实验前接受“Reviewer #2 红队压测”。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+ Stdlib](https://img.shields.io/badge/Python-3.10%2B%20Stdlib-3776AB.svg)](https://www.python.org/)
[![AgentSkills Compatible](https://img.shields.io/badge/Spec-AgentSkills%20Open-10B981.svg)](skills/research-innovation/SKILL.md)
[![Agents](https://img.shields.io/badge/Works%20With-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Cursor-6366F1.svg)](#安装方式)

---

## 为什么做这个 Skill？普通大模型对话 vs `research-innovation`

| 日常问 AI 找创新点的典型翻车 | 本 Skill 的工程与学术护栏 |
| :--- | :--- |
| **编造文献、拿摘要或 HTML 假装精读全文** | 强制隔离 `[Fact]` / `[Inference]` / `[Hypothesis]`，强制标注阅读深度 **`L0`–`L3`**；脚本校验 `%PDF-` 魔数，直接拦截付费墙网页。 |
| **空洞堆砌时髦词（“AI + X 套壳创新”）** | 强制执行**四元组拆解 + 反套壳自检**（去掉复杂模块、保持完全相同的因果特征与切分预算，强简单基线是否已拿到相近增益？）。 |
| **隐蔽未来泄漏与不公平基线对比** | 内置**三道硬科学闸门**：参数可辨识性、严格时间/分组防泄漏（化验延迟、禁止 `.bfill()`/全期阈值）、同输入强基线对比。 |
| **把观测相关性直接写成因果干预收益** | 通过学科扩展包（`domain-packs/`）区分经验支撑域内模型敏感性与真实因果干预效应，防止被审稿人一票拒稿。 |
| **换个对话就全忘，人工整理的笔记被覆盖** | 用 **`STATUS.md`** 作为跨会话/跨模型唯一状态板，并用脚本增量维护 **`matrix_index.csv`**，永久保留人工提炼列且不降级 `L2/L3` 深度。 |

---

## 五阶段端到端工作流

```mermaid
flowchart LR
    S0["Stage 0: 本地优先入库<br/>(PDF真伪校验 + SHA-256去重 + DOI/BibTeX)"] --> S1["Stage 1: 增量知识矩阵<br/>(保留人工标注列 & 阅读深度L0-L3)"]
    S1 --> S2["Stage 2: 五路协同挖掘<br/>(六维空白/问题导向/交叉迁移/EDA/跃迁)"]
    S2 --> S3["Stage 3: 严苛审计与红队压测<br/>(查重边界 + 3闸门 + 8维评分 + Reviewer #2)"]
    S3 --> S4["Stage 4: MVP方案与跨端交接<br/>(判决性消融 + STATUS.md更新)"]
    S4 -. "新增文献 / 新实验结果" .-> S1
```

---

## 核心特性

- **零第三方重依赖的本地文献工具链（纯 Python 3.10+ 标准库）**：
  - [`ingest_paper.py`](skills/research-innovation/scripts/ingest_paper.py)：校验 `%PDF-` 文件头与体积阈值、按 SHA-256 防重、自动把新下载 PDF 原位挂接到“仅题录欠档条目”，并支持按需调用 Crossref 公开接口补全 DOI 元数据。
  - [`sync_matrix_delta.py`](skills/research-innovation/scripts/sync_matrix_delta.py)：统一兼容 **JSON 索引、BibTeX `.bib`、Zotero 导出 CSV、以及本地 PDF/Markdown 文件夹扫描**，增量合入 `matrix_index.csv`，永久保留核心提炼列与用户自定义列、默认剥离本机附件绝对路径防泄露（需保留可传 `--keep-abs-paths`），并防止同标题不同 DOI 误合并。
- **三道通用硬科学闸门**（[`scientific-gates-and-portfolio.md`](skills/research-innovation/references/scientific-gates-and-portfolio.md)）：
  - **闸门 A**：参数可辨识性与模型失配剥离
  - **闸门 B**：严格时间/分组因果防泄漏、延迟标签对齐与二元预警完整性
  - **闸门 C**：归纳偏置/方法增量 vs 同输入强简单基线（反算力套壳）
- **可插拔学科扩展包（`domain-packs/`）**：首批内置 [`ai4science`](skills/research-innovation/domain-packs/ai4science.md)、[`empirical-ml`](skills/research-innovation/domain-packs/empirical-ml.md) 与 [`systems-and-engineering`](skills/research-innovation/domain-packs/systems-and-engineering.md)。
- **Reviewer #2 五维红队攻防压测**（[`reviewer2_attack.md`](skills/research-innovation/templates/reviewer2_attack.md)）：开题或敲大规模代码前，先用审稿人最尖锐的五个问题倒逼补充“无情消融”和边界收缩声明。
- **多篇论文簇 / 学位论文防撞车**：防止 Paper 1 无意泄露 Paper 2 的核心模块或形成重复切香肠风险。

---

## 安装方式

### 方式 A：`npx skills` 一键安装
```bash
npx skills add Snommaki/research-innovation-skill
```

### 方式 B：手动复制（支持 Antigravity / Claude Code / Codex / Cursor）
克隆本仓库后，将 `skills/research-innovation` 目录复制到对应客户端的技能目录：
```bash
git clone https://github.com/Snommaki/research-innovation-skill.git
```
- **Antigravity**：`~/.gemini/config/skills/research-innovation`（或 `~/.agents/skills/research-innovation`）
- **Claude Code**：`~/.claude/skills/research-innovation`
- **Codex**：`~/.codex/skills/research-innovation`
- **项目级局部启用**：复制到 `<你的项目>/.agents/skills/research-innovation`

> 对话中直接说 `“使用科研创新点skill”` 或 `“use research-innovation skill”` 即可激活。

---

## 命令行工具快速上手（纯标准库，无需额外 pip 装包）

```bash
# 1. 从 BibTeX / Zotero CSV / 本地 PDF 目录增量同步知识矩阵
python skills/research-innovation/scripts/sync_matrix_delta.py \
  --bibtex path/to/refs.bib \
  --matrix ./research_innovation/02_knowledge_matrix/matrix_index.csv \
  --sync-report ./research_innovation/02_knowledge_matrix/delta_sync_log.md

# 2. 校验并归档一篇本地 PDF（自动拦截假 HTML、按 SHA-256 去重并刷新矩阵）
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

---

## 脱敏实战样例预览（`examples/demo_workspace/`）

仓库自带一套完全脱敏的合成样例工作区（主题：**延迟检测约束下的锂电池健康状态因果物理预警**），可直接点开查看各阶段产出格式：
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

非常欢迎提交 PR 贡献更多学科的 **`domain-packs/`**（如生医临床、化学材料、计量经济、机器人控制等）、文献库适配器或脱敏示范样例，详见 [CONTRIBUTING.md](CONTRIBUTING.md)。本项目采用 [MIT License](LICENSE) 开源。
