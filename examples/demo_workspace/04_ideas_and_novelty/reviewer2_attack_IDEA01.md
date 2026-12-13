# Reviewer #2 Adversarial Red-Team Stress Test (`reviewer2_attack_IDEA01.md` · Synthetic Demo)

- **Target Candidate IDEA**: `IDEA-01: Causal BMS Forecasting Under Delayed Checkups`
- **Target Venue Tier**: `Top Applied Energy / ML Systems Journal`

| Red-Team Attack Dimension | Sharpest Likely Reviewer Objection | Current Vulnerability | Mandatory Ablation, Unit Test, or Claim Contraction |
| :--- | :--- | :--- | :--- |
| **1. Prior-Art Collision & Novelty** | "Standard gradient boosting + conformal prediction on battery data already exists." | Unclear separation if presented as pure accuracy leaderboard | Frame novelty explicitly around **checkup assay lag + causal first-onset budget + operational-vs-target-only marginal test** |
| **2. Minimum Ruthless Ablation** | "Maybe autoregressive SoH history alone already captures 95% of the gain." | Persistence baseline alone is too weak | Add `Delta_TargetOnly_Rolling` with **exact same lookback window & features** + align deep models (`L=30`) |
| **3. Identifiability, Leakage & Confounding** | "Did rolling thresholds or initial impedance imputation peek at future cycles?" | Early prototype used global median fill & full-period quantile | Replace all `bfill`/global medians with causal rolling means; add **mutation unit test** (+10 future corruption -> 0 past change) |
| **4. Sensing & Deployment Realism** | "Do field BMS deployments actually know today's reference capacity at prediction time?" | Implicit assumption of zero measurement delay | Evaluate **both** `Lag-0` (end-of-cycle known) and `Lag-1` (only previous settled checkup known) hypotheses side-by-side |
| **5. Extrapolation & Failure Bounds** | "What if rapid knee-point degradation is driven by unmeasured ambient shocks?" | Knee-point capture may saturate beyond a short lead horizon | Report horizon saturation bounds honestly & explicitly state unmeasured covariates as capability boundaries |

## Red-Team Verdict
- [x] **PASS — Mandatory ablations and mutation tests defined; ready for Stage 4 execution**
