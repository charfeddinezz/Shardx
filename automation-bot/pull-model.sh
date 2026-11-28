#!/usr/bin/env bash
#culled pull the local model only (no external AI service; everything runs on this machine)
set -euo pipefail
MODEL="${1:-qwen2.5:0.5b}"
if ! command -v ollama >/dev/null 2>&1; then
  echo "ollama غير مثبّت. ثبّت من https://ollama.com أو شغّل: curl -fsSL https://ollama.com/install.sh | sh"
  exit 1
fi
pgrep -x ollama >/dev/null || (nohup ollama serve >/tmp/ollama.log 2>&1 &)
sleep 2
ollama pull "$MODEL"
