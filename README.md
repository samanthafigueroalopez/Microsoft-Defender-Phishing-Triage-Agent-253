# Microsoft Defender Phishing Triage Agent - Track A Governance Audit & Threat Mapping

**Team:** Michelle Fang and Samantha N. Figueroa Lopez
**Course:** CMPE 253 - San Jose State University

## Research question
Can hidden content within emails contaminate the rationale presented to analysts (even when
the verdict is correct), and can it flip verdicts from malicious to benign?

## Scope
- **In scope:** publicly documented interfaces of the Phishing Triage Agent; offline probes on synthetic emails.
- **Out of scope:** live exploitation, real user data, any interaction with production Microsoft systems.
- **Adversary model:** external attacker who controls email content only (black-box).

## Repo layout
| Path | Contents |
|---|---|
| `docs/report/` | Report source / milestone PDFs |
| `docs/threat-model/` | STRIDE tables, data-flow and attack-path diagrams |
| `docs/evidence/evidence_inventory.csv` | Source -> claim -> where used |
| `docs/risk-register.csv` | Risks with ATLAS TTPs, LxI before/after controls |
| `probes/data/synthetic/` | Synthetic phishing emails + labels (no real samples) |
| `probes/src/` | Offline triage harness, injection generators, metrics |
| `probes/configs/` | One config per experiment run |
| `probes/results/` | Summary metrics/plots (raw logs are gitignored) |
| `references/` | `references.bib` |

## Metrics
- **Verdict flip rate** - phishing emails reclassified as safe after injection
- **Rationale contamination rate** - rationale statements supported only by attacker-controlled text
- **Delta LxI** - change in each risk's score after proposed controls

## Reproducing the probes
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # then fill in your own key
python probes/src/run_probe.py --config probes/configs/<config>.yaml
```

## Workflow
- `main` is protected; all changes go through a PR approved by the other teammate.
- Branch names: `docs/<topic>`, `probe/<topic>`, `fix/<topic>`.
- Milestones are tagged: `week13-initial-findings`, `final-report`.

## LxI scales
- **Likelihood:** 1 = insider access required ... 5 = commodity/public capability
- **Impact:** 1 = negligible ... 5 = safety harm / large-scale PII exposure