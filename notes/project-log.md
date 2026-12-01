# Project log

## 2026-10-07 — scoping session

### Decisions
- Focus: US EV **model lineups** (which models automakers choose to sell), not just aggregate sales.
- Theory paper; positive analysis; no policy recommendations.
- Design principle: pick one headline **result**; other forces enter as parameters/conditions of it,
  not as a list of additive causes. Staying open on which result until the model is built.
- Demand: Mussa-Rosen style vertical differentiation, but with two consumer segments
  (share m_R who need range, share 1-m_R who do not) instead of a second continuous taste dimension.
  Motivation: latent-class EV choice literature finds distinct segments; range need and willingness
  to pay look separable. Open concern: single taste dimension collapses income and range need.

### Candidate forces (all speculative until tested)
1. Trade barriers shielding the US low end from cheap imports
2. Fixed platform costs against thin low-end margins
3. 30D credit design: MSRP notch ($55k vs $80k by body type), flat $7,500, NA assembly/sourcing rules
4. Demand side: driving distance, home charging, early-adopter incomes, range need
5. CAFE footprint-based targets (likely mild; hard to separate)
Note: IRA-era 30D only ran 2023 to Sept 30, 2025, shorter than product development cycles, so it is
more plausibly a pricing/bunching story than a lineup-shape story.

### First-pass numerical results (code/model/ev_lineup_model.py)
Single multiproduct firm, normalized units, cL=0.20, cS=0.10, theta~U[0,1]. Probe only.
- Large-EV-only profit 0.16; gain from adding small EV about 0.009 (about 6%), max 0.014. Thin.
- ~~Gain falls as range-needy share rises (0.014 at 20% to 0.004 at 80%).~~ SUPERSEDED (audit 2026-10-07): pure
  scaling by the unconstrained share m_N, not an economic effect of range need. See 'AUDIT: closed-form gain'.
- Raising S marginal cost by 0.05 cuts the gain about 87%; 0.10 eliminates it. (But 0.05 is a 50%
  rise in S cost, so not "mild" here; calibration open.)
- ~~Range-needy segment's valuation of S had NO effect.~~ OVERTURNED, see correction below.
  (That result came from testing only rho in {0.3, 0.5, 0.7}.)
- Blocking a foreign entrant lifted L-only profit from about 0.04 to 0.16 in the base case.

### Correction
Earlier claim that blocking foreign entry could REDUCE domestic small-EV entry (removing a defensive
motive) is NOT supported. With an identical-quality foreign S priced at cost, domestic S earns nothing
extra, so blocking is what makes entry profitable. The defensive motive may reappear if foreign S
differs in quality or price. Untested.

### Next steps
- Add differentiated foreign entrant (lower quality, tariff-inclusive price) and a second domestic firm
- Document the stylized fact with registration/sales data before any model claims
- Test for price bunching under the 30D MSRP caps
- Compare disappearance of small ICE cars with absence of small EVs
- Verify all FROM-MEMORY-UNVERIFIED citations

## 2026-10-07 — correction: range-needy segment

A wider sweep (sigma=0.9, mR=0.5, same WTP dist) shows a regime switch, not "no effect":
| rho | gain | R segment buys S? |
|---|---|---|
| 0.30 to 0.70 | 0.0089 (flat) | no (captive L market) |
| 0.80 | 0.0110 | yes |
| 0.85 | 0.0135 | yes |
| 0.90 | 0.0178 | yes |
| 0.95 | 0.0238 | yes |
Below a threshold (between 0.7 and 0.8) the firm screens: S sold only to the unconstrained segment.
Above it, S serves both. The threshold/kink is a candidate headline object.

Related findings from the same probe:
- "Needs range" was mis-encoded as a lower valuation; better modeled as feasibility
  (S is useless below a range requirement), which is the captive regime above.
- Segments shared one WTP distribution, assuming away an income/range-need correlation.
  If the R segment is richer (WTP ~ U[0,1.4]) the gain rises to 0.0172. If poorer (U[0,0.6] or
  U[0,0.8]) the gain stays 0.00889 to five digits, robust to grid refinement (n=600/1500/3000).
  ~~UNEXPLAINED; do not rely on it until derived analytically.~~ RESOLVED (audit 2026-10-07): exact closed form,
  see 'AUDIT: closed-form gain'. The rise for the richer segment is a corner where the formula stops holding.
- Overstated earlier: latent class shares come from non-US stated-choice samples about attribute
  preferences, not US shares of drivers for whom a small EV is infeasible.

## 2026-10-07 — decision: energy basis
- Use usable battery energy (kWh, DC) as the pack measure. Do not mix with gross/marketing kWh.
- EPA label kWh/100mi is measured at the wall (includes charging losses, 40 CFR 600.116-12), so
  usable kWh x label efficiency understates label range. Keep one consistent basis.
- Efficiency: to be pinned to a published study of US average consumption (in progress).

## 2026-10-07 — decision: size and consumption
- Use Weiss et al. (2020) for how consumption scales with vehicle mass (the slope matters more
  than the level in the normalized model). Pending Derek's read on US applicability (data mostly German).
- Argonne (Gohlke & Zhou 2020) level used only if/when converting to dollars; wall-to-DC conversion
  must be an explicit, stated assumption.
- Climate: national market, no regional modeling (Derek). Open point from Claude: do not set the
  range-need threshold at national-average efficiency; let climate enter through the range-needy share.

## 2026-10-07 — US consumption-weight slope (EPA MY2024, code/analysis/consumption_weight_slope.py)
264 unique BEV model types. Consumption = unadjusted dyno kWh/100 mi (avoids label-approach choice).
| spec | elasticity | linear (kWh/100mi per 100 lb) |
|---|---|---|
| unadjusted, unweighted | 0.89 | 0.428 |
| unadjusted, production-weighted | 0.97 | 0.467 |
| label, unweighted | 0.88 | 0.616 |
| unadjusted, manufacturer FE | 0.83 | — |
- Linear slope matches Weiss et al. passenger cars converted (0.438) almost exactly. Elasticities differ
  because levels differ (unadjusted 2-cycle vs WLTP/real-world) and the US weight range is wider.
- NOT a pure mass effect: weight proxies for body type (frontal area, AWD, tires), and includes battery mass,
  which depends on range choice (pack -> weight -> consumption feedback). Treat as reduced-form size slope.
- Relation is not smooth: mean ~20-21 kWh/100mi from 3,000-4,500 lb, step to ~27 at 5,000 lb
  (likely car-to-SUV composition). Light end is thin (n=2, 1, 13 in the three lightest bins).
- Label approach (5-cycle share) shows no clear monotone pattern by weight bin; not formally tested.
- Label/unadjusted ratio: 2-cycle median 1.426 (~1/0.7), 5-cycle median 1.376. Choosing 5-cycle buys
  roughly 3.5% better label consumption.
- Pack size still unresolved: EPA battery field unusable.

## 2026-10-07 — data fixes and rerun
- Audi Q4 40 e-tron: EPA file swaps units between its kWh/100mi and MPGe rows; corrected in script
  (kWh row now 22.89 unadjusted / 33 label). Other Q4 variants were fine. Q4 battery field still unusable.
- Maserati and VinFast excluded (Derek: very small US segment; VinFast growing, revisit later).
- Hummer EV at 72 kWh/100mi label is extreme but plausible; kept.
- Rerun, 258 model types: unadjusted unweighted 0.452 kWh/100mi per 100 lb (elasticity 0.91);
  production-weighted 0.464 (0.97); manufacturer FE elasticity 0.87. Weiss converted 0.438. Conclusion unchanged.

