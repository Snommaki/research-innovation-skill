# Domain Pack: AI for Science (`ai4science`)

Load alongside `scientific-gates-and-portfolio.md` when working on PDE surrogates, differentiable physics, materials/molecular modeling, or hybrid mechanistic–ML systems.

## Mandatory Domain Checks
1. **Conservation & Physical Invariance**: Do learned terms obey mass/energy/momentum balance, positivity, boundary conditions, or monotonic trends—and are violations measured on held-out regimes rather than asserted?
2. **Numerical Baseline Honesty**: Compare runtime AND accuracy against properly configured classical solvers (not intentionally uncalibrated coarse baselines). Report wall-clock cost including offline training/mesh generation amortization.
3. **Extrapolation vs. Interpolation Separation**: Explicitly split held-out initial conditions, Reynolds/operating parameters, or geometries outside the training convex hull.
4. **Identifiability of Latent Closures**: Run fixed-parameter vs. joint mechanistic-residual optimization to expose parameter compensation.
5. **Mesh / Discretization / Scale Sensitivity**: Verify whether learned closures generalize across time-step or spatial resolution changes.
