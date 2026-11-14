# Cortensor Hackathon #5 — Submission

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
Hackathon #5 repository whose URL "will be added before kickoff". As of
14 Nov 2026 that URL is not published on the DoraHacks page, the Eventbrite
page, or either GitHub org (`cortensor`, `openminion`) — this file is the
PR body, ready to paste the moment the target repository is announced
(expected via the Cortensor Discord / a DoraHacks page update). A
DoraHacks BUIDL entry linking this repository is the remaining manual
step (done from the registered account in a browser); everything it
needs — repo, working example, demo video, notes — is in this repo.