## 2026-10-07 — proposal under discussion: label range for consumer utility
Derek: use EPA label range on the demand side because that is how range-sensitive shoppers compare vehicles.
Claude's suggested split: demand side = label range (what shoppers see); cost side = physical quantities
(usable kWh, unadjusted consumption). DECIDED 2026-10-07, see below.

## 2026-10-07 — DECISION: demand/cost split
- Demand side: EPA label range (MODEL_TYPE_DRIVING_RANGE), the attribute shoppers compare.
- Cost side: physical quantities: usable kWh (DC) and unadjusted consumption.
- Range-need threshold is expressed in label miles. Climate enters as a higher label-mile threshold for
  some buyers, not as regional modeling. National market.
- FLAG FOR LATER REVIEW: "range-sensitive shoppers select on EPA label range" is an assumption, not a finding.
  Needs support before the paper relies on it. Gasoline label literature is mixed (Allcott & Knittel 2019,
  AEJ: Economic Policy, recalled from memory, UNVERIFIED). EV range may be more salient than MPG (speculative).
- Possible regulatory channel: 5-cycle label path yields ~3.5% lower label consumption than 2-cycle path,
  i.e. more label range for the same car. Speculative; size and strategic use untested.

## Next: usable-kWh review (cost side)
Compare EPA battery field with manufacturer-advertised usable kWh; quantify the discrepancy (+/-).

## 2026-10-07 — DECISION: battery weight
Do not strip battery mass from vehicle weight (Derek: can of worms, little gain). The consumption-weight
slope stays a reduced-form size slope that includes battery mass.

## 2026-10-07 — usable-kWh review, top 25 packs (code/analysis/pack_review.py -> data/processed/pack_review.csv)
Top 25 packs = ~83% of MY2024 BEV production. 21 researched, 2 inferred (same EPA Ah/V, shared pack), 2 unresolved.
Findings:
1. Voltage basis differs by maker, systematically:
   - NOMINAL voltage reported: Hyundai/Kia, BMW, Toyota/Subaru, VW/Audi, Tesla (EPA V / nominal = 0.99-1.02).
   - MAXIMUM (full-charge) voltage reported: GM and Honda's GM-built pack (EPA V per series cell = 4.17-4.20),
     Ford (4.30 per cell, Mach-E ER). EPA Ah x V overstates gross energy ~12-18% for these.
2. With nominal voltage, EPA Ah x V_nominal ~= GROSS capacity: median 1.001 (0.952-1.074, n=17).
   Outliers: Tesla Model Y LR 1.074 (EU-variant proxy; US cells may differ); Kia Niro 0.952 (gross is an
   ev-database estimate; Kia's 64.8 may itself be gross).
3. usable / gross: median 0.955, range 0.896 (Toyota) to 0.969 (BMW i4), n=19.
   => working rule: usable_kWh ~= 0.955 x Ah x V_nominal, about +/-5% (Toyota is the low outlier).
4. EPA battery fields look assigned at TEST-GROUP level, not model type: some model types inherit another
   pack's Ah/V (Model 3 LR RWD grouped with LFP Model 3 RWD; i4 M50 grouped with the i7 pack although BMW's
   own comment gives the i4 M50 210.6 Ah / 398.5 V; Model Y RWD vs LR RWD unresolved).
