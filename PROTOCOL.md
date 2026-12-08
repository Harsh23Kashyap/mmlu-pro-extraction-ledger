# Protocol: how much of an MMLU-Pro score comes from rows the main regexes miss

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `prt seal`. Only the 3-model development slice has been scored (results/exposure-ledger.md).

## Question

In the released MMLU-Pro predictions (TIGER-AI-Lab/MMLU-Pro at f418b116), how many accuracy points does each model gain from rows that neither of the paper's two regexes matches, and is that gain larger for base models than for instruction-tuned models?

## Hypothesis

Base models end their CoT with "the answer is (X)" less often than tuned models, so more of their rows reach the later rules (last standalone letter, then a random letter), and those rules add more points to base models. Prediction: mean rescue share in base models minus mean rescue share in tuned models is at least 0.8 points.

## Data

Released per-question outputs in `eval_results/`, 12,032 MMLU-Pro test questions per file, pinned by sha256 in `environment/inputs.sha256`. Read in place from the shared cache; no generation.

## Evaluation cohort

- Rule fixed now: the 25 open-weight files listed as EVAL_COHORT in `src/cohort.py` (13 base, 12 tuned), all produced by the repo's local vLLM harness with a `generated_text` field. Group labels come from the model name (Instruct, Chat, instruct suffixes, and c4ai-command-r-v01 are tuned; the rest are base) and are fixed in the file.
- Exclusion: a file is excluded if, after keeping the first row per question_id, it does not hold exactly 12,032 questions. Exclusions are reported, not replaced.
- Development slice used before the seal: GPT-4o, Llama-3-8B-Instruct, Llama-3-8B. These are not in the cohort.
- Smallest cohort that clears the precision floor: the discriminating-power check below shows 7 base against 5 tuned (Table 2 models only) resolves only a 1.19-point difference, so the cohort was widened before the seal to every eligible open-weight file (13 against 12), which resolves 0.81 points. No further eligible open-weight files exist in the release.

## Methods

Per model, score all 12,032 rows in file order under 4 rules (`src/scoring.py`):

- strict: regex 1 `answer is \(?([A-J])\)?`, then regex 2 `.*[aA]nswer:\s*([A-J])`; unparsed rows count wrong.
- paper: strict extraction, then a random letter A to J (as Section 4 of the paper states).
- code_l2: strict extraction, then the last standalone letter A to J, then a random letter A to J (compute_accuracy.py level 2).
- code_l2_optcount: as code_l2 but the random fallback draws over the question's own option count (evaluate_from_api.py).

Random draws use `random.Random(12345)`, reseeded per model and rule. Rescue share = code_l2 accuracy minus strict accuracy, in points. Unparsed rate = share of rows matched by neither regex.

Mechanism check: Spearman correlation between unparsed rate and rescue share across the cohort, pass if at least 0.5. If it fails, a group difference is not attributed to format adherence.

## Control

The strict rule on the same rows of the same files: identical model outputs, only the extraction differs. Group comparison is within one harness (local vLLM, 5-shot CoT), so harness differences do not enter.

## Primary endpoint

Difference in mean rescue share, base minus tuned, in accuracy points. Numerical target: at least 0.8 points with one-sided permutation p below 0.05.

## Analysis plan

- Independent unit: model (n = 25 before exclusions). Rows within a model are not independent units for the group test; per-model rescue share is resolved to about 0.15 points (upper-bound standard error from the development slice, 0.099 to 0.149).
- Clustering: model families (Llama, Mistral, Qwen, Yi) appear in both groups; family is not modelled at quick depth, noted as a limitation.
- Minimum detectable effect and sample size: from the 3 development values (SD 0.726 points), the 80% power, two-sided 0.05 approximation 2.8 x SD x sqrt(1/n_base + 1/n_tuned) gives 0.81 points at 13 against 12. The 0.8 target is set at this floor. The SD comes from 3 models and may be off by a factor of 2 either way.
- Discordant-pair floor: not applicable to a between-model mean difference; for the secondary swap count, at least 1 swap among the Table 2 pairs is needed to report a rate.
- Equivalence margin for a tie: 95% bootstrap interval of the difference inside plus or minus 0.4 points.
- Method: 20,000 label permutations (seed 12345) for one-sided p in each direction; 10,000 within-group bootstrap resamples (seed 12345) for the 95% interval (`src/analysis.py`).
- Verdict rule: supported (difference at least 0.8, p greater-side below 0.05); reversed (difference at most -0.8, p less-side below 0.05); tie (interval inside plus or minus 0.4); otherwise inconclusive.

## Secondary measures

- Mean unparsed rate by group.
- For the 12 cohort models listed in Table 2: Kendall tau between paper-rule scores and Table 2 values, the largest absolute gap, and the number of pairwise order swaps between strict and code_l2 out of 66 pairs.
- code_l2_optcount minus code_l2 per model.
- Per-stage correct counts (rows rescued by the last-letter rule and how many are correct).

## Costs

CPU only, about 6 minutes estimated for 25 files (14 s per file in the baseline), no network, no paid service. Run through `python3 -m prt heavy`.

## Rerun tolerance

A clean rerun must reproduce every per-model score exactly (deterministic seed, same inputs); the primary difference must match to 1e-9 points.

## Failure handling

- Seal check fails or `results/primary/` exists: the runner stops. A correction goes in AMENDMENT-1.md with a new run directory; failed attempts and their logs are kept.
- A file fails to load: it is excluded and reported; the analysis runs on the rest if each group keeps at least 8 models, otherwise the verdict is inconclusive.
- Mechanism check fails: the primary verdict is still reported, with the attribution to format adherence withdrawn.

## Validation scope

Validates only the extraction-stage accounting of the released outputs at commit f418b116. It does not regenerate any output, does not test other prompts or shot counts, and says nothing about API models (they used a different harness and are outside the cohort).

## Unrun

- Primary run: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/run_primary.py`
- Clean rerun into a fresh directory: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/run_primary.py ./results/rerun-primary`
- Novelty search of later work on MMLU-Pro answer extraction (skipped at quick depth).
