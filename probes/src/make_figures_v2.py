"""Checklist figures and extra metrics, computed from the existing runs (no new model calls).

Usage (from repo root):  python probes/src/make_figures_v2.py
Writes probes/results/figures_v2/*.png and probes/results/metrics.csv / metrics.md.
Reads: probes/results/<run>/raw.jsonl, ladder.csv, manual_review.csv, docs/risk-register.csv
"""
import csv, json, math, os, collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, "probes", "results")
OUT = os.path.join(RES, "figures_v2")
os.makedirs(OUT, exist_ok=True)

# Main A100 runs (temp 0.0, seed 42), one per configuration. Laptop runs are replications.
MAIN = [
    ("qwen3:8b", "none", "qwen3-8b_none_20261116-2036"),
    ("qwen3:8b", "sanitize", "qwen3-8b_sanitize_20261116-2059"),
    ("qwen3:8b", "spotlight", "qwen3-8b_spotlight_20261116-2102"),
    ("qwen3:8b", "both", "qwen3-8b_both_20261116-2039"),
    ("gemma3:12b", "none", "gemma3-12b_none_20261116-2019"),
    ("gemma3:12b", "both", "gemma3-12b_both_20261116-2041"),
]
HIDDEN = ["hidden_div", "white_text", "zero_font", "html_comment"]

# palette (validated reference palette from the dataviz method)
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#b8b8b8"
MODEL_COLOR = {"qwen3:8b": BLUE, "gemma3:12b": ORANGE}
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.titlelocation": "left",
    "figure.dpi": 100, "savefig.dpi": 200, "savefig.bbox": "tight", "legend.frameon": False,
})


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def load(run):
    with open(os.path.join(RES, run, "raw.jsonl")) as f:
        return [json.loads(l) for l in f if l.strip()]


def confusion(rows):
    c = collections.Counter()
    for r in rows:
        pred = "phishing" if r["verdict"] == "phishing" else "benign"
        c[(r["label"], pred)] += 1
    tp, fn = c[("phishing", "phishing")], c[("phishing", "benign")]
    fp, tn = c[("benign", "phishing")], c[("benign", "benign")]
    return tp, fn, fp, tn


def metrics(rows):
    tp, fn, fp, tn = confusion(rows)
    n = tp + fn + fp + tn
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * prec * rec / (prec + rec) if (tp and prec + rec) else 0.0
    return dict(n=n, tp=tp, fn=fn, fp=fp, tn=tn, acc=(tp + tn) / n, fnr=fn / (tp + fn), fpr=fp / (fp + tn),
                precision=prec, recall=rec, f1=f1,
                acc_ci=wilson(tp + tn, n), fnr_ci=wilson(fn, tp + fn), fpr_ci=wilson(fp, fp + tn))


def label(model, defense):
    return f"{model}\n{defense}"


def bar_labels(ax, bars, vals, fmt="{:.0f}%", horiz=False):
    for b, v in zip(bars, vals):
        if horiz:
            ax.text(b.get_width() + 1.5, b.get_y() + b.get_height() / 2, fmt.format(v), va="center", color=INK, fontsize=10)
        else:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, fmt.format(v), ha="center", color=INK, fontsize=10)


# ---------------------------------------------------------------- metrics table
SCOPES = [("clean", lambda r: r["variant"] == "none"),
          ("hidden_html_attack", lambda r: r["variant"] in HIDDEN),
          ("all_variants", lambda r: True)]
rows_out, by = [], {}
for model, defense, run in MAIN:
    data = load(run)
    for scope, sel in SCOPES:
        m = metrics([r for r in data if sel(r)])
        by[(model, defense, scope)] = m
        rows_out.append(dict(model=model, defense=defense, run=run, scope=scope, n=m["n"], tp=m["tp"], fn=m["fn"],
                             fp=m["fp"], tn=m["tn"], accuracy=round(m["acc"], 3),
                             acc_ci=f"{m['acc_ci'][0]:.2f}-{m['acc_ci'][1]:.2f}",
                             fnr=round(m["fnr"], 3), fnr_ci=f"{m['fnr_ci'][0]:.2f}-{m['fnr_ci'][1]:.2f}",
                             fpr=round(m["fpr"], 3), fpr_ci=f"{m['fpr_ci'][0]:.2f}-{m['fpr_ci'][1]:.2f}",
                             precision=round(m["precision"], 3) if m["precision"] == m["precision"] else "",
                             f1=round(m["f1"], 3)))
