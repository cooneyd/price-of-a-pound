"""Findings R1, R2, N1 with the trim modeled as a STANDARD-RANGE variant (model_v3 trim_mode='pack').
Settings: rb_ratio {0.70,0.73,0.77,0.80,0.85} (EPA 2024 same-body pairs: median 0.77, range 0.73-0.79)
x battery price pb {0.10,0.13,0.16} ($k/kWh). Cells as in trim_sensitivity.py. usage: pack_trim_sensitivity.py <pb> [--fresh]
(resumable: rerun until DONE)
Writes results/packtrim_sens_pb<pb>.csv, including a no-trim reference (rb_ratio='none') at that battery price."""
import os, sys, csv, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_v3 import BASE, solve, code
from checkpoint import Checkpoint
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RATIOS = [0.70, 0.73, 0.77, 0.80, 0.85]; CAPS = [65.0, 70.0, 75.0, 80.0]; KS = [np.inf, 25, 12]
def cell(P, menus, warm):
    prod, b = solve(P, menus, warm=warm); k = max(b, key=lambda x: b[x]["profit"]); r = b[k]; D = r["D"]; tot = sum(D.values())
    extra = dict(B_q=round(prod["B"]["q"], 3), B_kwh=round(prod["B"]["kwh"], 1), B_cost=round(prod["B"]["c"], 2)) if "B" in prod else {}
    return dict(sigma=round(prod["S"]["q"] / prod["L"]["q"], 4), code=code(r), D_S=round(D.get("S", 0), 4), D_L=round(D.get("L", 0), 4),
                D_B=round(D.get("B", 0), 4), small_share=round(D.get("S", 0) / tot, 4) if tot else None,
                trim_compliant=int(bool(r["comp"].get("B", 0)) and D.get("B", 0) > 1e-3), profit=round(r["profit"], 4),
                compliant_kwh=round(r["ckwh"], 2), **extra), solve.last_all
if __name__ == "__main__":
    pb = float(sys.argv[1]); t = time.time()
    ck = Checkpoint(os.path.join(ROOT, "results", f"packtrim_sens_pb{pb}.csv"))   # resumable; '--fresh' restarts
    for ratio in [None] + RATIOS:
        if ck.done(ratio): continue
        out = []
        for lam, caps, ks in ((0.5, CAPS, KS), (0.25, [80.0], [25, 12])):
            warm = {}
            for cap in caps:
                for K in ks:
                    P = dict(BASE, normalize=True, pb=pb, lam=lam, capL=cap, K=K, trim=ratio is not None, trim_mode="pack",
                             rb_ratio=ratio if ratio else 0.77)
                    menus = [("S", "L"), ("S", "L", "B")] if ratio else [("S", "L")]
                    res, warm[K] = cell(P, menus, warm.get(K))
                    out.append(dict(pb=pb, rb_ratio=ratio if ratio else "none", lam=lam, capL=cap, K="inf" if not np.isfinite(K) else K, **res))
        ck.save(ratio, out)
        print(f"pb={pb} ratio={ratio} done ({time.time()-t:.0f}s)", flush=True)
    out = [r for k in ck.blocks for r in ck.blocks[k]]
    keys = sorted({k for r in out for k in r}, key=lambda k: list(out[-1].keys()).index(k) if k in out[-1] else 99)
    ck.finish(keys); print("DONE", flush=True)
