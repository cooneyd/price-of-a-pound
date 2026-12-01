"""US BEV energy consumption vs vehicle weight, EPA MY2024 CAFE/Trends model-type data.
Input : data/raw/model-year-2024-fuel-economy-and-technology-data.csv (EPA, downloaded by Derek 2026-10-07)
Input (since 2026-11-25): data/processed/bev_my2024_model_types.csv (build_bev_my2024.py). Output: printed estimates.
Run from repo root: python3 code/analysis/consumption_weight_slope.py
Notes:
- Consumption: UNRD_UNADJ_MT_COMB_FE = unadjusted (raw dynamometer) combined kWh/100 mi, wall basis.
  Used instead of label values to avoid the manufacturer's 2-cycle vs 5-cycle label-adjustment choice.
- Weight: 'CAFE Base Level Inertia Weight' (lb), binned in 500 lb steps. Includes battery mass.
- 'Batt Energy Capacity' is NOT kWh (appears to be amp-hours; voltage basis inconsistent across makers). Not used.
"""
import csv, os, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data", "raw", "model-year-2024-fuel-economy-and-technology-data.csv")
OUT = os.path.join(ROOT, "data", "processed", "bev_my2024_model_types.csv")
f = lambda x: float(x) if x not in ("", None) else None
# 2026-11-25: this script no longer writes the configuration file (its de-duplication dropped base Model X and
# double-counted model types with two base levels; see build_bev_my2024.py, which now writes it with the same
# Q4 fix and exclusions). Regressions use configurations with reported consumption.
d = [dict(r, inertia_wt_lb=float(r["inertia_wt_lb"]), unadj_kwh_100mi=f(r["unadj_kwh_100mi"]), label_kwh_100mi=f(r["label_kwh_100mi"]),
          prod_vol=float(r["prod_vol"])) for r in csv.DictReader(open(OUT))]
d = [x for x in d if x["unadj_kwh_100mi"] and x["label_kwh_100mi"] and x["prod_vol"] > 0]

def wls(y, X, wt):
    s = np.sqrt(wt)[:, None]; return np.linalg.lstsq(X * s, y * s[:, 0], rcond=None)[0]
W = np.array([x["inertia_wt_lb"] for x in d]); U = np.array([x["unadj_kwh_100mi"] for x in d])
L = np.array([x["label_kwh_100mi"] for x in d]); Q = np.maximum([x["prod_vol"] for x in d], 1); one = np.ones_like(W)
print(f"unique BEV model types: {len(d)}, production {int(sum(x['prod_vol'] for x in d))}")
for name, Y in (("unadjusted", U), ("label", L)):
    for wn, wt in (("unweighted", one), ("production-weighted", Q)):
        e = wls(np.log(Y), np.column_stack([one, np.log(W)]), wt)[1]
        s = wls(Y, np.column_stack([one, W / 100]), wt)[1]
        print(f"{name:10s} {wn:20s} elasticity {e:.3f} | linear {s:.3f} kWh/100mi per 100 lb")
mf = sorted({x["mfr"] for x in d}); Fx = np.array([[float(x["mfr"] == m) for m in mf[1:]] for x in d])
print("unadjusted, manufacturer FE: elasticity %.3f" % wls(np.log(U), np.column_stack([one, np.log(W), Fx]), one)[1])
# Weiss et al. (2020) passenger cars: +0.6 kWh/100 km per 100 kg -> kWh/100 mi per 100 lb
print("Weiss et al. converted: %.3f kWh/100mi per 100 lb" % (0.6 * 1.609344 / 2.204623))