5. Hummer EV (P25): unresolved in data. Inference, unverified: 596 Ah at 334 V fits a 20-module pack
   (80 series cells x 4.2 V = 336 V max; 80 x 3.6 V nominal = 288 V -> 172 kWh, vs Wikipedia's "c. 170").
Source quality: mostly third party. ev-database pages are EUROPEAN variants. Tesla publishes no official
pack figures. Manufacturer figures only via press/third party (Ford Lightning 131 usable, Rivian Large 135,
GM 85/102 usable). Lightning, Rivian, Mach-E nominal voltages not found.
Open: confirm US-variant Tesla packs; US MY24 Mach-E SR chemistry; GM/Ford nominal-voltage source.

## 2026-10-07 — Tesla packs: independent reporting (Derek: third-party figures acceptable since Tesla discloses none)
Where "usable" is EXPLICITLY stated:
| source | vehicle | gross / usable | usable explicit? | attribution |
|---|---|---|---|---|
| evspecs.org | Model Y LR, US Panasonic pack | 82 / 75 | yes ("Gross/Useable") | generic footer only |
| evspecs.org | Model 3 LR AWD (from 2023) | 78 / 75 | yes | generic footer; no supplier |
| evspecs.org | Model 3 RWD (Highland, LFP) | 60 / 57.5 | yes | generic footer |
| EVKX | Model Y LR | 78.0 / 75.0, 3.0 kWh buffer, 357 V | yes | none; no supplier/market |
| ev-database | Model 3/Y LR (EU, LG 5L); M3/MY RWD (EU, CATL LFP) | 78.1 / 75.0; 60 / 57 | yes (field) | states Tesla publishes no official figures |
| tycorun.com (retailer blog) | 2024 US Model Y RWD | ~60 usable, LFP | usable only | cites owner's manual/EPA generically; low quality |
| Recurrent (Sept 2022) | Model 3/Y | no kWh | n/a | chemistry/supplier only |
| TMC forum | 2024 US Model Y RWD | "66.5 kWh or so" | no | = EPA Ah x V, CIRCULAR, not independent |
Changes made: P02 (Model Y LR AWD) now uses the US Panasonic pack (82/75): EPA Ah x V / gross improves 1.068 -> 1.017.
P04 confirmed (two sources agree within 0.5 kWh). P05 kept (78.1/75), US supplier unconfirmed. P03 still unresolved.
Pattern: independent sites converge on 75 kWh usable for Long Range packs regardless of gross (78-82), i.e. the
usable figure may be the better-attested number for Tesla. Usable/gross for the US Model Y LR pack = 0.915,
below the review median (0.953).

## 2026-10-07 — DECISION: Model Y RWD (P03)
Usable 63.4 kWh (~63), labeled DERIVED in pack_review.csv: EPA Ah x V = 66.5 taken as gross (Tesla reports
nominal voltage), times median usable/gross 0.953. Not a reported figure. Excluded from summary statistics.

## 2026-10-07 — DECISION: Hummer EV (P25), 1.33% of MY2024 BEV production
Usable 163.5 kWh, labeled DERIVED. GMC 2024 brochures (SUV and Pickup) CONFIRM all MY2024 EPA Hummer rows
are the 20-module Ultium pack (ranges 314/311/303/298/279 match). GM publishes no kWh. Derivation: EPA 334 V
= 80 series cells x 4.2 V (GM reports full-charge voltage); nominal 288 V; gross 596 Ah x 288 V = 171.6 kWh
(Wikipedia's 'c. 170' agrees); usable = x 0.953 = 163.5. The 246.8/212.7 figures are the 24-module pack,
which is not in the MY2024 EPA data. All top-25 packs now have a usable figure (2 derived: P03, P25).

## 2026-10-07 — demand-cost bridge: usable kWh per 100 LABEL miles vs weight (code/analysis/kwh_per_label_mile.py)
148 model types (top-25 packs, 762,922 units, ~83% of production); 143 after dropping known battery-field
misassignments (Model 3 LR RWD, i4 M50, i4 xDrive40).
- Slope +0.60 to +0.65 usable kWh per 100 label mi per 100 lb across all specs; elasticity 1.03-1.15.
  => battery needed per label mile is roughly PROPORTIONAL to weight. Robust to dropping derived packs.
- Bin means: ~27 kWh/100 label mi at 4,500 lb vs ~43 at 7,000 lb. For 300 label miles: ~81 vs ~129 kWh usable.
- Consistency check: (usable/label range) / label wall consumption, median 0.88 (p10 0.84, p90 0.97): plausible
  wall-to-battery share; rows near 1 worth a look.
- Caveats: weight includes the battery (longer range -> heavier -> more kWh per mile), so part of the ~1 elasticity
  is mechanical; single cross-section (MY2024); 500 lb bins; light end thin (n=5 at 4,000 lb).
- Steeper than the consumption-weight slope (0.45 unadjusted) mainly because label miles are derated (~/0.7).

## 2026-10-07 — intellectual-honesty note: battery pack weight within model
The EPA data did not allow us to separate same-model differences in battery packs (500 lb weight bins;
test-group-level battery fields; trims confounded). Same-body pairs only suggest small pack-weight feedback.
Full statement in notes/limitations.md (L1), to carry into the paper.

## 2026-10-07 — multi-year lineup, fueleconomy.gov MY2011-2027 (code/analysis/lineup_by_year.py)
Data: data/raw/vehicles.csv + dictionary (Derek, 2026-10-07). 1,608 BEV rows; 2027 preliminary (171 rows).
EPA Trends detailed dashboard checked by Derek: tables are by manufacturer, weight class, drive type (aggregate);
no model-level weight/production before MY2024. Dead end for multi-year slopes.
- evMotor is MOTOR POWER (kW) per the dictionary, not battery; battery kWh appears in only 56 of 1,608 rows.
- Unadjusted consumption computable every year from UCity/UHighway (3370.5/MPGe, 55/45 combined, assumption).
  Cross-check 2024: median 26.9 (fueleconomy.gov) vs 26.8 (EPA Trends); median label range 282.5 vs 282. Agree.
- Lineup by distinct models (unweighted): cars 100% of BEV models in 2011, 85% 2016, 56% 2022, 41% 2024, ~33% 2025-26.
  Standard SUV + pickup: 0% through 2015, ~12% 2019-21, 25% 2022, 31% 2024, 33-37% 2025-27.
  Median label range ~84 mi (2013-14) -> 282 (2024) -> 311 (2027 prelim).
- TRAP: EPA size class is by interior volume, not price. 'Small car' in 2025 = Bugatti Rimac Nevera, Rolls-Royce
  Spectre, Porsche Taycan, Maserati coupes, Audi e-tron GT, BMW i4/i5, Fiat 500e. The cheap small cars of 2019
  (i3, 500e, e-Golf, smart) mostly vanished but the class count does not show it. The 'expensive' half of the
  stylized fact needs MSRP data, which this file does not have.

## 2026-10-07 — CORRECTION: production weights (Claude's cleaning error)
The de-duplication in consumption_weight_slope.py dropped rows that were separate production, not repeats:
Model Y Long Range AWD (139,779 passenger-car + 33,468 light-truck rows) and Model Y LR AWD-I (11,005 + 2,475).
Processed total was 921,287; corrected 1,072,071 (raw 1,074,403 less Maserati/VinFast). Matches EPA Trends A2
MY2024 BEV production (1,070,140) within 0.4%. Rule now: sum production over distinct (compliance category,
production) pairs within a model-type key. Unweighted results unaffected.
Reruns: consumption slope prod-wtd 0.466 (was 0.464); kWh per 100 label mi prod-wtd 0.618-0.656 (was 0.596-0.646).
Pack IDs frozen (code/analysis/pack_review_base.py); top-25 set unchanged; coverage 85.2% (was 83%); Model Y LR
pack now rank 1. Shares now: Hummer 1.14% (was 1.33%), Tesla 38.4% of BEV production.

## 2026-10-07 — EPA Trends A2 (weight class) export, MY2011-2025 (code/analysis/bev_weight_by_year.py)
File: data/raw/epa_trends_A2_weight_class_export.csv (Derek, unfiltered; cells = vehicle type x weight class x MY).
BEV units = Production(000) x BEV share. MY2025 is preliminary with no BEV shares.
Production-weighted mean BEV inertia weight: ~3,400-3,800 lb (2011-15) -> ~4,400 (2016-21) -> 4,602 (2022)
-> 4,688 (2023) -> 5,000 (2024). All vehicles: ~4,000-4,350 over the same period.
BEV share at <=4,000 lb: 100% (2011), 58% (2019), 36% (2022), 14% (2024).
By vehicle type, Sedan/Wagon share of BEVs: 90% (2018) -> 50% (2022) -> 23% (2024); Truck SUV 3% -> 28%.
BEVs cross from lighter than the fleet average (2011-15) to ~650 lb heavier than it (2024).

## 2026-10-07 — AUDIT: closed-form gain (code/model/audit_closed_form.py, two_segment_probe.py)
Re-derived from scratch at Derek's request ("take nothing in the notes for granted").
While the range-needy segment is captive (never buys S) and the unconstrained segment's demand is interior:
    Gain from launching S = m_N * (sigma*c_L - c_S)^2 / (4*sigma*(1 - sigma)),   S offered only if c_S < sigma*c_L
(m_N unconstrained share, theta ~ U[0,1]; sigma = S quality relative to L; c = unit costs). Derived symbolically
(sympy): with the S/L price split re-optimized, unconstrained-segment profit differs from L-only profit by a constant
independent of p_L. Grid search matches to 5 decimals in 6 cases; fails exactly where predicted (richer range-needy
segment pushes prices to a corner; high rho makes range-needy buyers buy S).
Consequences:
- With uniform tastes, launching S does not change L's optimal price: no cannibalization cost. SUPERSEDES the
  scoping-chat framing of cannibalization as an exogenous cost 'c' (that framing was never logged). Cannibalization
  needs non-uniform tastes or competition.
- Two-segment structure adds nothing beyond scaling unless range-needy buyers would buy S. With range need as a
  feasibility threshold (label miles), that is exactly whether S's label range clears the threshold.
- Wedge result explained: the squared cost gap (0.03/0.08)^2 = 14% of the gain remains at w = 0.05.
Model implication (SPECULATIVE, not empirical): with quality = label range and unit cost = body(size) +
battery price x kWh-per-label-mile(size) x range, sigma*c_L - c_S rises with battery price because large vehicles
need more kWh per label mile (2024 data: roughly proportional to weight). Pricier batteries then FAVOR launching S.
Sign becomes ambiguous if buyers also value size. Reverses Claude's earlier informal worry about battery costs.
Proposed rebuild (not started): products (size, label range); costs body(size) + p_b*k(size)*range + fixed F;
utility in label range with feasibility threshold; non-uniform tastes; two domestic firms + excludable foreign fringe.

## 2026-10-07 — DECISION: no sell-through analysis. Crude production-vs-sales check done
(code/analysis/production_vs_sales.py -> data/processed/production_vs_kbb_sales_2024.csv)
EPA MY2024 production vs KBB calendar-2024 sales ESTIMATES (Q4 2024 KBB report, as of 01/14/2025), 20 models.
Ratios: Tesla 0.16-0.81 (Model Y 0.75, Model 3 0.62, Model X 0.16); Rivian 0.38-0.54; Ford 0.73-0.80;
Hyundai/Kia/GM/Honda/BMW/Toyota mostly 1.04-1.69 (Ioniq 5 1.69, Prologue 1.36, Lyriq 1.34); Audi Q8 e-tron 2.19;
Hummer 0.87. Dispersion is dominated by model-year changeover timing; cannot separate overproduction from timing
with one model year of production. Pattern (SPECULATIVE): direct-sales makers (Tesla, Rivian) < 1, dealer-franchise
makers > 1, consistent with build-to-stock vs build-to-order; untested.
- Claude's earlier Hummer illustration (12,236 production vs 4,597 H1 sales) was misleading: full-year sales 13,993.
- Cybertruck is NOT in EPA MY2024 light-duty data (first appears in fueleconomy.gov for MY2025); KBB estimates
  38,965 CY2024 sales. Likely outside the light-duty program that year (weight rating), UNVERIFIED.
- Derek's view: overproduction for CAFE trading is a silly effort and irrelevant since OBBBA. Claude disagreed in part:
  MY2024 lineup/production decisions predate OBBBA (signed July 4, 2025), so penalties were expected at decision time;
  EPA GHG standards are separate from CAFE (in place as of mid-2025 reporting). Not resolved.

## 2026-10-07 — DECISION: headline lever = sourcing rules (Derek)
Battery critical minerals, battery components, AND final assembly (and component content). Keep tight to economic
regulation. Instruments to pin down and VERIFY (Claude's recollection): 30D NA final assembly (Aug 2022); 30D
component/mineral content shares (Apr 2023, rising); 30D FEOC exclusions (components 2024, minerals 2025);
USMCA rules of origin (trade rule, same supply chain); 45X production credit (status after 2025 unverified).
30D items were conditions on a subsidy, not mandates: model compliance as a per-product choice. 30D ended
Sept 30, 2025 (before/after). Candidate mechanism: flat per-vehicle subsidy vs compliance cost scaling with pack kWh
(favors small packs) vs MSRP cap notch $55k cars / $80k SUV-truck-van (favors large) vs assembly rule hitting imports.

## 2026-10-07 — import share by size, EPA MY2024 (code/analysis/import_share_by_size.py)
Proxy: CAFE Domestic/Import code (content classification, NOT the 30D final-assembly test). Production-weighted.
- All makers: <=4,500 lb 24% import / 71% domestic (Tesla-dominated); 5,000-5,500 45% import; >=7,000 1%.
- EXCLUDING TESLA: <=4,500 lb 79% import, 6% domestic, 16% unknown; 5,000-5,500 46%; 6,000-6,500 31%; >=7,000 1%.
  Import share falls monotonically with weight. Lightest models (Mini Cooper SE, Fiat 500e) 100% import.
- Interpretation: for non-Tesla makers, rules keyed to domestic production fell mainly on the small end. Tesla is
  the domestic exception at the light end.
- Caveats: proxy code; selection (products never offered are not in the data, e.g. Chinese small EVs); Claude
  recalls a leasing route (commercial credit for leased vehicles without sourcing rules) that may have blunted
  the 30D bite on imports, UNVERIFIED, must check.

## 2026-10-07 — DECISIONS: rebuild specification (Derek)
- Utility values BOTH label range and size (e.g. theta*(range + lambda*size)); battery-price effect becomes an open
  comparative static, not a fixed sign.
- Taste distribution weighted toward high willingness to pay (motivated by Borenstein & Davis 2025: pre-IRA EV
  credits >80% to top quintile).
- Experiment: sourcing rules as SCARCITY of compliant battery capacity; firms allocate compliant kWh by
  subsidy-adjusted margin per kWh. Flat per-vehicle subsidy is worth more per kWh in small packs (pushes small);
  higher margins on trucks/luxury push large. Sign is the candidate proposition. SPECULATIVE until modeled.
- Safety externality (Anderson & Auffhammer 2014) kept as motivation, not modeled (scope).
- Housekeeping: sources.md and DATA_SOURCES.md audited and backfilled; ~25 sources had been used but not recorded.

## 2026-10-07 — Model v3: verified solver, normalized size preference, stripped-trim robustness
Code: code/model/model_v3.py (exact vectorized N-product demand, grid + SLSQP with cap-corner and warm starts),
maps_v3.py, print_maps_v3.py. Results: results/map3_lambda_norm_K.csv, map3_lambda_norm_trim_K.csv,
map3_capL_trim_K.csv. Earlier maps (results/map_*.csv, solve_v2/maps_v2) are SUPERSEDED: their lambda axis mixed
relative preference for size with overall willingness to pay.
Verification: v3 reproduces v2 to 4 decimals at 7 points (independent demand code); normalization is the identity
at lam=0.5; profit non-decreasing in the SUV cap (first run had 3 violations -> fixed with cap-corner starts and
warm starts; 0 after); trim map earns >= no-trim map in all 72 cells.
Normalization: q_L held at 6.25; lam changes only sigma = q_S/q_L (0.867 at lam=0 to 0.676 at lam=3).
ILLUSTRATIVE calibration except the energy relation. Single firm. No foreign fringe yet.
FINDINGS
1. ROBUST: plentiful compliant capacity (K >= 45) + $80k SUV cap -> large EV carries the credit, small EV share
   falls to ~0% for sigma <= 0.79 (no-policy small share 7-28% there). Holds with and without the stripped trim.
2. ROBUST (threshold shifts): SUV cap level decides who captures the credit. sigma = 0.75, plentiful capacity:
   cap <= $65k -> small EV compliant, 77% small share; $70k -> ~~77%~~ 18% without trim [CORRECTED 2026-10-08: 77% is
   the K = 25-45 value; transcription error] but 32-35% with trim (stripped large
   trim captures the credit); >= $75k -> 0%. Trims move the threshold down; they do not remove it.
3. NOT ROBUST: 'compliant-cell scarcity tilts the lineup toward small EVs'. Without trims: small share 39-74% at
   K = 12-25 across sigma. WITH trims: scarce compliant cells go to the stripped large trim (price discrimination
   under the cap), small share 0-13% except at high sigma (lam <= 0.25). The earlier scarcity result was largely an
   artifact of one price per product. Do not headline it.
Testable implication (needs MSRP data): stripped large-EV trims priced just under the $80k cap during 30D.
Next: trim-parameter sensitivity (dq, dc arbitrary); duopoly; foreign fringe; anchor sigma empirically.
Ops note: local commands cap at ~3 min and background jobs do not survive; long maps run in the cloud workspace.
Deletion permission (needed by git) resets when the computer reconnects.

## 2026-10-08 — Findings register created
notes/findings.md now holds the current status of each result (R1, R2 ROBUST; N1 NOT ROBUST) and the testable
prediction P1 (stripped large-EV trims bunching just under the $80k cap during 30D). Keep it current; this log keeps
the dated reasoning. Next: trim-parameter sensitivity.

## 2026-10-08 — Trim-parameter sensitivity (code/model/trim_sensitivity.py, print_trim_sens.py;
results/trim_sens_dq{0.1,0.3,0.6,1.0}.csv, trim_sens_ref.csv)
Grid: trim quality cut dq in {0.1, 0.3, 0.6, 1.0} (2-16% of q_L) x cost saving dc in {$0k, 2k, 4k, 6k}.
Cells: lam=0.5 x SUV cap {65,70,75,80} x K {inf,25,12}; lam=0.25, cap 80, K {25,12}. 224 trim solves + 14 reference.
Run in the cloud workspace (2 parallel processes). Checks: default trim (0.3, $2k) reproduces map3 in 14/14 cells;
trim never earns less than no-trim reference (0 violations); profit monotone in cap (0 violations).
CORRECTION found while reading: findings.md and this log said the small EV gets 77% at a $70k cap without a trim.
Correct figure is 18% at plentiful capacity (77% only at K = 25-45). Both corrected.
Results:
- R1 (cap $80k, plentiful capacity): small share 0% in all 16 trim settings. Fully robust to trim parameters.
- R2 (cap threshold): the cap that lets the small EV carry the credit depends on how cheaply a near-identical
  large trim can be priced under it. No-trim: 77% small at $65k, 18% at $70k, 0% at >= $75k. At $65k a cheap,
  close trim (cost saving >= $4k with quality cut <= 5%) captures the credit (small 0-11%); a costly-to-strip trim
  (quality cut 16%) leaves 66-77%. Threshold survives; its location is set by the trim gap, not the cap alone.
- N1 (scarcity -> small): no-trim 39-40% small at K = 25/12 (cap $80k). With trims: collapses to 0-14% when a
  close, cheap trim exists (cut <= 5%, saving >= $2k); unaffected when stripping costs 16% of quality. At high sigma
  (lam=0.25) K=25 mostly holds (41%, except one cell 20%); K=12 collapses with cheap trims. Status stays NOT ROBUST.
Model gap identified: trim B keeps the full pack. Real stripped trims usually cut the battery (standard-range
variants), so quality loss (range) and cost saving (kWh x battery price) are linked, and a smaller-pack trim
uses fewer compliant kWh, which matters directly for scarcity. Natural next refinement: endogenize the trim as a
smaller-pack variant (dq from range lost, dc from kWh saved).

## 2026-10-08 — Standard-range trim (model_v3 trim_mode='pack'; pack_trim_sensitivity.py, print_packtrim_sens.py;
results/packtrim_sens_pb{0.1,0.13,0.16}.csv)
Data: 7 EPA 2024 same-body pairs. Standard/long range label range ratio median 0.77 (0.73-0.79); pack ratio median
0.75 (0.69-0.79). Trim defined by rb_ratio only: same body as L, range rb_ratio * R_L, kWh and cost from the 2024
energy relation, quality from the existing index, range-need feasibility applies (at 0.77: 231 mi < 280 threshold).
At 0.77 and $130/kWh: quality 5.56 vs 6.25 (11% cut), 91.3 vs 118.6 kWh, cost $49.37k vs $52.92k.
Grid: rb_ratio {0.70,0.73,0.77,0.80,0.85} x battery price {$100,130,160/kWh}; same 14 cells. 252 solves (cloud).
Checks: ratio 1.0 trim reproduces no-trim exactly; trims never lower profit (0); cap monotonicity (0 violations);
$130/kWh no-trim reference matches 2026-10-08 reference (14/14).
Results: R1 0% small in all settings. R2 threshold survives and moves with battery price ($100: 55/13/0% at caps
65/70/75; $160: 78/78/45%); realistic trims almost never capture the credit. N1 revised NOT ROBUST -> CONDITIONAL:
holds (39-40%) with realistic trims at <= $130/kWh; erodes with closer trims (0.80-0.85) or $160/kWh at K = 12.
Process notes: a pre-run check used a wrong grep pattern and blocked the first run (~9 min lost); cloud background
jobs DO persist between commands (local ones do not).

## 2026-10-08 — Duopoly (code/model/duopoly_v1.py, duopoly_cells.py, print_duopoly.py)
Design: two domestic firms; brand-level logit shocks (scale mu, $k) over each brand's best product, pure vertical
choice within brand (no within-brand variety effect); stage 1 lineups {S},{L},{S,L} with fixed cost F = 0.1 per line;
stage 2 price + compliance by best-response iteration; compliant capacity K/2 per firm; pure-strategy NE of the
3x3 lineup game. Discretized buyer types (N = 300). Same normalized primitives as model_v3; sigma 0.75.
Verification: monopoly limit (no rival, mu 0.05) reproduces model_v3 within 0.04% in 6 cases after two optimizer
fixes (multi-start + cap-corner starts; zoom refinement for steep demand near capacity limits); a broadcasting bug
fixed; 90/90 plentiful-capacity pricing games converged; mirror equilibria consistent; mu=3 rerun identical (45/45).
RESULTS (plentiful capacity): no policy -> both firms large-only, 0% small (both mu). With credit, any cap $65-80k:
mu=1: S | L specialization, 40% small (S $44.42k, L $62.40k, both compliant); mu=3: L | S+L, 11% small (L ~$61k).
Caps never bind under competition. => R1 and R2 are single-firm (market-power) results; revised to CONDITIONAL.
New D1: credit brings a small EV into the lineup under competition.
SCARCITY: with a hard compliant-capacity cap, 20/117 pricing games cycled (traced: period-3 Edgeworth-type cycle,
firm alternating compliant ~$70k limited volume vs non-compliant ~$59k). No pure-strategy price equilibrium in
that formulation; duopoly scarcity cells NOT reported (kept as results/duopoly_mu3.0_hardcap_INVALID_*.csv).
Fix proposed: model scarcity as a rising price of compliant cells (smooth), pending Derek's approval.
Process: first runner wrote results only at the end (risk of losing hours); runner now appends per cell. The mu=1
hard-cap run was stopped (cycling cells, no valid output). Runs: ~5 min per plentiful cell, 1-2 hr per scarcity
cell set (cycling to iteration cap).

## 2026-10-08 — Moved to new PC ('backup'); uv environment
Project copied with full git history (cb5c595, integrity ok). New PC workspace: 2 cores, 3 GB RAM; same limits as the
old PC (commands ~3 min; background jobs killed when a command ends; both verified). requirements.txt replaced by
pyproject.toml + uv.lock (34 packages pinned; numba added); environment kept outside the project at
$HOME/.venv-ev. model_v3 checks reproduce exactly; regenerated map3_lambda_norm_K.csv identical to the commit.

## 2026-10-08 — Duopoly solver: numba demand kernel; resumable cell runner
Profiling: ~90% of duopoly time was the demand function (~59k calls per cell). Replaced it with a numba kernel
(parallel over price points); the numpy original is kept as demand_numpy for reference. Checks: kernel vs numpy max
abs diff 1.2e-15 over 500 random price/lineup cases; full rerun of the committed plentiful cells (mu 1 and 3) gives
equilibria and payoff CSVs byte-identical to the commit. Time per cell ~240 s -> ~35-40 s (2-core PC), so duopoly
cells now run on the local PC. duopoly_cells.py no longer deletes its outputs: it skips finished cells, drops
payoff rows of a half-written cell, and takes --fresh / --outdir / --only. Resume tested by a timeout mid-run and a
planted partial row (dropped; final files identical to the commit).

## 2026-10-08 — Resumable model runners (code/model/checkpoint.py)
maps_v3, trim_sensitivity and pack_trim_sensitivity now save each finished block (an axis value with its warm
starts; a (dq, dc) pair; a trim ratio) as append-only records and skip done blocks on rerun; '--fresh' restarts.
Tests: maps_v3 lam killed mid-run and resumed -> CSV identical to the commit; trim_sensitivity ref and dq0.3
(interrupted) -> identical to the commit; pack_trim pb 0.13 with a deliberately corrupted last record -> recovered,
and the resumed CSV is byte-identical to an uninterrupted run on this PC.
NOTE: pack_trim pb 0.13 on this PC differs from the committed (cloud-computed) file in 2 of 84 rows, only in the
'code' label: rows where the trim sells nothing (D_B = 0), so the menu/compliance label of a zero-demand product is
a tie (SL vs SLB at cap 70 K inf; sLB vs sLb at cap 80 K 25 — ratio 0.77). All demands, profits and kWh identical.
Committed file kept. Implication for reporting: read a trim's compliance flag only where D_B > 0 (the printers'
trim_compliant column already requires D_B > 1e-3).

