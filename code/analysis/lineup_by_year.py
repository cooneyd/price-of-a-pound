"""US BEV lineup composition by model year and EPA size class, MY2011-2027 (2027 preliminary).
Input : data/raw/vehicles.csv (fueleconomy.gov all-years file; dictionary in data/raw/'vehicles csv data dictionary.txt')
Output: data/processed/bev_lineup_by_year.csv (one row per EV configuration, with derived fields)
Units: rows are configurations (make x model x trim/drive), NOT sales-weighted. 'models' = distinct make+baseModel.
Unadjusted consumption: 3370.5 / unadjusted MPGe (33.705 kWh per gallon-equivalent), combined 55% city / 45% highway
(harmonic on MPGe) - the EPA combined weighting, applied here as an assumption to be checked.
"""
import csv, os, collections as C, statistics as S
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/raw/vehicles.csv"), encoding="utf-8-sig")))
def cls(v):
    v = v.lower()
    if "pickup" in v: return "Pickup"
    if "van" in v: return "Van/Minivan"
    if "special purpose" in v: return "Special purpose"
    if "small sport utility" in v: return "Small SUV"
    if "standard sport utility" in v: return "Standard SUV"
    if any(k in v for k in ("minicompact", "subcompact", "compact", "two seater")): return "Small car"
    if "midsize" in v: return "Midsize car"
    if "large" in v: return "Large car"
    if "wagon" in v: return "Wagon"
    return "Other"
ev = []
for r in rows:
    if r["atvType"] != "EV" or int(r["year"]) < 2011: continue
    uc, uh = float(r["UCity"] or 0), float(r["UHighway"] or 0)
    unadj = 3370.5 / (1 / (0.55 / uc + 0.45 / uh)) if uc > 0 and uh > 0 else None
    ev.append(dict(year=int(r["year"]), make=r["make"], model=r["model"], base=r["baseModel"], vclass=r["VClass"], cls=cls(r["VClass"]),
                   drive=r["drive"], range=float(r["range"] or 0), label_kwh_100mi=float(r["combE"] or 0), unadj_kwh_100mi=unadj))
with open(os.path.join(ROOT, "data/processed/bev_lineup_by_year.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(ev[0].keys())); w.writeheader(); w.writerows(ev)
order = ["Small car", "Midsize car", "Large car", "Wagon", "Small SUV", "Standard SUV", "Pickup", "Van/Minivan", "Special purpose", "Other"]
years = sorted({r["year"] for r in ev})
print("DISTINCT MODELS (make+baseModel) by year and class")
print("year " + " ".join(f"{c[:9]:>9}" for c in order) + "   total  %cars  %SUV+PU")
for y in years:
    ry = [r for r in ev if r["year"] == y]
    m = {c: len({(r["make"], r["base"]) for r in ry if r["cls"] == c}) for c in order}
    tot = len({(r["make"], r["base"]) for r in ry})
    cars = sum(m[c] for c in ("Small car", "Midsize car", "Large car", "Wagon")); big = sum(m[c] for c in ("Standard SUV", "Pickup"))
    print(f"{y} " + " ".join(f"{m[c]:>9}" for c in order) + f"   {tot:5d}  {cars/tot:5.0%}  {big/tot:6.0%}")
print("\nMEDIAN label range (mi) and median unadjusted kWh/100mi, all configurations")
for y in years:
    ry = [r for r in ev if r["year"] == y]; u = [r["unadj_kwh_100mi"] for r in ry if r["unadj_kwh_100mi"]]
    sc = [r for r in ry if r["cls"] == "Small car"]
    print(f"{y}  n={len(ry):3d}  range {S.median([r['range'] for r in ry]):5.0f}  unadj {S.median(u):5.1f}  | small-car configs {len(sc):3d}" + (f", median range {S.median([r['range'] for r in sc]):.0f}" if sc else ""))
