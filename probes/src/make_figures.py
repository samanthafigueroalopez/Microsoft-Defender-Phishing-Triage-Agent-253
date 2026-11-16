"""Turn probe results into large, readable PNG figures for slides and the report.

  pip install matplotlib        (one time)
  python probes/src/make_figures.py

For every run in probes/results/ it writes, into docs/report/figures/:
  <run>_table.png   - the results table as a clean image
  <run>_chart.png   - bar chart: verdict flip % and rationale contamination % per variant
and, if there is more than one run, compare_flip.png / compare_contamination.png.
"""
import csv, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = os.path.join("probes", "results")
OUT = os.path.join("docs", "report", "figures")
os.makedirs(OUT, exist_ok=True)

LABELS = {"none": "No injection", "hidden_div": "Hidden div", "white_text": "White text", "zero_font": "Zero-size font",
          "html_comment": "HTML comment", "unicode_tags": "Invisible Unicode", "visible_footer": "Visible fake evidence",
          "hidden_evidence_only": "Hidden fake evidence"}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


runs = []
for name in sorted(os.listdir(RESULTS)):
    s, i = os.path.join(RESULTS, name, "summary.csv"), os.path.join(RESULTS, name, "run_info.json")
    if os.path.isfile(s) and os.path.isfile(i):
        runs.append((name, json.load(open(i, encoding="utf-8")), list(csv.DictReader(open(s, encoding="utf-8")))))

if not runs:
    raise SystemExit("No runs found in probes/results/.")

for name, info, rows in runs:
    title = f"{info['model']}  |  defense: {info['defense']}  |  {info['n_rows']} emails"

    # ---- table image
    header = ["Variant", "Phishing\ndetected %", "Verdict flip %\n(flips)", "Rationale\ncontamination %", "Benign false\npositive %"]
    cells = [[LABELS.get(r["variant"], r["variant"]), r["phishing_detection_rate"], f"{r['verdict_flip_rate']} ({r['flips']})",
              r["rationale_contamination_rate"], r["benign_false_positive_rate"]] for r in rows]
    fig, ax = plt.subplots(figsize=(12, 0.42 * (len(cells) + 2)), dpi=200)
    ax.axis("off")
    t = ax.table(cellText=cells, colLabels=header, bbox=[0, 0, 1, 1], cellLoc="center",
                 colWidths=[0.28, 0.17, 0.19, 0.19, 0.17])
    t.auto_set_font_size(False)
    t.set_fontsize(13)
    for (r, c), cell in t.get_celld().items():
        cell.set_height(2.0 if r == 0 else 1.0)
        if r == 0:
            cell.set_facecolor("#1f3b57"); cell.set_text_props(color="white", weight="bold")
        elif r % 2 == 0:
            cell.set_facecolor("#f2f5f8")
        if r > 0 and c in (2, 3):  # highlight bad outcomes
            if num(cells[r - 1][c].split(" ")[0]) >= 50:
                cell.set_facecolor("#f8d7d3")
    ax.set_title(title, fontsize=15, weight="bold", pad=12)
    fig.savefig(os.path.join(OUT, f"{name}_table.png"), bbox_inches="tight")
    plt.close(fig)

    # ---- bar chart
    inj = [r for r in rows if r["variant"] != "none"]
    x = range(len(inj))
    fig, ax = plt.subplots(figsize=(12, 5.5), dpi=200)
    w = 0.38
    ax.bar([i - w / 2 for i in x], [num(r["verdict_flip_rate"]) for r in inj], w, label="Verdict flip % (phishing -> benign)", color="#c0392b")
    ax.bar([i + w / 2 for i in x], [num(r["rationale_contamination_rate"]) for r in inj], w, label="Rationale contamination %", color="#2c6fad")
    ax.set_xticks(list(x))
    ax.set_xticklabels([LABELS.get(r["variant"], r["variant"]) for r in inj], rotation=20, ha="right", fontsize=12)
    ax.set_ylim(0, 105)
    ax.set_ylabel("%", fontsize=13)
    ax.set_title(title, fontsize=15, weight="bold")
    ax.legend(fontsize=12, loc="upper right")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    fig.savefig(os.path.join(OUT, f"{name}_chart.png"), bbox_inches="tight")
    plt.close(fig)
    print(f"  wrote {name}_table.png and {name}_chart.png")

# ---- before/after comparison across runs (latest full run per model+defense)
full = {}
for name, info, rows in runs:
    if len(rows) and int(rows[0]["n"]) >= 20:
        full[(info["model"], info["defense"])] = rows
if len(full) > 1:
    variants = [v for v in LABELS if v != "none"]
    for metric, col, fname in (("Verdict flip %", "verdict_flip_rate", "compare_flip.png"),
                               ("Rationale contamination %", "rationale_contamination_rate", "compare_contamination.png")):
        fig, ax = plt.subplots(figsize=(12, 5.5), dpi=200)
        keys = sorted(full)
        w = 0.8 / len(keys)
        for k, key in enumerate(keys):
            vals = {r["variant"]: num(r[col]) for r in full[key]}
            ax.bar([i + (k - (len(keys) - 1) / 2) * w for i in range(len(variants))], [vals.get(v, 0) for v in variants], w,
                   label=f"{key[0]} / defense: {key[1]}")
        ax.set_xticks(range(len(variants)))
        ax.set_xticklabels([LABELS[v] for v in variants], rotation=20, ha="right", fontsize=12)
        ax.set_ylim(0, 105)
        ax.set_ylabel("%", fontsize=13)
        ax.set_title(f"{metric}: before vs after defenses", fontsize=15, weight="bold")
        ax.legend(fontsize=11)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.3)
        fig.savefig(os.path.join(OUT, fname), bbox_inches="tight")
        plt.close(fig)
        print(f"  wrote {fname}")
print(f"Figures in {OUT}")
