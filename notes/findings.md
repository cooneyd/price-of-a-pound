# Findings register

Current status of every result the paper might rely on. Update entries in place when status changes; the dated
reasoning stays in project-log.md. Status: ROBUST (survived the checks listed) / NOT ROBUST (failed a check; do not
headline) / OPEN (not yet tested) / PREDICTION (testable implication, untested).
All model results: illustrative calibration except the energy relation, single firm, no foreign fringe (L16).
READ FOR SIGNS, NOT MAGNITUDES (L20, decided 2026-10-09): lineup regimes are discrete; shares jump between them.
CALIBRATION v4 (2026-10-09, code/model/calib_v4.py) is now the baseline for the duopoly; v3 results below are
labeled. v4: product specs from EPA MY2024 data, demand/cost fitted to MY2022 no-policy-ish moments (see C1).

## Draft paper (2026-10-09): paper/main.tex -- analytical benchmark (Props 1-5, verified symbolically and by brute
## force, code/model/benchmark_props.py) + v5 policy experiments (code/model/v5_policy.py; results/v5_policy_part*.csv).
## v5 updates to entries below: credit raises domestic small share 37.7 -> 53.1%; scarcity rise-then-fall (mild 75-93%,
## tight 42-56% vs no credit 47.5%); car cap: domestic small EV priced AT $55,000, domestic small share 60.9% (v4 had
## crowd-out -- result depends on price relative to cap); battery fall alone 80.8 -> 44.6%.

## Calibration

### C1. Calibration v4 — what it hits and misses (2026-10-09)
Data-based specs (EPA MY2024, production-weighted, small = inertia class <= 5,000 lb, 73% of units): small 4,525 lb,
288 label mi; large 6,212 lb, 297 label mi. THE RANGE GAP ASSUMED IN v3 (260 vs 300 mi) IS NOT IN THE DATA, so the
range-needy segment (threshold 280 mi) no longer separates the products (both feasible).
Fitted (mu 8 brand scale, lam 0.342 size taste, base cost b0 $20k; theta_max 14 kept): small share 76% (target 86%,
MY2022 EPA A2), avg price $58.8k (target $61.4k, KBB Dec 2022 EV ATP), margin 22% (target 26%, Tesla FY2022
automotive sales vs cost of sales). 86% is unattainable: pure lineup equilibria jump 100% -> 76% -> ~51% small as lam
rises; v4lo (lam 0.33, 100% small) and v4hi (lam 0.35, 51%) bracket the data. Small EV cap $80k (73% of small-group
units are SUVs on the EPA label, which sets the 30D cap class, IRS Notice 2023-16); v4car keeps $55k.
Untargeted check against MY2022 -> MY2024 (30D era): small share fell 86% -> 73% in the data; see D1/N1 below.
mu = $8k is a large brand-preference dispersion; it is what produces Tesla-like 26% margins in this demand system.
LAMBDA ANCHOR (2026-10-09). lambda = value of 1,000 lb (inertia weight) / value of 100 label miles. Fitted 0.342.
External evidence, Greene, Hossain, Hofmann, Helfand & Beach (2018, TRA 118:258-279; review of 52 US papers):
  range: 40 estimates, median $87.3/mile, mean $86.3, SD $51.5 (2015$; EPA-420-R-18-016 Table 5-1, read directly)
  weight: 19 estimates, median $1/lb, trimmed mean $6/lb (2015$; EPA 2017 slide deck, NOT yet checked against
          the published table)
  footprint: 17 estimates, median $2,283-3,273/sq ft, trimmed mean $3,404-3,856 (slide deck; slide and appendix
          disagree)
