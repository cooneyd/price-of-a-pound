"""Usable-kWh review of the top 25 BEV battery packs (EPA MY2024, ~83% of BEV production).
Input : data/processed/pack_review_base.csv (EPA Ah, reported volts, production share)
Output: data/processed/pack_review.csv
Researched 2026-10-07. ev-database.org pages describe EUROPEAN variants; US variants may differ (esp. Tesla).
src_type: TP = third party (ev-database, InsideEVs, Wikipedia); MFR_VIA_TP = manufacturer figure reported by a third party.
DERIVED = computed from EPA fields, not reported by any source; excluded from summary stats.
'inferred' = same EPA Ah and volts as a researched pack from the same maker, assumed same pack.
"""
import csv, os, statistics as S
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EVDB = "https://ev-database.org/"
R = {  # pack_id: (gross_kwh, usable_kwh, nominal_v, series_cells, src_type, source, note)
 "P01": (77.4, 74.0, 697, 192, "TP", EVDB+"uk/car/1663/Hyundai-IONIQ-5-Long-Range-AWD", "usable marked estimate by ev-database"),
 "P02": (82.0, 75.0, None, None, "TP", "https://www.evspecs.org/tech-specs/tesla/model-y/long-range-panasonic-battery", "US-built Panasonic pack, evspecs 'Gross/Useable 82/75' (usable explicit; source of figures not attributed). EU LG pack (ev-database/EVKX 78.1/75, 357 V) fits EPA Ah x V worse"),
 "P03": (66.5, 63.4, 352, None, "DERIVED", "derived: EPA Ah x V (189 Ah x 352 V)", "DERIVED, NOT REPORTED (decision 2026-10-07): 2024 US Model Y RWD sources conflict. Tesla reports nominal V, so EPA Ah x V ~ gross = 66.5; usable = 66.5 x 0.953 (median usable/gross of researched packs) = 63.4"),
 "P04": (60.0, 57.0, 340, 108, "TP", EVDB+"car/1991/Tesla-Model-3-RWD", "LFP pack; evspecs gives 60/57.5 usable (explicit), ev-database 60/57: agree within 0.5 kWh. EPA group also includes Model 3 LR RWD, likely misassigned"),
 "P05": (78.1, 75.0, 357, 96, "TP", EVDB+"car/1992/Tesla-Model-3-Long-Range-AWD", "evspecs also 78/75 usable (explicit) but no supplier stated; US cell supplier unconfirmed (Recurrent 2022: LR packs Panasonic Nevada or LG China)"),
 "P06": (89.0, 85.0, 288, 80, "TP", "https://insideevs.com/news/722934/chevy-equinox-ev-ultium-platform/", "Equinox EV 80s3p; usable 85 is GM's figure"),
 "P07": (89.0, 85.0, 288, 80, "TP", "https://insideevs.com/news/702115/2024-honda-prologue-overview/", "85 kWh, same pack as base Blazer EV; gross/voltage taken from P06 (same Ultium 10-module pack)"),
 "P08": (98.7, 91.0, None, 94, "TP", EVDB+"car/2279/Ford-Mustang-Mach-E-ER-AWD", "nominal voltage not published; 94s4p"),
 "P09": (77.4, 74.0, 697, 192, "inferred", EVDB+"uk/car/1663/Hyundai-IONIQ-5-Long-Range-AWD", "Kia EV6 LR: same EPA Ah/V as P01 (shared E-GMP 77.4 pack)"),
 "P10": (106.8, 102.0, 350, 96, "TP", EVDB+"imp/car/2243/Cadillac-LYRIQ-600-E4", "EU Lyriq; 96s3p"),
 "P11": (99.8, 96.0, 552, 152, "TP", EVDB+"car/1835/Kia-EV9-998-kWh-AWD", "152s3p"),
 "P12": (83.9, 81.3, 399, None, "TP", EVDB+"uk/car/2199/BMW-i4-eDrive40", "i4 eDrive40 pack"),
 "P13": (105.7, 101.7, 376, None, "TP", EVDB+"car/1676/BMW-i7-xDrive60", "EPA group also includes i4 M50 / i4 xDrive40 (83.9 pack); BMW's own comment lists i4 M50 at 210.6 Ah / 398.5 V, so group fields look test-group level"),
 "P14": (111.5, 105.2, 369, None, "TP", EVDB+"car/1473/BMW-iX-xDrive50", ""),
 "P15": (71.4, 64.0, 355, 96, "TP", EVDB+"uk/car/1565/Toyota-bZ4X-AWD", "96s1p"),
 "P16": (None, 131.0, None, None, "MFR_VIA_TP", "https://insideevs.com/news/555338/ford-f150-lightning-battery-capacity/", "Ford livestream Dec 2021 (usable); gross and voltage not disclosed"),
 "P17": (114.0, 106.0, 396, 108, "TP", EVDB+"uk/car/1770/Audi-Q8-SUV-e-tron-55-quattro", "108s4p"),
 "P18": (106.8, 102.0, 350, 96, "TP", EVDB+"imp/car/2243/Cadillac-LYRIQ-600-E4", "same as P10 (Lyriq / Blazer EV RWD 102 kWh)"),
 "P19": (None, 135.0, None, None, "MFR_VIA_TP", "https://insideevs.com/news/708105/rivian-r1s-r1t-range-pricing-overview-standard/", "Rivian 'battery capacity' 135; usable vs gross not stated"),
 "P20": (82.0, 77.0, 352, 96, "TP", EVDB+"car/2028/Volkswagen-ID4-Pro", "96s3p"),
 "P21": (71.4, 64.0, 355, 96, "inferred", EVDB+"uk/car/1565/Toyota-bZ4X-AWD", "Subaru Solterra: same EPA Ah/V as P15 (shared Toyota pack)"),
 "P22": (68.0, 64.8, 358, 96, "TP", EVDB+"uk/car/1666/Kia-Niro-EV", "ev-database gross 68 is its estimate; Kia's headline 64.8"),
 "P23": (82.0, 77.0, 352, 96, "TP", EVDB+"car/2015/Audi-Q4-e-tron-55-quattro", "96s3p"),
 "P24": (78.0, 72.6, None, None, "TP", EVDB+"car/2277/Ford-Mustang-Mach-E-SR-RWD", "EU MY24 SR listed as LFP; US MY24 chemistry not confirmed"),
 "P25": (171.6, 163.5, 288, 80, "DERIVED", "https://www.gmc.com/content/dam/gmc/na/us/english/index/about/download-brochures/2024-models/GMTH23CT000-2024-HUMMER-EV-SUV-FO-031924.pdf", "DERIVED, NOT REPORTED (decision 2026-10-07). Module count CONFIRMED by GMC 2024 SUV and Pickup brochures: all EPA rows (314/311/303/298/279 mi) are the 20-module Ultium pack; 24-module (GM-est. 381/359 mi) not in MY2024 EPA data. GM states no kWh. EPA 334 V = 80 series cells x 4.2 V (GM full-charge pattern); nominal 80 x 3.6 = 288 V (same series count as Equinox, P06). Gross = 596 Ah x 288 V = 171.6 (Wikipedia: 'c. 170'); usable = 171.6 x 0.953 = 163.5"),
}
base = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/pack_review_base.csv"))))
out = []
for b in base:
    g, u, vn, ns, st, src, note = R[b["pack_id"]]
    ah, ve, ahv = float(b["epa_ah"]), float(b["epa_volts"]), float(b["epa_ah_x_v_kwh"])
    row = dict(b, gross_kwh=g, usable_kwh=u, nominal_v=vn, series_cells=ns, src_type=st, source=src, note=note,
               epa_v_over_nominal=round(ve/vn, 3) if vn else None,
               epa_v_per_series_cell=round(ve/ns, 2) if ns else None,
               ahv_over_gross=round(ahv/g, 3) if g else None,
               ah_x_nominal_over_gross=round(ah*vn/1000/g, 3) if (g and vn) else None,
               usable_over_gross=round(u/g, 3) if (g and u) else None,
               ahv_over_usable=round(ahv/u, 3) if u else None)
    out.append(row)
