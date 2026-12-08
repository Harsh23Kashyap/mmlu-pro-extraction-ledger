# Feasibility

## Tools

- Python 3.14.6 (Homebrew, system `python3`) runs the scorers; they use the standard library only.
- uv 0.11.31 created `environment/.venv` with CPython 3.13.14 for the tests; `environment/uv.lock` pins pytest 8.3.5 (with packaging 26.4, pluggy 1.7.0, iniconfig).
- No GPU, no model inference, no network access at run time.

## Install commands used

```
cd environment
UV_CACHE_DIR=<shared cache>/uv uv lock
UV_CACHE_DIR=<shared cache>/uv uv sync
```

## Inputs

- Released predictions: https://github.com/TIGER-AI-Lab/MMLU-Pro, commit f418b116db00b065c2aea046518d8fcf74d39872, folder `eval_results/` (shallow clone in the shared cache, 200 MB of zips). The 28 files used and the read-only reference scorer are pinned by sha256 in `environment/inputs.sha256`.
- The zips are read in place with Python `zipfile`; nothing is extracted.

## Preflight

- All 48 zips open; 47 hold one JSON list, 1 (gemini-3.1-pro) holds per-subject files and is not used.
- Response text sits in one of 4 fields (`model_outputs`, `generated_text`, `response`, `rationale`); `src/scoring.py` reads whichever is present.
- Row counts: 27 of the 28 files used have 12,032 rows; Llama-3-70B-Instruct has 12,187 raw rows (deduplicated by question_id before scoring).
- Baseline replay of 3 files took 42.9 s; the 25-file primary run is estimated at about 6 minutes on this laptop.
- Unit tests: 14 of 14 pass (`environment/.venv/bin/python -m pytest -q tests`).
