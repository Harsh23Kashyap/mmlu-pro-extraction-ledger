# Data and licenses

| Item | Source | Version | License | In this package |
|---|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/) | this study | 2026-12-05 | MIT, see LICENSE | yes |
| MMLU-Pro code and released per-question predictions | https://github.com/TIGER-AI-Lab/MMLU-Pro | commit f418b116db00b065c2aea046518d8fcf74d39872 | Apache-2.0 | no; read from a local clone, sha256 of each used file in environment/inputs.sha256 |
| MMLU-Pro dataset | https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro | revision b189ec765aa7ed75c8acfea42df31fdae71f97be | MIT | no; not downloaded |
| MMLU-Pro paper | https://arxiv.org/abs/2406.01574 | v6 | arXiv non-exclusive distribution license | no; cited only |
| Derived results (results/) | computed here from the released predictions | 2026-12-05 | MIT, with the Apache-2.0 notice for the upstream predictions | yes; aggregate scores and counts, no completion text |

The site shows per-model counts and accuracies only. It shows no model completion text, so no redaction was needed.
