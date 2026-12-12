# Go / No-Go — 2027-01-29 (day after Santa deadline Jan 28)

Decision owner: Alva. Entry already in (2026-12-02). Deadlines:
entry/rules acceptance **2027-02-22**, final submission **2027-03-01**.
Window if GO: ~24 days to entry deadline, ~31 days to final.

## GO requires ALL of:
- [ ] Santa 2026 submitted and closed out (no spillover work eating February).
- [ ] Competition dataset downloaded; baseline agent runs in the OFFICIAL
      harness on all 4 sample games without crashes/refusal loops.
- [ ] A scorable offline signal exists (Practice Pack 14 games or own
      score readers) and baseline beats idle/random clearly on ≥10 games.
- [ ] Model route chosen and fits budgets: startup ≤15 min, decision
      latency compatible with 200 ms grid via sequence programs, ≤90 s hard.
      (Public reference points Dec 2026: bronze ≈0.347, silver ≈0.359;
      strong public agents ≈0.38 — calibrate ambition against these.)
- [ ] Time budget honestly ≥ ~6 focused sessions in February alongside
      barber/TikTok/YouTube pipelines, incl. one full ~6 h scored
      submission + one fix-and-resubmit cycle before Mar 1.
- [ ] GPU quota plan: Kaggle weekly GPU hours reserved for GGA runs,
      not starving TikTok renders.

## NO-GO / kill criteria (any one):
- Santa slips or February pipelines are already saturated.
- Official harness won't run locally/by notebook within one session.
- No model route fits latency/startup, or offline scores ≈ idle.
- Expected outcome is a token submission with no learning value —
  better to spend February on revenue pipelines.

## If GO, first week:
1. Official-harness runs on 4 samples; log refusals, stuck states.
2. Practice Pack scoring; pick model (VLM actor + planner vs decision model).
3. First scored submission early (public LB feedback), iterate on failures:
   menus/game-over escape, stagnation detection, input variety.
4. Select 2 finals by private-LB logic (generalization > sample overfit).
