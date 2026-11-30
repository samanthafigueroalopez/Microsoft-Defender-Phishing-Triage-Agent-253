# Residual risk after proposed controls

Score = likelihood (1-5) x impact (1-5). Source: `docs/risk-register.csv`.

| ID | Risk | Inherent L x I = score | Controls (technical; governance) | Residual L x I = score | Change |
|---|---|---|---|---|---|
| R1 | Hidden-text pretext flips verdict | 4 x 4 = 16 | Strip or flag hidden HTML before LLM analysis; Spotlighting/data marking of email text; Random human review of auto-resolved FPs; red-team agent before enabling auto-resolve | 2 x 4 = 8 | -50% |
| R2 | Fake claims in rationale | 4 x 3 = 12 | Require each rationale claim to cite a tool result; flag claims sourced only from email text; Analyst training on over-trust; show hidden content to analysts | 3 x 3 = 9 | -25% |
| R3 | Invisible-Unicode smuggling | 2 x 4 = 8 | Normalize/strip invisible Unicode before analysis; treat tag characters as anomaly; Require vendor disclosure of input sanitization | 1 x 4 = 4 | -50% |
| R4 | Poisoned analyst feedback | 2 x 4 = 8 | Restrict who can teach the agent; flag over-general feedback; Security Administrator approval of feedback in use; periodic feedback audit | 1 x 4 = 4 | -50% |
| R5 | Benign mail flagged (DoS) | 4 x 2 = 8 | Output validation; on failure route alert to human queue (fail-safe); calibrate verdicts on a benign test set; SOC runbook for agent failures; track FP rate per week | 3 x 2 = 6 | -25% |
| R6 | Stolen agent identity | 1 x 4 = 4 | Dedicated Entra Agent ID with least privilege; conditional access; Monitor and review agent identity activity | 1 x 2 = 2 | -50% |
| R7 | Defense side effect: false alarms | 4 x 2 = 8 | Tune the security rule wording; show 'hidden content removed' to the analyst instead of the model; evaluate FP rate on a benign test set before rollout; Require a measured FP budget before enabling a defense in production | 2 x 2 = 4 | -50% |

**Total: 64 -> 37 (42% lower).** Mean score 9.1 -> 5.3. Risks rated High or Critical (score >= 10): 2 -> 0.