## 2026-10-09 — Scarcity as a rising compliant-cell price (duopoly)
Derek approved replacing the hard compliant-capacity cap with a rising premium per compliant kWh. duopoly_v1:
premium(Q) = delta + scar_s (Q/scar_K)^scar_g on market compliant kWh; scar_mode 'internal' (firm sees its own
effect on the premium) or 'taker' (competitive cell market, damped fixed point); stage-1 timing 'joint' (lineup;
compliance with prices) or 'commit' (lineup + compliance, 8 actions, then prices). Runner duopoly_scarcity.py
(resumable), eq_reliable flag (own game and all deviation games converged).
Checks: scar_mode 'off' reproduces the committed plentiful rows byte for byte after the refactor; scar_s -> 0
reproduces the plentiful equilibrium (L | S+L, S 0.074 / L 0.594 at mu 3); commit timing reproduces the plentiful
mu 3 equilibrium exactly.
'taker' rejected: 4/6 pricing games at mu 3, K_bar 25 fail to converge (premium oscillates around the compliance
switch point; no pure-strategy fixed point). 'internal' baseline: mu 3 63/63 games converged per cell.
RESULTS: see findings N1 (revised) and D1 (survives scarcity). mu 3: S+L | S+L, small EV compliant, large not,
16-36% small (plentiful 11%). mu 1: mostly S | L, 24-37% small in reliable cells (plentiful 40%); 2 cells
unreliable. Small share falls as scarcity tightens. Commit timing (mu 3): same as joint in 6/7 cells.
Traced non-convergence at mu 1: (a) compliance-switch cycle in L|L (joint timing); (b) with compliance fixed, an
L-vs-S game cycles because the L seller's profit is bimodal (contest S shoppers vs sell to captive range-needy
buyers) -- Varian (1980)-type; mixed strategies, not computed. With commit timing the mu 1 plentiful stage-1 game
has no pure-strategy equilibrium unless that cycling game's payoff is below 2.729 (snapshot 4.475); mu 1 commit run
stopped after 2 cells (progress kept in results/duopoly_scarcity_commit_mu1.0*.partial.pkl, gitignored).
Single-firm benchmark under the same logit demand: at K_bar 50 L-only beats S+L by 0.2% of profit -- near tie,
not a prediction.

