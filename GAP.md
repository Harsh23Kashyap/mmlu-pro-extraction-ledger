# Gap

## Demonstrated

MMLU-Pro (arXiv 2406.01574v6) builds a 12,032-question, up-to-10-option benchmark and reports in Table 2 the 5-shot CoT accuracy of 34 models (GPT-4o 72.6 down to Gemma-2B 15.9). Scores depend on answer extraction from free text: two regexes, then a random option when both fail (Section 4). The paper shows lower prompt sensitivity than MMLU over 24 prompts (about 2%, max 3.74%) and attributes 1% of 120 sampled GPT-4o errors to answer extraction. Assumption: the extraction step adds little noise to the ranking.

## Reproducible here

The authors release per-question outputs for 48 runs. Re-scoring 3 of them on this laptop reproduces Table 2 within 0.2 points (BASELINE_FIDELITY.md, released-output replay). No GPU or API is needed; every rule can be applied to every released file in minutes.

## Weakness

1. The released code (compute_accuracy.py level 2, evaluate_from_api.py) adds a third rule, the last standalone letter A to J, that the paper text does not describe. On GPT-4o this rule adds 2.02 points over strict scoring, against 0.46 points from the paper's random fallback (development slice).
2. Unparsed rates differ by model: 570, 891 and 1,290 of 12,032 rows on the 3 development models. A rule that rescues unparsed rows therefore moves models by different amounts, and the paper does not report per-model unparsed counts.
3. Two fallbacks exist in the code (random over 10 letters, random over the question's own options); the paper does not say which produced Table 2.

## Prior work

Not searched (quick depth). Within the paper, the closest check is the 120-error GPT-4o analysis (1% extraction errors) and the 24-prompt sensitivity study; neither reports the per-model share of score that comes from rows the main regexes miss.

## Outcomes

- Useful: a per-model table of how many points come from rows rescued after the two regexes, and evidence on whether that share differs between base and instruction-tuned models.
- Tie: rescue share does not differ by group (difference within plus or minus 0.4 points); extraction then shifts scores roughly uniformly and leaves the ranking alone.
- Failure: the cohort cannot resolve a difference (inconclusive verdict), or files cannot be scored consistently.
