# Core Methodology & Standard Prompt Library / 核心方法论与标准 Prompt 库

Load this reference during **Stage 1–Stage 2** when structuring literature synthesis, research gap analysis, cross-disciplinary transfer, read-only EDA, or experimental design leaps.

---

## 1. Theoretical Taxonomy / 科研创新分类体系

### Four Innovation Quadrants (Innovations on Question vs. Method)
| Quadrant | Core Characteristic | Primary Review Risk & Winning Strategy |
| :--- | :--- | :--- |
| **New Question + New Method** *(新问题 + 新方法)* | Formulates an under-explored scientific problem and introduces a tailored method | Highest risk; must prove the problem matters scientifically and prior approaches structurally fail |
| **Established Question + New Method** *(老问题 + 新方法)* | Solves a classic bottleneck with new theory, representation, or inductive bias | Must beat **"buzzword wrapping"** via apples-to-apples ablations against strong baselines and mechanistic insight |
| **New Question + Established Method** *(新问题 + 老方法)* | Applies rigorous proven tools to an under-studied object, regime, or failure mode | Emphasize problem significance, domain boundary constraints, and new falsifiable findings over algorithmic novelty |
| **Established Question + Established Method** *(老问题 + 老方法)* | Achieves stronger evidence, new scale/boundary conditions, or decisive causal design | Often criticized as incremental unless decisive controlled/ablation evidence overturns prior assumptions |

### Six Practical Innovation Pathways (六大实用发现路径)
1. **Literature Gaps (Contradictions & Limitations)**: Mine unresolved tensions, scope limits, and *Future Work* sections in primary works.
2. **Problem-Driven (Anomalies & Failures)**: Start from real experimental/operational failures and trace underlying mechanisms.
3. **Cross-Disciplinary Transfer**: Import isomorphic mathematical frameworks, physical invariants, or measurement paradigms from another field under explicit validity assumptions.
4. **Exploratory Data Analysis (EDA)**: Discover non-linear regimes, thresholds, distribution shifts, and systematic baseline residual patterns in read-only data.
5. **Technological Shifts**: Re-examine previously unobservable problems enabled by higher-resolution sensing, compute, or differentiable solvers.
6. **Experimental & Causal Design**: Introduce new scales, dynamic perturbations, multi-factor couplings, or realistic stress tests separating competing hypotheses.

### Six-Dimension Research Gap Framework (六维研究空白)
| Gap Type | Core Diagnostic Question |
| :--- | :--- |
| **1. Knowledge Gap** *(知识空白)* | Which objects, regimes, interactions, or scales remain unmeasured or poorly characterized? |
| **2. Theoretical Gap** *(理论空白)* | Which empirical phenomena contradict existing theory or expose systematic structural model discrepancy? |
| **3. Methodological Gap** *(方法空白)* | Where do current estimators, solvers, or learners fail on identifiability, causality, calibration, generalization, or latency? |
| **4. Evidence Gap** *(证据空白)* | Which widely accepted claims or model mechanisms lack direct, controlled, leakage-free experimental/empirical proof? |
| **5. Conflict Gap** *(矛盾空白)* | Why do comparable papers reach conflicting conclusions (check measurement definitions, regimes, splits, and hidden confounders)? |
| **6. Application Gap** *(应用空白)* | Why do methods that succeed under benchmark/ideal conditions break under deployment delay, drift, noise, or operational interventions? |

### Seven Technological & Experimental Design Leaps (七大跃迁方向)
| Traditional Design | High-Leverage Innovation Leap |
| :--- | :--- |
| **Macroscopic averages** | Micro-macro mechanistic coupling (e.g., microscopic structural state ↔ bulk macroscopic response) |
| **Static endpoint sampling** | Dynamic, *in-situ*, early-trajectory forecasting & continuous monitoring |
| **One-factor-at-a-time** | Multi-factor coupling & interaction-aware identification |
| **Qualitative heuristics** | Quantitative estimation with identifiability guarantees & uncertainty calibration |
| **Purely empirical fits** | Mechanistic priors, conservation laws, or structured physics-informed constraints |
| **Ideal steady benchmarks** | Non-stationary disturbances, shift stress-testing & out-of-domain generalization |
| **Single-modality features** | Complementary multi-modal fusion with explicit marginal-value ablations |

---

## 2. Standard Prompt Templates / 全流程标准指令模板