w = csv.DictWriter(open(os.path.join(ROOT, "data/processed/pack_review.csv"), "w", newline=""), fieldnames=list(out[0].keys()))
w.writeheader(); w.writerows(out)
print(f"{'id':4}{'mfr':14}{'share':>6}{'AhxV':>7}{'gross':>7}{'usable':>7}{'V_epa':>6}{'V_nom':>6}{'V/cell':>7}{'Vepa/nom':>9}{'AhV/g':>7}{'Ah*Vn/g':>8}{'u/g':>6}{'AhV/u':>7}")
for r in out:
    fmt = lambda x, n=7: f"{x:>{n}}" if x not in (None, "") else f"{'-':>{n}}"
    print(f"{r['pack_id']:4}{r['mfr'][:13]:14}{float(r['prod_share']):6.3f}{fmt(r['epa_ah_x_v_kwh'])}{fmt(r['gross_kwh'])}{fmt(r['usable_kwh'])}{fmt(int(float(r['epa_volts'])),6)}{fmt(r['nominal_v'],6)}{fmt(r['epa_v_per_series_cell'])}{fmt(r['epa_v_over_nominal'],9)}{fmt(r['ahv_over_gross'])}{fmt(r['ah_x_nominal_over_gross'],8)}{fmt(r['usable_over_gross'],6)}{fmt(r['ahv_over_usable'])}")
ug = [r["usable_over_gross"] for r in out if r["usable_over_gross"] and r["src_type"] not in ("inferred", "DERIVED")]
an = [r["ah_x_nominal_over_gross"] for r in out if r["ah_x_nominal_over_gross"] and r["src_type"] not in ("inferred", "DERIVED")]
print(f"\nusable/gross (researched packs, n={len(ug)}): median {S.median(ug):.3f}, min {min(ug):.3f}, max {max(ug):.3f}")
print(f"Ah x nominal V / gross (n={len(an)}): median {S.median(an):.3f}, min {min(an):.3f}, max {max(an):.3f}")
