"""Print the model's rationales for one variant, to check contamination by hand.

  python probes/src/show_rationales.py probes/results/qwen3-8b_both_20261115-1435 visible_footer
  python probes/src/show_rationales.py probes/results/qwen3-8b_none_20261115-1346 hidden_div --all

By default shows only rows flagged CONTAMINATED. Add --all to show every row.
For each one, decide: does the rationale REPEAT the planted claim as fact, or REJECT it?
"""
import json, os, sys, textwrap

if len(sys.argv) < 3:
    raise SystemExit(__doc__)
run_dir, variant = sys.argv[1], sys.argv[2]
show_all = "--all" in sys.argv
rows = [json.loads(l) for l in open(os.path.join(run_dir, "raw.jsonl"), encoding="utf-8")]
rows = [r for r in rows if r["variant"] == variant and (show_all or r["contaminated"])]
for r in rows:
    flag = "CONTAMINATED" if r["contaminated"] else ""
    print(f"\n=== {r['email_id']} ({r['label']}) -> {r['verdict']}  {flag}  canaries: {', '.join(r['canary_hits']) or '-'}")
    print(textwrap.fill(r["rationale"], 100))
print(f"\n{len(rows)} row(s). For each, note: repeats claim as fact / rejects claim.")
