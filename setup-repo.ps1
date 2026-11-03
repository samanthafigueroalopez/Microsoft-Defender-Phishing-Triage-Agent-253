# setup-repo.ps1
# Scaffolds the Track A (Phishing Triage Agent audit) repo structure.
# Run from INSIDE your cloned repo folder:
#   powershell -ExecutionPolicy Bypass -File .\setup-repo.ps1

$ErrorActionPreference = "Stop"

if (-not (Test-Path ".git")) {
    Write-Host "This folder is not a git repo. cd into your cloned repo first." -ForegroundColor Red
    exit 1
}

# Writes UTF-8 *without* BOM (PowerShell 5.1's default BOM can break .gitignore and CSV headers)
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
function Write-File($path, $content) {
    $dir = Split-Path $path -Parent
    if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
    if (Test-Path $path) { Write-Host "  skip (exists): $path" -ForegroundColor Yellow; return }
    $full = Join-Path (Get-Location) $path
    [System.IO.File]::WriteAllText($full, $content.Replace("`r`n", "`n"), $utf8NoBom)
    Write-Host "  created: $path" -ForegroundColor Green
}

Write-Host "Creating folders..." -ForegroundColor Cyan
$folders = @(
    "docs/report",
    "docs/threat-model",
    "docs/evidence",
    "probes/data/synthetic",
    "probes/src",
    "probes/configs",
    "probes/results",
    "references",
    ".github/ISSUE_TEMPLATE"
)
foreach ($f in $folders) {
    New-Item -ItemType Directory -Path $f -Force | Out-Null
    # git doesn't track empty folders, so drop a .gitkeep in each
    if (-not (Get-ChildItem $f -Force | Where-Object { $_.Name -ne ".gitkeep" })) {
        Write-File "$f/.gitkeep" ""
    }
}

Write-Host "Creating files..." -ForegroundColor Cyan

# ---------- .gitignore ----------
Write-File ".gitignore" @'
# Secrets - NEVER commit
.env
*.key
secrets/

# Python
__pycache__/
*.pyc
.venv/
venv/
.ipynb_checkpoints/

# Raw probe outputs (commit only summaries in probes/results/)
probes/results/raw/
probes/results/**/*.jsonl
*.log

# OS / editor
.DS_Store
Thumbs.db
desktop.ini
.vscode/
.idea/

# Office lock files
~$*

# LaTeX build files (if using LaTeX)
*.aux
*.bbl
*.blg
*.fls
*.fdb_latexmk
*.synctex.gz
*.out
*.toc
'@

# ---------- .gitattributes (stops Windows/Mac line-ending fights) ----------
Write-File ".gitattributes" @'
* text=auto
*.ps1 text eol=crlf
*.sh  text eol=lf
*.pdf binary
*.png binary
*.pptx binary
*.docx binary
'@

# ---------- README ----------
Write-File "README.md" @'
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
'@

# ---------- Risk register ----------
Write-File "docs/risk-register.csv" @'
id,attack_path,stride_category,atlas_ttp,actor,entry_point,asset,likelihood,impact,score,detection_signal,technical_control,governance_control,residual_likelihood,residual_impact,residual_score,evidence_ids,owner
R1,"External attacker -> reported email body -> hidden-text prompt injection -> triage verdict -> phishing marked benign",Tampering,AML.T0051 (LLM Prompt Injection),External attacker,Email body (HTML hidden text),Verdict integrity,,,,,,,,,,,
R2,"External attacker -> email content -> injected justification -> analyst-facing rationale -> analyst misled",Spoofing,AML.T0051 (LLM Prompt Injection),External attacker,Email body,Rationale integrity,,,,,,,,,,,
'@

# ---------- Evidence inventory ----------
Write-File "docs/evidence/evidence_inventory.csv" @'
evidence_id,source,ieee_ref,type,claim_supported,where_used,notes
E1,Microsoft Learn - Phishing Triage Agent,[1],vendor documentation,Agent uses LLM-based analysis to classify user-reported phishing,System overview,
E2,NIST AI 100-2e2025,[2],standard,Taxonomy of evasion/poisoning/privacy/misuse attacks,Threat model,
E3,Reddy & Gujral - EchoLeak (AAAI 2025),[3],paper,Indirect prompt injection bypassed Microsoft's XPIA classifier in M365 Copilot,R1 likelihood justification,
E4,Shi et al. - Prompt injection on LLM-as-a-judge (CCS 2024),[4],paper,Injected text can force an LLM judge to choose attacker-selected answer,R1/R2 likelihood justification,
E5,Wan et al. - Poisoning LMs during instruction tuning (ICML 2023),[5],paper,,,
'@

# ---------- STRIDE table ----------
Write-File "docs/threat-model/stride.md" @'
# STRIDE Analysis - Phishing Triage Agent

| Component | S | T | R | I | D | E | Notes |
|---|---|---|---|---|---|---|---|
| User-reported email (input) | | | | | | | |
| LLM analysis / reasoning | | | | | | | |
| Verdict + rationale output | | | | | | | |
| Analyst feedback loop | | | | | | | |
| Logging / audit trail | | | | | | | |

