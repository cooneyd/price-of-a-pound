"""Footprint of MY2024 BEVs by size group (small = inertia class <= 5,000 lb), for the lambda cross-check (2026-10-09).
Joins data/raw/model-year-2024-footprint-data.csv (carline-level footprint, production) to
data/processed/bev_my2024_model_types.csv by manufacturer + carline name (exact upper-case match, else the
longest footprint carline name contained in the BEV carline name, or vice versa). Reports coverage."""
import os, re, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
fp = pd.read_csv(os.path.join(ROOT, "data/raw/model-year-2024-footprint-data.csv"), encoding="utf-8-sig")
fp = fp[fp.FINAL_MY_GHG_PROD_UNIT.fillna(0) > 0]
fp["car"] = fp.FOOTPRINT_CARLINE_NM.str.upper().str.strip()
g = fp.groupby(["CAFE_MFR_NM", "car"]).apply(lambda q: pd.Series(dict(fp=np.average(q.EPA_CALC_ROUNDED_AREA, weights=q.FINAL_MY_GHG_PROD_UNIT)))).reset_index()
bev = pd.read_csv(os.path.join(ROOT, "data/processed/bev_my2024_model_types.csv"))
bev["grp"] = np.where(bev.inertia_wt_lb <= 5000, "S", "L"); bev["car"] = bev.carline.str.upper().str.strip()
norm = lambda s: re.sub(r"[^A-Z0-9]", "", s)
def match(r):
    c = g[g.CAFE_MFR_NM == r.mfr]
    ex = c[c.car == r.car]
    if len(ex): return ex.fp.iloc[0], ex.car.iloc[0]
    cand = [(len(k), f, k) for k, f in zip(c.car, c.fp) if norm(k) and (norm(k) in norm(r.car) or norm(r.car) in norm(k))]
    if cand: _, f, k = max(cand); return f, k
    return np.nan, None
m = bev.apply(lambda r: pd.Series(match(r), index=["fp", "fp_carline"]), axis=1); bev = pd.concat([bev, m], axis=1)
ok = bev.fp.notna()
print(f"matched {ok.sum()}/{len(bev)} rows, {bev[ok].prod_vol.sum() / bev.prod_vol.sum():.1%} of BEV production")
for grp, q in bev[ok].groupby("grp"):
    print(grp, "footprint %.1f sq ft, inertia wt %.0f lb, units %.0f" % (np.average(q.fp, weights=q.prod_vol), np.average(q.inertia_wt_lb, weights=q.prod_vol), q.prod_vol.sum()))
q = bev[ok]; b = np.polyfit(q.inertia_wt_lb / 1000, q.fp, 1, w=np.sqrt(q.prod_vol))
print("prod-weighted slope: %.2f sq ft per 1,000 lb inertia weight" % b[0])
print(bev[ok].sort_values("prod_vol", ascending=False).head(8)[["mfr", "carline", "fp_carline", "fp", "inertia_wt_lb"]].to_string())
print("unmatched, largest:", bev[~ok].sort_values("prod_vol", ascending=False).head(6)[["mfr", "carline", "prod_vol"]].values.tolist())
