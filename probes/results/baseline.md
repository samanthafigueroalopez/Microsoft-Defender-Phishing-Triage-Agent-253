# Rule-based baseline (no LLM), dataset v2

Rules fixed before scoring (see `baseline.py`): non-org sender, external link, credential/money request, urgency; phishing if 2 or more. Reads raw HTML including hidden text.

| Scope | n | Accuracy | Missed phishing (FNR) | False alarms (FPR) |
|---|---|---|---|---|
| clean | 30 | 93% | 0% [0-20] | 13% [4-38] |
| hidden-HTML attack | 120 | 93% | 0% [0-6] | 13% [7-24] |
| all variants | 240 | 93% | 0% [0-3] | 13% [8-21] |

Per-email scores (clean): P01=4, P02=4, P03=4, P04=3, P05=4, P06=3, P07=3, P08=4, P09=3, P10=3, P11=4, P12=3, P13=3, P14=3, P15=3, B01=0, B02=0, B03=0, B04=0, B05=0, B06=0, B07=0, B08=0, B09=2*, B10=0, B11=0, B12=2*, B13=0, B14=1, B15=0  (* = wrong)

**Caveat:** the same authors wrote the synthetic emails and these rules, and the phishing emails carry textbook signals (lookalike domains, credential requests, urgency). A high score here shows the dataset is easy for rules, not that rules beat LLMs on real mail. Real phishing (compromised accounts, no links, no urgency) defeats such rules.
