# Model code
- `ev_lineup_model.py`: first-pass single-firm, two-product (L large EV, S small EV), two-segment
  Mussa-Rosen-style demand. Grid-search prices. Run: `python3 ev_lineup_model.py` (needs numpy).
  Probe only: no strategic interaction, normalized units. See notes/project-log.md for results and caveats.
- `two_segment_probe.py`, `audit_closed_form.py`: first-pass probe and the closed-form audit of its gain.
- `rebuild_v1.py`, `rebuild_v1_checks.py`: rebuild with sourcing-rule subsidy, MSRP caps, scarcity (grid search).
- `solve_v2.py`, `maps_v2.py`, `print_maps.py`: optimizer version and first maps. SUPERSEDED (lambda axis confounded).
- `model_v3.py`: current model (exact N-product demand, normalization, stripped trim, verified optimizer).
  `python3 code/model/model_v3.py` runs its verification checks.
- `maps_v3.py lam | lamtrim | captrim <caps>` and `print_maps_v3.py`: current maps.
- `trim_sensitivity.py <dq> | ref`, `print_trim_sens.py`: arbitrary-trim sensitivity (dq x dc).
- `pack_trim_sensitivity.py <pb>`, `print_packtrim_sens.py`: standard-range trim (trim_mode='pack') x battery price.
  ~3 min per battery price on the new PC.
- Long runners are RESUMABLE (`checkpoint.py`): each finished block is saved to `results/<out>.csv.partial.pkl`;
  rerun the same command until it prints DONE (then the CSV is written and the progress file removed). Add
  `--fresh` (last argument) to discard progress. A resumed run writes the same CSV as an uninterrupted one (tested).
- `duopoly_v1.py`: duopoly (brand-logit demand, lineup + price/compliance game). Verified monopoly limit.
  Demand is a numba kernel (verified against the numpy original, `check_kernel()`).
- `duopoly_cells.py <mu> [plentiful] [--fresh] [--outdir DIR] [--only CELLS]`, `print_duopoly.py`: duopoly cells;
  ~35-40 s per plentiful cell, so it runs locally: resumable, rerun the same command until it prints DONE.
- `calib_v5.py` (grid / stage2; v5 calibration with the import fringe), `fringe_experiments.py <lam mu b0 gap m22 m24
  [ell]>` (assembly-rule and lease-route experiments; 2022->2024 decomposition). Fringe: duopoly_v1.fringe_state.
- `single_firm_v4.py`: R1/R2/N1 single-firm rerun under v4 (same demand as the duopoly, one firm).
- `calib_v4.py` (calibration grid; CALIBS = named parameter sets v4, v4car, v4lo, v4hi), `print_scarcity_v4.py`,
  `recheck_stage1.py` (stage-1 equilibria recomputed from stored payoffs).
- `duopoly_scarcity.py <mu> [commit] [--calib NAME] [--fresh]`: duopoly with scarcity as a rising compliant-cell price (findings
  N1, D1). ~35 s per cell (joint timing), ~75-170 s (commit). Resumable. eq_reliable flags equilibria resting on
  non-converged pricing games. `print_duopoly_scarcity.py [mus]`: all mu side by side with the plentiful benchmark.
  Do NOT run finite-K (hard cap) cells for results: price competition cycles (see project log 2026-10-08).
