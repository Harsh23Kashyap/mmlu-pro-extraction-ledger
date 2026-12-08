# scripts

- `run_baseline.py`: scores the 3-model development slice with the paper's rule and writes `results/baseline/`.
- `run_primary.py [output folder]`: checks the seal, refuses to overwrite, scores the 25 cohort files and writes `scores.json` and `analysis.json`. Took 2,480 s here.