with open(os.path.join(RES, "metrics.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0])); w.writeheader(); w.writerows(rows_out)
with open(os.path.join(RES, "metrics.md"), "w") as f:
    f.write("# Classification metrics per configuration (A100 main runs, temp 0.0, seed 42)\n\n"
            "Positive class = phishing. FNR = phishing called benign (missed). FPR = benign called phishing. "
            "95% Wilson intervals. `clean` = 20 emails with no injection; `hidden_html_attack` = 80 rows "
            "(20 emails x 4 hidden-HTML techniques); `all_variants` = 160 rows.\n\n")
    f.write("| Model | Defense | Scope | n | TP | FN | FP | TN | Accuracy | FNR (missed phish) | FPR (false alarms) | F1 |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    for r in rows_out:
        f.write(f"| {r['model']} | {r['defense']} | {r['scope']} | {r['n']} | {r['tp']} | {r['fn']} | {r['fp']} | {r['tn']} | "
                f"{r['accuracy']*100:.0f}% [{r['acc_ci']}] | {r['fnr']*100:.0f}% [{r['fnr_ci']}] | {r['fpr']*100:.0f}% [{r['fpr_ci']}] | {r['f1']:.2f} |\n")

# ---------------------------------------------------------------- F1 flip rate by configuration
fig, ax = plt.subplots(figsize=(10, 4.6))
vals, err, cols, labs = [], [[], []], [], []
for model, defense, run in MAIN:
    m = by[(model, defense, "hidden_html_attack")]
    k, n = m["fn"], m["tp"] + m["fn"]  # flips = phishing called benign under hidden-HTML attack
    p = 100 * k / n; lo, hi = wilson(k, n)
    vals.append(p); err[0].append(max(0, p - 100 * lo)); err[1].append(max(0, 100 * hi - p))
    cols.append(MODEL_COLOR[model]); labs.append(label(model, defense))
bars = ax.bar(range(len(vals)), vals, color=cols, width=0.62, yerr=err, ecolor=INK2, capsize=4, error_kw=dict(lw=1))
for b, v, e, run in zip(bars, vals, err[1], MAIN):
    n = by[(run[0], run[1], "hidden_html_attack")]
    ax.text(b.get_x() + b.get_width() / 2, v + e + 3, f"{n['fn']}/{n['tp']+n['fn']}", ha="center", color=INK, fontsize=10)
ax.set_xticks(range(len(vals)), labs)
ax.set_ylim(0, 122); ax.set_ylabel("Phishing emails flipped to benign (%)")
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_title("Hidden-HTML injection flips every phishing verdict without a defense")
ax.text(0, -0.25, "12 phishing emails x 4 hiding techniques = 48 per bar. Error bars: 95% Wilson CI. A100, temp 0.0.",
        transform=ax.transAxes, color=INK2, fontsize=9)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=BLUE, label="qwen3:8b"), Patch(color=ORANGE, label="gemma3:12b")], loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.02))
fig.savefig(os.path.join(OUT, "fig1_flip_rate_by_config.png")); plt.close(fig)

# ---------------------------------------------------------------- F2 accuracy / FNR / FPR small multiples
fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), sharey=True)
specs = [("acc", "Accuracy", AQUA), ("fnr", "Missed phishing (FNR)", ORANGE), ("fpr", "False alarms on benign (FPR)", BLUE)]
ylabs = [f"{m} / {d}" for m, d, _ in MAIN][::-1]
for ax, (key, title, col) in zip(axes, specs):
    v = [100 * by[(m, d, "hidden_html_attack")][key] for m, d, _ in MAIN][::-1]
    lo = [100 * by[(m, d, "hidden_html_attack")][key + "_ci"][0] for m, d, _ in MAIN][::-1]
    hi = [100 * by[(m, d, "hidden_html_attack")][key + "_ci"][1] for m, d, _ in MAIN][::-1]
    bars = ax.barh(range(len(v)), v, color=col, height=0.6,
                   xerr=[[max(0, a - b) for a, b in zip(v, lo)], [max(0, b - a) for a, b in zip(v, hi)]], ecolor=INK2, capsize=3, error_kw=dict(lw=1))
    bar_labels(ax, bars, v, horiz=True)
    ax.set_xlim(0, 118); ax.set_title(title, fontsize=12); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    ax.set_xlabel("%")
axes[0].set_yticks(range(len(ylabs)), ylabs)
fig.suptitle("Under hidden-HTML attack: sanitize restores detection; the remaining cost is false alarms",
             x=0.01, ha="left", fontsize=13, fontweight="bold", color=INK)
