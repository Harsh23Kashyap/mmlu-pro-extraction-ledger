# Amendment 1: primary run timed out in the receipt wrapper

Date: 2026-12-05. Written after attempt 1, before attempt 2. Sealed files are unchanged.

## What happened

Attempt 1 ran `scripts/run_primary.py` (default output `results/primary/`) inside `prt.integrity.run_with_receipt` with `timeout=3000`. The 3000 s limit was set by the experimenter in the wrapper call; PROTOCOL.md sets no limit. The run reached the limit and was killed:

- Receipt: `results/primary-receipt.json.gz` (timed_out true, returncode null, 3000.03 s).
- Progress: `results/primary/progress.jsonl`, 18 of 25 cohort models finished; Llama-3.1-8B-Instruct was in progress. No scores.json or analysis.json was written.
- Cause of the slow models: on rows where regex 1 fails, the sealed patterns `.*[aA]nswer:` and the last-letter lookahead are quadratic in line length. In Llama-3.1-8B, 775 of 12,032 rows reach them, with single lines up to 15,003 characters. Llama-3.1-70B took 413 s and Llama-3.1-8B about 1,200 s, against about 25 s for most files. Up to 4 heavy jobs from other work shared the machine.

Attempt 1 is kept as is and is not used for any result.

## Change

Only the wrapper timeout changes: attempt 2 uses `timeout=21600` (6 hours). Same sealed runner, same cohort, same rules, seeds and analysis. The output goes to a new run directory, `results/primary-2/`, passed as the runner's documented argument, with its own receipt `results/primary-2-receipt.json.gz`.

## Effect on the protocol

None on the question, cohort, methods, endpoint or verdict rule. The cost estimate in PROTOCOL.md (about 6 minutes) was wrong by more than a factor of 8; this is a cost error, not a method change.
