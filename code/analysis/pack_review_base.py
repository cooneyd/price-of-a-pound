"""Builds data/processed/pack_review_base.csv: battery packs (mfr, EPA Ah, EPA volts) with production share.
Pack IDs P01-P25 are FROZEN as first assigned on 2026-10-07 (keyed by mfr, Ah, volts) so researched figures in
pack_review.py stay attached to the right pack. prod_share/rank are recomputed from the corrected model-type file.
"""
import csv, os, collections as C
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
FROZEN = {  # (mfr, Ah, V) -> pack_id
 ("Hyundai Motor Company",111.2,697.0):"P01",("Tesla, Inc.",235.0,355.0):"P02",("Tesla, Inc.",189.0,352.0):"P03",
 ("Tesla, Inc.",173.0,348.0):"P04",("Tesla, Inc.",230.0,354.0):"P05",("General Motors LLC",298.0,335.0):"P06",
 ("American Honda Motor Co., Inc.",298.0,336.0):"P07",("Ford Motor Company",288.0,404.0):"P08",("Kia Corporation",111.2,697.0):"P09",
 ("General Motors LLC",297.9,400.0):"P10",("Kia Corporation",180.9,552.0):"P11",("BMW",210.6,399.0):"P12",("BMW",280.8,376.0):"P13",
 ("BMW",303.0,369.0):"P14",("Toyota Motor Corporation",205.0,355.0):"P15",("Ford Motor Company",410.0,403.0):"P16",
 ("Volkswagen Group of America, Inc.",288.0,397.0):"P17",("General Motors LLC",298.0,400.0):"P18",("Rivian Automotive LLC",360.0,400.0):"P19",
 ("Volkswagen Group of America, Inc.",234.0,350.0):"P20",("Subaru Corporation",205.0,355.0):"P21",("Kia Corporation",180.9,358.0):"P22",
 ("Volkswagen Group of America, Inc.",234.0,352.0):"P23",("Ford Motor Company",223.0,410.0):"P24",("General Motors LLC",596.0,334.0):"P25"}
d = list(csv.DictReader(open(P("data/processed/bev_my2024_model_types.csv"))))
raw = list(csv.DictReader(open(P("data/raw/model-year-2024-fuel-economy-and-technology-data.csv"), encoding="utf-8-sig")))
bat = {}
for r in raw:
    if r["FUEL_USAGE_DESC"] == "Electricity" and r["FE_UNIT"] == "KW-HR/100Miles":
        bat[(r["CARLINE_NAME"].replace("&quot;", '"'), str(int(float(r["MODEL_TYPE_DRIVING_RANGE"]))) if r["MODEL_TYPE_DRIVING_RANGE"] else "")] = (r["CAFE Mfr Name"], float(r["Batt Energy Capacity"]), float(r["Ttl Volt Batt Pk"]))
vol = C.Counter(); members = C.defaultdict(C.Counter); rng = C.defaultdict(set)
for x in d:
    b = bat[(x["carline"], str(int(float(x["range_mi"]))) if x["range_mi"] else "")]; vol[b] += float(x["prod_vol"]); members[b][x["carline"]] += float(x["prod_vol"])
    if x["range_mi"]: rng[b].add(int(float(x["range_mi"])))
tot = sum(vol.values()); out = []
for rank, (k, v) in enumerate(vol.most_common(), 1):
    if k not in FROZEN: continue
    out.append(dict(pack_id=FROZEN[k], mfr=k[0], epa_ah=k[1], epa_volts=k[2], epa_ah_x_v_kwh=round(k[1]*k[2]/1000, 1),
                    prod_share=round(v/tot, 4), rank_2024=rank, epa_ranges_mi=" ".join(map(str, sorted(rng[k]))),
                    models="; ".join(c for c, _ in members[k].most_common(8))))
out.sort(key=lambda r: r["pack_id"])
w = csv.DictWriter(open(P("data/processed/pack_review_base.csv"), "w", newline=""), fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
cov = sum(r["prod_share"] for r in out)
print(f"25 frozen packs cover {cov:.1%} of production; ranks: " + ", ".join(f"{r['pack_id']}#{r['rank_2024']}" for r in out))
top = [k for k, _ in vol.most_common(25)]
new = [k for k in top if k not in FROZEN]
print("packs now in top 25 but not frozen set:", new or "none")
