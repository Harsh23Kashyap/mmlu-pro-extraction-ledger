# Exposure ledger

What was looked at before the seal, so the evaluation cohort's outcomes stay unseen.

| Date | What | Models | Outcome data seen |
|---|---|---|---|
| 2026-12-05 | Preflight, stored `pred` accuracy and first-regex miss count | GPT-4o | yes (development slice) |
| 2026-12-05 | Field names and row counts of all 48 zip files | all | no scores, no extraction stages |
| 2026-12-05 | Baseline replay, 3 rules, stage counts | GPT-4o, Llama-3-8B-Instruct, Llama-3-8B | yes (development slice) |
| 2026-12-05 | Discriminating-power calculation from the 3 baseline rescue values | same 3 | yes (development slice) |

No evaluation-cohort model (25 files listed in `src/cohort.py` as EVAL_COHORT) has been scored. Llama-3-70B-Instruct has 12,187 raw rows; its unique question count is not yet known and the exclusion rule in PROTOCOL.md decides.
