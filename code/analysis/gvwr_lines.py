"""Where MY2024 vehicles sit relative to the 6,000-lb GVWR line, BEVs vs all other vehicles, by footprint (2026-11-25).
Why: 26 U.S.C. 280F(d)(5): a truck or van (SUVs included) rated above 6,000 lb GVWR is not a 'passenger automobile',
so the luxury-auto depreciation caps do not apply to business buyers; 49 CFR 523.5(b)(1)(ii): GVWR > 6,000 lb can
stand in for 4WD on the off-highway route to light-truck status.
GVWR is not reported. Two indicators in the EPA MY2024 fuel economy and technology file:
  A: emissions vehicle class EPA_VEH_CLS: LDT3/LDT4 = GVWR > 6,000; MDPV = 8,501-10,000; LDT1/LDT2 = <= 6,000;
     LDV (passenger-car class) carries no GVWR information.
  B: EPA size class (40 CFR 600.315-08): Standard SUV / Standard pickup = GVWR >= 6,000 (characteristic GVWR, i.e.
     the average over a product line's GVWR versions); Small SUV = < 6,000; car classes: n/a (cars use the
     unloaded-weight test in 280F and are capped).
'Agree >6k' requires A and B not to contradict: B standard and A in {LDT3, LDT4, MDPV, LDV}. 'Either' = A or B.
Footprint: production-weighted, from the MY2024 footprint file, matched by manufacturer, compliance category, carline."""
import os, re, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
t = pd.read_csv(os.path.join(ROOT, "data/raw/model-year-2024-fuel-economy-and-technology-data.csv"), low_memory=False, encoding="utf-8-sig")
k = ["CAFE Mfr Name", "Compliance Category", "CARLINE_NAME", "MODEL_TYPE_INDEX", "BASE_LEVEL_INDEX", "EPA_VEH_CLS"]
g = t.groupby(k).agg(fuel=("FUEL_USAGE_DESC", lambda s: "|".join(sorted(set(s)))), mtp=("Model_Type_Actual_Prod_Vol", "max"), blw=("CARLINE_BASE_LVL_GHG_PROD_VOL", "max"),
                     cls=("CARLINE_CLASS_DESC", "first"), w=("CAFE Base Level Inertia Weight", "max")).reset_index()
g["bev"] = g.fuel.eq("Electricity")
# a base level certified in two emissions classes (e.g. F-150 Lightning LDT4 and MDPV) is one production count: split evenly
# production: model-type volume split across base levels by carline-base-level GHG volume (as build_bev_my2024.py),
# then evenly across emissions classes when one base level is certified in two (e.g. F-150 Lightning LDT4 and MDPV)
g["blw"] = g.blw.fillna(0); bl = g.drop_duplicates(k[:5])
sw = bl.groupby(k[:4]).blw.sum(); nb = bl.groupby(k[:4]).size()
g = g.join(sw.rename("sw"), on=k[:4]).join(nb.rename("nb"), on=k[:4])
g["p"] = np.where(g.sw > 0, g.mtp * g.blw / g.sw.where(g.sw > 0, 1), g.mtp / g.nb) / g.groupby(k[:5]).mtp.transform("size")
g = g[g.p > 0]
fp = pd.read_csv(os.path.join(ROOT, "data/raw/model-year-2024-footprint-data.csv"), encoding="utf-8-sig")
fp = fp[fp.FINAL_MY_GHG_PROD_UNIT.fillna(0) > 0]
norm = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper().replace("&QUOT;", ""))
fp["key"] = fp.FOOTPRINT_CARLINE_NM.map(norm)
fpa = fp.groupby(["CAFE_MFR_NM", "COMPLIANCE_CATEGORY_CD", "key"]).apply(lambda q: np.average(q.EPA_CALC_ROUNDED_AREA, weights=q.FINAL_MY_GHG_PROD_UNIT), include_groups=False)
fpd = {}
for (m, c, kk), v in fpa.items(): fpd.setdefault((m, c), {})[kk] = v
def foot(r):
    d = fpd.get((r["CAFE Mfr Name"], r["Compliance Category"]), {}); kk = norm(r.CARLINE_NAME)
    if kk in d: return d[kk]
    cand = [x for x in d if x and (x in kk or kk in x)]
    return d[max(cand, key=len)] if cand else np.nan
