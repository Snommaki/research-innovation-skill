# Contributing to `research-innovation-skill`

Contributions that improve cross-disciplinary rigor, library adapters, or agent usability are warmly welcome!

## Best Ways to Contribute

1. **Add a Domain Pack** (`skills/research-innovation/domain-packs/<your-field>.md`):
   - Focus on concrete domain traps (e.g., clinical cohort leakage, cryo-EM resolution inflation, econometric endogeneity, DFT functional sensitivity).
   - Follow the concise 5-item mandatory checklist format used in [`ai4science.md`](skills/research-innovation/domain-packs/ai4science.md) and link it in `domain-packs/README.md`.
2. **Improve Literature Adapters** (`skills/research-innovation/scripts/`):
   - Keep zero mandatory third-party dependencies (pure Python 3.10+ stdlib preferred).
   - Add unit tests in `tests/test_scripts.py` covering new file formats or edge cases.
3. **Contribute Sanitized Demo Workspaces**:
   - All demos under `examples/` must be strictly anonymized/synthetic or use permissive public datasets—never commit private lab data, unreleased manuscripts, or confidential patents.

## Running Tests Locally

```bash
python -m unittest discover -s tests -v
```
