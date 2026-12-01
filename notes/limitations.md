# Limitations (for the paper's limitations section)

Running list of things the data or method could not do. Write these into the paper; do not soften them.

## L1. EPA data cannot separate battery-pack weight within a model (2026-10-07)
We could not isolate how a larger battery pack in the same body changes energy consumption, so the
consumption-weight and kWh-per-label-mile slopes are reduced-form: they mix body size with battery mass.
Why the EPA MY2024 model-type data do not allow it:
1. Weight is reported only as inertia weight in 500 lb bins. Most pack upgrades within a model do not change
   bins (Mustang Mach-E standard -> extended: +27% pack energy, both 5,000 lb; EV9 and Kona Electric likewise).
2. Battery fields (Ah, volts) are assigned at test-group level, not model type, so different packs can share one
   value (all Rivian R1S/R1T Standard, Standard+ and Large rows show the same 360 Ah / 400 V).
3. Trims that differ in pack also differ in motors, wheels and sometimes chemistry (LFP vs NMC), so pack size is
   not the only thing changing.
What we saw, as suggestive evidence only: in 6 of 7 clean same-body, same-drive pairs (Mach-E RWD/AWD, Ioniq 5,
Ioniq 6, Kona Electric, EV6, EV9), a 27-45% larger pack changed unadjusted consumption by -7% to +3.5%; the
Blazer EV AWD pair (+22%) likely differs in trim. This hints that pack-weight feedback is small and the
cross-sectional slope is mostly body size, but the data cannot establish it.
Earlier decision (Derek): do not strip battery mass from vehicle weight using specific-energy fields.

## L2. Demand side assumes shoppers select on EPA label range (2026-10-07)
Assumption, not a finding; flagged for review. Evidence on whether buyers act on fuel-economy labels is mixed
(Allcott & Knittel 2019, AEJ: Economic Policy, recalled from memory, UNVERIFIED). EV range may be more salient
than MPG; speculative.

## L3. Single cross-section, model year 2024 only
All slopes come from one model year. No variation over time; cannot speak to how lineups or efficiency changed
as regulation changed. (Expansion beyond MY2024 under investigation.)

## L4. Weight is EPA inertia weight in 500 lb bins
Coarse measure; includes battery mass. Light end is thin (5 model types at 4,000 lb in the kWh-per-label-mile set).

## L5. Consumption-weight slope is reduced-form, not a mass effect
Weight proxies for body type (frontal area, AWD, tires) and includes the battery. US linear slope (0.45 kWh/100 mi
per 100 lb, unadjusted) agrees with Weiss et al. (2020) passenger cars converted (0.44), but Weiss is mostly
German data and the agreement is in units, not mechanism.

## L6. EPA battery fields: units, voltage basis, and assignment
- 'Batt Energy Capacity' is amp-hours, not kWh (confirmed by manufacturer comments in the file); no public data
  dictionary found.