g["f"] = g.apply(foot, axis=1)
print(f"model types {len(g)}; production {g.p.sum():,.0f}; footprint matched for {g.p[g.f.notna()].sum()/g.p.sum():.1%} of production")
g["A"] = g.EPA_VEH_CLS.map({"LDT3": 1, "LDT4": 1, "MDPV": 1, "LDT1": 0, "LDT2": 0}).astype(float)  # NaN for LDV
g["suvtruck"] = g.cls.str.contains("SUV|Pick-up|Van|Special Purpose", regex=True)
g["B"] = np.where(g.suvtruck, g.cls.str.startswith("Standard").astype(float), np.nan)
g.loc[g.cls.str.startswith("Special Purpose"), "B"] = np.nan
g["agree6k"] = (g.B == 1) & (g.A.isna() | (g.A == 1))
g["either6k"] = (g.B == 1) | (g.A == 1)
g["conflict"] = ((g.B == 1) & (g.A == 0)) | ((g.B == 0) & (g.A == 1))
W = lambda q, c: np.average(q[c], weights=q.p) if q.p.sum() > 0 else np.nan
for lab, q in (("BEV", g[g.bev]), ("non-BEV", g[~g.bev])):
    s = q[q.suvtruck]
    print(f"\n{lab}: production {q.p.sum():,.0f}; SUV/pickup/van share {W(q,'suvtruck'):.1%}")
    print(f"  GVWR > 6,000 (share of ALL {lab} production): agree {W(q,'agree6k'):.1%}, either {W(q,'either6k'):.1%}; conflicting indicators {W(q,'conflict'):.1%}")
    print(f"  among SUVs/pickups/vans: agree {W(s,'agree6k'):.1%}, either {W(s,'either6k'):.1%}; MDPV (8,501-10,000) share of all {lab}: {W(q, 'EPA_VEH_CLS').__class__ if False else np.average(q.EPA_VEH_CLS.eq('MDPV'), weights=q.p):.1%}")
print("\nSUVs/pickups/vans only, share with GVWR > 6,000 ('agree' | 'either') and mean inertia weight, by footprint band:")
bins = [0, 45, 48, 51, 54, 57, 62, 70, 200]
s = g[g.suvtruck & g.f.notna()]
rows = []
for iv, q in s.groupby(pd.cut(s.f, bins, right=False), observed=True):
    r = {"band": f"[{iv.left:.0f},{iv.right:.0f})"}
    for lab, qq in (("bev", q[q.bev]), ("ice", q[~q.bev])):
        r[f"{lab}_prod"] = qq.p.sum(); r[f"{lab}_agree"] = W(qq, "agree6k"); r[f"{lab}_either"] = W(qq, "either6k"); r[f"{lab}_w"] = W(qq, "w")
    rows.append(r)
tab = pd.DataFrame(rows)
print(tab.to_string(index=False, formatters={c: "{:.0%}".format for c in tab.columns if c.endswith(("agree", "either"))} | {c: "{:,.0f}".format for c in tab.columns if c.endswith(("prod", "_w"))}))
# weight premium of BEVs at a given footprint (all body types): regression of inertia weight on footprint + BEV
a = g[g.f.notna()]
X = np.column_stack([np.ones(len(a)), a.f, a.bev.astype(float), a.suvtruck.astype(float)]); s_ = np.sqrt(a.p.values)[:, None]
b = np.linalg.lstsq(X * s_, a.w.values * s_[:, 0], rcond=None)[0]
print(f"\ninertia weight = {b[0]:,.0f} + {b[1]:.0f} x footprint + {b[2]:,.0f} x BEV + {b[3]:,.0f} x SUV/pickup  (production-weighted)")
g.to_csv(os.path.join(ROOT, "data/processed/my2024_model_types_gvwr.csv"), index=False)
tab.to_csv(os.path.join(ROOT, "results/gvwr_by_footprint.csv"), index=False)
