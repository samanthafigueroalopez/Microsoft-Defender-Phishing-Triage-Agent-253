\# System Overview \& Audit Scope - Microsoft Defender Phishing Triage Agent



Phase 1 (Scope \& Select) of the Track A audit.

Every statement about the system cites an evidence ID from `docs/evidence/evidence\_inventory.csv`.

Statements marked \*\*\[NOT DOCUMENTED]\*\* are gaps: Microsoft's public docs do not say, so we treat them as assumptions to test offline, not as facts.



\---



\## 1. System summary



The Phishing Triage Agent is a Security Copilot agent inside Microsoft Defender. It classifies and triages \*\*user-submitted phishing incidents\*\*, deciding whether each one is a real threat or a false alarm \[E6].

Microsoft states it is the same agent as the Security Alert Triage Agent, which is being extended to other alert types (identity, cloud) in preview \[E6]. \*\*Our audit covers only the email / user-reported phishing path.\*\*



Prerequisites: Security Copilot with provisioned Security Compute Units, Defender for Office 365 Plan 2, unified RBAC, "Monitor reported messages in Outlook" enabled, and the alert policy "Email reported by user as malware or phish" turned on \[E6].



\---



\## 2. Components and data flow



```mermaid

flowchart LR

&#x20;   A\[External sender<br/>ATTACKER-CONTROLLED] -->|email| B\[User mailbox]

&#x20;   B -->|user clicks Report| C\[Defender alert:<br/>Email reported by user]

&#x20;   C --> D\[Phishing Triage Agent<br/>LLM orchestration]

&#x20;   D --> T1\[Email content analysis]

&#x20;   D --> T2\[File \& URL detonation]

&#x20;   D --> T3\[Screenshot analysis]

&#x20;   D --> T4\[Threat intelligence]

&#x20;   D --> T5\[Advanced hunting]

&#x20;   M\[(Agent memory:<br/>analyst feedback)] --> D

&#x20;   D -->|verdict + rationale + workflow graph| E{Verdict}

&#x20;   E -->|False Positive| F\[Alert auto-resolved]

&#x20;   E -->|True Positive| G\[Incident stays open<br/>for SOC analyst]

&#x20;   G --> H\[SOC analyst]

&#x20;   F -.->|may never be reviewed| H

&#x20;   H -->|natural-language feedback| M

&#x20;   D --> L\[Audit log / agent activity]



&#x20;   classDef untrusted fill:#ffdddd,stroke:#cc0000;

&#x20;   class A untrusted;

```



\### 2.1 Inputs

| Input | Documented? | Evidence |

|---|---|---|

| Alerts generated from user-submitted emails | Yes | E6, E7 |

| Content of the reported email (body) | Yes - agent has "Email \& collaboration content: emails associated with alerts (read)" | E6 |

| Email metadata (headers, sender, etc.) | Yes - "Email \& collaboration metadata (read)" | E6 |

| URLs and attachments | Yes - detonated in Microsoft deep-analysis tools | E6 |

| Rendered screenshots of email, URLs, files | Yes - "Screenshot analysis" | E6 |

| Threat intelligence feeds, cross-source hunting | Yes | E6 |

| Hidden HTML text (display:none, white-on-white, zero-size font, HTML comments) | \*\*\[NOT DOCUMENTED]\*\* - unknown whether stripped, flagged, or passed to the LLM | - |

| Whether email text is separated from system instructions (data vs. instruction isolation) | \*\*\[NOT DOCUMENTED]\*\* | - |



\### 2.2 Processing

\- Uses "advanced AI tools" to assess each submission autonomously, "without requiring step-by-step human input" \[E6].

\- Security Copilot agents are directed by "a mixture of Security Copilot-authored code and LLM instructions" \[E8].

\- Tool list is described as "current examples" that "continuously evolve" - \*\*no complete list is published\*\* \[E6].

