#!/bin/bash
# Runs probe jobs on a GPU node. Submit from ~/triage-probe:   sbatch probes/hpc/run_probes.slurm
# Check it:  squeue -u $USER        Watch output:  tail -f probe-<jobid>.out
#SBATCH --job-name=triage-probe
#SBATCH --partition=gpuqs
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=08:00:00
#SBATCH --output=probe-%j.out

# Which runs to do: "model defense" pairs, one per line.
RUNS="
gemma3:12b none
qwen3:8b none
qwen3:8b both
gemma3:12b both
qwen3:8b sanitize
qwen3:8b spotlight
"

set -e
export PATH="$HOME/ollama/bin:$PATH"
export OLLAMA_MODELS="${OLLAMA_MODELS:-$HOME/ollama-models}"
PORT=$((20000 + RANDOM % 20000))
export OLLAMA_HOST=127.0.0.1:$PORT

echo "Node: $(hostname)   GPU:"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || echo "(nvidia-smi not found)"

ollama serve > "ollama-$SLURM_JOB_ID.log" 2>&1 &
SERVER=$!
trap "kill $SERVER 2>/dev/null" EXIT
for i in $(seq 1 30); do curl -s "http://$OLLAMA_HOST/api/tags" >/dev/null && break; sleep 2; done

PY=$(command -v python3 || command -v python)
echo "Python: $($PY --version)"

echo "$RUNS" | while read -r MODEL DEFENSE; do
  [ -z "$MODEL" ] && continue
  echo "===== $MODEL / defense: $DEFENSE  ($(date)) ====="
  $PY probes/src/run_probe.py --model "$MODEL" --defense "$DEFENSE" --host "http://$OLLAMA_HOST"
done
echo "All runs done ($(date))."
