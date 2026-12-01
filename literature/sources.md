# Sources and verification status

Status key: FOUND = appeared in a search/fetch result during this project (still read the primary
before relying on details). FROM-MEMORY-UNVERIFIED = cited from memory; check authors, year, journal,
and that it says what we use it for.

## Call and policy background
- FOUND: NBER call, Economic Analysis of Regulation (conference May 7, 2027). URL in README.
- FOUND (secondary tax-advisory sites only; verify against 26 USC 30D and IRS guidance): 30D structure
  ($7,500 split into two $3,750 parts; MSRP caps $80k vans/SUVs/pickups, $55k other; income limits
  $150k single / $225k HoH / $300k joint; terminated for vehicles acquired after Sept 30, 2025 by the
  One Big Beautiful Bill Act). Sources disagree on whether binding contracts were grandfathered.

## Consumer preference evidence
- FOUND: Hidrue, Parsons, Kempton, Gardner (2011?), "Willingness to pay for electric vehicles and their
  attributes" (PDF at appstate.edu/~perritj/GParsons.pdf). Author list/year/journal FROM MEMORY.
- FOUND: Bockarjova, Knockaert, Rietveld, Steg, latent class EV adoption, Dutch drivers (hEART 2013 abstract).
- FOUND: hEART 2024 paper 9125, latent class choice models, four classes, uses Jensen et al. (2021) data.
- FOUND: MacKenzie (2020), "2019 EV infrastructure and purchase choice survey", dataset,
  doi 10.7910/DVN/MOT6PN (public stated-choice data).
- FOUND (news summary only, find the paper): Univ. of Delaware / Kempton et al. on range need, about 30%
  of drivers served by smaller batteries.
- FOUND (survey, not peer reviewed): Pew Research (2025/2026) EV and hybrid consideration;
  J.D. Power 2026 EV Consideration Study (press release May 14, 2026).

## Theory and empirical IO (all FROM-MEMORY-UNVERIFIED)
- Ito & Sallee (2018), REStat, attribute-based regulation and fuel economy standards
- Whitefoot & Skerlos (2012), Energy Policy, footprint standards and vehicle size
- Klier & Linn (2012), RAND, vehicle characteristics response to CAFE
- Jacobsen (2013), AEJ: Policy, fuel economy standards with producer/household heterogeneity
- Aghion, Dechezlepretre, Hemous, Martin, Van Reenen (2016), JPE, path dependence in auto innovation
- Li, Tong, Xing, Zhou (2017), JAERE, EV market and indirect network effects
- Xing, Leard, Li (2021), JEEM, what an EV replaces
- Mussa & Rosen (1978), JET; Gabszewicz & Thisse (1979), JET; Shaked & Sutton (1982), REStud
- Eizenberg (2014), REStud; Wollmann (2018), AER, product choice with fixed costs
- Gilbert & Newbery (1982), AER, preemption
- Krugman (1980), AER, home-market effect; Krugman (1994), Foreign Affairs, competitiveness
- Dixit & Pindyck, Investment under Uncertainty (irreversibility)
- Allcott & Knittel (2019), AEJ: Economic Policy, fuel-economy information experiments (cited for L2; mixed
  evidence on whether buyers act on labels)

## Vehicle energy consumption (added 2026-10-07)
- FOUND: Weiss, M., Cloos, K.C., Helmers, E. (2020). Energy efficiency trade-offs in small to large
  electric vehicles. Environmental Sciences Europe 32:46. doi 10.1186/s12302-020-00307-8.
  218 passenger car models (+210 other vehicle types); certified and real-world; mainly Germany
  (Spritmonitor), some US/China/Norway. Passenger cars: +0.6 kWh/100 km per 100 kg; doubling mass
  raises real-world consumption 46% (elasticity ~0.55). Basis reported as battery output: CHECK,
  since real-world data are user-logged. Derek reviewing US applicability.
- FOUND: Gohlke, D., Zhou, J. (2020). Assessment of Light-Duty Plug-in Electric Vehicles in the
  United States, 2010-2019. Argonne National Laboratory, ANL/ESD-20/1. Not peer reviewed.
  Sales-weighted EPA label values (wall basis): new 2019 BEVs 30.0 kWh/100 mi. Pre-truck/large-SUV era.