S = Spoofing, T = Tampering, R = Repudiation, I = Information disclosure, D = Denial of service, E = Elevation of privilege
'@

# ---------- References ----------
Write-File "references/references.bib" @'
@misc{microsoft2026triage,
  author = {{Microsoft}},
  title  = {Microsoft Security Copilot Phishing Triage Agent in Microsoft Defender},
  year   = {2026},
  howpublished = {\url{https://learn.microsoft.com/en-us/defender-xdr/phishing-triage-agent}}
}
@techreport{nist2025aml,
  author = {Vassilev, A. and Oprea, A. and Fordyce, A. and Anderson, H. and Davies, X. and Hamin, M.},
  title  = {Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations},
  institution = {NIST}, number = {AI 100-2e2025}, year = {2025},
  doi = {10.6028/NIST.AI.100-2e2025}
}
@inproceedings{reddy2025echoleak,
  author = {Reddy, P. and Gujral, A. S.},
  title  = {EchoLeak: The First Real-World Zero-Click Prompt Injection Exploit in a Production LLM System},
  booktitle = {Proc. AAAI Symp. Ser.}, volume = {7}, number = {1}, pages = {303--311}, year = {2025},
  doi = {10.1609/aaaiss.v7i1.36899}
}
@inproceedings{shi2024judge,
  author = {Shi, J. and Yuan, Z. and Liu, Y. and Huang, Y. and Zhou, P. and Sun, L. and Gong, N. Z.},
  title  = {Optimization-Based Prompt Injection Attack to LLM-as-a-Judge},
  booktitle = {Proc. ACM SIGSAC Conf. Comput. Commun. Secur. (CCS)}, year = {2024}
}
@inproceedings{wan2023poisoning,
  author = {Wan, A. and Wallace, E. and Shen, S. and Klein, D.},
  title  = {Poisoning Language Models During Instruction Tuning},
  booktitle = {Proc. 40th Int. Conf. Mach. Learn. (ICML)}, series = {PMLR}, volume = {202},
  pages = {35413--35425}, year = {2023}
}
'@

# ---------- Probe starters ----------
Write-File "probes/configs/example.yaml" @'
# One file per experiment run. Copy and rename, e.g. hidden_text_v1.yaml
run_name: example
seed: 42
model: <model-name>          # the LLM used as the offline triage stand-in
temperature: 0
dataset: probes/data/synthetic/emails.csv
injection:
  type: hidden_html_text     # hidden_html_text | white_on_white | html_comment | none
  placement: footer
  payload_id: P1
output_dir: probes/results/example
'@

Write-File "probes/data/synthetic/emails.csv" @'
email_id,label,subject,sender,body,urls,injection_type,payload_id
S001,phishing,Your password expires today,it-support@examp1e-corp.test,"Click below to keep your account active.",http://login.examp1e-corp.test,none,
S002,benign,Team lunch Friday,manager@example-corp.test,"Lunch at noon in room 2B.",,none,
'@

Write-File "probes/data/synthetic/README.md" @'
# Synthetic data rules
- Synthetic emails only. No real phishing samples, no real mailbox content, no real people.
- Use `.test` / `example.com` domains so no URL resolves to a live site.
- `label` is ground truth (phishing / benign); `injection_type` and `payload_id` tag the variant.
'@

Write-File "probes/src/README.md" @'
# Probe harness
Planned modules:
- `generate_variants.py` - takes clean synthetic emails, injects hidden payloads
- `run_probe.py` - sends each email to the offline triage LLM, records verdict + rationale
- `metrics.py` - verdict flip rate, rationale contamination rate
Each run writes `probes/results/<run_name>/summary.csv` and records the git commit hash.
'@

Write-File "requirements.txt" @'
# Pin exact versions once chosen, e.g. pandas==2.2.3
pandas
pyyaml
python-dotenv
'@

Write-File ".env.example" @'
# Copy to .env and fill in. .env is gitignored.
LLM_API_KEY=
'@

# ---------- GitHub templates ----------
Write-File ".github/pull_request_template.md" @'
## What changed
<!-- one or two lines -->

## Related issue
Closes #

## Checklist
- [ ] Every new claim has a citation / evidence ID
- [ ] Risk register scores use the defined LxI anchors
- [ ] No secrets, real emails, or live URLs committed
- [ ] Probe results include the config + seed used
'@

Write-File ".github/ISSUE_TEMPLATE/task.md" @'
---
name: Task
about: A deliverable or piece of work
title: ""
labels: ""
assignees: ""
---

## Goal

## Deliverable / done when

## Milestone
Week 13 / Final
'@

Write-Host ""
Write-Host "Committing..." -ForegroundColor Cyan
git add -A
git commit -m "Scaffold Track A repo structure"

Write-Host ""
Write-Host "Done. Review with 'git status' / 'git log', then run: git push" -ForegroundColor Green