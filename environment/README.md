# Environment

Fresh machine setup:

1. Install Python 3.12 or newer and uv.
2. `git clone https://github.com/TIGER-AI-Lab/MMLU-Pro && git -C MMLU-Pro checkout f418b116db00b065c2aea046518d8fcf74d39872`
3. Point `EVAL_DIR` in `src/cohort.py` at `MMLU-Pro/eval_results`.
4. Check inputs: `cd MMLU-Pro/eval_results && shasum -a 256 -c <package>/environment/inputs.sha256` (the last line, compute_accuracy.py, lives one folder up).
5. Tests: `cd environment && uv sync && .venv/bin/python -m pytest -q ../tests`.
6. Baseline: `python3 scripts/run_baseline.py`. Primary run (after the seal): `python3 scripts/run_primary.py`.

The scorers need only the Python standard library and the toolkit's `prt.integrity` module for hashing and the seal check.
