# Domain Pack: Environmental & Bioprocess Engineering (`environmental-and-bioprocess`)

Load alongside `scientific-gates-and-portfolio.md` when working on biological reactors, water/wastewater treatment, fermentation, or environmental monitoring systems.

## Mandatory Domain Checks
1. **Mass Balance & Unit Consistency**: Clearly separate concentrations (e.g., mg/L) from flow-weighted mass loads (e.g., kg/d), verify stoichiometric and physical plausibility (no unexplained persistent mass creation without documented recycle/internal sources), and standardize wet/dry-weight or temperature-compensated units before modeling.
2. **Residence Time & Sampling-Clock Alignment**: Respect physical transport/hydraulic residence delays and offline laboratory turnaround times (e.g., multi-day biological assays vs. instant online probes); avoid regressing instantaneous effluent readings on same-timestamp influent readings as if transport were instantaneous.
3. **Seasonal & Regime Non-Stationarity**: Biological and environmental processes shift markedly with ambient temperature, seasonal composition cycles, and community adaptation; validate across full seasonal cycles, distinct years, or independent sites rather than random splits within a single stable period.
4. **Sensor Drift, Fouling & Maintenance Artifacts**: Audit online probes for biofouling drift, zero-flow/maintenance flatlines, and step jumps right after cleaning or recalibration; document how instrument faults are flagged without silently discarding genuine process upsets.
5. **Routine Stability vs. Compliance Tail Risk**: Well-operated environmental facilities spend most of their time inside regulatory limits, making global `R²` or overall `MAE` insensitive to rare excursions; report routine-regime accuracy and high-risk/exceedance subsets separately with explicit sample counts.
