"""Builds data/processed/bev_my2024_model_types.csv (THE writer of that file since 2026-11-25).
Rebuild of from the EPA MY2024 fuel economy and technology file (2026-11-25).
The previous writer (consumption_weight_slope.py, 2026-10-07) (i) collapsed configurations
certified in both compliance categories to one label, (ii) dropped some configurations (base Model X, whose
unadjusted consumption is blank) and (iii) double-counted model types with two base levels; total 1,072,071 units. One row per (manufacturer, compliance category, carline, model type index,
base level). A model type spanning two base levels (Ioniq 5 LR AWD at 4,500 and 5,000 lb inertia weight) repeats
its total on each row; the total is split by the carline-base-level GHG volumes. Base-level volume fields cannot be
used directly: a base level can span several model types.
BEV rows: FUEL_USAGE_DESC == 'Electricity' and FE_UNIT == 'KW-HR/100Miles' (each BEV model type appears once per unit).
Columns kept from the old file, plus cat_cd (LT/PV), size class (EPA, 40 CFR 600.315-08), drive, model type index."""
import os, pandas as pd, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
t = pd.read_csv(os.path.join(ROOT, "data/raw/model-year-2024-fuel-economy-and-technology-data.csv"), low_memory=False, encoding="utf-8-sig")
# Carried over from consumption_weight_slope.py (2026-10-07), which wrote the old file:
# 1. Audi Q4 40 e-tron: the EPA file swaps the kWh/100mi and MPGe values between its two rows; take them from the MPG row.
FE_COLS = ["UNRD_UNADJ_MT_COMB_FE", "RND_5C_ADJ_MT_COMB_FE", "MFR_COMB_FE_LABEL"]
q4 = t[(t.CARLINE_NAME == "Q4 40 e-tron") & (t.FUEL_USAGE_DESC == "Electricity")]
if set(q4.FE_UNIT) == {"MPG", "KW-HR/100Miles"} and float(q4[q4.FE_UNIT == "KW-HR/100Miles"].UNRD_UNADJ_MT_COMB_FE.iloc[0]) > 100:
    iK, iM = q4.index[q4.FE_UNIT == "KW-HR/100Miles"][0], q4.index[q4.FE_UNIT == "MPG"][0]
    t.loc[[iK, iM], FE_COLS] = t.loc[[iM, iK], FE_COLS].values
# 2. Excluded by Derek's call (very small US segment): Maserati (also listed under FCA), VinFast.
EXCL = ("Maserati", "VinFast", "Grancabrio Folgore", "Granturismo Folgore")
t = t[~t["CAFE Mfr Name"].str.contains("|".join(EXCL)) & ~t.CARLINE_NAME.str.contains("|".join(EXCL))]
e = t[(t.FUEL_USAGE_DESC == "Electricity") & (t.FE_UNIT == "KW-HR/100Miles") & (t.HYBRID_YN != "Y")].copy()
# (the old OFF_BOARD_CHARGE_CAPABLE_YN == 'Y' filter is not used: the flag is blank for base Model X)
out = pd.DataFrame(dict(
    mfr=e["CAFE Mfr Name"], carline=e.CARLINE_NAME.str.replace("&quot;", '"', regex=False), mt_index=e.MODEL_TYPE_INDEX, bl_index=e.BASE_LEVEL_INDEX, veh_cls=e.EPA_VEH_CLS,
    cls=e.CARLINE_CLASS_DESC, cat_cd=e["Compliance Category"],
    category=np.where(e["Compliance Category"] == "LT", "Light Trucks", "Passenger Vehicles"),
    drive=e.DRIVE_SYSTEM_DESC, inertia_wt_lb=e["CAFE Base Level Inertia Weight"].astype(float),
    unadj_kwh_100mi=pd.to_numeric(e.UNRD_UNADJ_MT_COMB_FE, errors="coerce"),
    label_kwh_100mi=pd.to_numeric(e.RND_5C_ADJ_MT_COMB_FE, errors="coerce"), label_approach=e.FE_LABEL_CALC_APPROACH_DESC,
    range_mi=pd.to_numeric(e.MODEL_TYPE_DRIVING_RANGE, errors="coerce"),
    mt_prod=pd.to_numeric(e.Model_Type_Actual_Prod_Vol, errors="coerce").fillna(0),
    bl_wt=pd.to_numeric(e.CARLINE_BASE_LVL_GHG_PROD_VOL, errors="coerce").fillna(0)))
key = ["mfr", "cat_cd", "carline", "mt_index", "bl_index"]
dup = out.duplicated(key, keep=False)
if dup.any():
    # A model type listed once per emissions vehicle class (F-150 Lightning: LDT4 and MDPV) or per test group
    # (Audi Q4) repeats the model type's production on each row: keep one row (checked against the footprint file).
    print("repeated rows dropped (production is per model type):"); print(out[dup][key + ["mt_prod", "range_mi"]].to_string())
    out = out.drop_duplicates(key)
# Production: the model type's volume, split across its base levels in proportion to the carline-base-level GHG volume
mt = ["mfr", "cat_cd", "carline", "mt_index"]
sw = out.groupby(mt).bl_wt.transform("sum"); n = out.groupby(mt).bl_wt.transform("size")
out["prod_vol"] = np.where(sw > 0, out.mt_prod * out.bl_wt / sw.where(sw > 0, 1), out.mt_prod / n)
out = out.drop(columns=["mt_prod", "bl_wt"])
fp = pd.read_csv(os.path.join(ROOT, "data/raw/model-year-2024-footprint-data.csv"), encoding="utf-8-sig")
chk = fp[fp.FOOTPRINT_CARLINE_NM.isin(set(out.carline))].groupby("FOOTPRINT_CARLINE_NM").FINAL_MY_GHG_PROD_UNIT.sum()
mine = out.groupby("carline").prod_vol.sum().reindex(chk.index)
print(f"check vs footprint-file GHG production, {len(chk)} exact-name carlines: total {mine.sum():,.0f} vs {chk.sum():,.0f}; "
      f"carlines off by > 2%: {int(((mine - chk).abs() > 0.02 * chk).sum())}")
out = out.sort_values(["mfr", "carline", "cat_cd"])
out.to_csv(os.path.join(ROOT, "data/processed/bev_my2024_model_types.csv"), index=False)
print(f"rows {len(out)}; production {out.prod_vol.sum():,.0f}; light-truck share {np.average(out.cat_cd=='LT', weights=out.prod_vol):.1%}")
print(out.groupby("cls").prod_vol.sum().sort_values(ascending=False).to_string())