## 2026-10-09 — mu range for the scarcity duopoly (mu 2 and 5 added)
Runs: duopoly_cells.py 2.0/5.0 plentiful; duopoly_scarcity.py 2.0/5.0 (joint timing). All pricing games converged
at mu 2 and 5 (9/9 per scarcity cell). New printer print_duopoly_scarcity.py (all mu side by side).
Plentiful benchmark: mu 2 S | L 41% at caps 65-70, no pure stage-1 equilibrium at 75-80 (lineup cycle); mu 5
S+L | S+L 20%, both compliant. Scarcity: dominant regime S+L | S+L with only S compliant at mu 2, 3, 5 (mu 1:
mostly S | L). Small share in the dominant regime is ordered by the marginal compliance premium (Spearman -0.61
over all reliable cells; monotone within the regime), nearly independent of mu. The scarcity-vs-plentiful sign
flip between mu 2 and 3 comes from the plentiful benchmark changing regime. Interpretation and caveat (small EVs
do not sell without the credit in this calibration) in findings N1 and limitations L17.

## 2026-10-09 — Recalibration v4 (Derek: 'we certainly need the model to approximate reality')
Diagnosis: v3 sold no small EV without the credit at any mu, contradicting MY2020-22 (Tesla/GM had no credit and
small-by-weight BEVs were 86-96% of units). Causes: (1) assumed small-EV range 260 mi vs large 300 mi with a 280-mi
range-needy segment -- EPA MY2024 data show 288 vs 297 mi; (2) markups far below observed.
Steps: specs from EPA MY2024 (calib_v4.SPECS); grid over lam, theta_max, b0, mu (results/calib_v4_grid.csv).
theta_max raises units, not prices; b0 sets the price level but flips lineups; mu sets markups. Fit: mu 8,
lam 0.342, b0 20 (moments in findings C1). New finding: pure lineup equilibria are discrete (100/76/51% small).
30D cap class checked: EPA label class (IRS Notice 2023-16 via JoA) -> small SUVs at $80k; 73% of small units.
Calibrations v4, v4car, v4lo, v4hi run through the scarcity grid (duopoly_scarcity.py 8.0 --calib X); all
pricing games converged.
BUG FOUND AND FIXED: asymmetric same-lineup price equilibria; stage 1 previously used whichever role assignment
the solver reached. New stage1_equilibria (selection-supported + robust flag). Plentiful results reproduce byte
for byte; v3 scarcity equilibrium sets unchanged on recheck (recheck_stage1.py); flags recorded in L17.
RESULTS (v4): no policy 76% small; credit + plentiful cells 100% (large EV dropped); scarcity 64-73% (one 100%);
v4car: cap notch makes the large EV carry the credit. Data tension: MY2022->2024 small share fell 86% -> 73%.
See findings C1, D1, N1; limitations L19. Single-firm model_v3 results not re-run under v4 (flagged).

