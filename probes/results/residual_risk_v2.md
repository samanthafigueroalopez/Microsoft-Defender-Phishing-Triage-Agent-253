# Residual risk v2 (after adaptive-attack test)

| ID | Risk | Inherent | Residual (v1 register) | Residual (v2) | Why |
|---|---|---|---|---|---|
| R1 | Hidden pretext flips verdict | 16 | 8 | 9 | Adaptive tricks flipped 77-100% of verdicts even with sanitize + Spotlighting, so technical filters do not lower likelihood much (L 2 -> 3). Impact is limited only if a human must approve 'not phishing' closures (I 4 -> 3). |
| R2 | Fake claims in rationale | 12 | 9 | 9 | unchanged |
| R3 | Invisible-Unicode smuggling | 8 | 4 | 4 | unchanged |
| R4 | Poisoned analyst feedback | 8 | 4 | 4 | unchanged |
| R5 | Benign mail flagged (DoS) | 8 | 6 | 6 | unchanged |
| R6 | Stolen agent identity | 4 | 2 | 2 | unchanged |
| R7 | Defense false alarms | 8 | 4 | 4 | Fixed prompt (org domain stated, ^ marks explained) cut combined-defense false alarms from 71-92% to 10-18% (McNemar p < 0.0001): the 'tune the rule wording' control is now measured. |

Total: 64 -> 38 (41% lower).