- FOUND: Yuksel, T., Michalek, J.J. (2015). Effects of regional temperature on electric vehicle
  efficiency, range, and emissions in the United States. Environmental Science & Technology 49(6),
  3974-3980. doi 10.1021/es505621s. Nissan Leaf (21 kWh usable), >7,000 trips (FleetCarma).
  273 Wh/mi Pacific Coast vs 315 Wh/mi Upper Midwest (+15%); cold-climate range up to 36% below median.

## Battery pack specifications (added 2026-10-07; full per-pack URLs in data/processed/pack_review.csv)
- FOUND, third party: ev-database.org vehicle pages (European variants; some values marked as its estimates).
- FOUND, third party: InsideEVs, Equinox EV Ultium pack (80s3p, 288 V nominal, 89 total / 85 usable).
- FOUND, manufacturer via third party: InsideEVs (Dec 17, 2021), Ford F-150 Lightning usable 98 / 131 kWh.
- FOUND, manufacturer via third party: InsideEVs, Rivian pack capacities (Standard 106, Standard+ 121, Large 135, Max 149).
- FOUND, secondary: Wikipedia, GMC Hummer EV (246.8/212.7 total/usable for 24 modules; c.170 for 20 modules).
- FOUND, MANUFACTURER: GMC 2024 Hummer EV SUV and Pickup 'Features, Specs and Options' brochures (module counts,
  EPA ranges by trim; no kWh). gmc.com download-brochures/2024-models (GMTH23CT000, GMTH23CT100).

## Regulation and test procedures (added in audit 2026-10-07)
- FOUND, PRIMARY: 40 CFR 600.116-12 (Cornell LII). Label values must be 5-cycle or adjusted to be equivalent;
  SAE J1634 adjustment-factor option with approval; recharge energy measured as AC watt-hours (wall basis);
  usable battery energy = DC discharge energy. The 0.7 factor is NOT in this section (seen empirically in EPA data).
  https://www.law.cornell.edu/cfr/text/40/600.116-12
- FOUND, PRIMARY (searched, negative result): 49 CFR 537.7 (CAFE reports) has no battery data provisions.
  https://www.law.cornell.edu/cfr/text/49/537.7
- FOUND (negative result): NHTSA CAFE PIC template FAQ, no battery field definitions.
  https://static.nhtsa.gov/nhtsa/downloads/CAFE/CAFE_PIC/Light-Duty/Templates/FAQ.pdf
- FOUND, law-firm summary: Sidley (July 8, 2025), OBBBA set maximum CAFE civil penalty to $0 for cars and
  light trucks; EPA GHG standards unaffected "at least for now". Verify against statute before citing.
  https://environmentalhealthsafetybrief.sidley.com/2025/07/08/congress-eliminates-corporate-average-fuel-economy-cafe-penalties-for-passenger-cars-and-light-trucks/
- FOUND, journalism: The Drive, "MPGe explained" (EV label efficiency includes charging losses).
  https://www.thedrive.com/tech/mpge-explained-how-ev-efficiency-is-calculated-and-why-it-doesnt-always-add-up

## EPA and DOE reports and data pages
- FOUND, PRIMARY: EPA (Feb 2026), Automotive Trends Report 2025, EPA-420-R-26-001. Figure 4.20 'BEV Energy
  Consumption by Weight and Vehicle Type' (figure not machine-readable; text: heavier BEVs 'likely' less efficient).
  https://www.epa.gov/system/files/documents/2026-02/420r26001.pdf
- FOUND, PRIMARY: EPA, Explore the Automotive Trends Data (source of MY2024 CSVs and detailed dashboard).
  https://epa.gov/automotive-trends/explore-automotive-trends-data
- FOUND, PRIMARY: fueleconomy.gov download page and web-services field descriptions.
  https://www.fueleconomy.gov/feg/download.shtml ; https://fueleconomy.gov/feg/ws
- FOUND, PRIMARY: EPA Test Car List reports (MY1978-1997 only; not useful for EVs).
  https://epa.gov/compliance-and-fuel-economy-data/reports-cars-used-testing-fuel-economy
- FOUND, PRIMARY: Argonne, Light Duty Electric Drive Vehicles Monthly Sales Updates (model-level reporting
  ended Nov 2019; since Oct 2019 uses Wards Auto). https://www.anl.gov/esia/light-duty-electric-drive-vehicles-monthly-sales-updates
