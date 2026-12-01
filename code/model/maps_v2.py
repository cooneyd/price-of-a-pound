"""Outcome maps for the rebuild (solve_v2 optimizer). S+L menu (fixed cost F=0, so offering both is weakly best;
'S offered' means S quantity >= 0.01). Writes results/map_lambda_K.csv and results/map_capL_K.csv."""
import os, sys, csv, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solve_v2 import solve, code, BASE
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KS = [np.inf, 60, 45, 35, 25, 18, 12, 6]
def row(P, extra):
    _, b = solve(P); r = b["S+L"]; S, L = r["D"]["S"], r["D"]["L"]
    return dict(extra, code=code(r), S=round(S, 4), L=round(L, 4), small_share=round(S / (S + L), 4) if S + L > 0 else None,
                units=round(S + L, 4), profit=round(r["profit"], 4), compliant_kwh=round(r["ckwh"], 2),
                pS=round(r["p"]["S"], 2), pL=round(r["p"]["L"], 2))
def run(name, axis, values, append=False):
    out = []
    for v in values:
        ref = row(dict(BASE, **{axis: v}, tau=0.0), {axis: v, "K": "no policy"}); out.append(ref)
        for K in KS: out.append(row(dict(BASE, **{axis: v}, K=K), {axis: v, "K": "inf" if not np.isfinite(K) else K}))
        print(name, axis, v, "done", flush=True)
    path = os.path.join(ROOT, "results", name); new = not (append and os.path.exists(path))
    with open(path, "w" if new else "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        if new: w.writeheader()
        w.writerows(out)
if __name__ == "__main__":
    # usage: maps_v2.py <lam|capL> <comma-separated values> [append]   (chunked: each call must finish < 3 min)
    axis, vals = sys.argv[1], [float(v) for v in sys.argv[2].split(",")]
    run("map_lambda_K.csv" if axis == "lam" else "map_capL_K.csv", axis, vals, append=len(sys.argv) > 3)