## 2026-10-09 — Single-firm findings rerun under v4 (single_firm_v4.py)
One firm, same calibrated demand as the duopoly (brand logit with one brand); model_v3 not used (no brand layer).
56 cells (4 calibrations x 14), all converged, all three lineups solved per cell. R1 reversed for SUV-capped small
EVs, holds for car-capped ones; R2 holds only in the car-capped case, with the large EV priced at the cap; N1
replaced by N1' (scarcity undoes the credit's tilt; single-firm overshoot). Trims not yet in v4 (L19 note).

## 2026-10-09 — Standard-range trim folded in; battery-price counterfactual (v4)
duopoly_v1: optional trim lineups ({L,B}, {S,L,B}) via P['trim'] (trim_mode 'pack', rb 0.77); summarize counts B
in the large body; solve_duopoly(cache=path) resumes a cell game by game. Trim never sells (findings T1).
Battery price: single_firm_v4.py --pb, duopoly_scarcity.py --pb (v4, v4car at $100; single firm also $160).
Results in findings B1: battery fall shifts lineups to large EVs, credit sign survives, large EV qualifies under
the $80k cap at $100/kWh; model magnitudes 2-3x the observed MY2022->2024 change.

## 2026-10-09 — Discreteness stated (L20); citable anchor for lambda
Derek: state the discreteness and move on (limitations L20, findings header). lambda search: Greene et al. (2018,
TRA) / EPA-420-R-18-016 give range and weight/footprint WTP; implied lambda 0.11-0.70 (weight route), 1.05-1.78
(footprint route, using MY2024 BEV footprints merged by code/analysis/footprint_by_size.py, 100% of production
matched). Fitted 0.342 inside the weight-route range; known biases point higher. EPA PDF not downloadable from the
workspace (proxy 403); weight/footprint numbers from the 2017 slide deck pending verification against the paper.