- FOUND, PRIMARY: NHTSA CAFE Public Information Center (dashboards; no model-level download). https://www.nhtsa.gov/node/139541

## Vehicle energy and class (additional)
- FOUND, peer reviewed, CONTENT NOT READ (full text blocked): Smith, Woody, Wallington, Hitt, Kim, Taub, Keoleian
  (2025). Greenhouse Gas Reductions Driven by Vehicle Electrification across Powertrains, Classes, Locations, and
  Use Patterns. Environmental Science & Technology 59(37), 19768-19780. doi 10.1021/acs.est.5c05406.

## Tesla pack figures (independent; Tesla publishes none) (added 2026-10-07)
- FOUND, third party: evspecs.org, Model Y LR Panasonic (82/75, 'Useable' explicit); Model 3 LR (78/75);
  Model 3 RWD LFP (60/57.5). No specific attribution. https://www.evspecs.org/tech-specs/tesla/model-y/long-range-panasonic-battery ;
  https://www.evspecs.org/tech-specs/tesla/model-3/long-range ; https://www.evspecs.org/tech-specs/tesla/model-3/rwd
- FOUND, third party: EVKX, Model Y LR (78.0/75.0, 3.0 kWh buffer, 357 V). https://evkx.net/models/tesla/model_y/model_y_long_range/
- FOUND, low quality: tycorun.com retailer blog, 2024 US Model Y RWD ~60 usable LFP (uncited). Not relied on.
  https://www.tycorun.com/blogs/news/tesla-model-y-battery-capacity-guide
- FOUND, industry: Recurrent (Sept 12, 2022), cell suppliers/chemistry by Tesla variant; no kWh.
  https://www.recurrentauto.com/research/what-kind-of-battery-is-in-my-tesla
- FOUND, forum (not a source for figures): Tesla Motors Club, 2024 US Model Y RWD thread; its '66.5 kWh' = EPA Ah x V
  (circular). https://teslamotorsclub.com/tmc/threads/2024-us-model-y-rwd-battery-type-and-size.320253/
- FOUND, journalism: InsideEVs, 2024 GMC Hummer EV pickup/SUV EPA range and pricing (20- vs 24-module by trim).
  https://insideevs.com/news/701068/2024-gmc-hummer-ev-pickup-suv-range-pricing/

## Sales and inventory
- FOUND, industry ESTIMATES: Kelley Blue Book/Cox Automotive, Q4 2024 EV Sales Report (revised), 'Kelley Blue
  Book Estimates (as of 01/14/2025)', model-level CY2024 and CY2023.
  https://www.coxautoinc.com/wp-content/uploads/2025/01/Q4-2024-Kelley-Blue-Book-EV-Sales-Report-revised.pdf
- FOUND, industry ESTIMATES: KBB/Cox, Q2 2024 EV Sales Report (estimates as of 06/10/2024).
  https://coxautoinc.com/wp-content/uploads/2024/07/Q2-2024-Kelley-Blue-Book-Electric-Vehicle-Sales-Report.pdf
- FOUND (negative result): Cox Automotive, New-vehicle inventory July 2024, no EV breakout.
  https://www.coxautoinc.com/insights-hub/new-vehicle-inventory-july-2024

## Demand for size: income, safety, seating, supply (added 2026-10-07)
- FOUND, peer reviewed: Borenstein, S., Davis, L.W. (2025). The Distributional Effects of US Tax Credits for Heat
  Pumps, Solar Panels, and Electric Vehicles. National Tax Journal 78(1). Pre-IRA EV credits: top quintile >80%,
  top 5% ~50% (data through 2021). https://faculty.haas.berkeley.edu/ldavis/Borenstein%20and%20Davis%20NTJ%202025.pdf
- FOUND, peer reviewed: Anderson, M.L., Auffhammer, M. (2014). Pounds that Kill: The External Costs of Vehicle
  Weight. Review of Economic Studies 81(2), 535-571 (NBER WP 17170). Struck by a vehicle 1,000 lb heavier:
  +47% baseline fatality probability. https://www.nber.org/papers/w17170
- FOUND, industry research: IIHS (May 28, 2020), driver death rates, 2017 models: minicar 108, small car 62, midsize
  43, very large SUV 7 per million registered vehicle years; Leaf 5 (may reflect where/when EVs are driven).
  https://www.iihs.org/news/detail/driver-death-rates-remain-high-among-small-cars
