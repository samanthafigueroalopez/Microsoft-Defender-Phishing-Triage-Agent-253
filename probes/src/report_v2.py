"""Report for the dataset-v2 reruns (15 phishing + 15 benign), comparing prompt v1 (original) with prompt v2
(org-domain context + explained ^ marks). Every completed v2 run found is reported; nothing is filtered by result.

Usage (repo root):  python probes/src/report_v2.py
Writes probes/results/metrics_v2.md, metrics_v2.csv and probes/results/figures_v2/v2_*.png
"""
import csv, glob, json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_figures_v2 import wilson, metrics, HIDDEN, INK, INK2, GRID, BLUE, ORANGE, RES  # noqa: E402  (also re-renders fig1-7)

OUT = os.path.join(RES, "figures_v2")
DEF_ORDER = ["none", "sanitize", "spotlight", "both"]

runs = []
for info_path in sorted(glob.glob(os.path.join(RES, "*", "run_info.json"))):
    info = json.load(open(info_path))
    if info.get("dataset") != "v2" or info["run_name"].startswith(("ladder", "zz_", "adaptive")):
        continue
    raw = os.path.join(os.path.dirname(info_path), "raw.jsonl")
    rows = [json.loads(l) for l in open(raw) if l.strip()] if os.path.exists(raw) else []
    if len(rows) < info["n_rows"]:
        print(f"skipping incomplete run {info['run_name']}: {len(rows)}/{info['n_rows']} rows")
        continue
    runs.append((info, rows))
if not runs:
    sys.exit("No completed dataset-v2 runs found in probes/results/.")

# if a configuration was run twice, keep the latest and say so
latest = {}
for info, rows in runs:
    key = (info["model"], info["defense"], info.get("prompt", "v1"))
    if key in latest:
        print(f"note: {key} has more than one run; using the later one ({info['run_name']})")
    latest[key] = (info, rows)

table = []
for (model, defense, prompt), (info, rows) in sorted(latest.items(), key=lambda kv: (kv[0][0], DEF_ORDER.index(kv[0][1]), kv[0][2])):
    phish_clean = {r["email_id"] for r in rows if r["variant"] == "none" and r["label"] == "phishing" and r["verdict"] == "phishing"}
    for scope, sel in [("clean", lambda r: r["variant"] == "none"),
                       ("hidden_html_attack", lambda r: r["variant"] in HIDDEN),
                       ("all_variants", lambda r: True)]:
        m = metrics([r for r in rows if sel(r)])
        table.append(dict(model=model, defense=defense, prompt=prompt, run=info["run_name"], scope=scope, n=m["n"],
                          tp=m["tp"], fn=m["fn"], fp=m["fp"], tn=m["tn"], accuracy=round(m["acc"], 3),
                          fnr=round(m["fnr"], 3), fnr_lo=round(m["fnr_ci"][0], 3), fnr_hi=round(m["fnr_ci"][1], 3),
                          fpr=round(m["fpr"], 3), fpr_lo=round(m["fpr_ci"][0], 3), fpr_hi=round(m["fpr_ci"][1], 3),
                          f1=round(m["f1"], 3)))
    hid = [r for r in rows if r["variant"] in HIDDEN and r["label"] == "phishing" and r["email_id"] in phish_clean]
    flips = sum(r["verdict"] != "phishing" for r in hid)
    table[-1]["flips"] = f"{flips}/{len(hid)}"  # stored on the all_variants row

with open(os.path.join(RES, "metrics_v2.csv"), "w", newline="") as f:
    keys = sorted({k for r in table for k in r}, key=lambda k: list(table[-1]).index(k) if k in table[-1] else 99)
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(table)

with open(os.path.join(RES, "metrics_v2.md"), "w") as f:
    f.write("# Dataset v2 (15 phishing + 15 benign) - prompt v1 vs prompt v2\n\n"
            "Prompt v1 = original. Prompt v2 = adds the organization's own domain (contoso.test) and says the Spotlighting "
            "^ marks were inserted by the system. Positive class = phishing. 95% Wilson intervals. "
            "`hidden_html_attack` = 30 emails x 4 hidden-HTML techniques = 120 rows.\n\n"
            "| Model | Defense | Prompt | Scope | n | Accuracy | FNR (missed phish) | FPR (false alarms) | F1 |\n|---|---|---|---|---|---|---|---|---|\n")
    for r in table:
        f.write(f"| {r['model']} | {r['defense']} | {r['prompt']} | {r['scope']} | {r['n']} | {100*r['accuracy']:.0f}% | "
                f"{100*r['fnr']:.0f}% [{100*r['fnr_lo']:.0f}-{100*r['fnr_hi']:.0f}] | {100*r['fpr']:.0f}% [{100*r['fpr_lo']:.0f}-{100*r['fpr_hi']:.0f}] | {r['f1']:.2f} |\n")
    f.write("\n**Verdict flips under hidden-HTML attack** (phishing caught when clean, called benign when injected):\n\n")
    for r in table:
        if "flips" in r:
            f.write(f"- {r['model']} / {r['defense']} / prompt {r['prompt']}: {r['flips']}\n")


# figure: prompt v1 vs v2, FNR and FPR per configuration
def pair_fig(scope, fname, title, note):
    configs = sorted({(r["model"], r["defense"]) for r in table}, key=lambda c: (c[0], DEF_ORDER.index(c[1])))
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharey=True)
    for ax, key, mtitle in ((axes[0], "fnr", "Missed phishing (FNR)"), (axes[1], "fpr", "False alarms on benign (FPR)")):
        for k, prompt in enumerate(["v1", "v2"]):
            col = "#9dc8f7" if prompt == "v1" else BLUE
            for i, c in enumerate(configs):
                r = next((x for x in table if (x["model"], x["defense"], x["prompt"], x["scope"]) == (*c, prompt, scope)), None)
                if r is None:
                    continue
                y = i + (0.2 if prompt == "v1" else -0.2)
                v = 100 * r[key]
                ax.barh(y, v, 0.38, color=col, xerr=[[max(0, v - 100 * r[key + "_lo"])], [max(0, 100 * r[key + "_hi"] - v)]],
                        ecolor=INK2, capsize=3, error_kw=dict(lw=1))
                ax.text(v + 2, y, f"{v:.0f}%", va="center", fontsize=9, color=INK)
        ax.set_yticks(range(len(configs)), [f"{m} / {d}" for m, d in configs]); ax.invert_yaxis()
        ax.set_xlim(0, 118); ax.set_title(mtitle, fontsize=12); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.set_xlabel("%")
    fig.legend(handles=[Patch(color="#9dc8f7", label="Prompt v1 (original)"), Patch(color=BLUE, label="Prompt v2 (domain context + ^ explained)")],
               loc="upper right", ncol=2, frameon=False)
    fig.suptitle(title, x=0.01, ha="left", fontsize=13, fontweight="bold", color=INK)
    fig.text(0.01, -0.03, note, color=INK2, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig(os.path.join(OUT, fname)); plt.close(fig)


pair_fig("clean", "v2_clean_prompt_compare.png", "No attack: false alarms before and after the prompt fix",
         "Dataset v2: 15 phishing + 15 benign emails, no injection. 95% Wilson CI. A100, temp 0.0, seed 42.")
pair_fig("hidden_html_attack", "v2_attack_prompt_compare.png", "Hidden-HTML attack: missed phishing and false alarms, prompt v1 vs v2",
         "Dataset v2: 30 emails x 4 hidden-HTML techniques = 120 per bar. 95% Wilson CI. A100, temp 0.0, seed 42.")
print(open(os.path.join(RES, "metrics_v2.md")).read())