- Voltage basis differs by maker: nominal (Hyundai/Kia, BMW, Toyota/Subaru, VW/Audi, Tesla) vs full-charge
  (GM, Honda's GM pack, Ford). Classification inferred from published nominal voltages and cell counts.
- Battery fields are assigned at test-group level; some model types inherit another pack's values
  (Model 3 LR RWD, i4 M50 / xDrive40, all Rivian packs).

## L7. Usable-kWh figures are mostly third party
- ev-database.org pages describe EUROPEAN variants; US variants may differ.
- Tesla publishes no official pack figures; Tesla rows (~27% of covered production) rely on independent sites
  (evspecs, EVKX, ev-database) that do not attribute their numbers. They converge on 75 kWh usable for Long Range.
- Manufacturer figures reached us only through press coverage (Ford Lightning 131, Rivian Large 135, GM 85/102),
  except GMC brochures (module counts only, no kWh).
- Nominal voltages not found for Mach-E, Lightning, Rivian.

## L8. Two packs are DERIVED, not reported
- 2024 US Model Y RWD: 63.4 kWh usable = EPA Ah x V (66.5) x median usable/gross 0.953. Sources conflict.
- Hummer EV (20-module): 163.5 kWh usable = 596 Ah x 288 V (inferred nominal) x 0.953. Module count confirmed by
  GMC brochures; kWh not published by GM.
The usable/gross rule (median 0.953, range 0.896-0.969, n=19) itself rests on L7 sources.

## L9. Coverage and exclusions
- Usable kWh covers the top 25 packs, ~83% of MY2024 BEV production.
- Maserati and VinFast excluded (very small US segment; VinFast growing).
- Audi Q4 40 e-tron: EPA file swaps units between its kWh/100 mi and MPGe rows; corrected in code, raw file untouched.
- Market shares are EPA production volumes, not calendar-year sales.

## L10. Label method choice
Manufacturers choose 2-cycle (x ~0.7) or 5-cycle label derivation; 5-cycle yields ~3.5% lower label consumption.
Slopes use unadjusted consumption to avoid it, but the demand side (label range) inherits it.

## L11. Climate handled through segment shares, not regions
National market; the range-need threshold is in label miles, with climate raising it for some buyers.
Real-world range (e.g., Upper Midwest winter, Yuksel & Michalek 2015) is not modeled directly.

## L12. Theory sketch: open model issues
- First-pass model is a single firm, grid-searched, normalized units; no strategic interaction yet.
- ~~Unexplained: gain from small EV identical to five digits when range-needy WTP distribution is narrower.~~
  CLOSED 2026-10-07: exact closed form (project log, 'AUDIT: closed-form gain'). New limitation it reveals: with
  uniform tastes the first-pass model has no cannibalization and the segments only scale the gain; the rebuild needs
  non-uniform tastes or competition.

## L13. Multi-year lineup data have no weight, production, price, or battery size
fueleconomy.gov (MY2011-2027) gives label range, label and unadjusted consumption, size class and drive only.
Counts are configurations/models, not sales-weighted. EPA size class is based on interior volume, so 'small car'
includes six-figure luxury coupes; size class cannot show the disappearance of cheap EVs. MY2027 is preliminary.

## L14. EPA Trends weight-class table is aggregate and rounded
Production in thousands and BEV shares to 3 decimals; single small cells are imprecise. No model detail, no price.
MY2025 preliminary without BEV shares. Weight classes are inertia-weight bins (500 lb at the BEV range).

## L15. Weights are model-year production, not sales
All production weights are EPA model-year production for US sale. Sales, inventory and sell-through are not observed;
model years do not align with calendar years (changeover timing differs by maker). Reasoned justification: production
reflects what firms chose to build, and compliance calculations appear to use model-year production (the EPA file's
production fields are labeled for GHG/CAFE calculation; confirm against the regulations before stating it in the paper).

## L16. Model v3 is a single firm with an illustrative calibration
No competition, no foreign fringe. The 'flat' trim parameters (dq, dc) are arbitrary; the 'pack' trim (2026-10-08)
replaces them with a data-linked range ratio, but battery price and body costs remain illustrative and R2/N1 move
with battery price. sigma (relative value of the small EV) is not empirically anchored. Compliant capacity K is a hard
firm-level cap, not a market for compliant cells.

## L17. Duopoly assumptions
Two symmetric domestic firms; brand preferences are logit with scale mu ($1k, $3k tested); lineup fixed cost F = 0.1;
compliant capacity split evenly (K/2 each); pure-strategy equilibria only. With a hard capacity cap, price competition
has no pure-strategy equilibrium (cycles); scarcity under competition is modeled instead as a rising cell price (L18).
Pure-strategy price equilibria also fail in some subgames at mu = $1k (2026-10-09), for two traced reasons:
(a) compliance chosen together with prices: a firm undercut by a non-compliant rival escapes to the compliant
version at a high sticker price, which re-invites undercutting (period-3 cycle); (b) even with compliance fixed,
the large-EV seller's profit is bimodal in its price -- contest small-EV shoppers (~$60k) or sell only to the
range-needy buyers who cannot use the small EV (~$71k) -- the captive/shopper structure behind Varian's (1980)
model of sales, whose equilibrium is in mixed strategies. Equilibria whose verdict rests on a non-converged game
are flagged eq_reliable = False and not reported. Mixed-strategy equilibria are not computed.
Stage 1 can also lack a pure-strategy equilibrium with every pricing game converged: mu = $2k, plentiful capacity,
caps $75-80k (lineup best responses cycle L -> S -> S+L -> L; margins ~3% of profit). mu tested: 1, 2, 3, 5.
Stage-2 multiplicity (fixed 2026-10-09): a same-lineup price game can settle asymmetrically (one firm compliant,
one not); its role swap is also an equilibrium. Stage 1 now counts a profile as an equilibrium if supported when
each deviation meets the continuation worst for the deviator; 'robust' if it holds against the best one too.
Rechecked from stored payoffs (recheck_stage1.py): equilibrium sets of all v3 scarcity cells unchanged; v3 mu 3
K_bar 50 g 3 and four v4-family cells are selection-dependent (eq_robust_selection = False).
Calibration property that drove the v3 scarcity results: with no policy no small EV is sold at any mu (0%); real
small BEVs sold without 30D before 2023 (e.g. Chevrolet Bolt), so this margin needs checking (see findings N1). Competitive large-EV
prices (~$61-62k) depend on the illustrative cost and taste calibration and drive whether MSRP caps bind.

## L18. Scarcity as a rising compliant-cell price (added 2026-10-09)
Premium per compliant kWh delta(Q) = delta + s (Q / K_bar)^g with delta $20/kWh, s $100/kWh, K_bar {50, 25, 12} kWh
units, g {1, 3}: functional form and all three parameters are illustrative, not calibrated to compliant-cell
supply. One premium per kWh for both vehicles (no pack-size-specific sourcing). Firms account for their own effect
on the common premium (large buyers of a thin compliant-cell market; speculative as a description of real
contracting, which is largely long-term and partly through automaker-owned cell JVs). The alternative -- firms as
price-takers in the cell market -- has no pure-strategy equilibrium in 4 of 6 tested pricing games (discrete
compliance makes compliant demand jump across the supply curve) and is not used. Two timings tested: compliance
chosen with prices ('joint', baseline) and committed before prices ('commit', mu = 3 only so far).

## L19. Calibration v4 (added 2026-10-09)
Moments are approximate: MY2022 is not a no-policy year (Tesla and GM, most sales, had no credit; others had the
uncapped pre-IRA $7,500); 2022 prices were inflated by supply shortages; KBB ATP includes luxury EVs and options;
Tesla's 26% is a gross margin (cost of sales includes allocated fixed manufacturing cost), not price over marginal
cost, so it overstates the markup the model should match; Tesla is one firm (>65% of EVs) standing in for the
market. Symmetric duopoly cannot represent a dominant firm. Pure lineup equilibria are discrete, so the 86% small
target is missed (76%), and the calibration sits near regime boundaries (lam 0.338 -> 0.342 switches 100% -> 76%):
results can jump with small parameter changes; v4lo/v4hi bracket this. Small/large split at 5,000 lb is a choice.
Product specs are MY2024 averages applied to the MY2022 moments. theta_max, a, F, delta, scarcity parameters remain
illustrative. Untargeted: the model's prices rise under the credit; EV ATP fell ($61.4k Dec 2022 -> $55.5k Dec
2024, KBB) as battery costs and demand moved; the model holds battery price fixed.
v4 single-firm rerun (2026-10-09): the stripped/standard-range trim (model_v3 'B') is NOT in the v4 runs; R1/R2's
trim robustness was a v3 result. With large EVs priced exactly at the cap in v4car, a trim priced under the cap is
the obvious missing margin. Near-ties (best lineup beats the runner-up by < 1% of profit) in 11 of 56 single-firm
cells, mostly small-only vs both at the $80k cap (best_gap column).
Battery-price runs (2026-10-09): pb mapped proportionally (calibration $130 treated as 2022, BNEF $151 -> $115 in
2024); BNEF figures are global averages (US packs ~31% above China in 2024 per BNEF) and all-segment (BEV packs
$97 in 2024). One duopoly trim game ((S,L,B) vs (S,L,B), v4car capL 70) not solved (> 3 min per game locally).

