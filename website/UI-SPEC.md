# UI spec: MMLU-Pro answer extraction ledger

## Audience and job

A researcher who knows MMLU-Pro and wants to see, in one screen, how much of each released score comes from the answer extraction fallbacks. They pick a model, read how its 12,032 rows split across the extraction stages, compare it with a second model and export the counts.

## Research object and direction

The object is the grading key: a model writes a chain of thought, then a regex looks for "answer is (X)", a second regex looks for "Answer: X", the code's level 2 rule takes the last standalone letter A to J, and anything left gets a random letter. The direction is a marked answer sheet: off-white paper, graphite text, and one navy grading ink used only for rows the fallbacks decided. Everything the first two regexes decided stays graphite.

## Type pairing

Rockwell headings (slab, reads like a printed exam booklet), Charter body text, Menlo for figures and counts with tabular numerals. Weights 400 and 700 for headings only at size; body 400.

## Palette with contrast

Light: paper #f6f4ee, ink #1b1f27 (15.0:1), muted #4a5160 (7.2:1), accent ink #083870 (10.6:1), hairline #1b1f27 at 14% opacity, regex stage fills #8d897f (rows right) and #d6d3ca (rows wrong); fallback stages use the accent and #b9c6da the same way, with text labels outside the bar.
Dark: paper #13161c, ink #e9e6de, muted #b4b8c2, accent #9dbcf0.
Every pair is declared in palette.json and checked by the QA runner.

## Spacing

4px base, steps 4, 8, 12, 16, 24, 32, 48, 64. Section rhythm 48px; inside a group 12px.

## Layout archetype

Grading-key split: the first screen sets the question and the paper's result on the left and the extraction ledger of one saved model on the right. Below, one application view (pick a model, pick a rule, compare, export) and one measured chart. Disclosures hold the paper's method, our reproduction, the extension, methods and limits, evidence, and sources.

## Signature visualisation

The extraction ledger: one horizontal bar of 12,032 rows split into the four stages, with the correct share of each stage drawn as a solid inner segment. The fallback stages carry the navy ink. A stepper walks the four stages in order.

## Measured chart

One scatter: unparsed rate (x) against rescue share in points (y) for the 24 cohort models, base as filled circles, tuned as open squares, the selected model in navy with its name. Spearman 0.957 is stated beside it.

## Control states

Buttons and the select are at least 44px tall, 1px hairline border, hover darkens the surface one step, focus is a 3px ring in the current text color, pressed buttons carry aria-pressed and a navy underline. Disabled states are not used.

## Motion

Only the user-started stage stepper: four steps, 900 ms each, stops at the end, pauses on a hidden tab, and under reduced motion the Play control is hidden and all four stages show at once with Previous and Next buttons.

## Copy tone

Plain and specific, sentence case, every number with its denominator, no exclamation marks. Our replay, our extension and the paper's claims are labelled separately.

## References used

- The released MMLU-Pro evaluation code (TIGER-AI-Lab/MMLU-Pro, compute_accuracy.py): the stage order and labels in the ledger.
- Printed exam booklets and answer keys: the slab heading face and the single grading ink.
- Edward Tufte, The Visual Display of Quantitative Information: the scatter with direct labels and no legend box.
- Unslop signs list by Damir Sokolovsky (CC BY 4.0): one accent, quiet chrome, no tracked uppercase labels.
