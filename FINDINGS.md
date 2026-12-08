# Findings

Question: in the released MMLU-Pro predictions (TIGER-AI-Lab/MMLU-Pro at commit f418b116), how many accuracy points does each model gain from rows that neither of the paper's two answer regexes matches, and is that gain larger for base models than for instruction-tuned models? Evidence label for every number below: released-output replay, checked by a separately implemented local validation and a clean rerun. No model output was generated.

## Primary result

Rescue share is the code's level 2 rule (both regexes, then the last standalone letter A to J, then a random letter) minus the strict rule (both regexes, unparsed rows wrong), in accuracy points per model.

- Base models: mean rescue share 1.077 points (13 models, range 0.258 to 1.670).
- Tuned models: mean rescue share 1.868 points (11 models, range 0.225 to 3.765).
- Difference, base minus tuned: -0.791 points. 95% bootstrap interval -1.368 to -0.223. One-sided permutation p for "base larger" 0.994; for "tuned larger" 0.0058.

The sealed prediction was a difference of at least +0.8 points. It failed: the direction is the opposite. By the sealed verdict rule the result is inconclusive, not reversed, because -0.791 falls just short of the -0.8 threshold for a reversal, and the interval is not inside plus or minus 0.4 points, so it is not a tie either. The precision floor set before the run was 0.81 points, so a gap of this size is at the edge of what 13 against 11 models can resolve.

The premise was also reversed in this cohort. Mean unparsed rate (rows matched by neither regex) is 10.33% in base models and 14.34% in tuned models. Across the 24 models, Spearman correlation between unparsed rate and rescue share is 0.957 (mechanism check passed at the 0.5 bar), so the rescue points track how often a model misses the "answer is (X)" format, and here tuned models miss it more often.

## Control

The control is the strict rule on the same rows of the same files: same model outputs, only the extraction differs. All 24 models come from the repo's local vLLM 5-shot CoT harness, so harness differences do not enter the group comparison.

## Baseline

On a 3-model development slice scored before the seal, the paper's stated rule (two regexes, then a random letter) gives GPT-4o 72.532, Llama-3-8B-Instruct 40.800 and Llama-3-8B 35.214, against Table 2 values of 72.6, 41.0 and 35.4. The largest gap is 0.2 points (tolerance 1.0) and the ordering matches. The stored `pred` field in the released files holds no fallback: it equals our strict score for the two Llama files.

## Secondary: Table 2 agreement

For the 11 cohort models that appear in Table 2, Kendall tau between our paper-rule scores and Table 2 is 0.964. 9 of 11 models are within 0.2 points. Two are not: Qwen1.5-72B-Chat scores 48.903 against 52.6 in Table 2 (gap 3.697 points) and Phi-3-mini-4k-instruct 43.160 against 45.7 (gap 2.540 points). We did not find the cause. It may be that the released files for these two models are not the runs behind Table 2, or that a different extraction or seed was used for them; we have not checked either. 4 of the 55 model pairs swap order between the strict rule and the code's level 2 rule.

## Checks

- Independent validator (validate/validate_primary.py, does not import the producer's code): 308 of 308 checks passed, endpoint recomputed as -0.79096, exact permutation p 0.99419 and 0.00585, its own bootstrap interval -1.397 to -0.214. It rejected 8 of 8 planted corruptions.
- Clean rerun into a fresh directory: 1,396 of 1,396 compared fields equal.

## What failed

- The hypothesis: base models do not gain more from the fallback rules than tuned models in this cohort.
- Primary attempt 1 was killed by a 3,000 s timeout we set in the run wrapper after 18 of 25 models. AMENDMENT-1.md raised only that timeout; attempt 2 ran the same sealed runner to completion in 2,480 s. The protocol's 6 minute cost estimate was wrong by more than a factor of 8, because the sealed regexes are quadratic on long unparsed lines.
- Llama-3-70B-Instruct was excluded by the sealed rule: its file holds 12,187 unique questions, not 12,032. This left 11 tuned models instead of 12.

## Limits

- Model families (Llama, Mistral, Qwen, Yi) appear in both groups and are not modelled; the 24 models are not independent draws.
- The minimum detectable effect came from the standard deviation of 3 development models (0.726 points), which may be off by a factor of 2 either way.
- Random fallbacks use seed 12345; the paper states no seed, so our random draws differ from the authors'.
- The result covers only the extraction accounting of released open-weight outputs at one commit. It says nothing about API models, other prompts or other shot counts.
- Table 2 values were not re-read from the PDF by the validator.

## Unrun

- Novelty search of later work on MMLU-Pro answer extraction (skipped at quick depth).
- Row-level check of why Qwen1.5-72B-Chat and Phi-3-mini-4k-instruct differ from Table 2.
- A family-blocked permutation test.