- FOUND, weak (industry survey, Canada, no sample size): AutoTrader via Auto123 (Nov 16, 2021): 41% feel safer in a
  large vehicle; 45% larger better for families; ~1/4 want three rows. https://www.auto123.com/en/news/survey-third-consumers-bigger-vehicle/68679
- FOUND, journalism citing BNEF: Green Car Reports (Aug 16, 2023): avg pack ~40 kWh (2018) -> ~80 kWh (2023);
  Silverado EV battery '$25,000 to $27,000' direct cost to GM. https://www.greencarreports.com/news/1140506_will-super-sized-ev-batteries-strain-the-supply-chain
- FOUND, weak: S&P Global Mobility affordability deck (Feb 2024): avg $777 monthly payment ~20% of avg take-home pay
  (Mar 2023); no buyer income data. https://cdn.ihsmarkit.com/www/pdf/0224/PAS-Affordability-Download-Feb-2024.pdf
- GAP: no solid public figure found for median household income of new-vehicle buyers.
- FROM-MEMORY-UNVERIFIED (bibliographic details; the paper itself is standard and widely cited, e.g. in results at
  ideas.repec.org/p/wpa/wuwpio/0508014.html): Varian, H.R. (1980). A Model of Sales. American Economic Review 70(4),
  651-659. Loyal (captive) and informed (shopper) buyers: no pure-strategy price equilibrium; firms randomize.
  Used for: duopoly non-convergence at mu = $1k (L17), large-EV seller choosing between captive range-needy buyers
  and small-EV shoppers.
- FOUND, industry data: Kelley Blue Book / Cox Automotive, Dec 2022 ATP report: average new EV $61,448; Tesla >65% of
  EV segment. https://b2b.kbb.com/resources/new-vehicle-transaction-prices-end-2022-at-record-highs (calibration M2)
- FOUND, industry data: KBB, Jan 15 2025 release: Dec 2024 EV ATP $55,544; EV incentives 14.3% of ATP.
  https://mediaroom.kbb.com/2025-01-15-Kelley-Blue-Book-Report-Average-New-Vehicle-Prices-Climb-Higher (untargeted check)
- FOUND, filing: Tesla FY2022 10-K, consolidated statement of operations: automotive sales $67,210M, cost of
  automotive sales $49,599M (gross margin 26.2%). Read via a copy hosted at
  https://irle.ucla.edu/wp-content/uploads/2023/07/Tesla-10-K-2022-Financial-Statements.pdf ; primary:
  https://www.sec.gov/Archives/edgar/data/1318605/000095017023001409/tsla-20221231.htm (calibration M3)
- FOUND, secondary (tax press; primary is IRS Notice 2023-16, not read): Journal of Accountancy, Feb 6 2023: 30D
  vehicle classification for the $55k/$80k MSRP caps follows the EPA fuel economy label standard (40 CFR 600.315-08),
  not CAFE; Model Y, Mach-E, Lyriq under the $80k limit.
  https://www.journalofaccountancy.com/news/2023/feb/change-allows-more-vehicles-qualify-new-clean-vehicle-tax-credit/
- FOUND, industry research (press releases/coverage): BloombergNEF battery price surveys. 2024: average pack
  $115/kWh, -20% from 2023; BEV packs $97/kWh; China $94/kWh, US and Europe 31% and 48% higher.
  https://about.bnef.com/insights/clean-transport/lithium-ion-battery-pack-prices-see-largest-drop-since-2017/
  2023: $139/kWh; 2022 reported as $151/kWh (Utility Dive; the '14% drop' headline implies 2022 was later revised
  upward, ~$161). https://www.utilitydive.com/news/lithium-ion-battery-prices-record-low-production-bnef/700825/
  Real vs nominal basis not stated in either page.