### Prompt 1: Knowledge Graph & Incremental Matrix (Stage 1)
> Act as a rigorous peer reviewer and research synthesizer for `<research_topic>`. Based only on verified local library records and newly synced entries:
> 1. Trace the field's evolution and current state of the art (prioritizing recent 3-year primary works and comprehensive reviews' *Discussion / Limitations*);
> 2. Cluster major research sub-threads and core open questions;
> 3. Summarize dominant mechanistic theories, statistical/ML paradigms, and experimental protocols;
> 4. Extract for each key paper: `research_problem | method | core_conclusion | limitations | innovation_hooks`;
> 5. Update `matrix_index.csv` and `knowledge_graph_and_matrix.md`.
> **Constraint**: Anchor every substantive claim to `paper_id` and verified `reading_depth` (`L0`–`L3`). Never cite unread paywalled content as verified full-text knowledge.

### Prompt 2: Cross-Literature Critique & 6D Gap Mining (Stage 2 · Path A)
> Perform a critical cross-paper synthesis on `<knowledge_matrix>`:
> 1. Map consensus vs. genuine substantive disagreements;
> 2. Pinpoint conflicting results across methods/benchmarks;
> 3. Compare experimental scales, evaluation splits (random vs. temporal/grouped), measurement lag, and modeling assumptions;
> 4. Diagnose hidden confounders or model misspecification causing divergence;
> 5. Identify phenomena unexplained by both pure mechanistic models and black-box learners;
> 6. Organize findings strictly across the **6 Gap Dimensions** (Knowledge, Theoretical, Methodological, Evidence, Conflict, Application);
> 7. Distill **5–10** concrete candidate scientific questions.
> **Constraint**: Label every point explicitly with `[Fact]`, `[Inference]`, or `[Hypothesis]`.

### Prompt 3: Problem-Driven Mechanism Derivation (Stage 2 · Path B)
> Given this concrete empirical anomaly or failure mode: `<describe_phenomenon>`. Derive falsifiable research hypotheses:
> 1. Translate the operational/experimental symptom into a sharp scientific question;
> 2. Analyze plausible underlying physical, chemical, biological, statistical, or systems mechanisms;
> 3. Identify where existing textbook theory or baseline models break down;
> 4. Audit unobserved confounders, measurement delays, feedback loops, or timescale mismatches;
> 5. Formulate **2–4 competing hypotheses**;
> 6. Design decisive experiments or counterfactual ablations that distinguish among them;
> 7. Propose **3–5** testable candidate ideas.

### Prompt 4: Cross-Disciplinary Transfer & Validity Audit (Stage 2 · Path C)
> To overcome `<bottleneck>`, explore cross-disciplinary transfer (e.g., differentiable physics + control, conformal calibration + industrial forecasting, causal invariance + non-stationary benchmarks):
> 1. Strip the bottleneck to its core mathematical/structural form;
> 2. Identify isomorphic problems in mature adjacent fields;
> 3. Extract transferable operators, invariants, or statistical guarantees;
> 4. Stress-test **transfer assumptions & failure conditions** when mapped onto the target problem;
> 5. Propose **3–5** high-value transferable ideas with exact verification criteria.
> **Constraint**: Reject any idea that cannot answer "why is this imported structure strictly necessary here?"

### Prompt 5: Read-Only EDA & Residual Diagnostics (Stage 2 · Path D)
> Write reproducible Python scripts reading `<raw_data_path>` strictly in **read-only mode**:
> 1. Audit missingness patterns, duplicates, units, timestamps, and reporting delays;
> 2. Inspect covariate shift, seasonal/regime drift, and target tail distributions;
> 3. Probe non-linear thresholds, lag structures, and operator/feedback confounding;
> 4. Quantify systematic errors of simple strong baselines (e.g., persistence, linear, default GBDT/MLP) across regimes;
> 5. Derive falsifiable hypotheses directly from residual structure;
> 6. Export clean summary metrics and high-DPI/vector diagnostic plots.
> **Constraint**: Never modify raw files or cherry-pick/drop valid samples to fit a hypothesis. Never equate correlation in EDA with causal treatment effect.

### Prompt 6: Controlled Experimental & Leap Design (Stage 2 · Path E)
> Based on the 7 technological/experimental leaps and the user's real asset constraints (`profile.md`), formulate an executable study protocol specifying:
> 1. Falsifiable scientific hypotheses;
> 2. Exact definitions of inputs, interventions/independent variables, latent/proxy states, and primary/secondary endpoints;
> 3. Pure mechanistic baseline, strong same-input black-box baseline, and ablation sequence;
> 4. Technical risks, expected negative-result interpretations, and fallback deliverables.
