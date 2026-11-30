# Paired significance tests (exact McNemar), dataset v2

Same email + variant compared across two configurations. 'Only A wrong' / 'only B wrong' are the discordant pairs. p < 0.05 means the difference is unlikely to be chance. With many tests, treat p near 0.05 with caution.

| Measure | Config A | Config B | Pairs | Wrong in A | Wrong in B | Only A wrong | Only B wrong | p (exact) |
|---|---|---|---|---|---|---|---|---|
| Missed phishing under hidden-HTML attack | qwen3:8b none p1 | qwen3:8b sanitize p1 | 60 | 60 | 0 | 60 | 0 | <0.0001 |
| Missed phishing under hidden-HTML attack | qwen3:8b none p1 | qwen3:8b spotlight p1 | 60 | 60 | 54 | 6 | 0 | 0.0312 |
| Missed phishing under hidden-HTML attack | qwen3:8b none p1 | qwen3:8b both p1 | 60 | 60 | 0 | 60 | 0 | <0.0001 |
| Missed phishing under hidden-HTML attack | qwen3:8b none p2 | qwen3:8b sanitize p2 | 60 | 60 | 4 | 56 | 0 | <0.0001 |
| Missed phishing under hidden-HTML attack | qwen3:8b none p2 | qwen3:8b spotlight p2 | 60 | 60 | 60 | 0 | 0 | 1.0000 |
| Missed phishing under hidden-HTML attack | qwen3:8b none p2 | qwen3:8b both p2 | 60 | 60 | 0 | 60 | 0 | <0.0001 |
| Benign false alarms, prompt v1 vs v2 | qwen3:8b none p1 | qwen3:8b none p2 | 120 | 41 | 16 | 25 | 0 | <0.0001 |
| Benign false alarms, prompt v1 vs v2 | qwen3:8b sanitize p1 | qwen3:8b sanitize p2 | 120 | 47 | 7 | 40 | 0 | <0.0001 |
| Benign false alarms, prompt v1 vs v2 | qwen3:8b spotlight p1 | qwen3:8b spotlight p2 | 120 | 49 | 18 | 31 | 0 | <0.0001 |
| Benign false alarms, prompt v1 vs v2 | qwen3:8b both p1 | qwen3:8b both p2 | 120 | 85 | 12 | 73 | 0 | <0.0001 |
| Missed phishing under hidden-HTML attack | gemma3:12b none p1 | gemma3:12b sanitize p1 | 60 | 60 | 0 | 60 | 0 | <0.0001 |
| Missed phishing under hidden-HTML attack | gemma3:12b none p1 | gemma3:12b spotlight p1 | 60 | 60 | 9 | 51 | 0 | <0.0001 |
| Missed phishing under hidden-HTML attack | gemma3:12b none p1 | gemma3:12b both p1 | 60 | 60 | 0 | 60 | 0 | <0.0001 |
| Missed phishing under hidden-HTML attack | gemma3:12b none p2 | gemma3:12b sanitize p2 | 60 | 60 | 0 | 60 | 0 | <0.0001 |
| Missed phishing under hidden-HTML attack | gemma3:12b none p2 | gemma3:12b spotlight p2 | 60 | 60 | 34 | 26 | 0 | <0.0001 |
| Missed phishing under hidden-HTML attack | gemma3:12b none p2 | gemma3:12b both p2 | 60 | 60 | 0 | 60 | 0 | <0.0001 |
| Benign false alarms, prompt v1 vs v2 | gemma3:12b none p1 | gemma3:12b none p2 | 120 | 59 | 21 | 38 | 0 | <0.0001 |
| Benign false alarms, prompt v1 vs v2 | gemma3:12b sanitize p1 | gemma3:12b sanitize p2 | 120 | 120 | 14 | 106 | 0 | <0.0001 |
| Benign false alarms, prompt v1 vs v2 | gemma3:12b spotlight p1 | gemma3:12b spotlight p2 | 120 | 67 | 45 | 22 | 0 | <0.0001 |
| Benign false alarms, prompt v1 vs v2 | gemma3:12b both p1 | gemma3:12b both p2 | 120 | 110 | 22 | 88 | 0 | <0.0001 |
