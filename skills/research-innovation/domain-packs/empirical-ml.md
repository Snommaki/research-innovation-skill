# Domain Pack: Empirical ML & Forecasting (`empirical-ml`)

Load alongside `scientific-gates-and-portfolio.md` when evaluating new model architectures, forecasting pipelines, foundation models, or uncertainty estimators.

## Mandatory Domain Checks
1. **Equal-Lookback & Equal-Feature Alignment**: Ensure tabular/linear/GBDT baselines receive identical lookback windows (`L`), calendar covariates, and preprocessing as heavyweight deep architectures (never pit a 30-day tuned baseline against a 7-day uncalibrated model or vice versa).
2. **Autoregressive Target-Only Control**: Include a tuned `Target-Only + Calendar` model using identical horizons and rolling rules to prove auxiliary/multimodal features truly add marginal signal over target history alone.
3. **Distribution Drift & Temporal Splits**: Evaluate under rolling/expanding windows and explicit out-of-time periods rather than single static random splits; report year-by-year or regime-by-regime breakdowns.
4. **Calibrated Uncertainty & Actionable Budgets**: Compare intervals at matched coverage (or Winkler / Pinball loss) and evaluate alarms under strictly causal historical thresholds with paired block-bootstrap confidence intervals (preserving autocorrelation).
5. **Ablation Simplicity Rule**: When a simpler tree or linear baseline matches or outperforms a complex deep network on small/medium industrial data, report honestly and investigate regime boundaries rather than tuning the deep network until it overfits test data.
