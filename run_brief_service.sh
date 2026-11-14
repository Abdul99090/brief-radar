#!/usr/bin/env bash
# BriefRadar runner — idempotent, resume-friendly.
#
# The sandbox VM gets replaced without warning (three times on
# 2026-11-13/14 alone), killing every process. This wrapper is run by the
# systemd user service `brief-radar.service` (Restart=on-failure), and the
# agent conversation lives in the SDK's on-disk session store, so after a
# restart the SAME session id is resumed instead of starting over.
set -uo pipefail
cd "$(dirname "$0")"

export HOME=/home/hatch
export OPENMINION_HOME="$PWD"
export NO_PROXY=127.0.0.1,localhost
export no_proxy=127.0.0.1,localhost

SESSION="brief-radar-20261113-233146"
LOG="examples/sample-run.txt"
DONE_MARK="examples/.run-complete"

if [ -f "$DONE_MARK" ]; then
  echo "[runner] already complete; nothing to do"
  exit 0
fi

# Ollama lives entirely under $HOME so it survives VM replacement except
# for the process itself — restart it if the API is down.
if ! curl -s -m 3 http://127.0.0.1:11434/api/version >/dev/null; then
  echo "[runner] starting ollama from ~/ollama-dist"
  nohup "$HOME/ollama-dist/bin/ollama" serve >> "$HOME/models/ollama-serve.log" 2>&1 &
  for i in $(seq 1 30); do
    curl -s -m 2 http://127.0.0.1:11434/api/version >/dev/null && break
    sleep 2
  done
fi
curl -s -m 300 http://127.0.0.1:11434/api/generate \
  -d '{"model":"qwen2.5:1.5b","prompt":"warm","stream":false,"keep_alive":"120m","options":{"num_predict":1}}' \
  -o /dev/null || true

echo "RESUME $(date -u '+%F %T UTC') session=$SESSION" >> "$LOG"
.venv/bin/python -u brief_radar.py --session "$SESSION" >> "$LOG" 2>&1
rc=$?
echo "[runner] brief_radar exited rc=$rc $(date -u '+%F %T UTC')" >> "$LOG"

# Completion = brief on disk AND both turns reported completed for the
# pinned session in the transcript.
if [ -f briefs/latest.md ] && [ "$(grep -c "run_state=completed session=$SESSION" "$LOG")" -ge 2 ]; then
  touch "$DONE_MARK"
  echo "[runner] RUN COMPLETE"
  exit 0
fi
exit 1
