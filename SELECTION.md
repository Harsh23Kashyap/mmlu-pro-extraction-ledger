# Paper selection

Checked 2026-12-05. Speed-first rule: at most 2 candidates, take the first that passes the gate. Candidate 1 passed, so the search stopped.

## Candidate 1: MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark

- Venue and year: NeurIPS 2024 Datasets and Benchmarks Track (Spotlight), per the arXiv comment on v6.
- Open access: https://arxiv.org/abs/2406.01574 (v6).
- Authors (17): Yubo Wang, Xueguang Ma, Ge Zhang, Yuansheng Ni, Abhranil Chandra, Shiguang Guo, Weiming Ren, Aaran Arulraj, Xuan He, Ziyan Jiang, Tianle Li, Max Ku, Kai Wang, Alex Zhuang, Rongqi Fan, Xiang Yue, Wenhu Chen. Wenhu Chen is last author (17 of 17), marked as a core contributor and corresponding author with a uwaterloo.ca address. Affiliations in the paper source: 15 of 17 authors University of Waterloo, Kai Wang University of Toronto, Xiang Yue Carnegie Mellon University.
- Code: https://github.com/TIGER-AI-Lab/MMLU-Pro, commit f418b116db00b065c2aea046518d8fcf74d39872, LICENSE file read: Apache License 2.0.
- Data: Hugging Face dataset TIGER-Lab/MMLU-Pro, revision b189ec765aa7ed75c8acfea42df31fdae71f97be, card license MIT (the paper's appendix A.5 also states MIT). 12,032 test questions.
- Released model predictions: the repo's eval_results/ folder holds 48 zipped prediction files (200 MB of zips, kept in the shared cache), each with the question, gold answer, the model's full CoT response and the stored prediction.

### Feasibility gate

- Authorship: pass (last and corresponding author, Waterloo affiliation at the time).
- Access: pass (arXiv PDF and LaTeX source).
- Artifact: pass (Apache-2.0 scoring script compute_accuracy.py, 77 lines, pure Python standard library).
- Data: pass (MIT dataset and released predictions, no login).
- Compute fit: pass. The primary experiment re-scores released predictions; no LLM generation, no GPU, no paid API. A preflight on one file (GPT-4o, 12,032 rows) ran in seconds on this laptop.
- Scale: full scale. All 12,032 questions and every released model file fit on a CPU; the planned run plus clean rerun is estimated well under 15 minutes.

### Substance scores

- Scientific value 22 of 30: the leaderboard and the Table 2 accuracies depend on regex answer extraction with a random-letter fallback; how much of each score comes from extraction and the fallback is a real question for anyone ranking models.
- Centrality 22 of 25: MMLU-Pro is the first benchmark his site lists.
- Headroom 15 of 20: preflight already shows a gap (stored GPT-4o predictions give 72.07% against 72.6% in Table 2, with 571 of 12,032 responses not matched by the first regex).
- Scale invariance 14 of 15: no downscaling needed.
- Application and fit 8 of 10: matches the field hint (scoring checks on released MMLU-Pro predictions).
- Total 81 of 100.

## Candidate 2: TabFact: A Large-scale Dataset for Table-based Fact Verification

- Venue and year: ICLR 2020. https://arxiv.org/abs/1909.02164
- Authors (8): Wenhu Chen (first author), Hongmin Wang, Jianshu Chen, Yunkai Zhang, Hong Wang, Shiyang Li, Xiyou Zhou, William Yang Wang. Affiliations not checked further because candidate 1 already passed.
- Code: https://github.com/wenhuchen/Table-Fact-Checking, LICENSE file read: MIT License (copyright 2019 wenhu chen).
- Gate: not evaluated; skipped under the speed-first rule after candidate 1 passed. Scores: not assigned.

## Chosen paper

Chosen paper: MMLU-Pro (arXiv 2406.01574v6). It passed every gate item at full scale with Apache-2.0 code, MIT data and released per-question predictions, and its primary result (Table 2 accuracies) can be recomputed on a CPU in minutes. Caveat for the orchestrator: PROFILE.md records that the professor appears to have left Waterloo and states he is not accepting students.