## L20. Discreteness: lineup regimes, not smooth shares (added 2026-10-09; Derek: state it and move on)
STATEMENT FOR THE PAPER (draft): The model's lineup game has two symmetric firms, each choosing one of three
product sets. Equilibrium market shares are therefore piecewise: within a lineup regime they move smoothly with
parameters, but between regimes they jump (in the calibrated model the small-EV share moves among roughly 100%,
76% and 51% as the size-taste parameter changes by less than 0.01, and from 76% to 35% when battery prices fall
24%). The calibration sits near such regime boundaries. We therefore read the model for the SIGN and mechanism of
each comparative static (which vehicle carries the credit, the direction of lineup change), not for magnitudes.
Where the model's predicted change is compared with data (MY2022 to MY2024 small share, -13 pp observed), the
model's response is 2-3 times too large, which we attribute to this discreteness.
Remedies NOT pursued for this draft: asymmetric firms, more firms, a competitive (foreign) fringe, or continuous
product attributes. The fringe is the preferred extension (it also brings imports into the sourcing-rule story).

## L21. Import fringe (added 2026-10-09)
The fringe is not strategic (prices = cost x 1.025 + markup) and its markup level is calibrated per year: import
availability is fitted, not explained (2022 markup $31.0k vs 2024 $18.7k stands in for new import models). Imports
do not use the domestic compliant-cell market; in the 'no assembly rule' counterfactual they pay the plentiful
compliance premium only. Lease-route pass-through 0.5 is an assumption (no pass-through requirement in 45W;
lease shares of EVs 27-67% depending on source and date; luxury importers ~90%). One fringe brand stands for many
importers (logit gives it one brand draw). 2024 tariff changes (Section 301 100% on China; Section 232 25% from
Apr 2025) are not modeled (2.5% base rate only). Import shares from KBB estimates (Tesla modeled by KBB); import
small share from EPA's CAFE import code (content proxy). Calibration search ran in the cloud workspace with the
same locked environment (results reproduced locally to 4 decimals before launching).

