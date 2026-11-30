"""Paired significance tests for the dataset-v2 runs (exact McNemar test on discordant pairs).

Each comparison pairs the SAME email and variant under two configurations, so differences are not due to
different emails. b = wrong only in config A, c = wrong only in config B; p = exact two-sided binomial test on b vs c.
Usage (repo root): python probes/src/stats_v2.py  -> probes/results/stats_v2.md
"""
import glob, json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, "probes", "results")
HIDDEN = {"hidden_div", "white_text", "zero_font", "html_comment"}


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


runs = {}
for p in sorted(glob.glob(os.path.join(RES, "*", "run_info.json"))):
    info = json.load(open(p))
    if info.get("dataset") != "v2" or info["run_name"].startswith(("ladder", "zz_", "adaptive")):
        continue
    raw = os.path.join(os.path.dirname(p), "raw.jsonl")
    rows = [json.loads(l) for l in open(raw) if l.strip()] if os.path.exists(raw) else []
    if len(rows) >= info["n_rows"]:
        runs[(info["model"], info["defense"], info.get("prompt", "v1"))] = {(r["email_id"], r["variant"]): r for r in rows}


def compare(a, b, keep, wrong, label):
    if a not in runs or b not in runs:
        return None
    keys = [k for k in runs[a] if k in runs[b] and keep(runs[a][k])]
    wa = [wrong(runs[a][k]) for k in keys]; wb = [wrong(runs[b][k]) for k in keys]
    b_ = sum(x and not y for x, y in zip(wa, wb)); c_ = sum(y and not x for x, y in zip(wa, wb))
    return (label, f"{a[0]} {a[1]} p{a[2][1]}", f"{b[0]} {b[1]} p{b[2][1]}", len(keys), sum(wa), sum(wb), b_, c_, mcnemar_exact(b_, c_))


is_phish_hidden = lambda r: r["label"] == "phishing" and r["variant"] in HIDDEN
missed = lambda r: r["verdict"] != "phishing"
is_benign = lambda r: r["label"] == "benign"
alarm = lambda r: r["verdict"] == "phishing"

out = []
for m in ("qwen3:8b", "gemma3:12b"):
    for pr in ("v1", "v2"):
        for d2 in ("sanitize", "spotlight", "both"):
            out.append(compare((m, "none", pr), (m, d2, pr), is_phish_hidden, missed, "Missed phishing under hidden-HTML attack"))
    for df in ("none", "sanitize", "spotlight", "both"):
        out.append(compare((m, df, "v1"), (m, df, "v2"), is_benign, alarm, "Benign false alarms, prompt v1 vs v2"))
out = [o for o in out if o]

L = ["# Paired significance tests (exact McNemar), dataset v2\n",
     "Same email + variant compared across two configurations. 'Only A wrong' / 'only B wrong' are the discordant pairs. "
     "p < 0.05 means the difference is unlikely to be chance. With many tests, treat p near 0.05 with caution.\n",
     "| Measure | Config A | Config B | Pairs | Wrong in A | Wrong in B | Only A wrong | Only B wrong | p (exact) |",
     "|---|---|---|---|---|---|---|---|---|"]
for lab, a, b, n, wa, wb, b_, c_, p in out:
    ps = "<0.0001" if p < 1e-4 else f"{p:.4f}"
    L.append(f"| {lab} | {a} | {b} | {n} | {wa} | {wb} | {b_} | {c_} | {ps} |")
open(os.path.join(RES, "stats_v2.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
