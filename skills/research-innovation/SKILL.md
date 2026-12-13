---
name: research-innovation
description: >-
  Evidence-grounded, local-first scientific innovation mining & literature knowledge matrix skill (AgentSkills-compatible).
  Use when ingesting local papers (PDF/DOI/BibTeX/Zotero), building an incremental knowledge matrix, conducting 6-dimension
  cross-literature gap analysis, running problem-driven or cross-disciplinary ideation, performing read-only data EDA,
  auditing prior art, passing 3 hard scientific gates, stress-testing ideas with Reviewer #2 red-teaming, or planning
  multi-paper/thesis portfolios. Also triggers on bilingual prompts such as "use research-innovation skill" or
  "使用科研创新点skill" / "科研创新挖掘" / "文献知识矩阵" / "Reviewer #2 压测".
  Do not load for routine software engineering, bug fixing, or unrelated casual Q&A.
---

# Research Innovation Mining System (`research-innovation`)

A local-first, evidence-grounded AgentSkill for systematic scientific ideation and rigorous pre-experimental auditing. Every claim is anchored to verifiable local files or primary retrieved records, tracked in an incremental knowledge matrix, and stress-tested before weeks of lab work or coding begin. Designed to work seamlessly across **Antigravity, Claude Code, Codex, and Cursor** via persistent workspace state.

## 0. Workspace Isolation & Anti-Hallucination Iron Laws

1. **Read-Only Literature & Data Boundary**:
   - Never clutter or mutate raw literature directories or raw datasets with generated notes, matrices, or scripts.
   - All outputs live in an isolated workspace directory (e.g., `<project_root>/research_innovation/`):
     - `STATUS.md` — single source of truth for cross-session / multi-agent handoff
     - `01_research_profile/profile.md` — research scope, available assets, compute/lab boundaries, closest prior art
     - `02_knowledge_matrix/` — `matrix_index.csv`, `knowledge_graph_and_matrix.md`, `delta_sync_log.md`
     - `03_gaps_and_mining/` — 6D gap analysis, problem-driven & cross-disciplinary derivations
     - `04_ideas_and_novelty/` — structured idea cards (`templates/idea_card.md`), prior-art boundary audits, Reviewer #2 stress tests
     - `05_evaluation_and_proposals/` — 8D quantitative rubric, multi-paper/thesis roadmap (`templates/portfolio_roadmap.md`), research plans
     - `06_eda_and_pre_experiments/` — read-only EDA scripts, diagnostics, figures, and Minimum Viable Proof (MVP) checklists
2. **Honesty & Anti-Hallucination Rules**:
   - Strictly separate `[Fact]` (directly observed in verified paper body/data), `[Inference]` (reasoned from domain principles or cross-paper synthesis), and `[Hypothesis]` (untested claim requiring experiment/ablation).
   - Explicitly track reading depth `L0`–`L3` (`L0` metadata/abstract only, `L1` targeted sections, `L2` full verified paper body, `L3` code/data reproduced). See [`references/evaluation-and-guardrails.md`](references/evaluation-and-guardrails.md).
   - **Never bypass paywalls, CAPTCHAs, or anti-bot protections**, and never cite unread paywalled PDFs as read full text.
   - Mark any unverified secondary reference as `[UNVERIFIED - NEEDS CHECK]`.

---

## 1. Five-Stage Workflow (Incremental & Reproducible)

### Stage 0: Bind Research Profile & Ingest Local Papers (`01_research_profile/`)
1. Initialize or update `<workspace>/01_research_profile/profile.md` using [`templates/profile.md`](templates/profile.md).
2. Ingest local PDFs or attach newly downloaded PDFs to existing metadata records using [`scripts/ingest_paper.py`](scripts/ingest_paper.py) (pure Python 3.10+ stdlib):
   ```bash
   # Ingest a local PDF (optionally lookup DOI metadata via --fetch-metadata) and sync matrix
   python scripts/ingest_paper.py --library-dir <papers_dir> --pdf <local.pdf> --doi <doi> --category <topic> --matrix <workspace>/02_knowledge_matrix/matrix_index.csv

   # Auto-attach downloaded PDFs in a folder to existing metadata entries and refresh matrix
   python scripts/ingest_paper.py --library-dir <papers_dir> --attach-dir <downloads_dir> --matrix <workspace>/02_knowledge_matrix/matrix_index.csv
   ```
   The script validates `%PDF-` magic headers and minimum file sizes (rejecting HTML paywall/CAPTCHA pages cleanly), deduplicates by SHA-256, updates `library_index.json`, and invokes delta matrix synchronization.

### Stage 1: Incremental Knowledge Graph & Matrix (`02_knowledge_matrix/`)
1. Synchronize literature sources (JSON index, BibTeX `.bib`, Zotero `.csv`, or raw PDF/Markdown directories) via [`scripts/sync_matrix_delta.py`](scripts/sync_matrix_delta.py):
   ```bash
   python scripts/sync_matrix_delta.py --scan-dir <papers_dir> --matrix <workspace>/02_knowledge_matrix/matrix_index.csv --sync-report <workspace>/02_knowledge_matrix/delta_sync_log.md
   ```
   Curated synthesis columns and user-defined extra CSV columns are preserved permanently, absolute host attachment paths are stripped to basenames by default to protect local privacy (opt-in `--keep-abs-paths`), same-title records with differing DOIs are never merged, and verified `reading_depth` (`L0 < L1 < L2 < L3`) is never downgraded.
