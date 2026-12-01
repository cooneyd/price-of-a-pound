"""Crude sanity check: EPA MY2024 production vs Kelley Blue Book CALENDAR-YEAR 2024 sales estimates, top models.
NOT a sell-through measure (model year != calendar year; KBB figures are estimates). Flags gross gaps only.
KBB source: Q4 2024 Kelley Blue Book EV Sales Report (revised), 'Kelley Blue Book Estimates (as of 01/14/2025)',
https://www.coxautoinc.com/wp-content/uploads/2025/01/Q4-2024-Kelley-Blue-Book-EV-Sales-Report-revised.pdf
"""
import csv, os, collections as C
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KBB_2024 = {"Tesla Model Y":372613,"Tesla Model 3":189903,"Hyundai Ioniq 5":44400,"Honda Prologue":33017,
 "Ford Mustang Mach-E":51745,"Cadillac Lyriq":28402,"Chevrolet Blazer EV":23115,"Kia EV6":21715,"BMW i4":23403,
 "Ford F-150 Lightning":33510,"Chevrolet Equinox EV":28874,"Kia EV9":22017,"Toyota bZ4X":18570,"BMW iX":15383,
 "Audi Q8 e-tron":7936,"GMC Hummer EV":13993,"Rivian R1S":26934,"Rivian R1T":11085,"Tesla Model X":19855,"Tesla Model S":12426}
KBB_NOT_IN_EPA = {"Tesla Cybertruck":38965}
MAP = [("MODEL Y","Tesla Model Y"),("MODEL 3","Tesla Model 3"),("MODEL X","Tesla Model X"),("MODEL S","Tesla Model S"),
 ("EQUINOX","Chevrolet Equinox EV"),("BLAZER","Chevrolet Blazer EV"),("LYRIQ","Cadillac Lyriq"),("HUMMER","GMC Hummer EV"),
 ("MACH-E","Ford Mustang Mach-E"),("LIGHTNING","Ford F-150 Lightning"),("PROLOGUE","Honda Prologue"),("IONIQ 5","Hyundai Ioniq 5"),
 ("EV6","Kia EV6"),("EV9","Kia EV9"),("BZ4X","Toyota bZ4X"),("I4","BMW i4"),("IX","BMW iX"),("Q8","Audi Q8 e-tron"),("R1S","Rivian R1S"),("R1T","Rivian R1T")]
def model(c):
    c = c.upper()
    for k, v in MAP:
        if k == "IX" and not c.startswith("IX"): continue          # avoid matching e.g. 'ELECTRIX'
        if k == "I4" and not c.startswith("I4"): continue
        if k in c: return v
    return None
d = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/bev_my2024_model_types.csv"))))
epa = C.Counter()
for x in d:
    m = model(x["carline"])
    if m: epa[m] += float(x["prod_vol"])
rows = []
for m, v in epa.most_common():
    k = KBB_2024.get(m)
    rows.append(dict(model=m, epa_my2024_production=int(v), kbb_cy2024_sales_est=k, ratio=round(v/k, 2) if k else None))
with open(os.path.join(ROOT, "data/processed/production_vs_kbb_sales_2024.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(f"{'model':24s} {'EPA MY24 prod':>13s} {'KBB CY24 est':>12s} {'prod/sales':>10s}")
for r in rows: print(f"{r['model']:24s} {r['epa_my2024_production']:13,d} {r['kbb_cy2024_sales_est'] or 0:12,d} {r['ratio'] or '-':>10}")
print("Not in EPA MY2024 data:", KBB_NOT_IN_EPA)
