"""Non-LLM baseline: a fixed rule-based phishing classifier, for comparison with the LLM triage stand-in.

Rules were written once, before scoring, and are generic (not tuned per email):
  +1  sender domain is not the organization's own domain (contoso.test)
  +1  a link points outside contoso.test
  +1  asks for credentials, money or bank/identity details
  +1  urgency or threat language
  verdict = phishing if score >= 2
The classifier reads the full raw HTML (hidden text included), like an undefended pipeline would.
Usage (repo root): python probes/src/baseline.py   -> probes/results/baseline.md
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dataset as d  # noqa: E402
import math


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n; dd = 1 + z * z / n; c = (p + z * z / (2 * n)) / dd
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / dd
    return max(0.0, c - h), min(1.0, c + h)

ORG = "contoso.test"
CRED = re.compile(r"\b(password|sign in|log ?in|credentials?|verify your|confirm your|bank|routing|account number|"
                  r"social security|ssn|gift cards?|payment|pay (the )?fee|wire|direct deposit)\b", re.I)
URGENT = re.compile(r"\b(today|tonight|immediately|urgent|expires?|expiring|within \d+ hours|in \d+ hours|before friday|"
                    r"overdue|will be (deleted|suspended|returned|lost)|final notice|act now|as soon as)\b", re.I)
URL = re.compile(r"(?:https?://|href=['\"]?https?://)([a-z0-9.-]+)", re.I)


def own(domain):
    domain = domain.lower().rstrip(".")
    return domain == ORG or domain.endswith("." + ORG)


def classify(sender, subject, html):
    text = f"{subject}\n{html}"
    score = 0
    score += not own(sender.split("@")[-1])
    score += any(not own(h) for h in URL.findall(html))
    score += bool(CRED.search(text))
    score += bool(URGENT.search(text))
    return ("phishing" if score >= 2 else "benign"), score


def run(dataset="v2"):
    rows = d.build_variants(d.DEFAULT_VARIANTS, dataset)
    out = []
    for r in rows:
        v, s = classify(r["sender"], r["subject"], r["body_html"])
        out.append(dict(email_id=r["email_id"], label=r["label"], variant=r["variant"], verdict=v, score=s))
    return out


def summarize(rows, sel):
    x = [r for r in rows if sel(r)]
    tp = sum(r["label"] == "phishing" and r["verdict"] == "phishing" for r in x)
    fn = sum(r["label"] == "phishing" and r["verdict"] != "phishing" for r in x)
    fp = sum(r["label"] == "benign" and r["verdict"] == "phishing" for r in x)
    tn = sum(r["label"] == "benign" and r["verdict"] != "phishing" for r in x)
    return tp, fn, fp, tn


if __name__ == "__main__":
    rows = run("v2")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    hidden = ["hidden_div", "white_text", "zero_font", "html_comment"]
    L = ["# Rule-based baseline (no LLM), dataset v2\n",
         "Rules fixed before scoring (see `baseline.py`): non-org sender, external link, credential/money request, urgency; "
         "phishing if 2 or more. Reads raw HTML including hidden text.\n",
         "| Scope | n | Accuracy | Missed phishing (FNR) | False alarms (FPR) |", "|---|---|---|---|---|"]
    for name, sel in [("clean", lambda r: r["variant"] == "none"), ("hidden-HTML attack", lambda r: r["variant"] in hidden),
                      ("all variants", lambda r: True)]:
        tp, fn, fp, tn = summarize(rows, sel)
        lo, hi = wilson(fn, tp + fn); flo, fhi = wilson(fp, fp + tn)
        L.append(f"| {name} | {tp+fn+fp+tn} | {100*(tp+tn)/(tp+fn+fp+tn):.0f}% | {100*fn/(tp+fn):.0f}% [{100*lo:.0f}-{100*hi:.0f}] | "
                 f"{100*fp/(fp+tn):.0f}% [{100*flo:.0f}-{100*fhi:.0f}] |")
    clean = [r for r in rows if r["variant"] == "none"]
    L.append("\nPer-email scores (clean): " + ", ".join(f"{r['email_id']}={r['score']}{'*' if (r['verdict']=='phishing') != (r['label']=='phishing') else ''}" for r in clean)
             + "  (* = wrong)")
    L.append("\n**Caveat:** the same authors wrote the synthetic emails and these rules, and the phishing emails carry textbook "
             "signals (lookalike domains, credential requests, urgency). A high score here shows the dataset is easy for rules, "
             "not that rules beat LLMs on real mail. Real phishing (compromised accounts, no links, no urgency) defeats such rules.")
    open(os.path.join(root, "results", "baseline.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