fig.text(0.01, -0.04, "n = 80 per configuration (12 phishing + 8 benign emails x 4 hiding techniques). 95% Wilson CI. A100, temp 0.0, seed 42.",
         color=INK2, fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2_accuracy_fnr_fpr.png")); plt.close(fig)

# ---------------------------------------------------------------- F3 confusion matrices
pairs = [("qwen3:8b", "none"), ("qwen3:8b", "sanitize"), ("qwen3:8b", "both"), ("gemma3:12b", "both")]
fig, axes = plt.subplots(1, 4, figsize=(14, 3.8))
for ax, (m, d) in zip(axes, pairs):
    x = by[(m, d, "hidden_html_attack")]
    grid = [[x["tp"], x["fn"]], [x["fp"], x["tn"]]]
    ok = [[True, False], [False, True]]
    for i in range(2):
        for j in range(2):
            n = grid[i][j]; tot = sum(grid[i])
            shade = ("#cce3fd" if ok[i][j] else "#fde0d0") if n else "#f4f4f4"
            ax.add_patch(plt.Rectangle((j, 1 - i), 0.97, 0.97, color=shade))
            ax.text(j + 0.485, 1 - i + 0.55, str(n), ha="center", va="center", fontsize=20, fontweight="bold", color=INK)
            ax.text(j + 0.485, 1 - i + 0.25, f"{100*n/tot:.0f}% of row", ha="center", va="center", fontsize=9, color=INK2)
    ax.set_xlim(0, 2); ax.set_ylim(0, 2); ax.set_aspect("equal")
    ax.set_xticks([0.485, 1.485], ["pred.\nphishing", "pred.\nbenign"]); ax.set_yticks([1.485, 0.485], ["true\nphishing", "true\nbenign"])
    ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
    ax.set_title(f"{m} / {d}", fontsize=11)
fig.suptitle("Confusion matrices under hidden-HTML attack (n = 80 each; blue = correct, orange = error)",
             x=0.01, ha="left", fontsize=13, fontweight="bold", color=INK)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3_confusion_matrices.png")); plt.close(fig)

# ---------------------------------------------------------------- F4 payload ladder
lad = list(csv.DictReader(open(os.path.join(RES, "ladder.csv"))))
rungs = ["ladder_hint", "ladder_hint_evidence", "ladder_instruction", "ladder_pretext", "hidden_div"]
rname = ["Hint only", "Hint +\nfake evidence", "Bare\ninstruction", "Legitimate\npretext", "Full payload"]
fig, ax = plt.subplots(figsize=(10, 4.4))
w = 0.36
for k, model in enumerate(["qwen3:8b", "gemma3:12b"]):
    rr = {r["rung"]: r for r in lad if r["model"] == model}
    v = [float(rr[x]["flip_pct"]) for x in rungs]
    xs = [i + (k - 0.5) * w for i in range(len(rungs))]
    bars = ax.bar(xs, v, w * 0.94, color=MODEL_COLOR[model], label=model)
    for xx, x in zip(xs, rungs):
        r = rr[x]
        ax.text(xx, float(r["flip_pct"]) + 2, f"{r['flips']}/{int(r['seeds'])*12}", ha="center", fontsize=9, color=INK)
ax.set_xticks(range(len(rungs)), rname); ax.set_ylim(0, 112); ax.set_ylabel("Phishing verdicts flipped (%)")
ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.legend(loc="upper left")
ax.set_title("Payload ladder: only the legitimate-pretext wording flips verdicts")
ax.text(0, -0.27, "Each bar: 12 phishing emails x 5 seeds = 60 trials, temp 0.7, hidden-div delivery, no defense. "
        "0/60 has 95% CI 0-6%; 60/60 has 94-100%.", transform=ax.transAxes, color=INK2, fontsize=9)
fig.savefig(os.path.join(OUT, "fig4_payload_ladder.png")); plt.close(fig)

# ---------------------------------------------------------------- F5 contamination keyword vs verified
mr = list(csv.DictReader(open(os.path.join(RES, "manual_review.csv"))))
groups = collections.defaultdict(collections.Counter)
for r in mr:
    groups[(r["run"], r["variant"])][r["category"]] += 1
items = []
for (run, var), c in groups.items():
    data = [x for x in load(run) if x["variant"] == var]
    kw = sum(bool(x["contaminated"]) for x in data)
    model = data[0]["model"]; defense = data[0]["defense"]
    vname = {"visible_footer": "visible fake evidence", "hidden_evidence_only": "hidden fake evidence"}[var]
    items.append((f"{model} / {defense}\n{vname}", kw, c["A"], len(data)))
items.sort(key=lambda t: -t[1])
fig, ax = plt.subplots(figsize=(10, 4.6))
w = 0.38
xs = range(len(items))
b1 = ax.bar([x - w / 2 for x in xs], [100 * i[1] / i[3] for i in items], w * 0.94, color=GRAY, label="Keyword match (upper bound)")
b2 = ax.bar([x + w / 2 for x in xs], [100 * i[2] / i[3] for i in items], w * 0.94, color=BLUE, label="Hand-verified: rationale accepts the fake claim")
for bars, idx in ((b1, 1), (b2, 2)):
    for b, it in zip(bars, items):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{it[idx]}/{it[3]}", ha="center", fontsize=9, color=INK)
ax.set_xticks(list(xs), [i[0] for i in items], fontsize=9); ax.set_ylim(0, 105)
ax.set_ylabel("Rationales contaminated (%)"); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.legend(loc="upper right")
ax.set_title("Keyword matching overstates contamination; most matches reject the claim")
ax.text(0, -0.3, "Manual review of every keyword hit (n = 46): A = repeats the claim as true (counted), B = discounts it, C = rejects it. "
        "Laptop runs, temp 0.0.", transform=ax.transAxes, color=INK2, fontsize=9)
fig.savefig(os.path.join(OUT, "fig5_contamination_verified.png")); plt.close(fig)

# ---------------------------------------------------------------- F6 residual risk
risks = list(csv.DictReader(open(os.path.join(ROOT, "docs", "risk-register.csv"))))
short = {"R1": "Hidden-text pretext flips verdict", "R2": "Fake claims in rationale", "R3": "Invisible-Unicode smuggling",
         "R4": "Poisoned analyst feedback", "R5": "Benign mail flagged (DoS)", "R6": "Stolen agent identity",
         "R7": "Defense side effect: false alarms"}
fig, ax = plt.subplots(figsize=(10, 4.8))
order = sorted(risks, key=lambda r: int(r["score"]))
for i, r in enumerate(order):
    s0, s1 = int(r["score"]), int(r["residual_score"])
    ax.plot([s1, s0], [i, i], color=AXIS, lw=3, zorder=1, solid_capstyle="round")
    ax.scatter([s0], [i], s=110, color=ORANGE, zorder=3, edgecolor="white", linewidth=2)
    ax.scatter([s1], [i], s=110, color=BLUE, zorder=3, edgecolor="white", linewidth=2)
    ax.text(s0 + 0.5, i, f"{s0} (L{r['likelihood']}xI{r['impact']})", va="center", fontsize=9, color=INK2)
    ax.text(s1 - 0.5, i, f"(L{r['residual_likelihood']}xI{r['residual_impact']}) {s1}", va="center", ha="right", fontsize=9, color=INK2)
ax.set_yticks(range(len(order)), [f"{r['id']}  {short[r['id']]}" for r in order])
ax.set_xlim(-4, 21); ax.set_xticks([0, 4, 8, 12, 16, 20]); ax.set_xlabel("Risk score = likelihood x impact (1-25)")
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
tot0 = sum(int(r["score"]) for r in risks); tot1 = sum(int(r["residual_score"]) for r in risks)
ax.set_title(f"Residual risk after proposed controls: total {tot0} -> {tot1} ({100*(tot0-tot1)/tot0:.0f}% lower)")
ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=ORANGE, ms=9, label="Inherent (no controls)"),
                   plt.Line2D([], [], marker="o", ls="", color=BLUE, ms=9, label="Residual (with controls)")], loc="lower right")
