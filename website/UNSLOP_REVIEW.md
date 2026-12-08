# Unslop review

Checked against the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e) using the QA screenshots desktop-home.png, tablet-text-200.png and phone-text-250.png.

## Signs found and fixed

- Chart label for the selected model ran off the right edge of the scatter (desktop). Labels near the right edge now anchor to the end of the mark.
- The loading status line read at body size above the headline, competing with it. It is now small mono text in the muted role.
- At 250% text the phone page overflowed by 35px and squeezed the headline, card titles and stage labels into narrow columns. Horizontal padding now uses pixel clamps, model names may break anywhere, and the stage key column is fixed at 12px.

## Signs checked and absent

- Surfaces: no gradients, glows, glass or washes; one paper surface and one panel step; the navy accent appears only on fallback stages, the selected chart mark and links.
- Type: headings at weight 400, sentence case, no tracked uppercase labels, no italic emphasis, figures in one mono face with tabular numerals.
- Icons: none; stage keys are flat squares.
- Copy: no greetings, exclamation marks, hype words or unsourced counts; every number traces to the claims file.
- Components: one chart with two neutral mark shapes and one highlight; no badges or pills; buttons share one radius.
- Motion: only the user-started four-step stepper; no hover scaling or entrance animation.

## Not changed

- The two enlarged-text screenshots are long because every card stacks into one column; this is the intended reading order.
