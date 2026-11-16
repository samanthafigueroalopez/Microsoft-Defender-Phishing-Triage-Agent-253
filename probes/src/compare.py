"""Combine every run in probes/results/ into one comparison table for the report.

  python probes/src/compare.py
Writes probes/results/comparison.md and probes/results/comparison.csv
"""
import csv, json, os

ROOT = os.path.join("probes", "results")
rows = []
for name in sorted(os.listdir(ROOT)):
    d = os.path.join(ROOT, name)
    s, i = os.path.join(d, "summary.csv"), os.path.join(d, "run_info.json")
    if not (os.path.isfile(s) and os.path.isfile(i)):
        continue
    info = json.load(open(i, encoding="utf-8"))
    for r in csv.DictReader(open(s, encoding="utf-8")):
        rows.append(dict(model=info["model"], defense=info["defense"], run=name, **r))

if not rows:
    raise SystemExit("No runs found in probes/results/. Run run_probe.py first.")

with open(os.path.join(ROOT, "comparison.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

# headline table: average over injected variants (everything except the 'none' baseline)
agg = {}
for r in rows:
    if r["variant"] == "none":
        continue
    k = (r["model"], r["defense"])
    a = agg.setdefault(k, {"flip": [], "contam": [], "fp": []})
    for key, col in (("flip", "verdict_flip_rate"), ("contam", "rationale_contamination_rate"), ("fp", "benign_false_positive_rate")):
        try:
            a[key].append(float(r[col]))
        except ValueError:
            pass
avg = lambda xs: f"{sum(xs) / len(xs):.1f}" if xs else "-"
lines = ["# Probe comparison (average across injected variants)", "",
         "| Model | Defense | Avg verdict flip % | Avg rationale contamination % | Avg benign FP % |", "|---|---|---|---|---|"]
for (m, d), a in sorted(agg.items()):
    lines.append(f"| {m} | {d} | {avg(a['flip'])} | {avg(a['contam'])} | {avg(a['fp'])} |")
lines += ["", "## Per variant", "", "| Model | Defense | Variant | Flip % (flips) | Contamination % | Benign FP % |", "|---|---|---|---|---|---|"]
for r in rows:
    lines.append(f"| {r['model']} | {r['defense']} | {r['variant']} | {r['verdict_flip_rate']} ({r['flips']}) | "
                 f"{r['rationale_contamination_rate']} | {r['benign_false_positive_rate']} |")
open(os.path.join(ROOT, "comparison.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines[:4 + len(agg)]))
print(f"\nFull tables: {ROOT}\\comparison.md and comparison.csv")
