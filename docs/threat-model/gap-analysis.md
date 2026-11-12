\# Documentation Gap Analysis - Phishing Triage Agent



Track A, Phase 3 (Evidence Audit). Updated 2026-11-12.

Status key: \*\*OPEN\*\* = no public evidence; \*\*NARROWED\*\* = related evidence exists but not for this agent; \*\*PARTIALLY CLOSED\*\* = vendor evidence covers part of the gap.

Evidence IDs refer to `docs/evidence/evidence\_inventory.csv`. Reference numbers \[n] refer to `references/references\_ieee.md`.



\---



\## Summary table



| Gap | Question | Status | What closes it | What is still unknown |

|---|---|---|---|---|

| G1 | Is hidden / non-rendered email text handled before the LLM reads it? | PARTIALLY CLOSED | Defender for Office 365 now has \*Prompt Injection Protection\* in mail flow; detected emails become High Confidence Phish and are quarantined \[11]. Microsoft also hunts invisible Unicode "ASCII smuggling" in email \[12]. | Whether the Triage Agent itself strips or flags hidden text in the emails it analyzes. Low/medium-confidence injections are not documented as blocked. |

| G2 | Is email text isolated from the agent's instructions (data vs. instruction)? | NARROWED | Microsoft published Spotlighting, which cut indirect prompt injection success from >50% to <2% on GPT-family models \[9]. | No Microsoft source says Spotlighting or Prompt Shields is applied inside the Phishing Triage Agent. EchoLeak showed Microsoft's XPIA classifier can be bypassed \[3]. |

| G3 | What is the full toolset? | OPEN | - | Microsoft lists only "current examples" of tools \[1]. |

| G4 | Are rationale claims grounded in tool results or in attacker-written email text? | NARROWED (our research gap) | Hidden "legitimate pretexting" text makes LLM phishing detectors call phishing benign (e.g., 58.3% ASR on GPT-5) \[10]. Analysts shown a wrong benign verdict + plausible rationale missed 46% vs 17% \[8]. | No study measures whether the \*rationale\* repeats attacker-planted claims. \*\*This is the gap our offline probe targets.\*\* |

| G5 | How does the agent interpret analyst feedback in memory? | OPEN (vendor-confirmed limitation) | Microsoft states the agent gives no summary of its interpretation of feedback \[7]; conflicting feedback is flagged; admins can reject feedback \[1]. | How feedback changes the prompt / decision; no poisoning evaluation published. |

| G6 | Are auto-resolved False Positive alerts ever reviewed by a human? | OPEN | Microsoft guidance suggests monitoring classification accuracy and false positives in reports \[blog, not in refs]. | No documented sampling or mandatory review of auto-resolved alerts. |



\---



\## Key argument for the report: why mail-flow protection does not close G1 for the agent



\*(This is our analysis, built on \[1] and \[11] - label it as reasoning, not as a vendor fact.)\*



1\. Prompt Injection Protection runs in \*\*mail flow\*\* and quarantines \*\*high-confidence\*\* detections before delivery \[11].

2\. The Phishing Triage Agent only analyzes emails that \*\*users reported from their mailbox\*\* \[1], \[6].

3\. So every email the agent sees has \*\*already passed\*\* mail-flow filtering, including Prompt Injection Protection.

4\. Therefore the emails reaching the agent are exactly the ones whose hidden content was \*not\* caught upstream. The agent's own handling of hidden text (G1) and its instruction isolation (G2) still matter.



\---



\## Report-ready paragraph (Related Work \& Documentation Gaps)



> Microsoft's public documentation describes the Phishing Triage Agent's inputs, tools, and outputs \[1], \[6], but leaves several security-relevant behaviors undocumented. Most importantly, it does not state whether hidden or non-rendered email text is removed before LLM analysis, or whether attacker-written content is isolated from the agent's instructions. Microsoft has published related defenses: Spotlighting reduced indirect prompt injection success from over 50% to under 2% in GPT-family models \[9], and Defender for Office 365 now quarantines emails it classifies as high-confidence prompt injection during mail flow \[11], \[12]. However, no source confirms these defenses apply inside the triage agent, and because the agent only analyzes emails users report after delivery, the emails it receives have already passed mail-flow filtering. Research on LLM-based phishing detection shows the risk is real: hidden "legitimate pretexting" instructions caused GPT-5 to misclassify phishing as benign in 58.3% of trials under a standard prompt \[10], and EchoLeak demonstrated a bypass of Microsoft's own prompt injection classifier \[3]. The consequence for analysts is also documented: in Microsoft's randomized controlled trial, analysts shown an incorrect benign verdict with a plausible justification missed 46% of those phishing emails, compared with 17% for analysts without the agent \[8]. What remains unstudied is whether attacker-planted text contaminates the agent's \*rationale\* even when the verdict is correct - the gap our offline probe addresses.



\---



\## How each gap feeds the risk register



| Gap | Risk register entry | Effect on score |

|---|---|---|

| G1, G2 | R1 Hidden-text injection flips verdict -> alert auto-resolved | Likelihood stays high (3-4): upstream filter only blocks high-confidence cases |

| G4 | R2 Rationale contamination misleads analyst | Impact supported by E9 (46% vs 17%) |

| G5 | R3 Feedback memory poisoning (insider) | Likelihood lower (2): needs analyst access |

| G6 | R1 / R2 detection | No documented detection signal -> residual risk stays high until a review control is added |

| G3 | All | Limits assurance: rate assurance "low-medium" |



\---



\## Suggested controls (for the control stack)



| Gap | Technical control | Governance control |

|---|---|---|

| G1 | Strip / normalize hidden HTML and invisible Unicode before LLM analysis; show analysts a "hidden content" flag \[11], \[12] | Require vendor disclosure of pre-LLM sanitization |

| G2 | Spotlighting / data marking of email text \[9]; Prompt Shields | Red-team the agent with injected samples before enabling auto-resolve |

| G4 | Rationale claims must cite a tool result (detonation, TI), not only email text; flag unsupported claims | Analyst training on over-trust \[8] |

| G5 | Restrict who can submit feedback; periodic feedback review | Security Administrator approval for feedback in use \[1] |

| G6 | Random sampling of auto-resolved FPs for human review | SOC policy defining review rate |

