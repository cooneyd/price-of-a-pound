import csv, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
cols = ["no policy", "inf", "60", "45", "35", "25", "18", "12", "6"]
def show(name, axis, extra=None):
    rows = list(csv.DictReader(open(os.path.join(ROOT, "results", name))))
    key = lambda r: r["K"] if r["K"] in ("no policy", "inf") else str(int(float(r["K"])))
    print(f"\n{name}: small-EV share of units [compliance; B = stripped large trim]")
    print(f"{axis:>5} {'sigma':>6} " + " ".join(f"{c:>12}" for c in cols))
    for v in sorted({float(r[axis]) for r in rows}):
        rr = {key(r): r for r in rows if float(r[axis]) == v}; sig = next(iter(rr.values()))["sigma"]
        print(f"{v:5.2f} {float(sig):6.3f} " + " ".join(
            f"{float(rr[c]['small_share'] or 0)*100:4.0f}% [{rr[c]['code']}]".rjust(12) if c in rr else "-".rjust(12) for c in cols))
    print(f"{'':12s} total units:")
    for v in sorted({float(r[axis]) for r in rows}):
        rr = {key(r): r for r in rows if float(r[axis]) == v}
        print(f"{v:5.2f} {'':6s} " + " ".join(f"{float(rr[c]['units']):12.3f}" for c in cols))
    if extra:
        print(f"{'':12s} {extra} units:")
        for v in sorted({float(r[axis]) for r in rows}):
            rr = {key(r): r for r in rows if float(r[axis]) == v}
            print(f"{v:5.2f} {'':6s} " + " ".join(f"{float(rr[c][extra]):12.3f}" for c in cols))
show("map3_lambda_norm_K.csv", "lam")
show("map3_lambda_norm_trim_K.csv", "lam", extra="D_B")
show("map3_capL_trim_K.csv", "capL", extra="D_B")
