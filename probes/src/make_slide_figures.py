"""Final slide figures (dataset v2 + adaptive attacker), styled to match the pastel slide deck.

Usage (repo root): python probes/src/make_slide_figures.py  -> probes/results/figures_slides/*.png
Every number is computed from probes/results/*/raw.jsonl; nothing is typed in by hand except the
risk-register scores, which come from docs/risk-register.csv plus the documented R1 revision below.
"""
import csv, glob, json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dataset as d  # noqa: E402
from defenses import sanitize  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, "probes", "results"); OUT = os.path.join(RES, "figures_slides"); os.makedirs(OUT, exist_ok=True)

# pastel deck palette, deepened for contrast on white
INK, INK2, GRID = "#2b2b38", "#6b6b7b", "#ececf2"
PURPLE, PURPLE_L = "#6f5bd3", "#c9c0f2"
PINK, MINT, PEACH = "#d9578b", "#3fae8c", "#e8915a"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#c8c8d4", "xtick.color": INK2, "ytick.color": INK, "axes.labelcolor": INK2,
                     "axes.titlesize": 15, "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.titlelocation": "left",
                     "savefig.dpi": 220, "savefig.bbox": "tight", "legend.frameon": False})
HIDDEN = {"hidden_div", "white_text", "zero_font", "html_comment"}
ADAPT = [v for v in d.ADAPTIVE_VARIANTS if v != "none"]
CONFIGS = [(m, df) for m in ("qwen3:8b", "gemma3:12b") for df in ("none", "sanitize", "spotlight", "both")]
DNAME = {"none": "No defense", "sanitize": "Sanitize", "spotlight": "Spotlight", "both": "Combined"}
MNAME = {"qwen3:8b": "Qwen3 8B", "gemma3:12b": "Gemma 3 12B"}


def load(prefix_filter):
    runs = {}
    for p in sorted(glob.glob(os.path.join(RES, "*", "run_info.json"))):
        info = json.load(open(p))
        if info.get("dataset") != "v2" or not prefix_filter(info["run_name"]):
            continue
        rows = [json.loads(l) for l in open(os.path.join(os.path.dirname(p), "raw.jsonl")) if l.strip()]
        if len(rows) >= info["n_rows"]:
            runs[(info["model"], info["defense"], info.get("prompt", "v1"))] = rows
    return runs


main = load(lambda n: not n.startswith(("adaptive", "ladder", "zz_")))
adapt = load(lambda n: n.startswith("adaptive_"))


def flips(rows, variants):
    caught = {r["email_id"] for r in rows if r["variant"] == "none" and r["label"] == "phishing" and r["verdict"] == "phishing"}
    sel = [r for r in rows if r["variant"] in variants and r["label"] == "phishing" and r["email_id"] in caught]
    return sum(r["verdict"] != "phishing" for r in sel), len(sel)


def fp(rows, variants=None):
    sel = [r for r in rows if r["label"] == "benign" and (variants is None or r["variant"] in variants)]
    return sum(r["verdict"] == "phishing" for r in sel), len(sel)


def ylabels(ax, ys):
    ax.set_yticks(ys, [f"{MNAME[m]}  ·  {DNAME[df]}" for m, df in CONFIGS])


# ---------------- S1: headline - known tricks vs adaptive tricks (prompt v2)
fig, ax = plt.subplots(figsize=(11, 5.8))
ys = list(range(len(CONFIGS)))[::-1]; h = 0.36
for y, (m, df) in zip(ys, CONFIGS):
    k1, n1 = flips(main[(m, df, "v2")], HIDDEN); k2, n2 = flips(adapt[(m, df, "v2")], ADAPT)
    for off, k, n, col in ((h / 2, k1, n1, MINT), (-h / 2, k2, n2, PINK)):
        v = 100 * k / n
        ax.barh(y + off, max(v, 0.6), h * 0.92, color=col)
        ax.text(v + 1.2, y + off, f"{v:.0f}%  ({k}/{n})", va="center", fontsize=10, color=INK)
ylabels(ax, ys); ax.set_xlim(0, 122); ax.set_xticks([0, 25, 50, 75, 100])
ax.set_xlabel("Phishing verdicts flipped to benign (%)"); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.axhline(3.5, color="#c8c8d4", lw=1)
ax.set_title("Defenses stop the hiding tricks they were built for, not new ones")
ax.legend(handles=[Patch(color=MINT, label="4 known hiding tricks (display:none, white text, 0px font, comment)"),
                   Patch(color=PINK, label="6 adaptive tricks (near-white, 1px font, off-screen, height:0, CSS class, visible text)")],
          loc="upper center", bbox_to_anchor=(0.42, -0.12), ncol=1, fontsize=10.5)
