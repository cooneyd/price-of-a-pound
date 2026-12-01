"""GHG compliance credit per MY2024 BEV vs footprint and class (2026-11-25).
Rule (40 CFR 86.1865-12(k)(4); 86.1818-12, MY2024 curves; read via Cornell LII, pre-2026-rescission text):
  credit (Mg) = (target - 0) x lifetime VMT / 1e6 per vehicle, BEV compliance value 0 g/mi.
  MY2024 targets: cars  min(max(3.39 f - 0.4, 138.6), 189.5); trucks min(max(3.77 f + 17.4, 172.1), 296.5) g/mi.
  VMT: 195,264 (cars), 225,865 (light trucks). BEV multiplier 1.5 for MY2023-24 (subject to a 10 g/mi fleet cap;
  shown separately). $ values at an illustrative $40/Mg (early trade prices $36-63/Mg; RFF 2017).
Inputs: data/raw/model-year-2024-footprint-data.csv (all vehicles; carline x footprint; EPA targets; production),
        data/processed/bev_my2024_model_types.csv (BEV configurations; category; inertia weight; production)."""
import os, re, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
fp = pd.read_csv(os.path.join(ROOT, "data/raw/model-year-2024-footprint-data.csv"), encoding="utf-8-sig")
fp = fp[fp.FINAL_MY_GHG_PROD_UNIT.fillna(0) > 0].copy()
fp["f"] = fp.EPA_CALC_ROUNDED_AREA; fp["prod"] = fp.FINAL_MY_GHG_PROD_UNIT
fp["truck"] = fp.COMPLIANCE_CATEGORY_CD.astype(str).str.upper().str.startswith("LT")
def target(f, truck):
    return np.where(truck, np.clip(3.77 * f + 17.4, 172.1, 296.5), np.clip(3.39 * f - 0.4, 138.6, 189.5))
fp["tgt_calc"] = target(fp.f, fp.truck)
d = (fp.tgt_calc - fp.EPA_TARGET_GHG_RND_GPM_1).abs()
print(f"curve check vs EPA file target: median |diff| {d.median():.2f} g/mi, share within 1 g/mi {(d<=1).mean():.1%}  (n={len(fp)})")
# BEV carlines: match BEV configurations to footprint carlines (same rule as footprint_by_size.py)
bev = pd.read_csv(os.path.join(ROOT, "data/processed/bev_my2024_model_types.csv"))
norm = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper().replace("&QUOT;", ""))
fp["key"] = fp.FOOTPRINT_CARLINE_NM.map(norm)
def match(r):
    c = fp[fp.CAFE_MFR_NM == r.mfr]; k = norm(r.carline)
    ex = c[c.key == k]
    if not len(ex):
        cand = [kk for kk in c.key.unique() if kk and (kk in k or k in kk)]
        if not cand: return None
        ex = c[c.key == max(cand, key=len)]
    return ex
rows = []
# 2026-11-25 (rebuilt configuration file): configurations are now split by compliance category in the input, so each
# row is matched to footprint carlines of its own manufacturer AND category; class comes from the configuration.
fp["cat"] = np.where(fp.truck, "LT", "PV")
nomatch = 0
for _, r in bev.iterrows():
    if r.prod_vol <= 0: continue
    c = fp[(fp.CAFE_MFR_NM == r.mfr) & (fp.cat == r.cat_cd)]; k = norm(r.carline)
    ex = c[c.key == k]
    if not len(ex):
        cand = [kk for kk in c.key.unique() if kk and (kk in k or k in kk)]
        if not cand: nomatch += r.prod_vol; continue
        ex = c[c.key == max(cand, key=len)]
    rows.append(dict(mfr=r.mfr, carline=r.carline, w=r.inertia_wt_lb, prod=r.prod_vol, f=np.average(ex.f, weights=ex["prod"]),
                     truck=r.cat_cd == "LT", rng=r.range_mi, label=r.cls, gvwr_cls=r.veh_cls))
