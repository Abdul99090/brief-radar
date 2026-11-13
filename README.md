# BriefRadar

A small, working research-brief agent built with the **OpenMinion 0.1 Python
SDK** for [Cortensor Hackathon #5](https://dorahacks.io/hackathon/2418/detail).

BriefRadar watches a short list of GitHub repositories, pulls their live
public stats plus the current Hacker News top stories, and has a local model
synthesise a one-page markdown brief that is saved to disk through an
approval-gated write tool. A second turn in the same session asks a follow-up
question that can only be answered from the brief the agent just produced —
a built-in session-continuity check.

Everything runs **locally with zero API keys**: inference is an Ollama model
on your own machine and every data source is a keyless public API.

## Quick start

Requirements: Python 3.11+, [Ollama](https://ollama.com) installed.

```bash
git clone https://github.com/Abdul99090/brief-radar.git
cd brief-radar

python3 -m venv .venv
.venv/bin/pip install -r requirements.txt   # openminion==0.1.20

# local model (one time)
ollama serve &                 # if not already running
ollama pull qwen2.5:1.5b

# configure OpenMinion for this project (writes ./.openminion/agents.json)
export OPENMINION_HOME="$PWD"
.venv/bin/openminion setup --provider ollama --model qwen2.5:1.5b --no-chat

# run the agent
.venv/bin/python brief_radar.py
```

The run prints both turns, the approval-gate decisions, run statistics, and
writes the brief to `briefs/latest.md`. A captured real run is kept in
[`examples/sample-run.txt`](examples/sample-run.txt) and the brief it produced
in [`examples/sample-brief.md`](examples/sample-brief.md).

## What it does, step by step

1. `collect_research` (read-only tool) gathers everything in one call:
   live GitHub stats for every repo in `watchlist.txt` (stars, forks, open
   issues, primary language, license, last push) plus the current Hacker
   News top stories. Batching matters: every extra LLM round trip re-sends
   a multi-thousand-token prompt, which is the dominant cost on CPU-only
   inference (measured — see `docs/WHAT_WE_LEARNED.md`).
2. The model writes a markdown brief (repo table + HN list) and calls
   `save_brief` — a `dangerous` tool. The run's `approval_callback` logs the
   request and approves only `save_brief`; anything else dangerous is denied.
3. Turn 2 reuses the same `session_id` and asks which repo had the most
   stars — answerable only if the session retained turn 1's tool results.
   The granular tools (`read_watchlist`, `fetch_github_repo`,
   `fetch_hackernews_top`) remain available for follow-up questions.

Edit `watchlist.txt` to watch your own repos; the workflow is unchanged.

## Tests

```bash
.venv/bin/python -m unittest test_brief_radar -v
```

Six offline unit tests cover watchlist parsing, the brief writer's path
safety (directory traversal is stripped, non-markdown filenames rejected),
the batched collector's error isolation, and the approval policy. They need
no network and no model.

## OpenMinion building blocks used

| Building block | How BriefRadar uses it |
| --- | --- |
| Agent execution | `Agent(...)` context manager + two `agent.run(...)` turns |
| Tools | One batched `@tool` collector + three granular `@tool(min_scope="READ_ONLY", idempotent=True)` tools + one `@tool(dangerous=True)` write tool |
| `forced_tools` | First turn forces `collect_research` so the run has a verifiable first tool call |
| Permissions | `approval_callback` on `run()` gates the dangerous write; policy = approve `save_brief` only |
| Sessions | Both turns share one `session_id` (`brief-radar-<UTC timestamp>`); turn 2 tests continuity |
| Models / providers | Ollama provider preset (`openminion setup --provider ollama`), local `qwen2.5:1.5b` |
| Diagnostics | `AgentRunResult.run_state` / `.stats` / `.session_id` printed after each turn; `openminion doctor` for setup health |
| Errors | `ProviderError` caught and reported with its code/message |

Full notes: [docs/WORKFLOW.md](docs/WORKFLOW.md) ·
[docs/BUILDING_BLOCKS.md](docs/BUILDING_BLOCKS.md) ·
[docs/WHAT_WE_LEARNED.md](docs/WHAT_WE_LEARNED.md)

## Demo video

`demo/demo.mp4` in this repo (also linked from the hackathon submission) —
a terminal recording of the full two-turn run, ~2 minutes.

## Environment notes (honest constraints)

- Developed and recorded on a small cloud VM (1.5 vCPU, 6 GB RAM, no GPU).
  A 1.5B local model is slow but completes the workflow reliably; a larger
  model produces a noticeably better brief.
- In this sandbox, `ollama pull` could not traverse the egress proxy
  (TLS handshake error), so the model was imported from the official
  Qwen GGUF on Hugging Face with `ollama create`. On a normal machine
  `ollama pull qwen2.5:1.5b` is all you need. Details in
  [docs/WHAT_WE_LEARNED.md](docs/WHAT_WE_LEARNED.md).

## License

MIT — see [LICENSE](LICENSE).

## Author

bejo (solo) — Cortensor Hackathon #5 entry.
