"""Sensitivity of findings R1, R2, N1 to the stripped-trim parameters (model_v3).
dq = quality given up by the trim (q_L = 6.25), dc = unit-cost saving ($k). usage: trim_sensitivity.py <dq> | ref  [--fresh]  (resumable: rerun until DONE)
Cells: lam=0.5 (sigma 0.752) x capL {65,70,75,80} x K {inf,25,12}; plus lam=0.25 (sigma 0.789), capL 80, K {25,12}.
Caps solved in ascending order with warm starts per K (keeps profit monotone in the cap).
Writes results/trim_sens_<tag>.csv."""
import os, sys, csv, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_v3 import BASE, solve, setup, code
from checkpoint import Checkpoint
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DCS = [0.0, 2.0, 4.0, 6.0]; CAPS = [65.0, 70.0, 75.0, 80.0]; KS = [np.inf, 25, 12]
def cell(P, menus, warm):
    prod, b = solve(P, menus, warm=warm); k = max(b, key=lambda x: b[x]["profit"]); r = b[k]; D = r["D"]
    tot = sum(D.values())
    return dict(sigma=round(prod["S"]["q"] / prod["L"]["q"], 4), code=code(r), D_S=round(D.get("S", 0), 4),
                D_L=round(D.get("L", 0), 4), D_B=round(D.get("B", 0), 4), small_share=round(D.get("S", 0) / tot, 4) if tot else None,
                trim_compliant=int(bool(r["comp"].get("B", 0)) and D.get("B", 0) > 1e-3), profit=round(r["profit"], 4)), solve.last_all
def run(tag, combos, trim):
    t = time.time(); ck = Checkpoint(os.path.join(ROOT, "results", f"trim_sens_{tag}.csv"))   # resumable; '--fresh' restarts
    for dq, dc in combos:
        if ck.done((dq, dc)): continue
        out = []
        for lam, caps, ks in ((0.5, CAPS, KS), (0.25, [80.0], [25, 12])):
            warm = {}
            for cap in caps:
                for K in ks:
                    P = dict(BASE, normalize=True, trim=trim, dq=dq, dc=dc, lam=lam, capL=cap, K=K)
                    menus = [("S", "L"), ("S", "L", "B")] if trim else [("S", "L")]
                    res, warm[K] = cell(P, menus, warm.get(K))
                    out.append(dict(dq=dq, dc=dc, lam=lam, capL=cap, K="inf" if not np.isfinite(K) else K, **res))
        ck.save((dq, dc), out)
        print(f"{tag}: dq={dq} dc={dc} done ({time.time()-t:.0f}s)", flush=True)
    first = next(iter(ck.blocks.values()))[0]; ck.finish(list(first.keys())); print("DONE", flush=True)
if __name__ == "__main__":
    if sys.argv[1] == "ref": run("ref", [(None, None)], trim=False)
    else:
        dq = float(sys.argv[1]); run(f"dq{dq}", [(dq, dc) for dc in DCS], trim=True)
