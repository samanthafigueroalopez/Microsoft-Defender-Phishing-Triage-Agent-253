#!/bin/bash
# One-time setup on the HPC LOGIN node: installs Ollama in your home folder (no admin rights needed)
# and downloads the models. Usage:   bash probes/hpc/setup_ollama.sh qwen3:8b gemma3:12b
set -e
MODELS="${@:-qwen3:8b gemma3:12b}"
OLLAMA_HOME="${OLLAMA_HOME:-$HOME/ollama}"
export OLLAMA_MODELS="${OLLAMA_MODELS:-$HOME/ollama-models}"
mkdir -p "$OLLAMA_HOME" "$OLLAMA_MODELS"

echo "== Disk space in your home folder (models need ~6 GB for qwen3:8b, ~8 GB for gemma3:12b) =="
df -h "$HOME" | tail -1
command -v quota >/dev/null && quota -s 2>/dev/null || true

if [ ! -x "$OLLAMA_HOME/bin/ollama" ]; then
  echo "== Downloading Ollama =="
  cd "$OLLAMA_HOME"
  if curl -fL -o ollama.tgz https://ollama.com/download/ollama-linux-amd64.tgz; then
    tar -xzf ollama.tgz && rm ollama.tgz
  else
    curl -fL -o ollama.tar.zst https://ollama.com/download/ollama-linux-amd64.tar.zst
    tar --use-compress-program=unzstd -xf ollama.tar.zst && rm ollama.tar.zst
  fi
fi
export PATH="$OLLAMA_HOME/bin:$PATH"
ollama --version || { echo "Ollama did not install correctly"; exit 1; }

echo "== Starting a temporary Ollama server to download models =="
export OLLAMA_HOST=127.0.0.1:$((20000 + RANDOM % 20000))
ollama serve > "$HOME/ollama-setup.log" 2>&1 &
PID=$!
sleep 8
for m in $MODELS; do
  echo "== Pulling $m =="
  ollama pull "$m"
done
ollama list
kill $PID
echo
echo "Setup done. Models are in $OLLAMA_MODELS"
echo "Next:  sbatch probes/hpc/run_probes.slurm"