Implied lambda: weight route 1,000/8,730 = 0.11 (medians) to 6,000/8,630 = 0.70 (means). Footprint route (MY2024
BEVs: 4.0 sq ft per 1,000 lb, code/analysis/footprint_by_size.py; small 50.5 vs large 57.5 sq ft): 1.05-1.78.
=> The fitted 0.342 sits inside the weight-route range (implies ~$3/lb at the median range value) but well
below the footprint route. Direction of known biases: (i) range WTP falls with the range level (most studies
value ranges far below today's ~290 mi), which raises lambda; (ii) EV weight is partly battery that buys no
size, so the weight route understates the value of EV size per lb, which also raises lambda; (iii) estimates
are mostly ICE-era and dispersed (coefficients of variation 1.3-4.0). Both biases point ABOVE 0.342.
STATUS: lambda is citable as 'within the range implied by the review', not pinned by it. If lambda were set at
the footprint-route value (~1-1.8) the model could not reproduce the observed small share (lam >= 0.35 gives
<= ~51% at mu 8): tension to state, not hide.

### C2. Calibration v5 — with the import fringe (2026-10-09; calib_v5.py; now the BASELINE)
Two regimes. R22 (MY2022): battery $130/kWh; domestic firms no credit; imports (outside North America) the full
pre-IRA $7.5k. R24 (MY2024): $100/kWh; domestic 30D with sourcing and caps; imports 0.5 x $7.5k via 45W leases.
Import fringe = one logit brand priced at cost x 1.025 + markup; markup level per year (import availability).
Fitted: lam 0.346, mu $11k, b0 $19k (domestic); fringe gap $1.9k, markup $31.0k (2022) / $18.7k (2024).
| moment | target | model |
| R22 small share (all EVs) | 0.86 | 0.81 |
| R22 avg price | $61.4k | $63.0k |
| R22 domestic margin | 0.262 | 0.258 |
| R22 import share | 0.18 | 0.18 |
| R24 import share | 0.22 | 0.22 |
| R24 import small share | 0.80 | 0.80 |
| R24 small share (UNTARGETED) | 0.73 | 0.59 |
| R24 avg price (UNTARGETED) | $55.5k | $62.2k |
Better 2022 fit than v4 (81% vs 76% small; margin and price close). Both 2024 checks miss: too few small EVs and
prices too high (battery-price response too strong; L20 discreteness). Grid: results/calib_v5_stage1.csv (two
retargets logged in calib_v5.py), stage 2: results/calib_v5_stage2.csv.

### F1. The final-assembly rule tilted the US EV mix toward large vehicles, through imports (v5, 2026-10-09)
2024 regime (results/fringe_experiments_v5.csv; all 8 cases single equilibrium, converged):
| case | small (all EVs) | domestic small | import share | imports small |
| no credit | 47.5% | 37.7% | 23.8% | 79% |
| actual (assembly rule + 45W leases, pass-through 0.5) | 59.0% | 53.1% | 21.8% | 80% |
| assembly rule, no lease route | 57.2% | 52.6% | 17.0% | 80% |
| assembly rule, full lease pass-through | 60.5% | 53.0% | 27.4% | 80% |
| no assembly rule (imports eligible, pay compliance cost) | 63.9% | 53.4% | 24.8% | 96% |
 - The assembly rule lowers the small share by ~5-7 pp (63.9% -> 57.2% without leases) because it removes the
   credit from imports, which are mostly small; the DOMESTIC lineup barely moves (53.4% vs 52.6%).
 - The 45W lease route undoes part of it: ~27% at 0.5 pass-through, ~49% at full pass-through.
 - D1 holds with the fringe: the credit raises the small share (47.5% -> 59.0%; domestic 37.7% -> 53.1%).
 - Read for signs (L20). The size of the lease offset depends on the unknown pass-through (0.5 assumed).
### B2. 2022 -> 2024 decomposition with the fringe (v5)
R22 calibrated 80.8% small -> battery $130 -> $100: 44.6% (-36 pp) -> 2024 import availability: 53.7% (+9 pp) ->
2024 policy (domestic 30D, imports via leases instead of the full credit): 59.0% (+5 pp). Data: 86% -> 73%.
The model attributes the fall to cheaper batteries and overstates it (B1). Same discreteness caveat.

## Model results (model_v3; results/map3_*.csv) — v3 CALIBRATION (single firm not re-run under v4)

### D1. With competition, the sourcing-conditioned credit brings a small EV into the lineup — ROBUST (duopoly, plentiful capacity; v3 and v4)
v4 (2026-10-09): no policy 76% small -> credit with plentiful compliant cells 100% small (both firms drop the large
EV) in v4, v4lo, v4hi; v4car (small EV under the $55k car cap) has two equilibria, all-small or all-large.
DATA TENSION: in MY2022 -> MY2024 the small share FELL (86% -> 73%) while 30D applied. The plentiful-cell credit
moves the model the opposite way; the scarcity cells (64-73% small in v4) are closer to the data. Many
confounders (product launches planned before the IRA, the lease route, price cuts, battery prices), so this is
a check the plentiful-capacity reading fails, not evidence for scarcity.
Duopoly (duopoly_v1: brand-level logit shocks mu, lineup choice then price/compliance competition), sigma 0.75,
plentiful compliant capacity. No policy: both firms sell only the large EV (0% small). With the credit: one firm
enters the small segment. mu = $1k: one firm small-only, the other large-only, 40% small. mu = $3k: one large-only,
the other both, 11% small. Identical at SUV caps $65k-80k (caps do not bind: competitive large-EV prices ~$61-62k).
Checks survived: monopoly limit reproduced (6 cases within 0.04%); 90/90 pricing games converged; mirror
equilibria consistent; reruns reproduce. Pending: foreign fringe; mu range.
SURVIVES SCARCITY (2026-10-09; scarcity as a rising compliant-cell price, see N1): in every reliable scarcity
equilibrium a small EV is sold (11-42% small over mu = 1, 2, 3, 5), against 0% with no policy.
mu RANGE (2026-10-09): plentiful capacity, cap $80k: mu 1: S | L 40%; mu 2: S | L 41% at caps $65-70k, NO
pure-strategy lineup equilibrium at $75-80k (lineup best responses cycle; all pricing games converged); mu 3:
L | S+L 11%; mu 5: S+L | S+L 20%, both products compliant. The small share with plentiful capacity is not
monotone in mu: it depends on whether firms specialize (mu <= 2) or overlap (mu >= 3).

### R1. Plentiful compliant capacity + $80k SUV cap crowds out the small EV — CONDITIONAL on the small EV's cap class (revised 2026-10-09, v4)
v4 RERUN (single_firm_v4.py; results/single_firm_v4.csv; same calibrated demand as the duopoly, one firm):
 - small EV under the $80k SUV cap (v4, the class of 73% of small units): REVERSED. No policy 52% small -> credit
   100% small at every capL $65-80k (also v4lo, v4hi). The small EV carries the credit; the large is dropped.
 - small EV under the $55k car cap (v4car): HOLDS. capL $70-80k: 0% small, the large EV carries the credit priced
   AT the cap ($70.0k, $75.0k) or just under it ($77.7k at $80k). Duopoly v4car: all-small and all-large are both
   equilibria. So crowd-out survives only for car-class small EVs priced above $55k.
 v3 text below is superseded (v3 assumed a range gap the data do not show).
Single firm: the large EV carries the credit under the $80k cap and the small EV's share falls to ~0% for
sigma <= 0.79 (no-policy 7-28%). Robust within the single-firm model (normalized quality; arbitrary and
standard-range trims; battery price $100-160/kWh).
DUOPOLY REVERSES IT (D1): with competition the credit RAISES the small share (0% -> 11-40%), because competitive
large-EV prices fall below the caps. State only as: crowd-out occurs where large-EV pricing power puts prices at or
above the cap. Whether that holds in the real market is empirical (see P1).

### R2. The SUV cap decides who captures the credit — CONDITIONAL on a car-capped small EV (revised 2026-10-09, v4)
v4 RERUN: with the small EV SUV-capped (v4) capL is irrelevant over $65-80k (identical outcomes; the small EV takes
the credit). With the small EV car-capped (v4car): capL $65k -> nobody takes the credit (no-policy lineup, 52%
small); $70k and up -> the large EV takes it and is priced at the cap (bunching; supports P1's mechanism).
v3 text below is superseded.
Single firm, sigma 0.75, plentiful capacity, $130/kWh: cap $65k -> 77% small; $70k -> 18%; >= $75k -> 0%.
[Corrected 2026-10-08: earlier text said 77% at $70k; that is the K = 25-45 value.] Battery price moves the threshold
($100/kWh: 55/13/0%; $160/kWh: 78/78/45% at $65/70/75k). Realistic standard-range trims rarely capture the credit.
DUOPOLY: no threshold at all over $65-80k; competitive large-EV prices (~$61-62k) sit below every cap tested.
Statement that survives: the cap level matters only when large-EV prices are near it, i.e. with market power or
high costs. The calibration's competitive large-EV price (~$61k) is below many real large-EV prices (to check).

### N1. 'Scarce compliant cells tilt the lineup toward small EVs' — NOT GENERAL; replaced by N1' (revised 2026-10-09, v4)
N1' (v4, single firm and duopoly): SCARCITY UNDOES THE CREDIT'S LINEUP TILT, AND CAN OVERSHOOT.
 - v4 (credit tilts toward small: 52% -> 100% single firm, 76% -> 100% duopoly): scarcity lowers the small share,
   single firm 23-67% (premium cells; one cell 100%), duopoly 64-73% (one 100%). Single firm OVERSHOOTS below the
   no-policy 52% at K_bar 25-12 (23-41%): the small EV carries the credit and its compliance cost, is priced up to
   $70-71k against the large EV's $73k, and buyers move to the large EV.
 - v4car (credit tilts toward large: 52% -> 0% single firm): scarcity raises the small share to 32-84%; the large
   EV keeps the credit, a non-compliant small EV is added.
 - The tendency toward the no-policy lineup is mechanical (the credit is worth less when compliance costs more);
   the overshoot and the mixed-compliance lineups are the non-trivial part and need explaining before use.
 - Original hard cap (single firm, v4): K 50/25 do not bind (100% small); K 12 gives 48%.
Earlier v3 text follows.
Single firm (model_v3, hard cap): no trim: 39-40% small at K = 25/12 (sigma 0.75, cap $80k). Arbitrary close, cheap
trim: 0-14%. Realistic standard-range trim (ratio 0.70-0.77) at <= $130/kWh: holds (39-40%). Erodes with closer
trims or $160/kWh at K = 12.
DUOPOLY (duopoly_scarcity.py; results/duopoly_scarcity*_mu*.csv). The hard cap has no pure-strategy price
equilibrium (cycles), so scarcity is modeled as a rising premium per compliant kWh,
delta(Q) = $20/kWh + $100/kWh x (Q / K_bar)^g, Q = market compliant kWh, K_bar {50, 25, 12}, g {1, 3}; each firm
accounts for its own effect on the premium. Equilibrium premiums $34-89/kWh. ILLUSTRATIVE (L18).
 - ROBUST PART: scarcity moves the credit off the large EV and onto the small EV. In every reliable scarcity
   equilibrium every small EV sold is compliant and the large EV is not, except at the mildest scarcity
   (K_bar 50, g 3), where one firm keeps a compliant large EV. Largely mechanical: a per-vehicle credit is worth
   $116 per kWh on the small pack (64.6 kWh) and $63 per kWh on the large (118.6 kWh), so a per-kWh premium bites the
   large EV first. The economic content is the lineup response, below.
 - mu = 3 (all 63 pricing games converged per cell): both firms sell S+L (one exception), small share 16-36%
   against 11% with plentiful capacity, so scarcity RAISES the small share. Commit-to-sourcing timing (lineup and
   compliance chosen before prices) gives the same equilibrium in 6 of 7 cells; K_bar 50, g 3 gives 43% (joint: 22%).
 - mu = 1: S | L specialization mostly, small share 24-37% in reliable cells against 40% with plentiful capacity, so
   scarcity LOWERS it. 2 of 7 cells unreliable (their verdict rests on non-converged pricing games).
 - Within scarcity, tighter supply LOWERS the small share at both mu (g = 1: mu 3: 36 -> 26 -> 16%; mu 1: 37 -> 33
   -> 24% for K_bar 50 -> 25 -> 12): a scarce premium eventually makes the small EV's compliance costly too.
 - mu RANGE (2026-10-09; mu 1, 2, 3, 5; print_duopoly_scarcity.py). Scarcity outcomes are nearly independent of
   mu (K_bar 50 g 1: 36-37% small at every mu; K_bar 25 g 1: 26% at mu 2, 3, 5); the plentiful benchmark is not
   (40, 41 or none, 11, 20%). So the sign of 'scarcity vs plentiful' flips between mu 2 and 3 because the
   BENCHMARK changes regime (specialization -> overlap), not because scarcity acts differently. At mu 5 scarcity
   raises the share for K_bar 50/25 (26-42% vs 20%) and leaves it about equal at K_bar 12 (17-21%).
 - REGULARITY: in the dominant scarcity regime (both firms S+L, only the small EV compliant; 13 reliable cells
   across mu) the small share falls with the MARGINAL compliance premium a firm faces (premium plus its own effect
   on it): 35-37% at $61-73/kWh, 26% at $79-84, 16-21% at $92-100. Near-identity behind it: in this calibration a
   small EV does not sell without the credit (0% small with no policy at every mu), so every small EV sold uses
   compliant cells and small volume ~ compliant kWh / 64.6; the cell supply curve, not brand competition, pins it.
   CAVEAT: that calibration feature is contestable (small BEVs such as the Bolt sold without 30D before 2023);
   the regularity is a property of the calibration until the no-policy small-EV margin is checked.
   Exceptions: equilibria where one firm keeps a compliant large EV (mildest scarcity) and S | L specialization
   equilibria (mu 1-2), where one firm buys all compliant cells and faces a higher marginal premium.
Statement that survives (v3): scarcity decides WHICH vehicle carries the credit (the small one); its effect on
the small share depends on the competitive benchmark and is non-monotone.
v4 (2026-10-09; print_scarcity_v4.py): scarcity LOWERS the small share relative to plentiful cells in every v4
variant (v4: 100% -> 64-73% in 5 of 6 cells; v4hi 40-71%; v4lo 65-100%), and relative to no policy it is about
neutral in v4 (64-73% vs 76%, one cell 100%). Compliance under scarcity is MIXED: often one firm's small EV is
compliant and the other's is not; the large EV is rarely compliant (v4). v4car: the large EV carries the credit
(small EV priced above the $55k cap), i.e. the cap notch decides which vehicle complies (R2-type mechanism).
Several v4 equilibria are selection-dependent (see L17). Revised reading: in a calibration where small EVs sell
without the credit, scarcity keeps the large EV in the lineup that the credit would otherwise remove. Do not state N1 as 'scarcity tilts the
lineup toward small EVs' for the duopoly. Hard-cap duopoly cells remain invalid
(results/duopoly_mu3.0_hardcap_INVALID_*.csv, kept as evidence of cycling).

### Superseded or reinterpreted
- First-pass two-segment results: gain from adding the small EV has the exact closed form
  m_N (sigma c_L - c_S)^2 / (4 sigma (1 - sigma)) while range-needy buyers are captive; the range-needy share only
  scales it; no cannibalization with uniform tastes (audit, code/model/audit_closed_form.py).
- v2 maps (results/map_*.csv): lambda axis confounded taste level with relative value of size.

## Testable predictions

### P1. Stripped large-EV trims bunch just under the $80k cap while 30D applied — PREDICTION (now the key test)
Since R1/R2 hold only where large-EV prices sit near the cap, bunching under $80k is the direct test of whether the
cap binds in the real market. No bunching -> R1/R2 mechanism not operating; D1-type competition more relevant.
If R2's mechanism operates, firms offered stripped large-EV (SUV/truck/van) trims priced just under $80,000 MSRP
during the IRA 30D period (2023 to Sept 30, 2025), and that bunching should weaken after the credit ended.
Data needed: MSRP by trim and model year (not yet sourced), 30D eligibility lists by period (not yet located).
Comparison: bunching under $55,000 for cars should be weaker or absent if small EVs did not carry the credit.

### B1. Battery prices are first-order for the lineup; the credit's sign survives them (v4, 2026-10-09)
Counterfactual pb $100/kWh = calibration $130 x BNEF 2024/2022 ($115/$151, -24%); also $160.
 - Cheaper batteries shift lineups toward large EVs, in every case: no policy, duopoly 76% -> 35% small; single
   firm 52% -> 34% ($160: 100%). With credit + plentiful cells: duopoly 100% -> 52%.
 - D1 SURVIVES: at $100/kWh the credit still raises the small share (duopoly 35% -> 52%; single firm 34% -> 52%).
 - P2 MECHANISM IN THE MODEL: at $100/kWh the large EV prices under the $80k cap and BOTH products carry the credit
   (A:LS B:LS); at $130 only the small EV does. Car-capped small EV (v4car): large-EV crowd-out at capL $75-80k at
   all three battery prices; at $160 a $70k cap no longer lets the large EV qualify.
 - Scarcity at $100/kWh: duopoly 20-50% small (one cell 100%; v4car one cell with no pure equilibrium).
 - DATA COMPARISON (MY2022 86% -> MY2024 73% small, -13 pp): the model's battery fall ALONE moves the small share
   -41 pp (duopoly, no policy); 'battery fall + credit with plentiful cells' gives 76% -> 52% (-24 pp). Sign
   right, size about 2-3x too large. MAGNITUDES NOT RELIABLE: the calibration sits near lineup-regime boundaries
   (L19), so modest parameter changes swing the small share between ~35% and 100%. Use B1 for signs only.

### T1. The standard-range trim is redundant under v4 (2026-10-09)
Trim = large body at 0.77 x range (229 mi), smaller pack. Its quality (5.41) nearly equals the small EV's (5.43)
at $6k higher cost and less range, so the small EV fills its slot. Single firm (v4/v4car, capL $65-80k): never
offered. Duopoly (v4car, capL $70k, 14 of 15 lineup games solved): trim demand <= 0.1% of the market in every game;
adding it lowers profit by its fixed cost. The v3 role of trims (R1/R2 robustness) does not carry over. Caveat: a
firm WITHOUT a small-EV platform (a large-only maker) is outside this symmetric setup; that is where a trim could
matter, and the duopoly forces both firms to have the same product options.

### P2. Battery prices shift which vehicles can carry a capped credit — PREDICTION (candidate; mechanism shown in model, B1)
From R2: as battery prices fall, more large-EV trims fit under the $80k cap and capture the credit. Over the 30D
period, the share of credit-eligible large-EV trims should rise with falling battery costs, holding models fixed.
Data needed: MSRP by trim and date, eligibility lists by period, battery cost index (not yet sourced). Weak until
an identification strategy separates battery costs from other price changes.

## Empirical anchors (2024 data; details in project-log.md and data/DATA_SOURCES.md)
- Battery needed per label mile rises ~0.6 kWh/100 label mi per 100 lb (elasticity ~1.0-1.15); reduced-form (L1, L5).
- Within the same body, larger packs barely change consumption (6 of 7 pairs within -7% to +3.5%); suggestive only (L1).
- Standard-range trims keep a median 77% of the long-range label range (73-79%) and 75% of the pack (69-79%);
  7 same-body pairs, EPA 2024.
- Usable kWh ~= 0.953 x EPA Ah x nominal V (n = 19 researched packs; L7, L8).
- Excluding Tesla, the small end of 2024 BEV production is mostly imported (79% at <= 4,500 lb) and the large end
  domestic (1% import at >= 7,000 lb); CAFE domestic/import code is a proxy (L6, L9).
- BEVs went from lighter than the fleet average (2011-15) to ~650 lb heavier (2024); EPA Trends A2 (L14).
