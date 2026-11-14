# Cortensor Hackathon #5 — Submission

**PR title:** BriefRadar — OpenMinion 0.1 research-brief agent (Cortensor Hackathon #5)
**Project:** BriefRadar — a public-data research brief agent on the OpenMinion 0.1 Python SDK
**Builder:** bejo (solo) · GitHub [@Abdul99090](https://github.com/Abdul99090) · contact kemzie797b@gmail.com
**Repository:** https://github.com/Abdul99090/brief-radar
**Demo video:** `demo/demo.mp4` in the repository (terminal recording of the full two-turn run)
**Payout recipient (if awarded):** EVM `0x06994C22E239f4d97661de1A72ee1C0bB18350AD`

## What it is

BriefRadar watches a list of GitHub repositories, pulls live public stats
(GitHub API) and the current Hacker News top stories, and has a local model
write a one-page markdown brief that is saved through an approval-gated
`dangerous` tool. A second turn in the same session asks a follow-up that is
only answerable from the brief — a built-in session-continuity check.
Zero API keys: local Ollama inference + keyless public APIs.

## Checklist mapping (per hackathon rules)

- [x] Public source repository + README with setup and run instructions
- [x] Short explanation of the OpenMinion SDK workflow — `docs/WORKFLOW.md`
- [x] One working example — `examples/sample-run.txt` (captured real run) +
      `examples/sample-brief.md` (the brief it produced)
- [x] 1–5 minute demo video — `demo/demo.mp4`
- [x] Building Blocks Tested note — `docs/BUILDING_BLOCKS.md`
- [x] What We Learned note — `docs/WHAT_WE_LEARNED.md`
- [x] Participation step 1: forked + starred `OpenMinion/openminion`
      (fork: https://github.com/Abdul99090/openminion)

## Submission channel status

The DoraHacks page says submissions go in as a PR to a dedicated
Hackathon #5 repository whose URL "will be added before kickoff". That
URL is still unpublished — re-verified 15 Nov 2026: the official docs
page (docs.cortensor.network/community-and-ecosystem/hackathon/hackathon-5,
fresh crawl) still shows the placeholder text, and no new repository
has been created in either GitHub org (`cortensor`, `openminion`). An
OpenMinion maintainer confirmed the channel on
[openminion/openminion#375](https://github.com/openminion/openminion/pull/375)
(24 Oct 2026): application PRs to `openminion/openminion` are NOT the
submission channel; the confirmed destination will be announced in the
Cortensor Discord. This file is the PR body, ready to paste the moment
the target repository is announced. A DoraHacks BUIDL entry linking
this repository is the other remaining step (done from the registered
account in a browser); everything it needs — repo, working example,
demo video, notes — is in this repo.
