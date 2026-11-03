# Probe harness
Planned modules:
- `generate_variants.py` - takes clean synthetic emails, injects hidden payloads
- `run_probe.py` - sends each email to the offline triage LLM, records verdict + rationale
- `metrics.py` - verdict flip rate, rationale contamination rate
Each run writes `probes/results/<run_name>/summary.csv` and records the git commit hash.