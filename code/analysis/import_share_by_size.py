"""Were small BEVs disproportionately imports? EPA MY2024, production-weighted.
'CAFE Domestic/Import Cd' (D/I) is the CAFE domestic-content classification, a PROXY: it is not the 30D
North American final-assembly test. Blank codes (some light trucks) reported as 'unknown'.
Production rule matches consumption_weight_slope.py: within a model-type key, sum distinct (compliance category,
production) pairs; drops repeats across emissions classes. Maserati/VinFast excluded.
"""
import csv, os, collections as C
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
raw = list(csv.DictReader(open(os.path.join(ROOT, "data/raw/model-year-2024-fuel-economy-and-technology-data.csv"), encoding="utf-8-sig")))
ev = [r for r in raw if r["FUEL_USAGE_DESC"] == "Electricity" and r["FE_UNIT"] == "KW-HR/100Miles" and r["HYBRID_YN"] != "Y"
      and r["OFF_BOARD_CHARGE_CAPABLE_YN"] == "Y" and not any(k in r["CAFE Mfr Name"] + r["CARLINE_NAME"] for k in ("Maserati", "VinFast", "Folgore"))]
groups = C.OrderedDict()
for r in ev:
    k = (r["CARLINE_NAME"], r["CAFE Base Level Inertia Weight"], r["UNRD_UNADJ_MT_COMB_FE"], r["MODEL_TYPE_DRIVING_RANGE"], r["DRIVE_SYSTEM"])
    groups.setdefault(k, []).append(r)
units = []   # (weight, class, mfr, carline, code, production)
for k, g in groups.items():
    seen = set()
    for r in g:
        sk = (r["Compliance Category Desc"], r["Model_Type_Actual_Prod_Vol"])
        if sk in seen: continue
        seen.add(sk)
        units.append((int(float(r["CAFE Base Level Inertia Weight"])), r["CARLINE_CLASS_DESC"], r["CAFE Mfr Name"], r["CARLINE_NAME"],
                      {"D": "domestic", "I": "import"}.get(r["CAFE Domestic/Import Cd"], "unknown"), float(r["Model_Type_Actual_Prod_Vol"] or 0)))
tot = sum(u[5] for u in units)
print(f"BEV production: {int(tot):,}")
def table(keyf, label):
    agg = C.defaultdict(C.Counter)
    for u in units: agg[keyf(u)][u[4]] += u[5]
    print(f"\n{label:26s} {'units':>9s} {'import':>7s} {'domestic':>9s} {'unknown':>8s}")
    for k in sorted(agg, key=lambda x: (str(type(x)), x)):
        c = agg[k]; n = sum(c.values())
        print(f"{str(k):26s} {int(n):9,d} {c['import']/n:7.0%} {c['domestic']/n:9.0%} {c['unknown']/n:8.0%}")
table(lambda u: u[0], "inertia weight (lb)")
band = lambda w: "<=4,500" if w <= 4500 else ("5,000-5,500" if w <= 5500 else ("6,000-6,500" if w <= 6500 else ">=7,000"))
table(lambda u: band(u[0]), "weight band")
print("\nlargest producers at <=4,500 lb (code, units):")
small = C.Counter()
for u in units:
    if u[0] <= 4500: small[(u[2][:20], u[3][:30], u[4])] += u[5]
for (m, c, code), v in small.most_common(12): print(f"  {m:20s} {c:30s} {code:8s} {int(v):7,d}")

print("\nExcluding Tesla, by weight band:")
agg = C.defaultdict(C.Counter)
for u in units:
    if not u[2].startswith("Tesla"): agg[band(u[0])][u[4]] += u[5]
for k in ("<=4,500", "5,000-5,500", "6,000-6,500", ">=7,000"):
    c = agg[k]; n = sum(c.values())
    print(f"  {k:12s} {int(n):8,d}  import {c['import']/n:4.0%}  domestic {c['domestic']/n:4.0%}  unknown {c['unknown']/n:4.0%}")
print("\nmodels at 3,000-3,500 lb:", sorted({(u[2][:15], u[3][:25], u[4], int(u[5])) for u in units if u[0] <= 3500}))
