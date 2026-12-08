# Ideas

## Candidates

1. Rescue share by model type: points added by rows not matched by the two regexes (code level 2 rule minus strict), compared between base and instruction-tuned open-weight models scored by the same local harness. Chosen.
2. Ranking stability: count pairwise order swaps among the Table 2 models between strict scoring and the code level 2 rule.
3. Fallback variant: random over 10 letters versus random over the question's own option count (17% of questions have fewer than 10 options, per the paper), and its effect on low-scoring models.
4. Last-letter precision: accuracy of the last-letter rule on rows it rescues, against the 10% chance rate, per model.

Candidates 2 to 4 are kept as secondary measures of candidate 1 rather than separate studies.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the MMLU-Pro paper itself (arXiv 2406.01574v6), whose GPT-4o error analysis and 24-prompt robustness study touch extraction but do not split scores by extraction stage or by model type.

## Chosen hypothesis

Base models do not reliably end with the "the answer is (X)" phrase that the 5-shot CoT examples teach, so more of their rows fall past the two regexes, and the later rules (last letter, then random) add more points to base models than to tuned ones. Prediction: the mean rescue share (code level 2 accuracy minus strict accuracy, in points) is at least 0.8 points higher in base models than in tuned models. Mechanism check: across models, the unparsed rate and the rescue share have a Spearman correlation of at least 0.5. Outcomes that can be told apart: supported (difference at least 0.8, one-sided permutation p below 0.05), reversed (difference at most -0.8, p below 0.05 on the other side), tie (95% interval inside plus or minus 0.4), inconclusive (anything else). The development slice already leans against the prediction (GPT-4o, a tuned model, has the largest rescue share of the 3, 2.02 points), so a reversed or inconclusive result is plausible.
