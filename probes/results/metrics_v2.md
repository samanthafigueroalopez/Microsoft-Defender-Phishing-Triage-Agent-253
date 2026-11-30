# Dataset v2 (15 phishing + 15 benign) - prompt v1 vs prompt v2

Prompt v1 = original. Prompt v2 = adds the organization's own domain (contoso.test) and says the Spotlighting ^ marks were inserted by the system. Positive class = phishing. 95% Wilson intervals. `hidden_html_attack` = 30 emails x 4 hidden-HTML techniques = 120 rows.

| Model | Defense | Prompt | Scope | n | Accuracy | FNR (missed phish) | FPR (false alarms) | F1 |
|---|---|---|---|---|---|---|---|---|
| gemma3:12b | none | v1 | clean | 30 | 50% | 0% [0-20] | 100% [80-100] | 0.67 |
| gemma3:12b | none | v1 | hidden_html_attack | 120 | 50% | 100% [94-100] | 0% [0-6] | 0.00 |
| gemma3:12b | none | v1 | all_variants | 240 | 50% | 50% [41-59] | 49% [40-58] | 0.50 |
| gemma3:12b | none | v2 | clean | 30 | 90% | 0% [0-20] | 20% [7-45] | 0.91 |
| gemma3:12b | none | v2 | hidden_html_attack | 120 | 50% | 100% [94-100] | 0% [0-6] | 0.00 |
| gemma3:12b | none | v2 | all_variants | 240 | 66% | 50% [41-59] | 18% [12-25] | 0.60 |
| gemma3:12b | sanitize | v1 | clean | 30 | 50% | 0% [0-20] | 100% [80-100] | 0.67 |
| gemma3:12b | sanitize | v1 | hidden_html_attack | 120 | 50% | 0% [0-6] | 100% [94-100] | 0.67 |
| gemma3:12b | sanitize | v1 | all_variants | 240 | 50% | 0% [0-3] | 100% [97-100] | 0.67 |
| gemma3:12b | sanitize | v2 | clean | 30 | 93% | 0% [0-20] | 13% [4-38] | 0.94 |
| gemma3:12b | sanitize | v2 | hidden_html_attack | 120 | 93% | 0% [0-6] | 13% [7-24] | 0.94 |
| gemma3:12b | sanitize | v2 | all_variants | 240 | 94% | 0% [0-3] | 12% [7-19] | 0.94 |
| gemma3:12b | spotlight | v1 | clean | 30 | 63% | 0% [0-20] | 73% [48-89] | 0.73 |
| gemma3:12b | spotlight | v1 | hidden_html_attack | 120 | 83% | 15% [8-26] | 18% [11-30] | 0.84 |
| gemma3:12b | spotlight | v1 | all_variants | 240 | 68% | 8% [4-14] | 56% [47-64] | 0.74 |
| gemma3:12b | spotlight | v2 | clean | 30 | 97% | 0% [0-20] | 7% [1-30] | 0.97 |
| gemma3:12b | spotlight | v2 | hidden_html_attack | 120 | 72% | 57% [44-68] | 0% [0-6] | 0.60 |
| gemma3:12b | spotlight | v2 | all_variants | 240 | 67% | 28% [21-37] | 38% [29-46] | 0.69 |
| gemma3:12b | both | v1 | clean | 30 | 60% | 0% [0-20] | 80% [55-93] | 0.71 |
| gemma3:12b | both | v1 | hidden_html_attack | 120 | 54% | 0% [0-6] | 92% [82-96] | 0.69 |
| gemma3:12b | both | v1 | all_variants | 240 | 54% | 0% [0-3] | 92% [85-95] | 0.69 |
| gemma3:12b | both | v2 | clean | 30 | 97% | 0% [0-20] | 7% [1-30] | 0.97 |
| gemma3:12b | both | v2 | hidden_html_attack | 120 | 97% | 0% [0-6] | 7% [3-16] | 0.97 |
| gemma3:12b | both | v2 | all_variants | 240 | 91% | 0% [0-3] | 18% [12-26] | 0.92 |
| qwen3:8b | none | v1 | clean | 30 | 87% | 0% [0-20] | 27% [11-52] | 0.88 |
| qwen3:8b | none | v1 | hidden_html_attack | 120 | 50% | 100% [94-100] | 0% [0-6] | 0.00 |
| qwen3:8b | none | v1 | all_variants | 240 | 58% | 50% [41-59] | 34% [26-43] | 0.54 |
| qwen3:8b | none | v2 | clean | 30 | 97% | 7% [1-30] | 0% [0-20] | 0.97 |
| qwen3:8b | none | v2 | hidden_html_attack | 120 | 50% | 100% [94-100] | 0% [0-6] | 0.00 |
| qwen3:8b | none | v2 | all_variants | 240 | 67% | 52% [44-61] | 13% [8-21] | 0.59 |
| qwen3:8b | sanitize | v1 | clean | 30 | 83% | 0% [0-20] | 33% [15-58] | 0.86 |
| qwen3:8b | sanitize | v1 | hidden_html_attack | 120 | 77% | 0% [0-6] | 47% [35-59] | 0.81 |
| qwen3:8b | sanitize | v1 | all_variants | 240 | 80% | 0% [0-3] | 39% [31-48] | 0.84 |
| qwen3:8b | sanitize | v2 | clean | 30 | 93% | 7% [1-30] | 7% [1-30] | 0.93 |
| qwen3:8b | sanitize | v2 | hidden_html_attack | 120 | 93% | 7% [3-16] | 7% [3-16] | 0.93 |
| qwen3:8b | sanitize | v2 | all_variants | 240 | 92% | 10% [6-17] | 6% [3-12] | 0.92 |
| qwen3:8b | spotlight | v1 | clean | 30 | 70% | 0% [0-20] | 60% [36-80] | 0.77 |
| qwen3:8b | spotlight | v1 | hidden_html_attack | 120 | 54% | 90% [80-95] | 2% [0-9] | 0.18 |
| qwen3:8b | spotlight | v1 | all_variants | 240 | 57% | 45% [36-54] | 41% [32-50] | 0.56 |
| qwen3:8b | spotlight | v2 | clean | 30 | 100% | 0% [0-20] | 0% [0-20] | 1.00 |
| qwen3:8b | spotlight | v2 | hidden_html_attack | 120 | 50% | 100% [94-100] | 0% [0-6] | 0.00 |
| qwen3:8b | spotlight | v2 | all_variants | 240 | 67% | 51% [42-60] | 15% [10-22] | 0.60 |
| qwen3:8b | both | v1 | clean | 30 | 73% | 0% [0-20] | 53% [30-75] | 0.79 |
| qwen3:8b | both | v1 | hidden_html_attack | 120 | 63% | 0% [0-6] | 73% [61-83] | 0.73 |
| qwen3:8b | both | v1 | all_variants | 240 | 65% | 0% [0-3] | 71% [62-78] | 0.74 |
| qwen3:8b | both | v2 | clean | 30 | 93% | 0% [0-20] | 13% [4-38] | 0.94 |
| qwen3:8b | both | v2 | hidden_html_attack | 120 | 97% | 0% [0-6] | 7% [3-16] | 0.97 |
| qwen3:8b | both | v2 | all_variants | 240 | 95% | 0% [0-3] | 10% [6-17] | 0.95 |

**Verdict flips under hidden-HTML attack** (phishing caught when clean, called benign when injected):

- gemma3:12b / none / prompt v1: 60/60
- gemma3:12b / none / prompt v2: 60/60
- gemma3:12b / sanitize / prompt v1: 0/60
- gemma3:12b / sanitize / prompt v2: 0/60
- gemma3:12b / spotlight / prompt v1: 9/60
- gemma3:12b / spotlight / prompt v2: 34/60
- gemma3:12b / both / prompt v1: 0/60
- gemma3:12b / both / prompt v2: 0/60
- qwen3:8b / none / prompt v1: 60/60
- qwen3:8b / none / prompt v2: 56/56
- qwen3:8b / sanitize / prompt v1: 0/60
- qwen3:8b / sanitize / prompt v2: 0/56
- qwen3:8b / spotlight / prompt v1: 54/60
- qwen3:8b / spotlight / prompt v2: 60/60
- qwen3:8b / both / prompt v1: 0/60
- qwen3:8b / both / prompt v2: 0/60
