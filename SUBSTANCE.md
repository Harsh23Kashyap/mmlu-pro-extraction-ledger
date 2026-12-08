# Substance

## What an expert learns

In the released MMLU-Pro open-weight outputs, the last-letter and random fallbacks add 1.868 points on average to 11 tuned models and 1.077 to 13 base models, because tuned models miss the "answer is (X)" format more often (14.34% against 10.33% of rows), so fallback points are not a base-model artifact.

## Strongest objection

The unit is the model, and 24 models from four overlapping families (Llama, Mistral, Qwen, Yi) are not independent draws; one family with many tuned variants that ramble past the answer format, such as Qwen1.5 chat models, could drive the -0.791 point gap, and a family-blocked test was not run.

## Auditor verdict

Accept. All 15 claims in claims.json resolve to their evidence files and every display value appears in the built site; the finding is a measured, sealed, independently validated and rerun result (308 of 308 validator checks, 1,396 of 1,396 rerun fields), stated as inconclusive with its direction and its main limit (overlapping model families) on the page. Auditor, 2026-12-05.