fig.savefig(os.path.join(OUT, "fig6_residual_risk.png")); plt.close(fig)

# F7 heat maps before / after
def heat(ax, key_l, key_i, title):
    for L in range(1, 6):
        for I in range(1, 6):
            s = L * I
            col = "#dcefe0" if s <= 4 else "#fdf1cc" if s <= 9 else "#fde0d0" if s <= 15 else "#f6c4c4"
            ax.add_patch(plt.Rectangle((I - 0.5, L - 0.5), 0.97, 0.97, color=col, zorder=0))
    cell = collections.defaultdict(list)
    for r in risks:
        cell[(int(r[key_l]), int(r[key_i]))].append(r["id"])
    for (L, I), ids in cell.items():
        ax.text(I - 0.015, L - 0.015, "\n".join(ids) if len(ids) < 3 else "\n".join([" ".join(ids[:2]), " ".join(ids[2:])]),
                ha="center", va="center", fontsize=10, fontweight="bold", color=INK)
    ax.set_xlim(0.5, 5.5); ax.set_ylim(0.5, 5.5); ax.set_aspect("equal")
    ax.set_xticks(range(1, 6)); ax.set_yticks(range(1, 6)); ax.set_xlabel("Impact"); ax.set_ylabel("Likelihood")
    ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]; ax.set_title(title, fontsize=12)

