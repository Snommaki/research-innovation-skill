# Research Innovation Skill (`research-innovation`)

**English** | [简体中文](README_zh.md)

**A local-first research workflow and pre-experiment audit AgentSkill for Antigravity, Claude Code, Codex, and Cursor.**  
It helps researchers move systematically from local literature and read-only datasets to incremental knowledge matrices, falsifiable research questions, and reviewer-hardened study plans—keeping the researcher in full control while preventing fabricated citations, hidden data leakage, and shallow "AI + X" ideas.

[![CI](https://github.com/Snommaki/research-innovation-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/Snommaki/research-innovation-skill/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+ Stdlib](https://img.shields.io/badge/Python-3.10%2B%20Stdlib-3776AB.svg)](https://www.python.org/)
[![AgentSkills Open Spec](https://img.shields.io/badge/Spec-AgentSkills%20Open-10B981.svg)](skills/research-innovation/SKILL.md)

---

## What Makes It Different (Beyond Plain Prompting)

Most LLM research prompts stop at brainstorming text. `research-innovation` treats literature synthesis and ideation as an **auditable, stateful engineering pipeline**:

1. **Executable Local Tooling, Not Just Prompts**: Pure Python 3.10+ standard-library scripts validate `%PDF-` headers (blocking HTML paywalls), deduplicate via SHA-256, sync BibTeX / Zotero / JSON / local folders incrementally, preserve user-defined CSV columns, and strip host absolute paths (`C:\...`, `/Users/...`, `file://`) by default so private filenames never leak.
2. **Evidence & Reading-Depth Discipline**: Separates every claim into `[Fact]`, `[Inference]`, or `[Hypothesis]` and tracks honest verification depth (`L0` abstract/metadata → `L1` targeted sections → `L2` full paper body → `L3` code/data reproduced).
3. **Structured Pre-Experiment Audits**: Before writing multi-week training pipelines or starting lab work, candidates must pass a **4-tuple prior-art check**, **3 Hard Scientific Gates** (Identifiability, Causality/Leakage, Strong Same-Input Baselines), an **8-dimension rubric**, and a **5-axis Reviewer #2 stress test**.
4. **Session & Multi-Agent Continuity**: Persists workspace state in [`STATUS.md`](skills/research-innovation/templates/STATUS.md) and separates literature libraries from isolated analysis folders—making multi-day research seamless across Antigravity, Claude Code, Codex, and Cursor.

---

## Plain LLM Chat vs. `research-innovation`

| Common Failure Mode in AI Ideation | How `research-innovation` Addresses It |
| :--- | :--- |
| **Hallucinated papers or guessing behind paywalls** | Enforces `[Fact]` / `[Inference]` / `[Hypothesis]` separation, `L0–L3` depth tracking, and `%PDF-` magic-header validation. |
| **Generic "AI + X" buzzword stacking** | Requires a **4-tuple decomposition** + **Anti-Buzzword check** (verifying whether a tuned simple baseline on the same causal inputs already achieves the gain). |
| **Hidden future leakage & unfair benchmarks** | Enforces **3 Hard Scientific Gates**: identifiability separation, strict temporal/grouped causality (assay delays, no `bfill` or test-period thresholds), and aligned same-input baselines. |
| **Overclaiming correlations as causal effects** | Uses modular checklists ([`domain-packs/`](skills/research-innovation/domain-packs/README.md)) to separate empirical sensitivity (`k`-NN support checks) from field causal claims. |
| **Losing curated notes across sessions** | Maintains [`STATUS.md`](skills/research-innovation/templates/STATUS.md) handoffs and incrementally syncs `matrix_index.csv` while preserving curated columns, custom user columns, and verified `L2`/`L3` depth. |

---

## Clear 5-Stage End-to-End Workflow

Each stage reads explicit inputs, enforces clear verification rules, and writes structured artifacts into an isolated workspace (`research_innovation/`) without modifying your original papers or datasets:

```mermaid
flowchart TD
    S0["Stage 0 · Profile & Local Ingestion (profile.md + ingest_paper.py)"]
    S1["Stage 1 · Incremental Knowledge Matrix (sync_matrix_delta.py -> matrix_index.csv)"]
    S2["Stage 2 · 5-Path Discovery (6D Gaps, Problem-Driven, Transfer, Read-Only EDA, Leaps)"]
    S3["Stage 3 · Audits & Red-Teaming (4-Tuple Prior Art -> 3 Hard Gates -> 8D Score -> Reviewer #2)"]
    S4["Stage 4 · MVP Plan & Cross-Session Handoff (Protocols + STATUS.md)"]
    H(["Researcher Decision & Next Cycle"])

    S0 --> S1 --> S2 --> S3 --> S4 --> H
    H -. "New papers, ablations, or negative results" .-> S1
```

### Stage-by-Stage Inputs, Actions & Deliverables

| Stage | Inputs | Core Workflow & Guardrails | Saved Artifacts (`research_innovation/`) |
| :--- | :--- | :--- | :--- |
| **Stage 0: Setup & Ingestion** | Local PDFs, DOIs, or existing library folder | Bind scope, compute/lab constraints, and known prior art; validate `%PDF-` headers and SHA-256 deduplication without altering raw folders. | `01_research_profile/profile.md`, clean `library_index.json` |
| **Stage 1: Incremental Matrix** | `library_index.json`, `.bib`, Zotero `.csv`, or PDF folder | Merge entries incrementally into CSV; retain curated columns, custom user columns, and `L0–L3` depth; map clusters & recent limitations. | `02_knowledge_matrix/matrix_index.csv`, `delta_sync_log.md`, `knowledge_graph_and_matrix.md` |
| **Stage 2: Multi-Path Ideation** | Synced matrix + read-only raw datasets | Combine 5 complementary lenses: **6D Gap Analysis**, **Problem-Driven Mechanics**, **Cross-Disciplinary Transfer**, **Read-Only EDA**, and **7 Design Leaps**. | `03_gaps_and_mining/*.md`, `04_ideas_and_novelty/IDEA-xx.md` |
| **Stage 3: Hard Audits & Red-Team** | Candidate `IDEA-xx` cards + prior art | Run 4-tuple prior-art claim boundary audit (`Must Disclaim` vs. `Delta`), **3 Hard Scientific Gates**, optional `domain-packs/`, **8D scoring**, portfolio de-confliction, and **Reviewer #2** stress testing. | `prior_art_audit.md`, `reviewer2_attack.md`, `05_evaluation_and_proposals/portfolio_roadmap.md` |
| **Stage 4: MVP & Handoff** | Approved Top 1–2 ideas | Specify exact independent/dependent/control variables, strong same-input baselines, falsifiable MVP checklist, and sync `STATUS.md` for seamless handoff. | `06_eda_and_pre_experiments/`, updated `STATUS.md` |

---

## How You Actually Use It in Chat

1. **Initialize & Build Your Literature Matrix (Stage 0–1)**:
   > *"Use `research-innovation` skill. Scan my local `refs.bib` and `./papers` folder (read-only), build `research_innovation/02_knowledge_matrix/matrix_index.csv`, and summarize the top open limitations across the verified papers."*
2. **Mine & Stress-Test an Idea Before Coding (Stage 2–3)**:
   > *"Run Path D read-only EDA on `./data/benchmark.csv`, propose 3 candidate RQs, pass them through the 3 Hard Scientific Gates (`empirical-ml` pack), and write a Reviewer #2 stress-test table before we train anything."*
3. **Resume Across Sessions or Agents (Stage 4 Loop)**:
   > *"Read `research_innovation/STATUS.md` and `reviewer2_attack_IDEA01.md`, execute the Target-Only baseline ablation, and update `STATUS.md` when finished."*

---

## Modular Extensions & Templates

- **Three Universal Hard Scientific Gates** ([`scientific-gates-and-portfolio.md`](skills/research-innovation/references/scientific-gates-and-portfolio.md)): Parameter Identifiability, Temporal/Group Leakage Prevention, and Fair Baseline Comparison—plus multi-paper/thesis portfolio de-confliction.
- **Pluggable Discipline Checklists (`domain-packs/`)**: Ready-to-use packs for [`ai4science`](skills/research-innovation/domain-packs/ai4science.md), [`empirical-ml`](skills/research-innovation/domain-packs/empirical-ml.md), [`systems-and-engineering`](skills/research-innovation/domain-packs/systems-and-engineering.md), and [`environmental-and-bioprocess`](skills/research-innovation/domain-packs/environmental-and-bioprocess.md).
- **Zero-Coupling Companion Support**: Works cleanly standalone; optionally coordinates with web search, Socratic clarification tools, or plotting utilities if present in your host environment.

---

## Installation

### Option A: `npx skills` (Recommended for AgentSkills-compatible hosts)
```bash
npx skills add Snommaki/research-innovation-skill
```

### Option B: Manual Copy (Antigravity / Claude Code / Codex / Cursor)
Clone this repository and copy `skills/research-innovation` into your agent's skills directory:
```bash
git clone https://github.com/Snommaki/research-innovation-skill.git
```
- **Antigravity**: `~/.gemini/config/skills/research-innovation` (or `~/.agents/skills/research-innovation`)
- **Claude Code**: `~/.claude/skills/research-innovation`
- **Codex**: `~/.codex/skills/research-innovation`
- **Project-local**: `<your-project>/.agents/skills/research-innovation`

> In chat, activate with `"use research-innovation skill"` or `"使用科研创新点skill"`.

---

## CLI Scripts Quickstart (Zero Third-Party Dependencies)

```bash
# 1. Sync BibTeX, Zotero CSV, JSON index, or PDF directory into an incremental matrix
python skills/research-innovation/scripts/sync_matrix_delta.py \
  --bibtex path/to/refs.bib \
  --matrix ./research_innovation/02_knowledge_matrix/matrix_index.csv \
  --sync-report ./research_innovation/02_knowledge_matrix/delta_sync_log.md

# 2. Validate & archive a local PDF (rejects HTML paywalls, deduplicates SHA-256)
python skills/research-innovation/scripts/ingest_paper.py \
  --library-dir ./papers \
  --pdf ./downloads/new_paper.pdf \
  --doi "10.xxxx/xxxxx" \
  --category "forecasting" \
  --matrix ./research_innovation/02_knowledge_matrix/matrix_index.csv

# 3. Auto-attach newly downloaded PDFs in a folder & refresh the matrix
python skills/research-innovation/scripts/ingest_paper.py \
  --library-dir ./papers \
  --attach-dir ./downloads \
  --matrix ./research_innovation/02_knowledge_matrix/matrix_index.csv
```

*Note: Local research folders (`papers/`, `downloads/`, `research_innovation/`) and raw `.pdf`/`.bib` files are pre-ignored in `.gitignore`, and attachment paths are stripped to basenames by default (`--keep-abs-paths` to opt out).*

---

## Synthetic Demo Output (`examples/demo_workspace/`)

Inspect a complete, sanitized synthetic demo workflow (**Battery SoH Forecasting under Delayed Checkups**) to see exact file outputs:
- Cross-session state: [`examples/demo_workspace/STATUS.md`](examples/demo_workspace/STATUS.md)
- Incremental knowledge matrix: [`examples/demo_workspace/02_knowledge_matrix/matrix_index.csv`](examples/demo_workspace/02_knowledge_matrix/matrix_index.csv)
- Structured idea card: [`examples/demo_workspace/04_ideas_and_novelty/IDEA-01_causal_physics_battery_soh.md`](examples/demo_workspace/04_ideas_and_novelty/IDEA-01_causal_physics_battery_soh.md)
- Reviewer #2 stress test: [`examples/demo_workspace/04_ideas_and_novelty/reviewer2_attack_IDEA01.md`](examples/demo_workspace/04_ideas_and_novelty/reviewer2_attack_IDEA01.md)

---

## Running Unit Tests

```bash
python -m unittest discover -s tests -v
```

---

## Contributing & License

Contributions adding new **`domain-packs/`** (biomedical, economics, robotics, materials, etc.), library adapters, or sanitized demos are welcome—see [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT License](LICENSE).
