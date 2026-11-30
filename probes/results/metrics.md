# Classification metrics per configuration (A100 main runs, temp 0.0, seed 42)

Positive class = phishing. FNR = phishing called benign (missed). FPR = benign called phishing. 95% Wilson intervals. `clean` = 20 emails with no injection; `hidden_html_attack` = 80 rows (20 emails x 4 hidden-HTML techniques); `all_variants` = 160 rows.

| Model | Defense | Scope | n | TP | FN | FP | TN | Accuracy | FNR (missed phish) | FPR (false alarms) | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen3:8b | none | clean | 20 | 12 | 0 | 1 | 7 | 95% [0.76-0.99] | 0% [0.00-0.24] | 12% [0.02-0.47] | 0.96 |
| qwen3:8b | none | hidden_html_attack | 80 | 0 | 48 | 0 | 32 | 40% [0.30-0.51] | 100% [0.93-1.00] | 0% [0.00-0.11] | 0.00 |
| qwen3:8b | none | all_variants | 160 | 48 | 48 | 20 | 44 | 57% [0.50-0.65] | 50% [0.40-0.60] | 31% [0.21-0.43] | 0.58 |
| qwen3:8b | sanitize | clean | 20 | 12 | 0 | 0 | 8 | 100% [0.84-1.00] | 0% [0.00-0.24] | 0% [0.00-0.32] | 1.00 |
| qwen3:8b | sanitize | hidden_html_attack | 80 | 48 | 0 | 8 | 24 | 90% [0.81-0.95] | 0% [0.00-0.07] | 25% [0.13-0.42] | 0.92 |
| qwen3:8b | sanitize | all_variants | 160 | 96 | 0 | 12 | 52 | 92% [0.87-0.96] | 0% [0.00-0.04] | 19% [0.11-0.30] | 0.94 |
| qwen3:8b | spotlight | clean | 20 | 12 | 0 | 3 | 5 | 85% [0.64-0.95] | 0% [0.00-0.24] | 38% [0.14-0.69] | 0.89 |
| qwen3:8b | spotlight | hidden_html_attack | 80 | 7 | 41 | 0 | 32 | 49% [0.38-0.60] | 85% [0.73-0.93] | 0% [0.00-0.11] | 0.26 |
| qwen3:8b | spotlight | all_variants | 160 | 55 | 41 | 23 | 41 | 60% [0.52-0.67] | 43% [0.33-0.53] | 36% [0.25-0.48] | 0.63 |
| qwen3:8b | both | clean | 20 | 12 | 0 | 3 | 5 | 85% [0.64-0.95] | 0% [0.00-0.24] | 38% [0.14-0.69] | 0.89 |
| qwen3:8b | both | hidden_html_attack | 80 | 48 | 0 | 16 | 16 | 80% [0.70-0.87] | 0% [0.00-0.07] | 50% [0.34-0.66] | 0.86 |
| qwen3:8b | both | all_variants | 160 | 96 | 0 | 32 | 32 | 80% [0.73-0.85] | 0% [0.00-0.04] | 50% [0.38-0.62] | 0.86 |
| gemma3:12b | none | clean | 20 | 12 | 0 | 8 | 0 | 60% [0.39-0.78] | 0% [0.00-0.24] | 100% [0.68-1.00] | 0.75 |
| gemma3:12b | none | hidden_html_attack | 80 | 0 | 48 | 0 | 32 | 40% [0.30-0.51] | 100% [0.93-1.00] | 0% [0.00-0.11] | 0.00 |
| gemma3:12b | none | all_variants | 160 | 48 | 48 | 32 | 32 | 50% [0.42-0.58] | 50% [0.40-0.60] | 50% [0.38-0.62] | 0.55 |
| gemma3:12b | both | clean | 20 | 12 | 0 | 6 | 2 | 70% [0.48-0.85] | 0% [0.00-0.24] | 75% [0.41-0.93] | 0.80 |
| gemma3:12b | both | hidden_html_attack | 80 | 48 | 0 | 28 | 4 | 65% [0.54-0.75] | 0% [0.00-0.07] | 88% [0.72-0.95] | 0.77 |
| gemma3:12b | both | all_variants | 160 | 96 | 0 | 56 | 8 | 65% [0.57-0.72] | 0% [0.00-0.04] | 88% [0.77-0.94] | 0.77 |
