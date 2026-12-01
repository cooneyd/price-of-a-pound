"""Standards-credit experiments, calibration v5, 2024 regime (2026-11-25). Per-vehicle GHG credits from
code/analysis/ghg_credit_gradient.py: small BEV 35.0 Mg, large BEV 50.7 Mg (production-weighted MY2024 means), valued at a
credit price p_c ($/Mg). Cases cross the credit price {0, 40, 80} with the IRA credit (actual 2024 policy vs none), plus a
'flat' control giving both vehicles the small-BEV credit (level effect without the size gradient).
usage: standards_experiments.py <part> <nparts>  -> results/standards_experiments_part<k>.csv (resumable)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duopoly_v1 as D
from calib_v5 import params, moments
from calib_v4 import CALIBS, V5_FRINGE
from checkpoint import Checkpoint
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MG = {"S": 35.0, "L": 50.7}
c = CALIBS["v5"]; F = V5_FRINGE
def P24(pc, ira=True, flat=False):
    P = params(c["lam"], c["mu"], c["b0"], "R24", F["m24"], F["gap"], F["ell"])
    if not ira: P["tau"] = 0.0; P["fringe"] = dict(P["fringe"], credit=0.0)
    if pc: P["reg_credit"] = {j: pc * (MG["S"] if flat else MG[j]) / 1000 for j in ("S", "L")}
    return P
CASES = [(f"pc{pc}_{'ira' if ira else 'noira'}", dict(pc=pc, ira=ira)) for pc in (0, 40, 80) for ira in (True, False)] + \
        [("pc40_ira_flat", dict(pc=40, ira=True, flat=True)), ("pc80_ira_flat", dict(pc=80, ira=True, flat=True))]
if __name__ == "__main__":
    part, nparts = int(sys.argv[1]), int(sys.argv[2])
    ck = Checkpoint(os.path.join(ROOT, "results", f"standards_experiments_part{part}.csv")); t = time.time()
    for i, (name, kw) in enumerate(CASES):
        if i % nparts != part or ck.done(name): continue
        res = moments(P24(**kw))
        ck.save(name, [dict(case=name, **kw, **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}) for r in res] or [dict(case=name, eq="none")])
        print(name, "; ".join(f"{r['eq']} {r['code']} small {r['small']:.3f} dom {r['dom_small']:.3f} imp {r['imp']:.3f} price {r['price']:.1f} robust {r['robust']} conv {r['conv']}" for r in res) or "NO PURE EQ", f"({time.time()-t:.0f}s)", flush=True)
    ck.finish(); print("DONE", flush=True)
