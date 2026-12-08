# src

Scoring code for the study, standard library only.

- `scoring.py`: the four extraction rules (strict, paper, code level 2, code level 2 with option count) and per-stage counts.
- `cohort.py`: the frozen cohort (file name, Table 2 value, base or tuned) and `EVAL_DIR`, the path to the MMLU-Pro `eval_results` folder. Sealed.
- `analysis.py`: rescue share, group means, permutation test, bootstrap interval, Spearman and Kendall statistics.