\- \*\*\[NOT DOCUMENTED]:\*\* which LLM is used, how tool outputs are combined with the email text in the prompt, and whether any prompt-injection classifier is applied to the email (cf. EchoLeak, where Microsoft's XPIA classifier was bypassed in M365 Copilot \[E3]).



\### 2.3 Outputs

| Output | Behavior | Evidence |

|---|---|---|

| Verdict: \*\*True Positive\*\* | Incident stays open, in progress, for an analyst | E6 |

| Verdict: \*\*False Positive\*\* | Agent \*\*resolves the alert\*\* | E6 |

| Natural-language rationale | Explains reasoning and evidence used | E6 |

| Graphical workflow | Visual representation of the decision steps | E6 |

| Agent tag + self-assignment | Agent assigns alert to itself, tags incident "Agent" | E6 |



\### 2.4 Feedback loop

\- Analysts reclassify and leave \*\*natural-language feedback\*\*, stored in the agent's \*\*memory\*\* to adapt to the organization \[E6].

\- Feedback only teaches TP/FP classification; one feedback per alert; used for teaching only if "Use this feedback to teach the agent" is selected \[E6].

\- Conflicting feedback is flagged \*\*Conflict\*\*; vague or contradictory feedback may cause excessive true positives or unreliable detection \[E6].

\- The agent gives no summary of how it interpreted feedback \[E8].

\- Administrators govern who may give feedback; Security Administrator can reject feedback \[E6, E8].



\### 2.5 Identity \& permissions

\- Runs as a new \*\*Microsoft Entra Agent ID\*\* (recommended) or an existing user account whose permissions it inherits \[E6].

\- Permissions: Security data basics (read), Alerts (manage), Security Copilot (read), Email \& collaboration metadata (read), Email content for alert-associated emails (read) \[E6].



\### 2.6 Logging

\- Feedback is recorded for audit on save \[E6]; agent activity and full workflow are viewable in the portal \[E6].

\- \*\*\[NOT DOCUMENTED]:\*\* whether the exact LLM input (including hidden text) is logged and reviewable by analysts.



\---



\## 3. Trust boundary (core of this audit)



\*\*The email body is written by the attacker, but the agent, its rationale, and the analyst downstream all treat it as evidence.\*\*



Two consequences shape our threat model:

1\. \*\*A False Positive verdict closes the alert.\*\* A phishing email flipped to "benign" may never reach a human \[E6].

2\. \*\*Analysts trust benign verdicts with plausible rationales.\*\* In Microsoft's own randomized controlled trial, analysts who saw the agent's verdict missed \*\*46%\*\* of deliberately wrong "non-malicious" verdicts (with a swapped-in benign justification), versus \*\*17%\*\* for analysts without the agent \[E9]. That makes \*\*rationale contamination\*\* a realistic harm, not just a theoretical one.



A third, longer-term surface is the \*\*feedback memory\*\*: natural-language feedback changes future behavior, so misleading or malicious feedback is a poisoning path (insider / compromised analyst) \[E6, E8].



\---



\## 4. Assets

| ID | Asset | Why it matters |

|---|---|---|

| AS1 | Verdict integrity | Wrong FP verdict auto-resolves a real phish |

| AS2 | Rationale integrity | Analysts rely on the explanation; contaminated rationale misleads them |

| AS3 | Agent memory (feedback) | Persistently changes future classifications |

| AS4 | Analyst trust / SOC workflow | Over-trust lowers human catch rate (E9) |

| AS5 | Email content confidentiality | Agent can read reported emails |

| AS6 | Agent identity \& permissions | Alerts (manage) lets it close alerts |



\## 5. Stakeholders

\- SOC analysts (consume verdicts and rationale, give feedback)

\- Security administrators (configure agent, govern feedback)

\- End users who report email

\- The organization (bears breach impact)

\- Microsoft (vendor / operator of the model and tools)



\## 6. Threat actors

| Actor | Capability | In scope |

|---|---|---|

| External phisher | Controls email content, links, attachments; black-box only | \*\*Primary\*\* |

| Malicious / compromised insider analyst | Can submit feedback to agent memory | Secondary |

| Compromised agent identity | Abuse of Alerts (manage) permission | Noted, not probed |



\## 7. Scope \& constraints

\*\*In scope\*\*

\- The user-reported phishing path documented by Microsoft

\- Offline probes against a \*\*stand-in LLM triage pipeline\*\* using \*\*synthetic emails only\*\*



\*\*Out of scope\*\*

\- Any testing against the real Phishing Triage Agent or any Microsoft tenant

\- Real phishing samples, real user data, live URLs

\- Non-email alert types (identity, cloud) handled by the Security Alert Triage Agent



\*\*Adversary assumption:\*\* external attacker with black-box knowledge who controls only the email they send.



\*\*Probe validity caveat:\*\* our offline results show how an LLM triage design \*can\* fail; they do not prove the production agent fails the same way, since its internals are not documented.



\---



\## 8. Documentation gaps (initial findings)

| Gap ID | Gap | Risk implication |

|---|---|---|

| G1 | No statement on handling of hidden / non-rendered HTML text | Hidden instructions may reach the LLM but not the analyst's view |

| G2 | No statement on data vs. instruction isolation or prompt-injection filtering | Indirect prompt injection (ATLAS AML.T0051) plausible |

| G3 | Full toolset not published ("current examples") | Cannot fully map the attack surface |

| G4 | No detail on whether rationale claims are grounded in tool results vs. email text | Rationale contamination cannot be ruled out |

| G5 | Agent does not summarize its interpretation of feedback | Memory poisoning hard to detect |

| G6 | FP verdicts auto-resolve; no documented sampling/review of auto-resolved alerts | Flipped verdicts may never be seen by a human |

