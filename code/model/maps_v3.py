"""Maps with model_v3. usage: maps_v3.py lam   -> results/map3_lambda_norm_K.csv (normalized quality)
                              maps_v3.py lamtrim -> results/map3_lambda_norm_trim_K.csv (normalized, trim allowed)
                              maps_v3.py captrim <caps> -> results/map3_capL_trim_K.csv (stripped L trim allowed)
Resumable (one block per axis value, warm starts saved with it): rerun until DONE; add --fresh last to restart."""
import os, sys, csv, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_v3 import BASE, solve, setup, code
from checkpoint import Checkpoint
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KS = [np.inf, 60, 45, 35, 25, 18, 12, 6]
WARM = {}
def row(P, menus, extra, warm_key=None):
    prod, b = solve(P, menus, warm=WARM.get(warm_key))
    if warm_key is not None: WARM[warm_key] = solve.last_all; key = max(b, key=lambda k: b[k]["profit"]) if menus else "S+L"
    r = b[key]; D = r["D"]; small = D.get("S", 0.0); tot = sum(D.values())
    return dict(extra, sigma=round(prod["S"]["q"] / prod["L"]["q"], 4), menu=key, code=code(r),
                **{f"D_{j}": round(D.get(j, 0.0), 4) for j in ("S", "L", "B")},
                small_share=round(small / tot, 4) if tot > 0 else None, units=round(tot, 4),
                profit=round(r["profit"], 4), compliant_kwh=round(r["ckwh"], 2),
                **{f"p_{j}": round(r["p"].get(j, float("nan")), 2) for j in ("S", "L", "B")})
def run(name, axis, values, base, menus):
    t = time.time(); ck = Checkpoint(os.path.join(ROOT, "results", name))   # resumable; '--fresh' restarts
    for v in values:
        if ck.done(v): WARM.clear(); WARM.update(ck.state); continue        # restore warm starts saved with the block
        P0 = dict(base, **{axis: v}); out = []
        # warm-start each cell from the previous value on the axis at the same K (guarantees profit is
        # non-decreasing along a relaxing constraint, e.g. a rising cap)
        out.append(row(dict(P0, tau=0.0), menus, {axis: v, "K": "no policy"}, warm_key="np"))
        for K in KS: out.append(row(dict(P0, K=K), menus, {axis: v, "K": "inf" if not np.isfinite(K) else K}, warm_key=K))
        ck.save(v, out, dict(WARM))
        print(f"{axis}={v} done ({time.time()-t:.0f}s)", flush=True)
    first = next(iter(ck.blocks.values()))[0]; ck.finish(list(first.keys())); print("DONE", flush=True)
if __name__ == "__main__":
    if sys.argv[1] == "lam":
        run("map3_lambda_norm_K.csv", "lam", [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0], dict(BASE, normalize=True), [("S", "L")])
    elif sys.argv[1] == "lamtrim":
        run("map3_lambda_norm_trim_K.csv", "lam", [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0], dict(BASE, normalize=True, trim=True),
            [("S", "L"), ("S", "L", "B")])
    elif sys.argv[1] == "captrim":
        run("map3_capL_trim_K.csv", "capL", [float(v) for v in sys.argv[2].split(",")], dict(BASE, normalize=True, trim=True),
            [("S", "L"), ("S", "L", "B")])
