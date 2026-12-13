# Research Innovation Skill (`research-innovation`)

**English** | [简体中文](README_zh.md)

> **Stop letting AI hallucinate shallow paper ideas.** A local-first, evidence-grounded AgentSkill for building incremental literature matrices, mining 6-dimension research gaps, enforcing hard scientific gates, and red-teaming proposals before writing code or running experiments.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+ Stdlib](https://img.shields.io/badge/Python-3.10%2B%20Stdlib-3776AB.svg)](https://www.python.org/)
[![AgentSkills Compatible](https://img.shields.io/badge/Spec-AgentSkills%20Open-10B981.svg)](skills/research-innovation/SKILL.md)
[![Agents](https://img.shields.io/badge/Works%20With-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Cursor-6366F1.svg)](#installation)

---

## Why This Exists: Naive Prompting vs. `research-innovation`

| Failure Mode in Everyday AI Brainstorming | How `research-innovation` Enforces Rigor |
| :--- | :--- |
| **Hallucinated papers & paywall guessing** | Separates `[Fact]` / `[Inference]` / `[Hypothesis]`; enforces honest reading depth **`L0`–`L3`**; rejects HTML paywall pages with `%PDF-` + byte checks. |
| **Repeating generic "AI + X" buzzwords** | Requires a **4-tuple decomposition** + **Anti-Buzzword check** (*"if we strip the neural module under identical features/splits, does the gain survive?"*). |
| **Data leakage & unfair baselines** | Enforces **3 Hard Scientific Gates**: Identifiability, Strict Temporal/Group Causality (assay delays, no `bfill`/future quantiles), and Strong Same-Input Baselines. |
| **Overclaiming correlations as field causality** | Separates observational sensitivity (with `k`-NN support density checks) from active treatment claims via domain checklists (`domain-packs/`). |
| **Context forgotten across long sessions** | Persists structured state in **`STATUS.md`** and incrementally syncs **`matrix_index.csv`** without losing curated annotations or downgrading `L2`/`L3` depth. |

---

## 5-Stage End-to-End Architecture

```mermaid
flowchart LR
    S0["Stage 0: Local-First Ingestion<br/>(PDF Check + SHA-256 + DOI/BibTeX)"] --> S1["Stage 1: Incremental Matrix<br/>(Preserve Curated Cols & Depth L0-L3)"]
    S1 --> S2["Stage 2: 5-Path Gap Mining<br/>(6D Gaps, Problem, Transfer, EDA, Leaps)"]
    S2 --> S3["Stage 3: Hard Audits & Red-Team<br/>(Prior Art + 3 Gates + 8D Score + Reviewer #2)"]
    S3 --> S4["Stage 4: MVP & Cross-Agent Handoff<br/>(Falsifiable Ablations + STATUS.md)"]
    S4 -. "New Papers / Results" .-> S1
```

---

## Key Features

- **Zero-Dependency Local Literature Tooling (Pure Python 3.10+ Stdlib)**:
  - [`ingest_paper.py`](skills/research-innovation/scripts/ingest_paper.py): Validates `%PDF-` magic headers, deduplicates via SHA-256, attaches local PDFs in-place to metadata-only entries, and optionally fetches public Crossref DOI metadata.
  - [`sync_matrix_delta.py`](skills/research-innovation/scripts/sync_matrix_delta.py): Incrementally syncs **JSON indexes, BibTeX `.bib`, Zotero CSV exports, or raw PDF/Markdown folders** into `matrix_index.csv` while preserving curated & custom user CSV columns, stripping host absolute attachment paths by default (`--keep-abs-paths` opt-in), and keeping distinct DOIs separate even when titles collide.
- **Three Universal Hard Scientific Gates** ([`scientific-gates-and-portfolio.md`](skills/research-innovation/references/scientific-gates-and-portfolio.md)):
  - **Gate A**: Parameter Identifiability & Model Discrepancy Isolation
  - **Gate B**: Strict Temporal/Group Causality, Delay Modeling & Binary Event Partition Integrity
  - **Gate C**: Structural Gain Over Tuned Simple / Autoregressive Baselines
- **Pluggable Discipline Checklists (`domain-packs/`)**: Ready-to-use packs for [`ai4science`](skills/research-innovation/domain-packs/ai4science.md), [`empirical-ml`](skills/research-innovation/domain-packs/empirical-ml.md), and [`systems-and-engineering`](skills/research-innovation/domain-packs/systems-and-engineering.md).
- **Adversarial Reviewer #2 Red-Teaming** ([`reviewer2_attack.md`](skills/research-innovation/templates/reviewer2_attack.md)): Forces concrete ruthless ablations, mutation unit tests, and honest failure boundaries *before* running multi-week experiments.
- **Multi-Paper Portfolio De-Confliction**: Prevents accidental self-overlap or premature feature leaks across Paper 1 → Paper 2 → Thesis chapters.

---

## Installation

Choose the option that matches your coding agent:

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
- **Project-local**: copy into `<your-project>/.agents/skills/research-innovation`

> In chat, trigger with `"use research-innovation skill"` or `"使用科研创新点skill"`.

---

## CLI Scripts Quickstart (No Third-Party Packages Required)

```bash
# 1. Sync a BibTeX or Zotero export (or PDF folder) into an incremental matrix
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

# 3. Auto-attach all newly downloaded PDFs in a folder & refresh the matrix
python skills/research-innovation/scripts/ingest_paper.py \
  --library-dir ./papers \
  --attach-dir ./downloads \
  --matrix ./research_innovation/02_knowledge_matrix/matrix_index.csv
```

---

## Concrete Demo Output (`examples/demo_workspace/`)

Browse a complete, sanitized synthetic demo workflow on **Battery SoH Forecasting under Delayed Checkups** to inspect the exact artifacts the skill generates:
- Workspace handoff state: [`examples/demo_workspace/STATUS.md`](examples/demo_workspace/STATUS.md)
- Incremental knowledge matrix: [`examples/demo_workspace/02_knowledge_matrix/matrix_index.csv`](examples/demo_workspace/02_knowledge_matrix/matrix_index.csv)
- Structured idea card: [`examples/demo_workspace/04_ideas_and_novelty/IDEA-01_causal_physics_battery_soh.md`](examples/demo_workspace/04_ideas_and_novelty/IDEA-01_causal_physics_battery_soh.md)
- Reviewer #2 attack matrix: [`examples/demo_workspace/04_ideas_and_novelty/reviewer2_attack_IDEA01.md`](examples/demo_workspace/04_ideas_and_novelty/reviewer2_attack_IDEA01.md)

---

## Running Unit Tests

```bash
python -m unittest discover -s tests -v
```

---

## Contributing & License

Pull requests adding new **`domain-packs/`** (e.g., biomedical, economics, robotics, materials), bibliography adapters, or sanitized demos are welcome—see [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT License](LICENSE).
