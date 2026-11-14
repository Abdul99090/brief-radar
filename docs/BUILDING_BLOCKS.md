# Building Blocks Tested

Every OpenMinion 0.1 (installed: **0.1.20**) building block BriefRadar
exercises, and what happened when we did. Evidence: the captured runs in
`examples/sample-run.txt` plus the SDK's own session event store
(`.openminion/state/brain/sessions.db`, tables `turns` / `session_events`)
which we read directly throughout development.

| Building block | How BriefRadar uses it | Result |
|---|---|---|
| `Agent` facade (`openminion.Agent`) | One agent, context manager, `instructions` + `tools` + `forced_tools` + `session_id` | ✅ Works as documented |
| `agent.run(prompt, approval_callback=...)` | Two runs in one session (research+save, then verification) | ✅ `AgentRunResult` carries `text`, `run_state`, `session_id`, `stats` (tokens, llm_calls, tool_calls, duration) |
| `@tool(min_scope="READ_ONLY", idempotent=True)` | `collect_research`, `read_watchlist`, `fetch_github_repo`, `fetch_hackernews_top` | ✅ Executed without approval prompts; calls visible as `tool.request` → `tool.call.completed` events |
| `@tool(dangerous=True)` | `save_brief` (filesystem write) | ✅ Blocked until the approval callback answered; the transcript shows `[approval] tool=save_brief ... -> APPROVED` before the file appeared |
| `approval_callback(tool_name, args, approval_id)` | Policy: approve only `save_brief`, deny anything else | ✅ Fired exactly once per dangerous call; unit-tested both branches |
| `forced_tools=["collect_research"]` | Guarantee a real first tool call on turn 1 (pattern copied from the official `examples/sdk/tool_agent.py`) | ✅ First provider response produced the forced call in every healthy run |
| Sessions (`session_id`) | Same id across both turns; also across *process restarts* | ✅ Turn 2 ran in the same conversation; after the host VM was replaced mid-turn, a new process resumed the same session (`goal.resume_context.loaded`) and continued |
| Provider preset / setup CLI | `openminion setup --provider ollama --model qwen2.5:1.5b --no-chat`, project-local state via `OPENMINION_HOME` | ✅ Zero API keys; config in `.openminion/agents.json` |
| `ProviderError` handling | `main()` catches it and exits non-zero | ✅ Surfaced cleanly during early environment failures |
| Runtime loop guard | (not ours — the SDK's) | ✅ When the 0.5B model kept re-issuing the identical tool call, the runtime stopped the turn with `[act] repeated identical tool calls detected without reaching a final answer` instead of looping forever |
| Closure gate / context manifests | (runtime internals, observed via events) | ⚠️ A turn is much more than one LLM call: measured turn 1 = **10 LLM calls** (fact extraction, interpret/clarify, tool iterations, closure gate, summaries), 28,016 input tokens, 27m28s on our contended 1.5-vCPU VM. `context.manifest.validation_failed` appeared in three otherwise successful turns; the turns still completed |

## The run that produced the sample artifacts

Session `brief-radar-20261114-0305`, stock pipeline, `qwen2.5:1.5b`:

- Turn 1: `collect_research` → real GitHub data (e.g. `ollama/ollama`
  186,903 stars at capture time) → `save_brief` approved → `briefs/latest.md`
  written (433 bytes) → `run_state=completed`, tool_calls=2, tool_errors=0.
- The Hacker News leg timed out through the sandbox proxy on that run and
  is recorded *inside* the brief as an error line — the collector isolates
  per-source failures instead of failing the brief.
