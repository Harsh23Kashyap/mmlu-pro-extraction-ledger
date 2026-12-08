# Where the fallback points go in MMLU-Pro scoring

A re-scoring study of the released MMLU-Pro predictions (Wang et al., 2024, arXiv 2406.01574v6; code and outputs at TIGER-AI-Lab/MMLU-Pro commit f418b116). No model output was generated: every number comes from the per-question outputs the authors released.

## Question

MMLU-Pro extracts an answer letter with two regexes. The repository's level 2 rule then tries the last standalone letter A to J, and finally a random letter. How many accuracy points per model come from rows that neither regex matches, and is that gain larger for base models than for instruction-tuned models?

## Finding

- Rescue share (level 2 rule minus the strict rule, in accuracy points) averaged 1.077 points across 13 base models and 1.868 points across 11 tuned models.
- Base minus tuned: -0.791 points, 95% bootstrap interval -1.368 to -0.223; one-sided permutation p 0.994 for "base larger" and 0.0058 for "tuned larger".
- The sealed prediction was at least +0.8 points. The direction came out the other way. By the sealed verdict rule the result is inconclusive, since -0.791 falls just short of the -0.8 reversal threshold.
- Tuned models missed the "answer is (X)" format more often: mean unparsed rate 14.34% against 10.33% for base models. Spearman correlation between unparsed rate and rescue share across the 24 models was 0.957.
- Control: the strict rule on the same rows of the same files, so only the extraction differs.

## What was reproduced, extended and built

- Reproduced (released-output replay): on a 3-model development slice the paper's rule gave GPT-4o 72.532, Llama-3-8B-Instruct 40.800 and Llama-3-8B 35.214 against Table 2 values of 72.6, 41.0 and 35.4 (largest gap 0.2 points, tolerance 1.0).
- Extended and measured: the base against tuned rescue comparison above, over a cohort frozen before the run (25 files; Llama-3-70B-Instruct excluded by the sealed rule because its file holds 12,187 unique questions instead of 12,032).
- Secondary: for 11 models in Table 2, Kendall tau between our paper-rule scores and Table 2 was 0.964, with 9 of 11 within 0.2 points. Qwen1.5-72B-Chat (48.903 against 52.6) and Phi-3-mini-4k-instruct (43.160 against 45.7) differ by more; we did not find the cause.
- Application (`website/`): pick a model and a rule (strict, paper, code level 2), compare them, step through the four extraction stages, and export the per-stage ledger as JSON.

## Run it

Inputs: clone the upstream repository and check the inputs, as in `environment/README.md`. `src/cohort.py` and `validate/validate_primary.py` hold the path to `MMLU-Pro/eval_results` in `EVAL_DIR`, and `scripts/run_primary.py` holds the toolkit path; these are sealed files, so on a new machine either place the clone at that path or record a dated amendment before editing them.

- Tests: `uv sync --project environment && PYTHONPATH=../../toolkit environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (14 tests).
- Baseline: `python3 scripts/run_baseline.py`.
- Primary run (refuses to overwrite and checks the seal): `python3 scripts/run_primary.py <new output folder>`. It took 2,480 s here.
- Validator: `python3 validate/validate_primary.py`. Rerun comparison: `python3 validate/compare_rerun.py`.
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1).

## Evidence labels

Every result number is `released-output replay`. The validator is a `separately implemented local validation` (308 of 308 checks, 8 of 8 planted corruptions rejected), the rerun a `clean rerun` (1,396 of 1,396 fields equal), the protocol `locally frozen`, and the site `locally QA checked`. The hosted site is `awaiting deployment`.

## Limits

- The 24 models come from four overlapping families (Llama, Mistral, Qwen, Yi) and are not independent draws; a family-blocked test was not run.
- The precision floor of 0.81 points came from the spread of 3 development models (standard deviation 0.726 points) and may be off by a factor of 2 either way.
- Random fallbacks use seed 12345; the paper states no seed.
- The result covers the extraction accounting of released open-weight outputs at one commit, not API models, other prompts or other shot counts.

## Licenses and credits

Our code is MIT (`LICENSE`). MMLU-Pro code and released predictions are Apache-2.0 and the dataset is MIT; see `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`.

Written with AI assistance and checked by the author. This is an independent study, not affiliated with or endorsed by the MMLU-Pro authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
