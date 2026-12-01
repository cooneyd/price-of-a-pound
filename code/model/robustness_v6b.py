"""Sign-robustness map (2026-11-28, referee point 6): re-solve the experiments that the paper reads for signs on a
grid of (lam, mu) around the v6b calibration, holding b0 and the fringe parameters at their calibrated values (the
fringe markups are not re-fitted, so moments drift away from the targets off the calibrated point).
Signs checked: IRA credit raises the domestic small share (E1 vs E0); the assembly rule lowers the small share of all
EVs (E2 vs E4); the standards gradient lowers it relative to a flat credit (E1 vs S_flat40) and the flat credit leaves it
unchanged relative to none (S_flat40 vs S_pc0); cheaper batteries lower it in the 2022 regime (D1 vs D0).
usage: robustness_v6b.py <b0> <gap> <m22> <m24> <part> <nparts> -> results/robustness_v6b_part<k>.csv"""
import os, sys, time, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from experiments_v6b import cases
from calib_v6 import moments
from checkpoint import Checkpoint
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAMES = ("E0_no_credit", "E1_actual", "E2_no_lease", "E4_no_assembly", "S_pc0_ira", "S_flat40_ira", "D0_R22", "D1_R22_battery100")
GRID = list(itertools.product((0.288, 0.291, 0.294, 0.297, 0.300), (10.0, 11.0, 12.0)))
if __name__ == "__main__":
    b0, gap, m22, m24 = map(float, sys.argv[1:5]); part, nparts = int(sys.argv[5]), int(sys.argv[6])
    ck = Checkpoint(os.path.join(ROOT, "results", f"robustness_v6b_part{part}.csv")); t = time.time()
    jobs = [(lam, mu, n) for lam, mu in GRID for n in NAMES]
    for i, (lam, mu, name) in enumerate(jobs):
        key = f"{lam}_{mu}_{name}"
        if i % nparts != part or ck.done(key): continue
        mk = dict(cases(lam, mu, b0, gap, m22, m24))[name]
        res = moments(mk())
        ck.save(key, [dict(case=key, lam=lam, mu=mu, name=name, n_eq=len(res), **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}) for r in res] or [dict(case=key, lam=lam, mu=mu, name=name, n_eq=0, eq="none")])
        print(key, "; ".join(f"{r['eq']} small {r['small']:.3f} dom {r['dom_small']:.3f}" for r in res) or "NONE", f"({time.time()-t:.0f}s)", flush=True)
    ck.finish(); print("DONE", flush=True)
