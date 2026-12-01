"""Prints the outcome maps. Cell = small-EV share of units (%) and compliance code (UPPER = compliant)."""
import csv, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for name, axis in (("map_lambda_K.csv", "lam"), ("map_capL_K.csv", "capL")):
    rows = list(csv.DictReader(open(os.path.join(ROOT, "results", name))))
    cols = ["no policy", "inf", "60", "45", "35", "25", "18", "12", "6"]
    print(f"\n{name}: small-EV share of units [compliance]   (columns: compliant-kWh cap K)")
    print(f"{axis:>6} " + " ".join(f"{c:>11}" for c in cols))
    for v in sorted({float(r[axis]) for r in rows}):
        cell = {}
        for r in rows:
            if float(r[axis]) == v:
                k = r["K"] if r["K"] in ("no policy", "inf") else str(int(float(r["K"])))
                sh = float(r["small_share"]) if r["small_share"] else 0.0
                cell[k] = f"{sh*100:3.0f}% [{r['code']}]"
        print(f"{v:6.1f} " + " ".join(f"{cell.get(c,'-'):>11}" for c in cols))
    print(f"\n{name}: total units sold (S+L)")
    for v in sorted({float(r[axis]) for r in rows}):
        u = {(r["K"] if r["K"] in ("no policy", "inf") else str(int(float(r["K"])))): float(r["units"]) for r in rows if float(r[axis]) == v}
        print(f"{v:6.1f} " + " ".join(f"{u.get(c,0):11.3f}" for c in cols))
