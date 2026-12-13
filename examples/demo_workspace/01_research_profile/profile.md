# Research Profile (`profile.md` · Synthetic Demo)

- **Research Domain**: AI4Science + Time-Series Reliability (Lithium-Ion Battery SoH Forecasting)
- **External Literature Library (Read-Only)**: `./sample_library`
- **Library Index / Metadata Source**: `refs.bib`
- **Workspace Root**: `examples/demo_workspace`

## 1. Core Scientific Interests & Practical Bottlenecks
- Accurate early capacity fade forecasting when field cycling schedules shift from constant-current lab protocols to irregular partial-charge field profiles.

## 2. Existing Assets & Resource Boundaries
- **Code & Model Baselines**: PyTorch CUDA workstation; open public cycling datasets.
- **Empirical Constraints**: Periodic capacity checkup tests occur only every `N` cycles (`Assay Lag`); online cycle predictions cannot inspect future checkup capacities or full-life normalization stats.
- **Known Prior-Art Red Lines**: Standard PINN capacity fitters tested only under fixed C-rate lab splits.

## 3. Target Deliverables
- **Target Output**: Peer-reviewed journal paper (`Applied Energy` / `Nature Energy` tier methods rigor).