## 2026-10-09 — Import fringe (calibration v5) and institutional verification
Derek: go ahead with the fringe and verification; runtimes unconstrained (local-compute attention was not about
run length). Verification: notes/institutions.md (11 items; 9 verified, 2 partly). Key for the model: the 45W
lease route is in the statute (45W does not borrow 30D's assembly/sourcing/MSRP/income conditions; no
pass-through requirement), so imports kept partial access to the credit after Aug 2022; in 2022 imports had the
full uncapped pre-IRA credit while Tesla and GM had none.
Fringe design (duopoly_v1.fringe_state): one more logit brand 'F' (imports assembled outside North America),
products S and L priced at cost x 1.025 + markup (not strategic), credit by regime; never draws on the domestic
compliant-cell market. Calibration-relevant data: import share of US BEV sales 17.9% (2022) and ~21.9% (2024) from
KBB model sales x DOE assembly list (EPA's CAFE import code gives 29% for MY2024 but is a content proxy);
imports ~80% small (EPA MY2024 CAFE code).
First pass (v4 parameters + fringe): 2024 targets can be met (markups S 9.5 / L 11.3) but the same fringe in 2022
takes 54% of sales and turns the domestic lineup all-small. Import availability grew 2022 -> 2024 (Ioniq 6, EV9,
i5...), so fringe availability (markup level) is calibrated PER YEAR; domestic parameters re-fitted with the
fringe present (calib_v5.py, run in the cloud workspace: grid over lam x mu x b0, 2022 fringe markup solved per
point by bisection; then stage 2 fits the 2024 markup and the L-S markup gap; 2024 small share and price left
untargeted as checks). Experiments: code/model/fringe_experiments.py.
RESULT (calibration v5 + experiments): see findings C2, F1, B2. Fit: lam 0.346, mu 11, b0 19, gap 1.9, fringe
markup 31.0 (2022) / 18.7 (2024). Assembly rule lowers the small share ~5-7 pp through imports; 45W leases undo a
quarter to a half; domestic lineups barely move. Process: grid retargeted twice (logged in calib_v5.py); a
pkill pattern matched its own shell twice (no data lost; pattern lesson: kill in a separate command).

## 2026-10-09 — First full draft (paper/), LaTeX for Overleaf
Derek: assemble a draft, flag anything that deserves reevaluation; limitations to revisit after he reads it.
Before writing: reran cap-class, cap-level, scarcity and battery cases under v5 (with fringe) so the paper uses one
calibration (cloud workspace; v5_policy.py; all converged; all equilibria robust to the selection rule; two equilibria
at a $65k large-EV cap). Found while writing and added to the draft: an analytical benchmark (single-firm Mussa-Rosen,
uniform tastes) with five propositions on a flat credit with a per-kWh compliance cost (flat credit raises small sales,
large unchanged; per-kWh cost hits large first; scarcity rise-then-fall with peak at tau/e_L = $67/kWh and return at
tau/e_S = $97/kWh; large-only credit = one-for-one crowd-out; cheaper batteries favor large when R_L >= R_S and kWh ~
weight x range). Bibliography: 30 references verified by a search pass (corrections: Sallee 2011 pp. 189-219;
Borenstein & Davis 2025 pp. 263-288; Barwick et al. 'Drive down the cost' is NBER WP 33378, 2025) plus two close papers
found: Allcott et al. NBER WP 33032 (IRA 'Buy American', leasing loophole) and Barwick, Kwon & Li NBER WP 32264
(attribute-based subsidies). Statute text of 30D(e) checked (minerals: extracted/processed in US or FTA country, or
recycled in North America; components: manufactured/assembled in North America).
Corrections made during drafting: 2024 small share is 71% in the Trends table (73% in the model-year file) -> 71% used
so 2022 and 2024 share a source; 'two to three times' overshoot was a v4 number -> v5: battery alone 36 pp vs 15 pp
observed; the 'imports not subject to the 200k cap' wording was wrong -> stated as an assumption; k(z) = 6.39z - 2 is the
unweighted clean fit (weighted intercept -3.5). Drafting flags F1-F14 are in paper/sections/00_flags.tex.
Tables and in-text numbers are generated by code/paper_tables.py (verified identical on both machines).


## 2026-11-25 — GHG credit gradient across MY2024 BEVs (code/analysis/ghg_credit_gradient.py)
Literature check (2026-10-09, sources.md) found the idea stated (Linn 2023) but not quantified for EVs. Computed per-BEV
GHG credit = target x lifetime VMT (BEV 0 g/mi), MY2024 curves; curve reproduces EPA file targets (median diff 0.02
g/mi). BUG FOUND: data/processed/bev_my2024_model_types.csv 'category' keeps one label when a configuration's production
is split across car and truck categories (Model Y LR AWD labeled all 'Light Trucks'; truly 139,779 car + 33,468 truck).
Fixed in this script by apportioning from the footprint file; processed file NOT yet fixed; base Model X missing from it.
Results (production-weighted; $ at illustrative $40/Mg, no multiplier): BEV cars 68.6% of production, 50.7 sq ft, 33.5 Mg
($1,339); BEV light trucks 31.4%, 56.2 sq ft, 51.8 Mg ($2,070). Small vs large BEVs $1,399 vs $2,028. Slope ~$303 per
1,000 lb; within cars $25/sq ft, within trucks $34/sq ft. Truck share: BEVs 31% vs all vehicles 66%. No visible bunching
below the 56 sq ft car cutpoint (8% of BEV cars at 53-56). Reading: the gradient is real but small relative to the battery
cost of size (~$1,850 per 1,000 lb at $100/kWh, from k(z) x 290 mi), and BEVs are far LESS truck-classified than the fleet.

## 2026-11-25 — Reframe: "The Price of a Pound" (reference version, not for submission)
Derek handed over direction (not submitting; final paper to be hosted on his site; flesh out pressure on weight/size).
- DATA FIX (old Flag 17): data/processed/bev_my2024_model_types.csv is now written by code/analysis/build_bev_my2024.py.
  The old writer (consumption_weight_slope.py) dropped base Model X (blank consumption), double-counted model types with
  two base levels (Ioniq 5 LR AWD) and collapsed car/truck splits. New file: 1,064,109 units, matches footprint-file
  GHG production (245 exact carlines, 37 units off). Small share 71.2% (old 73.0%; Trends 71% -> old Flag 8 resolved).
  Specs zS 4.518 RS 2.887 zL 6.174 RL 2.993; k(z) = 6.42z - 2.2 (clean unweighted). Model X pack not yet reviewed.
- NEW: code/analysis/gvwr_lines.py (GVWR bins from EPA size class + emissions vehicle class; BEV weight premium +608 lb
  at given footprint/body), code/analysis/size_wedges.py ($ per 1,000 lb by instrument; 280F PV notch).
- Rules verified from primary text this session: 280F(d)(5) (Govinfo USC 2023), 179(b)(5) (uscode.house.gov), 45W(b)(4)
  and (g), 49 CFR 523.5(b) (GVWR > 6,000 alt to 4WD), 523.2 MDPV, 40 CFR 600.315-08 size classes (GVWR), 86.1866-12
  multipliers (none MY2022; 1.5 MY23-24; 10 g/mi cap), Rev. Proc. 2024-13 (caps; 60% bonus 2024), IRS release on
  OBBB 100% bonus after Jan 19, 2025. Linn (2023) RFF comments: $2,700 (45->55 sq ft) and $3,100 (car->truck), implying
  ~$230-410/Mg -> added $200/Mg sensitivity; conclusions now conditional on the GHG credit value.
- CALIBRATION v6 (cloud run; numpy 2.5 vs device 2.2; v5 baseline reproduced to 4 decimals first): rebuilt specs,
  standards credits in both regimes ($40/Mg: S 1.40, L 2.00), ell 0.7 (Allcott et al.), range segment dropped.
  lam 0.294 (only grid point in S|S+L regime; 0.292 -> S|S, 0.296 -> S+L|S+L), mu 11, b0 19, m22 31.0, m24 20.0, gap 1.9.
  Fit: 2022 small 0.81, price 61.6, margin 0.267, imports 0.18; 2024 (untargeted) small 0.58 (data 0.71), price 60.9 (55.5).
  Experiments (results/experiments_v6_part0.csv): all single equilibrium, robust, converged. Removing the standards
  gradient flips the 2024 market to S|S (98.5%) -- a lineup switch; flat credit = none (proposition holds).
- ABANDONED: price-cap experiments (sign changed across calibrations; old Flags 2b/7), scarcity table (illustrative;
  old Flag 13), drafting-flag apparatus (all flags resolved, moved to limitations, or dropped). Welfare: out of scope.

## 2026-11-25 (later) — GHG credit price bounded
Tesla 2021-24 regulatory-credit revenue ($7.79B, all types) / GHG Mg sold from MY2021-23 credits (74.8M) <= $104/Mg
(cumulative variant <= $86). The $200/Mg sensitivity (Linn-implied compliance-cost value) is dropped as inconsistent with
what the dominant seller was paid; upper bound now $100/Mg. At the bound the net regulatory slope is +$376-752 per
1,000 lb (8-15% of MC), about the size of the battery price fall (+$566), not larger. Paper text updated accordingly.

## 2026-11-25 — PRE-SPECIFICATION: bunching at 6,000 lb GVWR (written before any GVWR value outside Lyriq/EV9 was seen)
Question: did the 280F business-depreciation notch (caps apply at GVWR <= 6,000 lb for trucks/SUVs) cause
manufacturers to rate SUVs/pickups just above 6,000 lb?
Data: MY2024 GVWR by trim from iseecars.com spec pages ("Weight Rating"), spot-checked against manufacturer or other
sources. Unit = model x distinct GVWR value (trims sharing a rating count once); production weights as a variant.
Samples, fixed now from EPA MY2024 data, not from GVWR:
  BEV: every BEV SUV/pickup model with MY2024 EPA production >= 1,000.
  Comparison: every non-BEV SUV/pickup/van model family with footprint 52-62 sq ft and MY2024 production >= 15,000
  (48 models; list in code/analysis/gvwr_bunching.py).
Tests (one-sided exact binomial, H0 share above = 0.5 for a locally flat density):
  primary: units with GVWR in [5,700, 6,300]: share with GVWR > 6,000;
  narrow: [5,850, 6,150]. Reported for BEV, comparison, pooled; Fisher test BEV vs comparison.
Already seen before writing this: Lyriq 6,724/7,000; EV9 6,415-7,187 (both outside the primary window).

## 2026-11-25 — GVWR bunching RESULTS (pre-specified test above)
Data: data/hand/gvwr_my2024.csv (195 model-ratings: 53 BEV/24 models, 142 comparison/47 models; iseecars 'Weight
Rating' = GVWR, verified vs WA DES for Blazer EV AWD 6,504). Missing BEV ratings: 11 of 35 models (Mach-E, Solterra,
ZDX, I-Pace, Wagoneer S, EQS/EQE SUV, Macan EV, XC40/C40, GV60). Results (results/gvwr_bunching.csv):
  +-300 (primary): pooled 47/79 above p=0.057; BEV 9/15 p=0.30; comparison 38/64 p=0.084.
  +-150: pooled 32/47 p=0.009; BEV 8/9 p=0.020; comparison 24/38 p=0.072. Model-level: pooled 23/36 p=0.066.
  +-50 (POST HOC): pooled 20/25 p=0.002; BEV 6/6.
  Bin (6,000, 6,100]: 26 ratings vs 12 just below and mean 8.25 in the four neighbouring bins.
Kilogram signature: Q4 e-tron 40 and EQB 250+ at 2,725 kg (6,008 lb) = first 5-kg step above 6,000 lb.
Attribution: bunched BEVs (Q4, EQB, Electrified GV70, Equinox EV FWD) are PV (cars) in EPA data and have no tailpipe
standards -> emissions classes and light-truck route do not apply -> 280F the remaining federal rule in the inventory.
Also seen (not tested): R1S/R1T 8,532 and Lightning 8,600 (just above 8,500); Hummer SUV / Silverado EV WT 9,990.

## 2026-11-28 — Referee review (feedback file 7a6de42c) and calibration v6b

Point-by-point disposition:
1. Benchmark generalizes to regular F: correct; verified by brute force (code/model/check_prop_regular.py, a=2, sigma=0.8, rho=0.828). Added Proposition prop:regular and its proof (A_proofs).
2. Signs hold for every lambda >= 0: correct (sigma in [0.73, 0.96]; ratios 1.13, 0.70, 0.69 lie outside). Stated in 07a.
3. Ranking used the wrong statistic: correct. Added share-index column to tab_accounting (IRA +18.0, battery -14.2, standards -8.2 at $40, -20.5 at $100). Intro no longer claims batteries are the largest force; model's Shapley ranking (battery -42.2 pp, credit +10.9, imports +8.3) disagrees with the local index because the battery fall crosses a lineup boundary. Paper reports both, ranks neither.
4. Domestic lease route: correct omission. Modeled as tau0 = ell*pi_lease*tau = 2.1k (pi_lease=0.4, Wards/Experian), uncapped; import lease credit uncapped. Compliance thresholds fall to ~$48/$70 per kWh. At delta0=$20 nothing changes (domestic small share 52.4 without vs 52.0 with; 52.1 at lease share 0.6). Scarcity/cap results were already unreported.
5. Income limits: direction-of-bias statement added (07b); not modeled.
6. Discreteness: F commitment-device note (07b); smoothing via Eizenberg/Wollmann noted as future work (08); sign-robustness map (tab_robust: 15-point lam x mu grid, all six signs hold at 15/15, unique equilibria; 2022 small share ranges 59-100% across the grid); Shapley decomposition replaces the order-dependent sequential table.
7. Outside option without ICE flagged (08); $730 light-truck figure was already replaced by $558 at equal footprint; pass-through-of-1/2 note added next to Prop 2; Fact 5 confirmed.

Calibration v6b: 2022 stage unchanged (lam 0.294, mu 11, b0 19, m22 31.0); 2024 fringe refit m24 22.5, gap 1.9. Runs: experiments_v6b.py, robustness_v6b.py (cloud, ~50 min). Tables regenerated on this machine; numbers.tex and tables byte-identical to the cloud run.
