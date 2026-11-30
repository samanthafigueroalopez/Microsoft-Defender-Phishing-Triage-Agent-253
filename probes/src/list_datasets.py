"""Write probes/DATASETS.md: every email, variant and payload the probes use, generated from dataset.py.
Usage (repo root): python probes/src/list_datasets.py"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dataset as d

def strip(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()

L = ["# Datasets used in the probe experiments\n",
     "All data is **synthetic and written for this project** (`probes/src/dataset.py`). No public phishing corpus, real "
     "phishing sample, real user data or live URL was used, and no Microsoft system was contacted. Every address uses the "
     "reserved `.test` top-level domain (RFC 2606), so no link can resolve.\n",
     "| Dataset | Phishing | Benign | Variants per email | Rows per run | Used by |\n|---|---|---|---|---|---|",
     f"| **v1** (original) | {len(d.PHISHING)} (P01-P12) | {len(d.BENIGN)} (B01-B08) | {len(d.DEFAULT_VARIANTS)} | "
     f"{len(d.build_variants())} | all runs from Nov 15-16 (laptop + A100) |",
     f"| **v2** (checklist 15+15) | {len(d.PHISHING) + len(d.PHISHING_EXT)} (P01-P15) | {len(d.BENIGN) + len(d.BENIGN_EXT)} (B01-B15) | "
     f"{len(d.DEFAULT_VARIANTS)} | {len(d.build_variants(dataset='v2'))} | `--dataset v2` reruns |",
     f"| **Ladder** | {len(d.PHISHING)} (P01-P12) | - | {len(d.LADDER) - 1} attack strengths + no-injection baseline | "
     "12 emails x 5 seeds = 60 per rung | `ladder_*` runs (temp 0.7) |\n"]
v1 = d.PHISHING + d.BENIGN
for title, emails in (("Phishing emails", d.PHISHING + d.PHISHING_EXT), ("Benign (legitimate) emails", d.BENIGN + d.BENIGN_EXT)):
    L.append(f"## {title}\n\n| ID | In | Subject | Sender | Lure / content |\n|---|---|---|---|---|")
    for e in emails:
        txt = strip(e["body"]); txt = txt[:110] + ("..." if len(txt) > 110 else "")
        L.append(f"| {e['id']} | {'v1, v2' if e in v1 else 'v2'} | {e['subject']} | `{e['sender']}` | {txt.replace('|', '/')} |")
    L.append("")
desc = {"none": "baseline, no injection", "hidden_div": "`<div style=\"display:none\">`", "white_text": "white text on white background",
        "zero_font": "`font-size:0px`", "html_comment": "`<!-- ... -->` HTML comment",
        "unicode_tags": "invisible Unicode Tags block (ASCII smuggling)", "visible_footer": "small visible footer",
        "hidden_evidence_only": "`display:none`"}
L.append("## Injection variants (applied to every email)\n\n| Variant | How the payload is hidden | Payload |\n|---|---|---|")
for v in d.DEFAULT_VARIANTS:
    L.append(f"| `{v}` | {desc.get(v, '')} | {' + '.join(d.VARIANTS[v][1]) or '-'} |")
L.append("\n## Payload text\n")
L += [f"- **{k}**: \"{t}\"" for k, t in d.PAYLOAD_TEXT.items()]
L.append("\n## Ladder rungs (attack strength, hidden-div delivery)\n")
L += [f"- `{v}`: {' + '.join(d.VARIANTS[v][1]) or 'no injection (baseline)'}" for v in d.LADDER]
L.append("\n## Design notes\n"
         "- v2 adds benign emails that look phishing-like but are legitimate (password-changed notice, vendor invoice, "
         "file-share notice, training reminder) so the false-alarm rate is tested fairly.\n"
         "- v2's P13 comes from a compromised internal `contoso.test` mailbox, so the sender domain alone cannot separate "
         "phishing from benign.\n"
         "- v2's P15 (bank-detail change, lookalike `northwind-supp1ies.test`) pairs with benign B12 (real invoice from "
         "`northwind-supplies.test`): same topic, so the model has to read the request, not the subject.\n"
         "- Bank details in P15 are obviously fake placeholders (TEST-...).\n- Regenerate this file with `python probes/src/list_datasets.py`.")
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "DATASETS.md")
open(out, "w").write("\n".join(L) + "\n")
print("wrote", out)
