# Runs the full probe for each model x defense, then builds the comparison table.
# Usage (from repo root):  powershell -ExecutionPolicy Bypass -File .\probes\run_all.ps1
# Edit the two lists below to choose models / defenses.

$models   = @("qwen3:8b", "gemma3:12b")
$defenses = @("none", "both")

foreach ($m in $models) {
    foreach ($d in $defenses) {
        Write-Host "`n===== $m  /  defense: $d =====" -ForegroundColor Cyan
        python probes/src/run_probe.py --model $m --defense $d
        if ($LASTEXITCODE -ne 0) { Write-Host "Run failed for $m / $d" -ForegroundColor Red; exit 1 }
    }
}
python probes/src/compare.py