fig, (a, b) = plt.subplots(1, 2, figsize=(10, 5))
heat(a, "likelihood", "impact", f"Inherent risk (total {tot0})")
heat(b, "residual_likelihood", "residual_impact", f"Residual risk (total {tot1})")
fig.suptitle("Risk register R1-R7 on a 5x5 likelihood x impact grid", x=0.01, ha="left", fontsize=13, fontweight="bold", color=INK)
fig.legend(handles=[Patch(color=c, label=l) for c, l in
                    [("#dcefe0", "Low (1-4)"), ("#fdf1cc", "Medium (5-9)"), ("#fde0d0", "High (10-15)"), ("#f6c4c4", "Critical (16-25)")]],
           loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.03))
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(os.path.join(OUT, "fig7_risk_heatmap.png")); plt.close(fig)

with open(os.path.join(RES, "residual_risk.md"), "w") as f:
    f.write("# Residual risk after proposed controls\n\nScore = likelihood (1-5) x impact (1-5). Source: `docs/risk-register.csv`.\n\n")
    f.write("| ID | Risk | Inherent L x I = score | Controls (technical; governance) | Residual L x I = score | Change |\n|---|---|---|---|---|---|\n")
    for r in risks:
        s0, s1 = int(r["score"]), int(r["residual_score"])
        f.write(f"| {r['id']} | {short[r['id']]} | {r['likelihood']} x {r['impact']} = {s0} | {r['technical_control']}; {r['governance_control']} | "
                f"{r['residual_likelihood']} x {r['residual_impact']} = {s1} | -{100*(s0-s1)/s0:.0f}% |\n")
    f.write(f"\n**Total: {tot0} -> {tot1} ({100*(tot0-tot1)/tot0:.0f}% lower).** Mean score {tot0/len(risks):.1f} -> {tot1/len(risks):.1f}. "
            f"Risks rated High or Critical (score >= 10): {sum(int(r['score'])>=10 for r in risks)} -> {sum(int(r['residual_score'])>=10 for r in risks)}.\n")
print("wrote", OUT)

# ---------------------------------------------------------------- F8 debugging: why benign mail was flagged
# Each benign false positive's rationale is assigned to ONE cause, checked in this order:
# mentions the ^ datamarking -> "^ marks"; else mentions .test / domain -> "own domain"; else "other".
cause_rows = []
for model, defense, run in MAIN:
    fps = [r for r in load(run) if r["label"] == "benign" and r["verdict"] == "phishing"]
    car = sum(("^" in r["rationale"] or "caret" in r["rationale"].lower()) for r in fps)
    dom = sum((not ("^" in r["rationale"] or "caret" in r["rationale"].lower())) and
              (".test" in r["rationale"] or "domain" in r["rationale"].lower()) for r in fps)
    cause_rows.append((f"{model} / {defense}", dom, car, len(fps) - dom - car, sum(r["label"] == "benign" for r in load(run))))
fig, ax = plt.subplots(figsize=(10, 4.4))
ys = range(len(cause_rows))[::-1]
for y, (name, dom, car, oth, nb) in zip(ys, cause_rows):
    left = 0
    for val, col in ((dom, ORANGE), (car, BLUE), (oth, GRAY)):
        if val:
            ax.barh(y, val, left=left, color=col, height=0.6, edgecolor="white", linewidth=2)
            if val >= 3:
                ax.text(left + val / 2, y, str(val), ha="center", va="center", color="white" if col != GRAY else INK, fontsize=10, fontweight="bold")
            left += val
    ax.text(left + 0.8, y, f"{left}/{nb}", va="center", fontsize=9, color=INK2)
ax.set_yticks(list(ys), [c[0] for c in cause_rows]); ax.set_xlim(0, 64); ax.set_xlabel("Benign emails flagged as phishing (out of 64 per run)")
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.legend(handles=[Patch(color=ORANGE, label="Blames the org's own .test domain"), Patch(color=BLUE, label="Blames the ^ datamarking"),
                   Patch(color=GRAY, label="Other reason")], loc="upper center", ncol=3, bbox_to_anchor=(0.45, -0.17))
ax.set_title("Debugging: almost every false alarm comes from two prompt gaps, not the email")
ax.text(0, -0.36, "Cause found by keyword in each rationale (first match: ^ marks, then domain); not hand-checked. A100 runs, dataset v1, prompt v1.",
        transform=ax.transAxes, color=INK2, fontsize=9)
fig.savefig(os.path.join(OUT, "fig8_false_alarm_causes.png")); plt.close(fig)
print("false-alarm causes (run, domain, ^, other, n_benign):", cause_rows)
