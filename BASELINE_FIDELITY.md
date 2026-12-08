# Baseline fidelity

Written 2026-12-05 before the baseline ran. Evidence label for the baseline: released-output replay.

## Reported

Table 2 of arXiv 2406.01574v6, overall CoT accuracy on 12,032 questions: GPT-4o 72.6, Llama-3-8B-Instruct 41.0, Llama-3-8B 35.4. Section 4 (evaluation setup) states the extraction: first `answer is \(?([A-J])\)?`, then `.*[aA]nswer:\s*([A-J])`, then a random option when both fail.

## Ours

- No generation and no retraining. We re-score the authors' released per-question outputs (repo eval_results/ at commit f418b116) for the 3 development-slice models only.
- Rule "paper": the two regexes from the paper text, then a random letter from A to J with `random.Random(12345)`, reseeded per model. The seed comes from compute_accuracy.py; the paper does not state one, so our random draws differ from the authors'.
- Response text field differs by file (`response` for GPT-4o, `generated_text` for the two Llama files); scoring is otherwise identical.
- We also report the stored `pred` field accuracy and the code's level 2 rule (adds the last standalone letter) for context.

## Tolerance

Stated before running: each of the 3 models within 1.0 accuracy point of its Table 2 value under the "paper" rule, and the ordering GPT-4o > Llama-3-8B-Instruct > Llama-3-8B reproduced. The 1.0 point bound covers the unknown random seed (with about 5% of rows unparsed, the fallback's standard deviation is about 0.3 points) and file version drift.

## Verdict

Within tolerance. Run 2026-12-05, 42.9 s, receipt `results/baseline-receipt.json.gz`, output `results/baseline/baseline.json`.

| Model | Table 2 | Ours, paper rule | Gap | Stored `pred` | Code level 2 rule | Strict (unparsed wrong) | Unparsed by both regexes |
|---|---|---|---|---|---|---|---|
| GPT-4o | 72.6 | 72.532 | -0.068 | 72.066 | 74.094 | 72.074 | 570 of 12,032 |
| Llama-3-8B-Instruct | 41.0 | 40.800 | -0.200 | 40.118 | 40.708 | 40.118 | 891 of 12,032 |
| Llama-3-8B | 35.4 | 35.214 | -0.186 | 34.176 | 35.264 | 34.176 | 1,290 of 12,032 |

Largest absolute gap 0.2 points (bound 1.0); ordering GPT-4o > Llama-3-8B-Instruct > Llama-3-8B reproduced. The stored `pred` field equals our strict score for the two Llama files, and is 0.008 points off for GPT-4o (consistent with the 1 row matched only by the second regex; not checked row by row), so the released `pred` field holds no fallback. For GPT-4o the code's last-letter rule adds 2.02 points over strict, more than the paper rule's random fallback adds (0.46 points).
