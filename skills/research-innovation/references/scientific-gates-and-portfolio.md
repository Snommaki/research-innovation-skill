# Hard Scientific Gates & Multi-Paper Portfolio Planner / 硬科学闸门与多篇论文簇规划

Load this reference in **Stage 2–Stage 3** when filtering physics-informed / hybrid AI ideas, empirical ML pipelines, or coordinating multiple related papers / thesis chapters without self-overlap.

> **Optional Discipline Packs**: Also see [`domain-packs/README.md`](../domain-packs/README.md) for domain-specific checklists (`ai4science.md`, `empirical-ml.md`, `systems-and-engineering.md`).

---

## 1. Three Universal Hard Scientific Gates / 三道通用硬科学闸门

Any candidate computational, physics-guided, or empirical modeling idea should pass all three gates before scaling up experiments:

### Gate A: Parameter Identifiability & Model Discrepancy Isolation (可辨识性与模型失配剥离)
- **Core Attack**: When adding neural closures, residual learners, or extra latent parameters on top of a domain model, do they become collinear or mutually compensating with physical/mechanistic parameters?
- **Passing Criteria**:
  1. Distinguish clearly between **true physical/causal parameters** and **misspecification-constrained effective projections** (never market good output fit or tight posterior intervals as true parameter recovery without identifiability checks).
  2. Impose explicit structural discipline where warranted (e.g., monotonic guardrails supported by empirical data, conservation constraints, bounded residual correction, or orthogonality) and test **frozen mechanistic parameters vs. joint estimation**.

### Gate B: Strict Temporal / Group Causality & Leakage Prevention (严格因果与防泄漏)
- **Core Attack**: Do preprocessing, normalization, feature imputation (`bfill` / global medians), hyperparameter/threshold selection, or train-test splits implicitly leak future outcomes or same-batch/same-subject correlations?
- **Passing Criteria**:
  1. **Temporal Causality**: At forecast issue time $t$, strictly exclude any observations, global min-max/median statistics, backward fills, or alert thresholds from dates/timestamps $> t$ (minus any real reporting/assay delay!).
  2. **Grouped / Out-of-Time Splits**: Never validate time series or multi-batch data with random row shuffling; enforce rolling-origin / blocked temporal splits, leave-one-group/domain-out, or strict out-of-time holdouts.
  3. **Delayed Label Calibration & Paired Uncertainty Checks**: Online recalibrators (e.g., adaptive conformal intervals) must update only after true labels settle; report uncertainty intervals alongside **coverage-matched width / Winkler score / proper calibration** rather than uncalibrated width alone.
  4. **Binary Partition Integrity & Anti-Leakage Unit Tests**: For event warning tasks (e.g., first-onset detection), verify positive + negative definitions form a non-overlapping, exhaustive partition of eligible test days, and run synthetic mutation tests (e.g., corrupting future scores and asserting zero change in past decisions).

### Gate C: Structural / Methodological Gain vs. Strong Baselines (反“算力/套壳红利”)
- **Core Attack**: Does the improvement actually come from your proposed domain structure, features, or hybrid formulation—or merely from an unfair lookback window, unaligned baselines, or extra tuning?
- **Passing Criteria**:
  1. Benchmark apples-to-apples against BOTH:
     - **Pure domain / simple structural baselines** (e.g., persistence, mechanistic baseline, autoregressive target-only model with identical lookback & retraining cadence);
     - **Same-input strong baselines** (well-tuned tabular GBDTs and representative modern deep architectures under identical causal inputs, lookback windows, and hardware budget).
  2. Quantify statistical significance with **block/clustered paired confidence intervals** (accounting for autocorrelation), and report regimes where the simpler model wins! (Honest negative ablations often strengthen top-journal papers.)

---

## 2. Multi-Paper / Thesis Portfolio Planner (防撞车路线图)

When designing a connected sequence of studies (**Paper 1 → Paper 2 → Paper 3 / Dissertation**) using [`templates/portfolio_roadmap.md`](../templates/portfolio_roadmap.md), verify four constraints:

1. **Non-Overlapping Core Research Questions**: Each paper must own one distinct central question and methodological hook. Never leak Paper 2's core modality or cross-scale module as a throwaway appendix ablation inside Paper 1.
2. **Clean Dataset & Endpoint Isolation**: Document each paper's exact minimum data scope, evaluation metric, and split boundary. If two papers touch the same facility, cohort, or benchmark source, explicitly clarify distinct new variables, timescales, or scientific questions introduced by the follow-up.
3. **Prior-Art & IP Timing Locks**: Track external overlapping papers/patents per paper AND enforce publication-vs-patent ordering rules (e.g., patent filing receipts before preprint/journal public disclosure where applicable).
4. **Coherent Narrative Arc**: Verify that together the papers tell an ascending scientific story rather than repetitive slicing ("salami slicing").
