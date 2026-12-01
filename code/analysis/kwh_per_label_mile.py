"""Usable kWh per 100 LABEL miles vs inertia weight: the demand-cost bridge.
Inputs: data/processed/bev_my2024_model_types.csv, data/processed/pack_review.csv, EPA raw (for pack keys).
Covers model types whose pack is in the top-25 review (~83% of MY2024 BEV production).
Known battery-field misassignments (EPA assigns Ah/V by test group) are flagged and dropped in the 'clean' run:
  Model 3 Long Range RWD (grouped with LFP Model 3 RWD), i4 M50 / i4 xDrive40 (grouped with i7 pack).
"""
import csv, os, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
d = list(csv.DictReader(open(P("data/processed/bev_my2024_model_types.csv"))))
raw = list(csv.DictReader(open(P("data/raw/model-year-2024-fuel-economy-and-technology-data.csv"), encoding="utf-8-sig")))
packs = {(r["mfr"], float(r["epa_ah"]), float(r["epa_volts"])): r for r in csv.DictReader(open(P("data/processed/pack_review.csv")))}
key = {}
for r in raw:
    if r["FUEL_USAGE_DESC"] == "Electricity" and r["FE_UNIT"] == "KW-HR/100Miles":
        key[(r["CARLINE_NAME"].replace("&quot;", '"'), str(int(float(r["MODEL_TYPE_DRIVING_RANGE"]))) if r["MODEL_TYPE_DRIVING_RANGE"] else "")] = (r["CAFE Mfr Name"], float(r["Batt Energy Capacity"]), float(r["Ttl Volt Batt Pk"]))
MIS = ("Model 3 Long Range RWD", "i4 M50", "i4 xDrive40")
rows = []
for x in d:
    k = key.get((x["carline"], str(int(float(x["range_mi"]))) if x["range_mi"] else ""))
    if not k or k not in packs or not x["range_mi"]: continue
    p = packs[k]; u = float(p["usable_kwh"]); rng = float(x["range_mi"])
    rows.append(dict(carline=x["carline"], pack=p["pack_id"], src=p["src_type"], w=float(x["inertia_wt_lb"]), q=max(float(x["prod_vol"]), 1),
                     rng=rng, usable=u, k100=100*u/rng, label=float(x["label_kwh_100mi"]), unadj=float(x["unadj_kwh_100mi"]),
                     mis=any(m in x["carline"] for m in MIS)))
def fit(rs, wtd):
    W = np.array([r["w"] for r in rs]); Y = np.array([r["k100"] for r in rs]); q = np.array([r["q"] for r in rs]) if wtd else np.ones(len(rs))
    s = np.sqrt(q)[:, None]; X = np.column_stack([np.ones_like(W), W/100])
    lin = np.linalg.lstsq(X*s, Y*s[:, 0], rcond=None)[0]
    el = np.linalg.lstsq(np.column_stack([np.ones_like(W), np.log(W)])*s, np.log(Y)*s[:, 0], rcond=None)[0][1]
    return lin, el
clean = [r for r in rows if not r["mis"]]
print(f"model types matched: {len(rows)} (clean {len(clean)}); production covered: {int(sum(r['q'] for r in rows))}")
for name, rs in (("all matched", rows), ("clean (drop misassigned)", clean), ("clean, no DERIVED packs", [r for r in clean if r["src"] != "DERIVED"])):
    for wtd in (False, True):
        lin, el = fit(rs, wtd)
        print(f"{name:26s} {'prod-wtd' if wtd else 'unwtd':8s} usable kWh/100 label mi = {lin[0]:5.1f} + {lin[1]:.3f} per 100 lb | elasticity {el:.2f}")
ce = [r["k100"]/r["label"] for r in clean]
print(f"\nconsistency: (usable/label range) / label wall consumption, clean: median {np.median(ce):.3f}, p10 {np.percentile(ce,10):.3f}, p90 {np.percentile(ce,90):.3f}")
print("(should sit below 1: charging losses plus the usable-energy definition)")
print("\nmean usable kWh per 100 label mi by weight bin (clean):")
for wb in sorted({r["w"] for r in clean}):
    b = [r for r in clean if r["w"] == wb]
    print(f"  {int(wb)} lb  n={len(b):3d}  {np.mean([r['k100'] for r in b]):5.1f}   e.g. {b[0]['carline'][:30]}")
with open(P("data/processed/kwh_per_label_mile.csv"), "w", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