2. Read priority full-text sections (`Abstract / Introduction / Methods / Discussion / Limitations / Future work`), then maintain `knowledge_graph_and_matrix.md` per [`templates/matrix_schema.md`](templates/matrix_schema.md).

### Stage 2: Multi-Path Collaborative Mining (`03_gaps_and_mining/` -> `04_ideas_and_novelty/`)
Load [`references/methodology-and-prompts.md`](references/methodology-and-prompts.md) and combine five complementary pathways:
- **Path A**: 6-Dimension Cross-Literature Gap Analysis (Knowledge, Theoretical, Methodological, Evidence, Conflict, Application)
- **Path B**: Problem-Driven Mechanism Derivation (turning observed anomalies/failures into falsifiable competing hypotheses)
- **Path C**: Cross-Disciplinary Transfer (isomorphic mathematical/physical structures + strict validity conditions)
- **Path D**: Read-Only Exploratory Data Analysis (data quality, drift, regime shifts, systematic residual structure)
- **Path E**: Technological & Experimental Design Leaps (micro/multi-scale, in-situ dynamics, multi-factor coupling, physics-constrained learning, domain shift, multi-modal sensing)

Record each candidate candidate idea using [`templates/idea_card.md`](templates/idea_card.md).

### Stage 3: Prior-Art Audit, Hard Gates, 8D Scoring & Reviewer #2 Red-Teaming
1. **Prior-Art & Claim Boundary Audit** ([`references/evaluation-and-guardrails.md`](references/evaluation-and-guardrails.md)): Decompose each idea into a 4-tuple (`Research Question + Object & Regime + Key Variables + Methodology`), compare against local + external primary prior art, explicitly isolate `Must Disclaim` vs. `Differential Novelty`, and score across 8 quantitative dimensions (1–5 scale).
2. **Three Hard Scientific Gates & Portfolio De-confliction** ([`references/scientific-gates-and-portfolio.md`](references/scientific-gates-and-portfolio.md)):
   - **Gate A**: Parameter Identifiability & Model Discrepancy Isolation
   - **Gate B**: Strict Temporal/Group Causality & Leakage Prevention
   - **Gate C**: Inductive Bias / Methodological Gain vs. Strong Baselines
   - Optionally load a discipline-specific pack from [`domain-packs/`](domain-packs/README.md) (`ai4science.md`, `empirical-ml.md`, `systems-and-engineering.md`, or `environmental-and-bioprocess.md`).
   - If planning multiple papers or a thesis, isolate per-paper research questions and data/scope boundaries in [`templates/portfolio_roadmap.md`](templates/portfolio_roadmap.md).
3. **Reviewer #2 Red-Team Stress Test**: Challenge Top 1–2 candidate ideas across 5 adversarial review dimensions using [`templates/reviewer2_attack.md`](templates/reviewer2_attack.md) and define mandatory ruthless ablations before committing resources. Present trade-offs to the researcher for final go/no-go decision.

### Stage 4: MVP Experimental Plan & Cross-Session Handoff (`05_evaluation_and_proposals/`, `06_eda_and_pre_experiments/`)
1. Design executable research protocols (hypotheses, independent/dependent/control variables, strong baselines, ablation tables, risk mitigation / fallback plans, and MVP sanity checks).
2. At the end of every working turn, update `<workspace>/STATUS.md` following [`templates/STATUS.md`](templates/STATUS.md) with library/matrix counts, depth breakdown (`L0`–`L3`), open human checkpoints, and concrete next-turn commands.

---

## 2. Optional Ecosystem Integrations (Not Required)

If compatible companion skills or tools are installed in the user's environment, coordinate with them cleanly; otherwise execute the corresponding step directly:
- **Deep Literature Search** (e.g., web search / `deep-research`): broaden recent 3-year primary-source prior-art coverage in Stages 1 & 3.
- **Interactive Socratic Clarification** (e.g., `ask_question` / interview skills): narrow ambiguous research hypotheses with the user in Stage 2.
- **Publication Plotting** (e.g., `matplotlib` / plotting skills): generate reproducible vector/high-DPI EDA & validation plots from verified CSV outputs only (never fabricate charts or synthetic data disguised as measurements).

---

## 中文快速触发说明 (Bilingual Quick Guide)
- 触发方式：在对话中说明“使用科研创新点 skill”、“启动科研创新流程”、“增量更新知识矩阵”或“对 IDEA 做审稿人红队压测”。
- 核心原则：**本地一手文献与只读原始数据优先**、严格隔离 `[Fact] / [Inference] / [Hypothesis]` 与阅读深度 `L0–L3`、拒绝空洞“AI+X 套壳”、先过三道硬科学闸门再写代码或做实验，并在每轮结束后维护 `STATUS.md` 方便多模型无缝接力。
