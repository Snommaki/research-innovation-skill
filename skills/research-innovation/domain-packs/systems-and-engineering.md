# Domain Pack: Industrial & Engineering Systems (`systems-and-engineering`)

Load alongside `scientific-gates-and-portfolio.md` when analyzing operational ledgers, sensor networks, industrial plants, or human-in-the-loop processes.

## Mandatory Domain Checks
1. **Assay / Reporting Lag Protocols**: Model realistic label availability explicitly (e.g., `Lag-0` vs. `Lag-1` or multi-day lab assay delay); confirm both feature construction AND persistence baselines use only information actually available at forecast issue time.
2. **Feedback Confounding Separation**: Distinguish causal intervention effect from reactive operator control (operators dose more chemicals or adjust setpoints *because* upstream conditions worsened—creating spurious positive correlations in naive observational models).
3. **In-Support Sensitivity vs. Causal Treatment Claim**: If counterfactual perturbations (e.g., "+delta control input") are probed with observational models, verify empirical support density (`k`-NN neighbor checks inside historical 5–95% range) and report strictly as *model sensitivity* rather than field causal gain unless tested via randomized/quasi-experimental or independent validation.
4. **Unified Event Partition for Early Warning**: When evaluating first-onset threshold exceedance alerts, classify continuing post-onset high days properly in the non-onset negative pool so neither threshold calibration nor false-alarm rates silently undercount alarms.
5. **Sensor & Maintenance Realism**: Clearly log missing sensors (e.g., absent ambient/process probes) as honest capability boundaries rather than silently imputing future readings via backward fills.
