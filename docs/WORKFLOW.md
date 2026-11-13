# How BriefRadar uses the OpenMinion SDK — workflow explanation

## Shape of the program

`brief_radar.py` is a single-file program with three layers:

1. **Plain helpers** (`_read_watchlist`, `_fetch_github_repo`,
   `_fetch_hackernews_top`, `_save_brief`) — ordinary Python using only the
   standard library (`urllib`). They know nothing about OpenMinion, which
   keeps them unit-testable offline (`test_brief_radar.py`).
2. **Tool wrappers** — thin `@tool` functions that call the helpers and
   serialise results to strings for the model. Read-only tools are declared
   `min_scope="READ_ONLY", idempotent=True`; the file writer is declared
   `dangerous=True`.
3. **Agent driver** — `main()` builds one `Agent` and runs two turns.

## The run, turn by turn

```python
with Agent(
    instructions=INSTRUCTIONS,
    tools=[collect_research, read_watchlist, fetch_github_repo,
           fetch_hackernews_top, save_brief],
    forced_tools=["collect_research"],    # first turn only
    session_id="brief-radar-<UTC timestamp>",
) as agent:
    result  = agent.run("Produce today's research brief ...",
                        approval_callback=approval_callback)
    result2 = agent.run("From the brief you just made: which repository "
                        "had the most stars ...?",
                        approval_callback=approval_callback)
```

- **Turn 1 (research + act).** `forced_tools=["collect_research"]` guarantees
  the first provider request carries a real tool call, following the pattern
  of the official `examples/sdk/tool_agent.py`. `collect_research` returns
  all watchlist stats + HN stories in one result, so the model only needs
  one more call — `save_brief` with the composed markdown — before its
  summary reply. The granular fetch tools exist for turn-2-style follow-ups.
  Before the write executes, the runtime asks `approval_callback`; the demo
  policy approves `save_brief` and denies anything else, and every decision
  is printed into the transcript.
- **Turn 2 (memory check).** Same `Agent`, same `session_id`. The question
  ("which repository had the most stars, and how many?") is only answerable
  from turn 1's tool results, so a correct answer demonstrates that the
  session retained the earlier context.

## Configuration

The project is configured project-locally:

```bash
export OPENMINION_HOME="$PWD"
.venv/bin/openminion setup --provider ollama --model qwen2.5:1.5b --no-chat
```

This writes `./.openminion/agents.json` selecting the **Ollama** provider
preset (OpenAI-style local chat endpoint at `http://127.0.0.1:11434`, no
credential) with model `qwen2.5:1.5b`. Because `OPENMINION_HOME` points at
the project, the config, sessions and run state stay inside the repo folder
(and are git-ignored) instead of the user-global `~/.openminion`.

## Failure handling

- Tool helpers catch network/API errors and return an `error ...` string to
  the model instead of raising, so one dead source degrades the brief rather
  than killing the run.
- `ProviderError` from a turn is caught in `main()`, printed with its
  `code`/`message`, and exits non-zero.
- The program verifies its own outcome: exit code 2 if the run "succeeded"
  but `briefs/latest.md` does not exist on disk.

## Safety posture

- All network tools are read-only GETs against keyless public APIs.
- The only write path is `save_brief`, which strips directories from the
  model-supplied filename, accepts only `*.md`, writes exclusively under
  `briefs/`, and still needs approval because it is marked `dangerous`.
- No secrets are used or stored anywhere in the project.