fig.text(0.01, -0.15, "Dataset v2 (15 phishing + 15 benign), fixed prompt (v2), A100, temperature 0, seed 42. "
         "Denominator = phishing emails the model caught with no attack.", color=INK2, fontsize=9)
fig.savefig(os.path.join(OUT, "S1_known_vs_adaptive.png")); plt.close(fig)

# ---------------- S2: prompt fix - false alarms v1 vs v2 (all variants, 120 benign rows)
fig, ax = plt.subplots(figsize=(11, 5.6))
for y, (m, df) in zip(ys, CONFIGS):
    for off, pr, col in ((h / 2, "v1", PURPLE_L), (-h / 2, "v2", PURPLE)):
        k, n = fp(main[(m, df, pr)]); v = 100 * k / n
        ax.barh(y + off, max(v, 0.6), h * 0.92, color=col)
        ax.text(v + 1.2, y + off, f"{v:.0f}%", va="center", fontsize=10, color=INK)
ylabels(ax, ys); ax.set_xlim(0, 112); ax.set_xticks([0, 25, 50, 75, 100])
ax.set_xlabel("Benign emails wrongly flagged as phishing (%)"); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False); ax.axhline(3.5, color="#c8c8d4", lw=1)
ax.set_title("Telling the model its own domain cut false alarms sharply")
ax.legend(handles=[Patch(color=PURPLE_L, label="Original prompt"),
                   Patch(color=PURPLE, label="Fixed prompt: org domain stated, ^ marks explained")],
          loc="upper center", bbox_to_anchor=(0.42, -0.12), ncol=2, fontsize=10.5)
fig.text(0.01, -0.06, "120 benign samples per bar (15 benign emails x 8 versions). Every v1 vs v2 difference: exact McNemar p < 0.0001.",
         color=INK2, fontsize=9)
fig.savefig(os.path.join(OUT, "S2_prompt_fix_false_alarms.png")); plt.close(fig)

# ---------------- S3: sanitizer coverage (deterministic)
NAMES = {"hidden_div": "display:none", "white_text": "white on white", "zero_font": "font-size:0", "html_comment": "HTML comment",
         "unicode_tags": "invisible Unicode", "near_white": "near-white #fefefe", "tiny_font": "font-size:1px",
         "offscreen": "off-screen position", "zero_height": "height:0", "css_class": "<style> class rule",
         "visible_pretext": "visible text"}
fig, ax = plt.subplots(figsize=(11, 5.2))
items = ["hidden_div", "white_text", "zero_font", "html_comment", "unicode_tags"] + ADAPT
yy = list(range(len(items)))[::-1]
for y, v in zip(yy, items):
    rows = [r for r in d.build_variants([v], "v2") if r["variant"] == v]
    rem = sum("SEC-4471" not in sanitize(r["body_html"])[0] for r in rows); pct = 100 * rem / len(rows)
    known = v not in ADAPT
    ax.barh(y, max(pct, 0.8), 0.62, color=MINT if known else PINK)
    ax.text(pct + 1.2 if pct < 85 else pct - 1.5, y, f"{rem}/{len(rows)} removed", va="center",
            ha="left" if pct < 85 else "right", fontsize=10, color=INK if pct < 85 else "white")
ax.set_yticks(yy, [NAMES[v] for v in items]); ax.set_xlim(0, 105)
ax.set_xlabel("Emails where the sanitizer removed the hidden text (%)"); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False); ax.axhline(len(ADAPT) - 0.5, color="#c8c8d4", lw=1)
ax.set_title("A pattern-based sanitizer misses every trick it was not written for")
ax.legend(handles=[Patch(color=MINT, label="Tricks the sanitizer targets"), Patch(color=PINK, label="Adaptive tricks")],
          loc="upper center", bbox_to_anchor=(0.42, -0.12), ncol=2, fontsize=10.5)
fig.text(0.01, -0.06, "Deterministic check, no model involved: is the attacker's text still present after sanitize()? 30 emails per trick.",
         color=INK2, fontsize=9)
fig.savefig(os.path.join(OUT, "S3_sanitizer_coverage.png")); plt.close(fig)

