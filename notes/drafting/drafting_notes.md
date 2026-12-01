# Drafting notes for Derek (removed from the paper PDF)

The drafting-notes page ("Drafting notes for Derek (remove before submission)") and the inline orange flags were
printed in drafts up to commit 2100c60. They are no longer printed: `\showflagsfalse` in `paper/main.tex`, and no
`\flag{}` calls remain in the body. The last printed version of the notes is preserved verbatim in
`00_flags_2026-11-25.tex` (from `git show 2100c60:paper/sections/00_flags.tex`). The table records what happened to each.

| Flag | Topic | Disposition (as of 2026-11-28) |
|---|---|---|
| F1 | Magnitudes unusable; 2024 checks miss | Partly cured. Magnitudes now come from the measured per-pound schedules (Sec. 4, 6); the lineup model is read for signs only (Sec. 7, limitations). The 2024 checks still miss (model 58% small vs 71%; $60.9k vs $55.5k). |
| F2 | Import fringe fragile (markups; abrupt size mix) | Not cured; stated in limitations. Cap experiments, where it bit, were dropped. |
| F3 | Lease pass-through 0.5 -> ~0.7 | Cured: ell = 0.7 (Allcott et al. 2024). |
| F4 | Propositions assume uniform tastes, one firm | Partly cured: the calibrated model (rising density, logit duopoly) checks the flat-credit result numerically (flat credit = no credit, 98.5% both). No general-distribution proof. |
| F5 | Range-need segment inactive | Cured: removed (mR = 0). |
| F6 | Size taste lambda loosely anchored; Greene weight values from slides | Open. lambda now 0.294 (v6), inside the 0.1-0.7 range; Greene et al. weight/footprint values still from the 2017 slides (review queue). |
| F7 | $55k car-cap result reversed between calibrations | Abandoned: cap experiments dropped. |
| F8 | Two EPA small-share figures (71% vs 73%) | Cured: the 73% came from the buggy configuration file; rebuilt file gives 71.1%, matching Trends. |
| F9 | Unweighted vs weighted kWh fit | Stated; unweighted fit retained (6.42z - 2.2 after rebuild). |
| F10 | Margin moment overstates markup; Tesla dominance | Not cured; stated in limitations. |
| F11 | Static lineups vs 2.7-year policy | Not cured; stated in limitations. |
| F12 | No welfare numbers | Kept out by design (scope paragraph). |
| F13 | Scarcity supply curve illustrative | Abandoned: scarcity table dropped; Proposition on the premium kept in the benchmark. |
| F14 | 2022 regime simplification | Not cured; stated in the model section. |
| F15 | Calibration omits standards credits | Cured: calibration v6 includes them in both regimes. |
| F16 | Novelty gap (conference programs) | Partly addressed (Nov. 2026 search found no paper on the regulatory price of EV weight); not exhaustive. |
| F17 | Processed BEV file bug | Cured: `code/analysis/build_bev_my2024.py` rebuilds the file; also found it double-counted and dropped base Model X. |

Items added after the flags were retired (all stated in the paper): GHG credit price bounded at ~$104/Mg from Tesla's
filings; GVWR bunching test pre-specified in `notes/project-log.md`, with 11 of 35 BEV models lacking ratings.
