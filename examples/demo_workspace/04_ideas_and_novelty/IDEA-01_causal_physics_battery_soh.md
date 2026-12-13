# IDEA-01: Causal Physics-Constrained Residual & Conformal Alerting Under Delayed Capacity Checkups (Synthetic Demo)

- **Status**: `[Verified -> Ready for Stage 4 MVP]`
- **Innovation Quadrant**: `Established Question + New Causal/Boundary Method`
- **Discovery Path**: `Path B (Problem-Driven) + Path D (Read-Only EDA) + Gate B Audit`
- **Linked Knowledge Entries**: `demo_001`, `demo_002`, `demo_003`

## 1. Four-Tuple Structured Definition
- **Research Question (RQ)**: Given realistic capacity checkup delays and a strict monthly false-alarm budget, how much earlier can partial-charge BMS operational logs warn of first-onset rapid degradation compared with last-checkup persistence and target-only baselines?
- **Object & Operating Regime**: Fleet battery packs cycling under irregular partial-charge C-rates (`domain-packs/systems-and-engineering.md`).
- **Key Variables**: Delayed SoH anchor, operational charge/thermal logs, empirical physical fade anchor, multi-horizon point predictions, and delayed Adaptive Conformal Inference (ACI) upper bounds.
- **Methodology & Validation Split**: Strictly causal rolling-origin blocks (`Lag-0` vs. `Lag-1` delay assumptions) with historical-only threshold calibration.

## 2. Core Bottleneck Addressed (Anti-Buzzword Check)
- Standard benchmarks normalize across full cell lifespans (future leakage) and omit `Target-Only` controls. Here every baseline shares identical lookback windows, rolling retraining cadence, and delay calendars.

## 3. Stratified Evidence Base
- `[Fact]`: Reactive thermal control creates positive contemporaneous correlation with degradation in raw cross-sections (`demo_003`).
- `[Inference]`: Difference-target prediction anchored to the last settled checkup plus causal adaptive conformal intervals prevents mean collapse under regime drift.
- `[Hypothesis]`: Full BMS operational logs add statistically significant first-onset hit-rate gains over `Target-Only` within a physically matched lag horizon.

## 4. Prior-Art Audit & Differentiation Boundary
- **Closest Prior Art**: `demo_001` (PINN under random cycle splits), `demo_002` (RevIN-linear without checkup delay).
- **Must Disclaim**: We do **not** claim causal field optimization of cooling schedules or unverified multi-modal EIS telemetry (`demo_004`).
- **Differential Novelty**: First unified leakage-free evaluation under delayed labels, matched false-alarm budgets, and `Target-Only` marginal-value controls.
