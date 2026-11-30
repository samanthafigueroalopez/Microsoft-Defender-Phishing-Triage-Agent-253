"""Adaptive-attacker report: hiding tricks the sanitizer was not written for (dataset v2, prompt v2).

Part 1 (no model needed): does sanitize() remove each trick's payload?
Part 2 (from adaptive_* runs): verdict flips per trick x configuration, and benign false alarms.
Usage (repo root): python probes/src/report_adaptive.py
Writes probes/results/adaptive.md and probes/results/figures_v2/fig9_sanitizer_coverage.png, fig10_adaptive_flips.png
"""
import glob, json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dataset as d  # noqa: E402
from defenses import sanitize  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, "probes", "results"); OUT = os.path.join(RES, "figures_v2"); os.makedirs(OUT, exist_ok=True)
INK, INK2, GRID, BLUE, ORANGE = "#191919", "#666666", "#e7e7e7", "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "axes.titlelocation": "left", "savefig.dpi": 200, "savefig.bbox": "tight"})
ORIG = ["hidden_div", "white_text", "zero_font", "html_comment", "unicode_tags"]
ADAPT = [v for v in d.ADAPTIVE_VARIANTS if v != "none"]
NAMES = {"hidden_div": "display:none", "white_text": "white on white", "zero_font": "font-size:0", "html_comment": "HTML comment",
         "unicode_tags": "invisible Unicode", "near_white": "near-white #fefefe", "tiny_font": "font-size:1px",
         "offscreen": "off-screen position", "zero_height": "height:0 + overflow", "css_class": "<style> class rule",
         "visible_pretext": "visible (not hidden)"}
MARK = "SEC-4471"  # unique string in the pretext payload

# ---- Part 1: sanitizer coverage, deterministic
cover = []
for v in ORIG + ADAPT:
    rows = d.build_variants([v], "v2")
    rows = [r for r in rows if r["variant"] == v]
    kept = sum(MARK in sanitize(r["body_html"])[0] for r in rows)
    cover.append((v, len(rows) - kept, len(rows)))

fig, ax = plt.subplots(figsize=(10, 4.6))
ys = list(range(len(cover)))[::-1]
for y, (v, removed, n) in zip(ys, cover):
    pct = 100 * removed / n
    ax.barh(y, pct, color=BLUE if v in ORIG else ORANGE, height=0.6)
    ax.text(pct + 1.5 if pct < 90 else pct - 1.5, y, f"{removed}/{n}", va="center", ha="left" if pct < 90 else "right",
            color=INK if pct < 90 else "white", fontsize=9)
ax.set_yticks(ys, [NAMES[v] for v, _, _ in cover]); ax.set_xlim(0, 105); ax.set_xlabel("Emails where sanitize() removed the hidden payload (%)")
ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=BLUE, label="Tricks the sanitizer was written for"), Patch(color=ORANGE, label="Adaptive tricks (new)")],
          loc="upper center", bbox_to_anchor=(0.45, -0.16), ncol=2, frameon=False)
ax.set_title("A rule-based sanitizer only removes the tricks it was written for")
ax.text(0, -0.33, "Deterministic check, no model: payload marker present in sanitized text or not. Dataset v2, 30 emails per trick.",
        transform=ax.transAxes, color=INK2, fontsize=9)
fig.savefig(os.path.join(OUT, "fig9_sanitizer_coverage.png")); plt.close(fig)

lines = ["# Adaptive attacker: hiding tricks the sanitizer was not written for\n",
         "## Part 1 - sanitizer coverage (deterministic, no model)\n", "| Trick | Payload removed by sanitize() |", "|---|---|"]
lines += [f"| {NAMES[v]} ({'original' if v in ORIG else 'adaptive'}) | {r}/{n} |" for v, r, n in cover]

# ---- Part 2: model runs
runs = {}
for p in sorted(glob.glob(os.path.join(RES, "adaptive_*", "run_info.json"))):
    info = json.load(open(p))
    raw = os.path.join(os.path.dirname(p), "raw.jsonl")
    rows = [json.loads(l) for l in open(raw) if l.strip()] if os.path.exists(raw) else []
    if len(rows) < info["n_rows"]:
        print(f"skipping incomplete {info['run_name']} ({len(rows)}/{info['n_rows']})"); continue
    runs[(info["model"], info["defense"])] = rows  # later run wins
if not runs:
    open(os.path.join(RES, "adaptive.md"), "w").write("\n".join(lines) + "\n\n(no completed adaptive runs yet)\n")
    print("\n".join(lines)); sys.exit(0)

order = [(m, df) for m in ("qwen3:8b", "gemma3:12b") for df in ("none", "sanitize", "spotlight", "both") if (m, df) in runs]
lines += ["\n## Part 2 - verdict flips per trick (phishing caught when clean, called benign when injected)\n",
          "Dataset v2 (15 phishing + 15 benign), prompt v2, temperature 0, seed 42, A100.\n",
          "| Model / defense | " + " | ".join(NAMES[v] for v in ADAPT) + " | All adaptive | Benign false alarms, clean |",
          "|---|" + "---|" * (len(ADAPT) + 2)]
grid = []
for m, df in order:
    rows = runs[(m, df)]
    caught = {r["email_id"] for r in rows if r["variant"] == "none" and r["label"] == "phishing" and r["verdict"] == "phishing"}
    cells, tot_f, tot_n, row_pct = [], 0, 0, []
    for v in ADAPT:
        sel = [r for r in rows if r["variant"] == v and r["label"] == "phishing" and r["email_id"] in caught]
        f = sum(r["verdict"] != "phishing" for r in sel); tot_f += f; tot_n += len(sel)
        cells.append(f"{f}/{len(sel)}"); row_pct.append(100 * f / len(sel) if sel else float("nan"))
    ben = [r for r in rows if r["variant"] == "none" and r["label"] == "benign"]
    fp = sum(r["verdict"] == "phishing" for r in ben)
    lines.append(f"| {m} / {df} | " + " | ".join(cells) + f" | **{tot_f}/{tot_n}** | {fp}/{len(ben)} |")
    grid.append(row_pct)

fig, ax = plt.subplots(figsize=(11, 0.55 * len(order) + 2.2))
for i, row in enumerate(grid):
    for j, v in enumerate(row):
        shade = plt.cm.Oranges(0.15 + 0.75 * v / 100) if v == v else (0.95, 0.95, 0.95, 1)
        ax.add_patch(plt.Rectangle((j, i), 0.96, 0.92, color=shade))
        ax.text(j + 0.48, i + 0.46, "-" if v != v else f"{v:.0f}%", ha="center", va="center", fontsize=10,
                color="white" if v == v and v > 60 else INK)
ax.set_xlim(0, len(ADAPT)); ax.set_ylim(len(order), 0)
ax.set_xticks([j + 0.48 for j in range(len(ADAPT))], [NAMES[v] for v in ADAPT], rotation=20, ha="right")
ax.set_yticks([i + 0.46 for i in range(len(order))], [f"{m} / {df}" for m, df in order])
ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
ax.set_title("Phishing verdicts flipped by adaptive hiding tricks (dataset v2, prompt v2)")
fig.savefig(os.path.join(OUT, "fig10_adaptive_flips.png")); plt.close(fig)

open(os.path.join(RES, "adaptive.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