print(f"unmatched production: {nomatch:,.0f}")
b = pd.DataFrame(rows); b = b[b["prod"] > 0]
print(f"BEV configurations matched: {len(b)} of {len(bev)}; production {b['prod'].sum():,.0f} of {bev.prod_vol.sum():,.0f}")
b["tgt"] = target(b.f, b.truck); b["vmt"] = np.where(b.truck, 225865, 195264)
b["Mg"] = b.tgt * b.vmt / 1e6; b["usd40"] = 40 * b.Mg; b["usd40_mult"] = 1.5 * b.usd40
W = lambda q, c: np.average(q[c], weights=q["prod"])
print("\nPer-BEV credit by class (production-weighted):")
for tr, q in b.groupby("truck"):
    print(f"  {'light truck' if tr else 'car':11s} share of BEV prod {q['prod'].sum()/b['prod'].sum():.1%}  footprint {W(q,'f'):.1f} sq ft  "
          f"target {W(q,'tgt'):.0f} g/mi  credit {W(q,'Mg'):.1f} Mg = ${W(q,'usd40'):,.0f} at $40 (x1.5 mult: ${W(q,'usd40_mult'):,.0f})")
b["grp"] = np.where(b.w <= 5000, "small", "large")
print("\nBy size group:")
for g, q in b.groupby("grp"):
    print(f"  {g:5s} truck share {np.average(q.truck, weights=q['prod']):.1%}  footprint {W(q,'f'):.1f}  credit {W(q,'Mg'):.1f} Mg (${W(q,'usd40'):,.0f})")
x = np.column_stack([np.ones(len(b)), b.w / 1000]); beta = np.linalg.lstsq(x * np.sqrt(b["prod"].values)[:, None], b.usd40 * np.sqrt(b["prod"].values), rcond=None)[0]
print(f"\nprod-weighted slope: ${beta[1]:,.0f} of credit (at $40/Mg) per 1,000 lb inertia weight")
for tr in (False, True):
    q = b[b.truck == tr]; xx = np.column_stack([np.ones(len(q)), q.f]); bb = np.linalg.lstsq(xx * np.sqrt(q["prod"].values)[:, None], q.Mg * np.sqrt(q["prod"].values), rcond=None)[0]
    print(f"  within {'trucks' if tr else 'cars'}: {bb[1]:.2f} Mg per sq ft (${40*bb[1]:,.0f})")
# Class: BEV vs all vehicles, by footprint band
fp["bev"] = False
# Clustering at cutpoints: share of production in footprint bins
print("\nFootprint distribution (production share), cars vs trucks, BEV vs all vehicles:")
bins = [0, 41, 45, 50, 53, 56, 60, 65, 74, 200]
for lab, df in (("BEV", b.rename(columns={"prod": "p"})), ("ALL", fp.rename(columns={"prod": "p"}))):
    for tr in (False, True):
        q = df[df.truck == tr]; h = q.groupby(pd.cut(q.f, bins, right=False), observed=False).p.sum() / q.p.sum()
        print(f"  {lab} {'truck' if tr else 'car  '}: " + "  ".join(f"[{iv.left:.0f},{iv.right:.0f}):{v:.0%}" for iv, v in h.items()))
print(f"\ntruck share of production: BEV {np.average(b.truck, weights=b['prod']):.1%}  all vehicles {np.average(fp.truck, weights=fp['prod']):.1%}")
# within-model car/truck splits among BEVs
sp = b.groupby(["mfr", b.carline.str.split().str[:2].str.join(" ")]).apply(lambda q: pd.Series(dict(p=q["prod"].sum(), tr=np.average(q.truck, weights=q["prod"]))), include_groups=False)
print("\nBEV models with both car and truck variants:"); print(sp[(sp.tr > 0) & (sp.tr < 1)].sort_values("p", ascending=False).head(10).round(3).to_string())
b.to_csv(os.path.join(ROOT, "data/processed/bev_ghg_credit_my2024.csv"), index=False)
