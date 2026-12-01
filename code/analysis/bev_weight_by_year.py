"""BEV production by EPA weight class, vehicle type and model year, MY2011-2025.
Input : data/raw/epa_trends_A2_weight_class_export.csv (EPA Automotive Trends 'Detailed' dashboard, table A2
        'by weight class', exported unfiltered by Derek 2026-10-07; cells = vehicle type x weight class x MY).
Output: data/processed/bev_by_weight_class_year.csv
BEV units per cell = Production (000) x 'Powertrain - Battery Electric Vehicle (BEV)' share. Production is rounded to
thousands and shares to 3 decimals, so small cells are imprecise; aggregates are reliable, single cells less so.
"""
import csv, os, collections as C
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/raw/epa_trends_A2_weight_class_export.csv"), encoding="utf-8-sig")))
def num(x):
    x = x.strip().replace(",", "")          # thousands separators appear in some cells (e.g. '1,286')
    if x in ("-", ""): return 0.0
    return float(x.rstrip("%")) / 100 if x.endswith("%") else float(x)
out = []
for r in rows:
    ylab = r["Model Year"]; y = int(ylab.split()[-1])   # 'Prelim. 2025' = preliminary MY2025
    p = num(r["Production (000)"]) * 1000; s = num(r["Powertrain - Battery Electric Vehicle (BEV)"])
    if y >= 2011: out.append(dict(year=y, prelim=ylab.startswith("Prelim"), vtype=r["Vehicle Type"], wclass=int(r["Weight Class (lbs)"]), prod_all=p, bev_share=s, bev=p*s))
with open(os.path.join(ROOT, "data/processed/bev_by_weight_class_year.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
years = sorted({o["year"] for o in out})
print("year   BEV units  BEV share  mean wt(BEV)  mean wt(all)  <=4000  4500-5000  5500-6500  >=7000")
for y in years:
    oy = [o for o in out if o["year"] == y]; b = sum(o["bev"] for o in oy); a = sum(o["prod_all"] for o in oy)
    if b < 1: continue
    mw = sum(o["bev"] * o["wclass"] for o in oy) / b; ma = sum(o["prod_all"] * o["wclass"] for o in oy) / a
    band = lambda lo, hi: sum(o["bev"] for o in oy if lo <= o["wclass"] <= hi) / b
    pl = "*" if any(o["prelim"] for o in oy) else " "
    print(f"{y}{pl} {b:9.0f}  {b/a:8.1%}  {mw:11.0f}  {ma:12.0f}  {band(0,4000):6.0%}  {band(4500,5000):9.0%}  {band(5500,6500):9.0%}  {band(7000,99999):6.0%}")
print("* = preliminary model year")
print("\nBEV units by vehicle type:")
vts = ["Sedan/Wagon", "Car SUV", "Truck SUV", "Pickup", "Minivan/Van"]
print("year  " + "  ".join(f"{v:>11}" for v in vts))
for y in years[-8:]:
    oy = [o for o in out if o["year"] == y]; b = sum(o["bev"] for o in oy)
    if b < 1: print(f"{y}  no BEV shares reported (preliminary)"); continue
    print(f"{y}  " + "  ".join(f"{sum(o['bev'] for o in oy if o['vtype']==v)/b:11.0%}" for v in vts))