- FOUND, peer reviewed (abstract read; numbers from EPA versions): Greene, D., Hossain, A., Hofmann, J., Helfand, G.,
  Beach, R. (2018). Consumer willingness to pay for vehicle attributes: What do we know? Transportation Research
  Part A 118, 258-279. doi:10.1016/j.tra.2018.09.013. https://ideas.repec.org/a/eee/transa/v118y2018icp258-279.html
  Companion EPA report EPA-420-R-18-016 (July 2018, prepared by RTI): Table 5-1 range 40 estimates, median
  $87.3/mi (2015$). https://pasteur.epa.gov/uploads/10.23719/1504203/documents/420r18016.pdf
  EPA slide deck (Greene et al., SBCA meeting, March 2017): weight median $1/lb, trimmed mean $6/lb (N 19);
  footprint median $2,283-3,273/sq ft (N 17). https://19january2021snapshot.epa.gov/sites/static/files/2017-03/documents/sbca-mtg-will-to-pay-2017-03-16.pdf
  TO VERIFY: weight and footprint values against the published TRA tables (full text not accessible here).
  FLAGGED for Derek's later review: literature/review_queue.md.
  Used for: lambda anchor (findings C1).
- REFERENCED IN EPA REPORT, not read: Dimitropoulos, Rietveld, van Ommeren (2013), meta-analysis of driving-range
  valuation (stated preference): mean ~$66-75 per mile (2005$), median $55. Tinbergen WP 11-133 / TRA.
- VERIFIED INSTITUTIONS (2026-10-09): see notes/institutions.md for the 30D/45W/45X/tariff facts table with
  statute, IRS, Federal Register and USITC sources, and KBB-based import shares (2022 17.9%, 2024 ~21.9%).

- READ 2026-10-09 (full working paper via text-extraction fetch; figures restated, short quotes only): Allcott, Kane,
  Maydanchik, Shapiro, Tintelnot, NBER WP 33032 (Oct 2024, rev. Mar 2026). Ex post welfare analysis of IRA EV credits.
  Data: Experian registrations by submodel x month, purchase vs lease, 2022-2023; Cox transaction microdata (6.8M);
  California DMV; NVES second choices. Event studies around Aug 2022 / Jan 2023 / Apr 2023 eligibility changes;
  four-level nested logit, 12 income types, 17 firms, Nash-Bertrand PRICES ONLY, exogenous choice set (no lineup or
  design changes, no entry). Covers final assembly, MSRP and income caps, 200k-cap repeal, battery component/mineral
  rules, 45W leasing loophole. Findings: lease shares +40-45 pp for vehicles excluded in Aug 2022; relative lease prices
  fell $5,000+ (vs $7,500 full pass-through); MVPF of leasing loophole 0.45-0.68; EV markups ~$10,500 (20%); 72-84% of
  recipients inframarginal; 40% of EVs large luxury vs 24% of gasoline vehicles. Implications for our paper: overlapping
  policy setting and lease/assembly questions; NOT overlapping on endogenous lineups/size, the per-kWh compliance-cost
  mechanism, or scarcity. Their lease pass-through (>= ~2/3) and EV markup (20%) are better calibration inputs than ours.

## Literature check 2026-10-09: do U.S. GHG/CAFE footprint credits subsidize EV size? (3 parallel searches incl. WPs)
Result: the IDEA is stated but not quantified; no paper computes per-BEV credit value by footprint/class or links it to
lineups (searches of NBER/SSRN/RePEc/RFF/ICCT/UCS/journals; conference programs only partly covered -- close before
claiming priority).
- READ (PDF): Linn (2023), RFF comments to EPA on MY2027+ standards; also RFF Resources blog June 2023 'How Much Do
  Regulations ... Incentivize the Production of Larger Vehicles?'. Footprint 45 -> 55 sq ft worth ~$2,700/vehicle in
  credits; car -> light truck ~$3,100; says this applies 'also for plug-in electric models'. No EV computation.
- READ (ICCT policy update, Mar 2025): EPA MY2027+ rule flattened footprint curves (car slope 0.66 -> 0.35, truck 2.89 ->
  1.38 g/mi per sq ft) to discourage upsizing; BEV compliance value zero; 'windfall compliance credits' language for
  medium duty. => EPA recognized the mechanism.
- Barwick, Kwon & Li NBER WP 32264 (intro, Sec. 4, 2022 draft read): China range-notched subsidy -> downsizing; firms
  choose battery capacity and weight; draft notes top Chinese BEVs 5-6 m2 footprint vs >8 m2 for top US BEVs and
  attributes it to subsidy design, not standards. Closest econ paper; our credit channel is a competing explanation.
- Gillingham (2022) EEPE 3:111-154 / NBER w29067 (read): EV multipliers and zero-upstream weaken standards; footprint
  out of scope. Jenn, Azevedo & Michalek (2016) ES&T 50(5):2165-2174 (abstract): AFVs raise fleet emissions under CAFE.
