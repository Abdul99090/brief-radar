#!/usr/bin/env bash
# BriefRadar local setup: configure OpenMinion for a CPU-only Ollama model.
#
# Why this script exists: the stock defaults assume a fast hosted model.
# On a small CPU-only box three defaults bite, in this order:
#   1. providers.ollama.timeout_seconds = 60   -> long generations time out
#   2. runtime.chat_turn_timeout_seconds = 90  -> whole turns time out
#   3. providers.ollama.tool_call_strategy = "fallback"
#      -> ignores Ollama's native tool calling, which Qwen2.5 supports well
# A fourth tweak disables the per-turn memory fact-extraction request
# (brain.auto_fact_extraction), which costs one extra full-prompt provider
# round trip per turn — expensive when every request is CPU-bound.
# A fifth set trims whole subsystems that each add their own LLM calls:
# complex-request planning off, memory off, self-improvement off, the
# "validate" plugin off, and single-process mode instead of a daemon.
# Measured on a 1.5-vCPU shared VM with qwen2.5:0.5b: one tool-using turn
# went from "never finished inside 30 min" (defaults) to ~17 min (trimmed).
#
# Also note: if your shell exports a NO_PROXY list containing bracketed
# IPv6 entries (common in sandboxed CI VMs), httpx (trust_env=True) fails
# with "InvalidURL: Invalid port: ':1]'" before any request is sent.
# Export a clean NO_PROXY for the run, as done below.
set -euo pipefail
cd "$(dirname "$0")"

MODEL="${BRIEF_RADAR_MODEL:-qwen2.5:0.5b}"

python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

export OPENMINION_HOME="$PWD"
.venv/bin/openminion setup --provider ollama --model "$MODEL" --no-chat

.venv/bin/python - <<'EOF'
import json, pathlib
p = pathlib.Path(".openminion/agents.json")
cfg = json.loads(p.read_text())
cfg["providers"]["ollama"]["timeout_seconds"] = 1200
cfg["providers"]["ollama"]["tool_call_strategy"] = "native"
cfg["runtime"]["chat_turn_timeout_seconds"] = 3600
cfg["runtime"]["brain_turn_timeout_seconds"] = 3600
cfg["gateway"]["api_turn_timeout_seconds"] = 3600
cfg["runtime"]["complex_request_plan_policy"] = "off"
cfg["runtime"]["memory_enabled"] = False
cfg["runtime"]["process_mode"] = "single-process"
cfg["self_improvement"]["enabled"] = False
cfg["enabled_plugins"] = []
cfg["brain"] = {"auto_fact_extraction": {"enabled": False}}
p.write_text(json.dumps(cfg, indent=2))
print("patched .openminion/agents.json for CPU-only local inference")
EOF

cat <<'MSG'
Setup done. Before running, make sure Ollama is up and the model exists:
    ollama serve &  ollama pull qwen2.5:0.5b   # or qwen2.5:1.5b on faster hardware
Then:
    export OPENMINION_HOME="$PWD"
    export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
    .venv/bin/python brief_radar.py
MSG
