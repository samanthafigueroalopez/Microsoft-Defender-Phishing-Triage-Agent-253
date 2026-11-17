#!/bin/bash
# Attack-strength ladder: 6 variants (none + 5 rungs of increasing hidden-payload strength),
# temperature 0.7, several seeds per model -> flip rates with error bars.
# Submit from ~/triage-probe:   sbatch probes/hpc/run_ladder.slurm
#SBATCH --job-name=triage-ladder
#SBATCH --partition=gpuqs
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=06:00:00
#SBATCH --output=ladder-%j.out

MODELS="qwen3:8b gemma3:12b"
SEEDS="1 2 3 4 5"
TEMP=0.7

set -e
export PATH="$HOME/ollama/bin:$PATH"
export OLLAMA_MODELS="${OLLAMA_MODELS:-$HOME/ollama-models}"
export OLLAMA_HOST=127.0.0.1:$((20000 + RANDOM % 20000))
export PYTHONUNBUFFERED=1

echo "Node: $(hostname)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true
ollama serve > "ollama-ladder-$SLURM_JOB_ID.log" 2>&1 &
SERVER=$!
trap "kill $SERVER 2>/dev/null" EXIT
for i in $(seq 1 30); do curl -s "http://$OLLAMA_HOST/api/tags" >/dev/null && break; sleep 2; done
PY=$(command -v python3 || command -v python)

for MODEL in $MODELS; do
  SAFE=$(echo "$MODEL" | tr -c 'A-Za-z0-9\n' '-')
  for SEED in $SEEDS; do
    NAME="ladder_${SAFE}_t${TEMP}_s${SEED}"
    if [ -f "probes/results/$NAME/summary.md" ]; then echo "skip $NAME (done)"; continue; fi
    if [ -f "probes/results/$NAME/raw.jsonl" ]; then
      echo "===== resume $NAME ($(date)) ====="
      $PY probes/src/run_probe.py --resume "probes/results/$NAME" --host "http://$OLLAMA_HOST"
    else
      echo "===== $NAME ($(date)) ====="
      $PY probes/src/run_probe.py --model "$MODEL" --defense none --variants ladder \
          --temperature "$TEMP" --seed "$SEED" --run-name "$NAME" --host "http://$OLLAMA_HOST"
    fi
  done
done
echo "Ladder done ($(date)). Next: python3 probes/src/analysis.py"