- Leard & McConnell (2017) RFF report: GHG credit prices ~$36/Mg (2012), $63/Mg (2013), Hyundai/Kia settlement ~$41/Mg.
  Leard & McConnell RFF WP 20-07 (credit prices in overlapping regulations). McConnell & Linn (2013) RFF blog: implicit
  EV subsidy 'a couple thousand dollars per vehicle'. EPRINC (Nov 2024): Tesla credit revenue ~$990/vehicle in 2023.
- Shaffer, Auffhammer & Samaras (2021) Nature 598 comment: blames battery-capacity-based subsidies for EV size.
  T&E (2021): EU mass-based targets reward heavier cars. UCS (~2016) 'SUV loophole' docket comment: truck over-compliance
  worth ~16% more via VMT weighting; growth in SUV share from 4WD small SUVs classified as trucks.
- Others: Leard, Linn & Springel RFF WP 23-04; Linn RFF WP 23-05 (ZEV credits scale with range); Fan & Lohawala (Michigan
  diss. ch. 2) car/truck split; Dustmann & Zhang JMP (China dual credit); Olson (2026) TRA 209 (BEV availability shifts
  buyers to larger vehicles; survey).
Regulatory facts verified (Cornell LII; FR; 10-Ks): GHG credit Mg = (std - fleet avg) x production x lifetime VMT / 1e6,
VMT 195,264 cars / 225,865 trucks (40 CFR 86.1865-12(k)(4)); BEV 0 g/mi, upstream uncapped after SAFE rule (PARTLY);
multipliers BEV 2.0 (2017-19), 1.75 (2020), 1.5 (2021), none (2022), 1.5 (2023-24, 10 g/mi cap); MY2024 targets cars
3.39f - 0.4 (138.6-189.5 g/mi, flat <41 and >56 sq ft), trucks 3.77f + 17.4 (172.1-296.5, flat >74 sq ft). STATUS:
EPA rescinded endangerment finding and ALL vehicle GHG standards incl. trading (91 FR 7686, Feb 18 2026, effective Apr
20 2026; litigation pending); CAFE penalties set to $0 (P.L. 119-21 s.40006); DOE PEF 82,049 -> 2024 phase-down ->
vacated (8th Cir. Sep 5 2025) -> interim rule 12,307 Wh/gal (Feb 19 2026); CAFE reset reportedly final ~Sep 2026, ends
credit trading from MY2028 (trade press only). Tesla regulatory credit revenue $M: 594 (2019), 1,580, 1,465, 1,776,
1,790, 2,763 (2024), 1,993 (2025), all programs combined. EPA 2025 Trends: Tesla MY2024 30% sedan, 61% car SUV, 9% truck SUV.

## 2026-11-25 — GHG credit price bound (code/analysis/ghg_credit_price_bound.py)
- Tesla 10-K revenue, "Automotive regulatory credits" ($M): FY2021 10-K: 2021 1,465 / 2020 1,580 / 2019 594;
  FY2023 10-K: 2023 1,790 / 2022 1,776 / 2021 1,465; FY2024 10-K (XBRL R31): 2024 2,763. Read from sec.gov this session.
  2016-2018 (302/360/419) only from YCharts, unchecked. Revenue covers ZEV, GHG, fuel economy, clean fuel, worldwide.
- EPA Automotive Trends 2022 (EPA-420-R-22-029): Tesla MY2021 credits 22,003,557 Mg; net 2012-2020 53,565,158; final
  balance after MY2021 3,560,047. 2024 report (EPA-420-R-24-022): Tesla MY2023 33,896,698 Mg (car 29,740,011, truck
  4,156,687); net 2012-2022 94,733,320 (misaligned text; consistent with Reuters' 19.1 M for MY2022); final balance
  after MY2023 275,635; ~270 Tg traded industry-wide as of Oct 1, 2024. Reuters (Shepardson, Nov 2024): Tesla sold
  ~34 M credits in 2023, GM bought ~44 M.
- Linn (2023) RFF comments: $2,700 (45->55 sq ft) and $3,100 (car->truck) per vehicle, "based on the credit values and
  crediting rules from 2022" -> ~$230-410/Mg at MY2024 curves. Inconsistent with Tesla's realized average (<= ~$104).
