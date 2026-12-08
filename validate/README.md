# validate

- `validate_primary.py`: re-scores every cohort file from `generated_text` without importing `src/` or `scripts/`, recomputes the endpoint and its statistics, checks 308 items and rejects planted corruptions. Writes `results/primary-2-validation.json`.
- `compare_rerun.py`: compares `results/rerun-primary` with `results/primary-2` field by field and writes `results/rerun.json`; refuses to overwrite it.