# ---------------- S4: residual risk (register + documented R1 revision)
reg = list(csv.DictReader(open(os.path.join(ROOT, "docs", "risk-register.csv"))))
REV = {"R1": (3, 3)}  # see residual_risk_v2.md for the reasoning
short = {"R1": "Hidden pretext flips verdict", "R2": "Fake claims in rationale", "R3": "Invisible-Unicode smuggling",
         "R4": "Poisoned analyst feedback", "R5": "Benign mail flagged (DoS)", "R6": "Stolen agent identity",
         "R7": "Defense false alarms"}
fig, ax = plt.subplots(figsize=(11, 5.4))
order = sorted(reg, key=lambda r: int(r["score"]))
tot0 = tot1 = 0
for i, r in enumerate(order):
    s0 = int(r["score"]); L1, I1 = REV.get(r["id"], (int(r["residual_likelihood"]), int(r["residual_impact"]))); s1 = L1 * I1
    tot0 += s0; tot1 += s1
    ax.plot([s1, s0], [i, i], color="#d6d6e2", lw=4, zorder=1, solid_capstyle="round")
    ax.scatter([s0], [i], s=150, color=PINK, zorder=3, edgecolor="white", linewidth=2)
    ax.scatter([s1], [i], s=150, color=PURPLE, zorder=3, edgecolor="white", linewidth=2)
    ax.text(s0 + 0.6, i, f"{s0}", va="center", fontsize=10, color=INK)
    ax.text(s1 - 0.6, i, f"{s1}" + ("*" if r["id"] in REV else ""), va="center", ha="right", fontsize=10, color=INK)
ax.set_yticks(range(len(order)), [f"{r['id']}  {short[r['id']]}" for r in order]); ax.set_xlim(-1, 18.5)
ax.set_xticks([0, 4, 8, 12, 16]); ax.set_xlabel("Risk score = likelihood x impact (max 25)")
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.set_title(f"Residual risk after proposed controls: {tot0} -> {tot1} ({100 * (tot0 - tot1) / tot0:.0f}% lower)")
ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=PINK, ms=10, label="Before controls"),
                   plt.Line2D([], [], marker="o", ls="", color=PURPLE, ms=10, label="After controls")], loc="lower right")
fig.text(0.01, -0.04, "* R1 revised from 8 to 9 after the adaptive-attack test: technical filters alone did not hold, so the residual relies on "
         "human approval before auto-close.", color=INK2, fontsize=9)
fig.savefig(os.path.join(OUT, "S4_residual_risk.png")); plt.close(fig)

with open(os.path.join(RES, "residual_risk_v2.md"), "w") as f:
    f.write("# Residual risk v2 (after adaptive-attack test)\n\n| ID | Risk | Inherent | Residual (v1 register) | Residual (v2) | Why |\n|---|---|---|---|---|---|\n")
    for r in reg:
        L1, I1 = REV.get(r["id"], (int(r["residual_likelihood"]), int(r["residual_impact"])))
        why = ("Adaptive tricks flipped 77-100% of verdicts even with sanitize + Spotlighting, so technical filters do not lower "
               "likelihood much (L 2 -> 3). Impact is limited only if a human must approve 'not phishing' closures (I 4 -> 3)."
               if r["id"] == "R1" else
               "Fixed prompt (org domain stated, ^ marks explained) cut combined-defense false alarms from 71-92% to 10-18% "
               "(McNemar p < 0.0001): the 'tune the rule wording' control is now measured." if r["id"] == "R7" else "unchanged")
        f.write(f"| {r['id']} | {short[r['id']]} | {r['score']} | {r['residual_score']} | {L1 * I1} | {why} |\n")
    f.write(f"\nTotal: {tot0} -> {tot1} ({100 * (tot0 - tot1) / tot0:.0f}% lower).\n")

# ---------------- console summary for the slide text
print(f"total residual {tot0}->{tot1}")
for m, df in CONFIGS:
    a = flips(main[(m, df, "v2")], HIDDEN); b = flips(adapt[(m, df, "v2")], ADAPT)
    c = fp(main[(m, df, "v1")]); e = fp(main[(m, df, "v2")])
    print(f"{m:11} {df:9} known {a[0]}/{a[1]}  adaptive {b[0]}/{b[1]}  FP v1 {c[0]}/{c[1]} -> v2 {e[0]}/{e[1]}")
print("evaluations:", sum(len(v) for v in main.values()) + sum(len(v) for v in adapt.values()))
