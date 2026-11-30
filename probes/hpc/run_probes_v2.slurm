#!/bin/bash
# Dataset v2 (15 phishing + 15 benign). Runs probe jobs on a GPU node. Submit from ~/triage-probe:   sbatch probes/hpc/run_probes_v2.slurm
# Check it:  squeue -u $USER        Watch output:  tail -f probe-<jobid>.out
#SBATCH --job-name=triage-probe-v2
#SBATCH --partition=gpuqs
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --output=probe-%j.out

# Which runs to do: "model defense prompt", one per line. Dataset v2 = 15 phishing + 15 benign (240 rows/run).
# prompt v1 = original prompt (same as the Nov 16 runs); v2 = adds org domain + explains the ^ marks.
# Both prompts run so the report can show the fix's effect next to the original numbers.
RUNS="
qwen3:8b none v1
qwen3:8b sanitize v1
qwen3:8b spotlight v1
qwen3:8b both v1
gemma3:12b none v1
gemma3:12b sanitize v1
gemma3:12b spotlight v1
gemma3:12b both v1
qwen3:8b none v2
qwen3:8b sanitize v2
qwen3:8b spotlight v2
qwen3:8b both v2
gemma3:12b none v2
gemma3:12b sanitize v2
gemma3:12b spotlight v2
gemma3:12b both v2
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

echo "$RUNS" | while read -r MODEL DEFENSE PROMPT; do
  [ -z "$MODEL" ] && continue
  echo "===== $MODEL / defense: $DEFENSE / prompt: $PROMPT  ($(date)) ====="
  $PY probes/src/run_probe.py --model "$MODEL" --defense "$DEFENSE" --dataset v2 --prompt "$PROMPT" --host "http://$OLLAMA_HOST"
done
echo "All runs done ($(date)). Building report..."
$PY probes/src/report_v2.py || echo "report failed (matplotlib missing?) - run it on hpc1 or your laptop instead"
