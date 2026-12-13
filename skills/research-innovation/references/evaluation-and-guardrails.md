# Academic Integrity Guardrails, Prior-Art Audit & Evaluation Rubric / 学术诚信护栏、查重核验与多维评价体系

Load this reference during **Stage 1 (Literature Verification)** and **Stage 3 (Prior-Art Audit, 8D Scoring & Reviewer #2 Red-Teaming)**.

---

## 1. Four Academic Integrity & Anti-Hallucination Iron Laws

1. **Zero Fabrication (No Invented Papers, Citations, or Metrics)**:
   - Every matrix row, gap claim, and prior-art contrast must link to a verifiable record (verified local file or retrieved primary metadata/DOI/URL).
   - Secondary leads or unverified recall must carry `[UNVERIFIED - NEEDS CHECK]`; never guess publication years, sample sizes, p-values, or benchmark scores.
   - **Honest Reading Depth (`L0`–`L3`)**:
     - `L0`: Metadata, official index, or abstract only (including local PDFs not yet inspected in body text)
     - `L1`: Targeted body-text sections read (e.g., Introduction / Methods / Discussion / key equations/tables)
     - `L2`: Complete verified paper body read and cross-checked
     - `L3`: Official code or open dataset reproduced/verified
     *Never pass HTML landing pages, paywall previews, or supplementary abstracts off as full-text verification.*

2. **Strict Evidence Separation**:
   Tag claims consistently as:
   - `[Fact]`: Directly reported in verified paper text/tables or observed in read-only local data
   - `[Inference]`: Logical deduction grounded in domain laws or cross-paper synthesis
   - `[Hypothesis]`: Unproven proposition awaiting prospective validation or controlled ablation

3. **Anti-Buzzword Stacking Check**:
   Ask before advancing any method-heavy idea: *If we remove the trendy architecture or buzzword module while preserving the exact same causal features, evaluation split, and calibration budget, do strong simple baselines already achieve nearly the same gain?* Every mathematical or neural layer must justify a distinct structural bottleneck.

4. **Data & Evaluation Integrity**:
   - Read raw data strictly read-only. Keep reproducible scripts permanent. Never tune thresholds, normalization stats, or feature selection on future test windows. Separate correlation/observational sensitivity from causal intervention effects.

---

## 2. Prior-Art & Claim Boundary Audit Checklist (Stage 3 · Prompt 7)

Audit each prioritized candidate idea in `04_ideas_and_novelty/`:

1. **Structured 4-Tuple Decomposition**:
   - `Research Question (RQ)`: Core scientific or engineering question
   - `Object & Operating Regime`: System, scale, sensing modalities, boundary conditions
   - `Key Variables`: Available causal inputs, decision/intervention variables, latent targets, primary endpoint(s)
   - `Methodology`: Mechanistic priors, statistical/learning formulation, uncertainty calibration, and split protocol
2. **Dual-Source Closest Prior Art Check**:
   - Search the local knowledge matrix (`matrix_index.csv`) for overlapping objectives, sensors, or methods;
   - Search external recent peer-reviewed papers, preprints (arXiv/bioRxiv/etc.), and public patents for the closest 4-tuple neighbors.
3. **Explicit Claim Partition**:
   - `Must Disclaim / Occupied by Prior Art`: What adjacent work already demonstrated
   - `Differential Novelty`: Exact verifiable differences (mechanistic identifiability, leakage-free delayed evaluation, controlled deployment budget, out-of-domain boundary, etc.)
4. **Gate Status Verdict**:
   - `[Collision - Pivot or Drop]` / `[Near-Neighbor Overlap - Narrow Claims]` / `[Clear Delta - Proceed to Scoring]`

---

## 3. Quantitative 8-Dimension Evaluation Rubric (Stage 3 · Prompt 8)

Score each prior-art-cleared candidate idea on a **1–5 scale** with concrete evidence anchors:

| Dimension | 1 (Critical Risk / Weak) | 3 (Solid / Viable) | 5 (Exceptional / Strong) |
| :--- | :--- | :--- | :--- |
| **1. Novelty** *(创新性)* | Near-duplicate of existing paper/patent; trivial hyperparameter or dataset swap | Clear new constraint, regime test, or clean boundary improvement on a classic question | Novel formulation or paradigm resolving a long-standing structural limitation |
| **2. Scientific Value** *(科学价值)* | Pure metric chasing without mechanistic, theoretical, or generalizable insight | Explains specific empirical behavior or improves practically meaningful decisions | Uncovers general principles, identifiability limits, or resolves major literature conflicts |
| **3. Feasibility** *(研究可行性)* | Requires unavailable sensors, prohibitive compute, or unvalidated complex pipelines | Core components mature with 1–2 manageable technical risks | Fully executable end-to-end with verified tools, codebase, and domain expertise |
| **4. Theoretical & Literature Grounding** *(理论文献基础)* | Pure black-box intuition without physical, statistical, or prior-art alignment | Relevant literature mapped; transfer assumptions partially tested | Conservation laws, statistical assumptions, and prior-art boundaries rigorously aligned |
| **5. Experimental / Empirical Readiness** *(实验条件)* | Needs expensive new apparatus or unobtainable labels | Existing rig/protocol sufficient plus targeted validation runs | Controlled dataset, simulation testbed, or physical apparatus immediately ready |
| **6. Data Availability & Quality** *(数据资源)* | Insufficient samples, missing key targets, or unfixable leakage/confounding | Usable historical/public data requiring careful alignment & delay modeling | Clean multi-year or multi-benchmark data with realistic split structure |
| **7. Timeline Fit** *(周期适配)* | > 18 months to first decisive evidence | 6–12 months aligned with single-paper / milestone schedule | Reaches decisive MVP validation within weeks to 3–6 months |
| **8. Risk Control & Fallback Value** *(可控性与保底价值, 5=lowest risk)* | Single failure point invalidates entire project | Clear risks mitigated via pre-planned diagnostic ablations | Even negative/boundary outcomes yield publishable falsification & rigorous domain insights |

> **Human Checkpoint**: Structured scores assist prioritization; final topic lock-in must be confirmed by the researcher (and advisors/collaborators) against real asset and publication goals.

---

## 4. Reviewer #2 Five-Dimension Adversarial Red-Team Protocol

Before committing major resources, attack the Top 1–2 ideas from the perspective of a strict reviewer at top peer-reviewed journals or conferences (e.g., *Nature/Science family, top domain transactions, NeurIPS/ICML/ICLR/IEEE*):

1. **Prior-Art Collision & Incrementalism**: *"How does this fundamentally differ from closest prior art `[Author, Year]` beyond combining standard components or tuning on one benchmark?"*
2. **Minimum Ruthless Ablation**: *"If we strip away your flagship deep/hybrid module and run a tuned simple baseline under the exact same feature set, lookback window, and calibration budget, does a statistically significant margin remain?"*
3. **Identifiability, Leakage & Confounding**: *"Could hidden future-peeking (post-cutoff thresholds, backfill, lookahead normalization, or target leakage) or feedback confounding explain the apparent gain?"*
4. **Deployment & Sensing Realism**: *"Does the pipeline silently assume sensors, zero assay/reporting delay, or clean stationary conditions absent in real-world operation?"*
5. **Generalization & Failure Boundaries**: *"Where does the approach break down (scarce events, unobserved covariates like missing sensors, severe regime shift), and are those boundaries honestly quantified rather than cherry-picked?"*

Every attack vector in [`templates/reviewer2_attack.md`](../templates/reviewer2_attack.md) must map to either a **decisive ablation/unit test** or an **explicit claim contraction**.
