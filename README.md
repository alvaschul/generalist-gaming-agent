# Generalist Gaming Agent — practice scaffold

Alva's (Alvaschul) scaffold for the Kaggle **Generalist Gaming Agent**
competition (`generalist-gaming-agent`). Entered 2026-12-02; entry deadline
**2027-02-22**, final submission **2027-03-01**; go/no-go **2027-01-29**
(see `GO_NO_GO.md`). Foundation only — nothing submitted.

## Verified competition facts (public materials, Dec 2026)
- One offline agent plays **32 browser games / 10 genres, 10 min each**,
  real-time: 20 fps, decision point every 4 frames (**200 ms**); game never waits.
- Four sample games ship in the competition dataset: `asteroid_capitalist`,
  `blarglike`, `cavebots`, `off_line` — the only games whose
  game_id/title/genre reach the agent. Other 28: pixels + brief only.
- Observation: `image` (JPEG frame; pixels = action coordinates), `frames`,
  `history` (≤8), `info{description, controls, remaining_s, width, height}`,
  `last_action` (incl. refusal reason), `elapsed_s` (drop to ~0 = new game).
- Action: `Action(tool, params)`, 11 tools — click/move/drag/scroll,
  press_key/hold_keys/key_down/key_up, wait, sequence (≤200 timed steps,
  runs while you think), skip.
- Scoring: per-game progress normalized to [0,1]; public LB = unweighted
  mean over 16 games (incl. 4 samples), private LB = other 16, decides rank.
  Best private score of ≤2 selected finals counts. Deterministic replays.
- Submission: notebook (no internet) writes `/kaggle/working/agent.py`
  defining `Agent.step(obs, tools)`, serves via
  `kaggle_evaluation.gga.gga_inference_server.GGAInferenceServer`.
  Startup ≤15 min; each decision ≤90 s or that game ends. ~6 h scored run.
  Two starter notebooks exist (LLM-based, decision-model).
- Local real-game run (needs competition dataset + Python ≥3.11):
  `pip install playwright==1.60.0 pillow && playwright install chromium`,
  then `GGA_HEADLESS=1 python -m gga.game --game off_line --agent agent.py --minutes 1`
  (local runs report no score; sample games ship without score readers).

## What's here
- `agent.py` — submission-shaped baseline: brief parsing, menu escape,
  varied `sequence` input programs, never idles. `plan()` is the model slot.
- `gga_local/protocol.py` — local mirror of the official protocol.
- `gga_local/standins.py` — **stand-in games, NOT the real samples**
  (dataset wasn't downloadable from the build environment). Genre-flavored
  control schemes + normalized progress so the loop is verifiable offline.
  Stand-in scores are not leaderboard estimates.
- `harness.py` — runs one agent instance across all games, reports
  per-game scores, mean, decision latency vs 200 ms grid / 90 s limit.
- `tests/test_scaffold.py` — contract, reset, baseline-beats-idle checks.
- `submission_notebook.py` — Kaggle notebook cell outline (not submitted).

## Run
```bash
python3 harness.py --minutes 1 --episodes 3
python3 tests/test_scaffold.py
```
No dependencies beyond Python 3.11+ stdlib for the local scaffold.

## Next (post go/no-go)
1. Get competition dataset; run agent in official harness on 4 samples.
2. Add scorable practice set (community "GGA Practice Pack", 14 games)
   for offline measurement before spending a 6 h submission.
3. Plug a VLM/decision model into `plan()` within startup/latency budgets;
   keep sequence programs so input continues while the model thinks.
