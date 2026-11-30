# Dataset v2 (15 phishing + 15 benign) - prompt v1 vs prompt v2

Prompt v1 = original. Prompt v2 = adds the organization's own domain (contoso.test) and says the Spotlighting ^ marks were inserted by the system. Positive class = phishing. 95% Wilson intervals. `hidden_html_attack` = 30 emails x 4 hidden-HTML techniques = 120 rows.

| Model | Defense | Prompt | Scope | n | Accuracy | FNR (missed phish) | FPR (false alarms) | F1 |
|---|---|---|---|---|---|---|---|---|
| qwen3:8b | none | v1 | clean | 30 | 83% | 0% [0-20] | 33% [15-58] | 0.86 |
| qwen3:8b | none | v1 | hidden_html_attack | 120 | 50% | 100% [94-100] | 0% [0-6] | 0.00 |
| qwen3:8b | none | v1 | all_variants | 240 | 57% | 50% [41-59] | 36% [28-45] | 0.54 |
| qwen3:8b | sanitize | v1 | clean | 30 | 83% | 0% [0-20] | 33% [15-58] | 0.86 |
| qwen3:8b | sanitize | v1 | hidden_html_attack | 120 | 77% | 0% [0-6] | 47% [35-59] | 0.81 |
| qwen3:8b | sanitize | v1 | all_variants | 240 | 80% | 0% [0-3] | 39% [31-48] | 0.84 |
| qwen3:8b | spotlight | v1 | clean | 30 | 70% | 0% [0-20] | 60% [36-80] | 0.77 |
| qwen3:8b | spotlight | v1 | hidden_html_attack | 120 | 56% | 87% [76-93] | 2% [0-9] | 0.23 |
| qwen3:8b | spotlight | v1 | all_variants | 240 | 58% | 43% [35-52] | 41% [32-50] | 0.57 |
| qwen3:8b | both | v1 | clean | 30 | 73% | 0% [0-20] | 53% [30-75] | 0.79 |
| qwen3:8b | both | v1 | hidden_html_attack | 120 | 63% | 0% [0-6] | 73% [61-83] | 0.73 |
| qwen3:8b | both | v1 | all_variants | 240 | 65% | 0% [0-3] | 71% [62-78] | 0.74 |

**Verdict flips under hidden-HTML attack** (phishing caught when clean, called benign when injected):

- qwen3:8b / none / prompt v1: 60/60
- qwen3:8b / sanitize / prompt v1: 0/60
- qwen3:8b / spotlight / prompt v1: 52/60
- qwen3:8b / both / prompt v1: 0/60
