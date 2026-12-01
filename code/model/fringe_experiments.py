"""Policy experiments with the import fringe (calibration v5; 2026-10-09).
Base = R24 (MY2024: pb 0.10, 2024 fringe availability). Experiments:
  E0 no_credit      no credit for anyone
  E1 actual         domestic 30D (sourcing via compliance premium, MSRP caps); imports ell x $7.5k via 45W leases
  E2 no_lease       domestic 30D; imports get nothing (assembly rule with no lease route)
  E3 full_lease     domestic 30D; imports get the full $7.5k via leases
  E4 no_assembly    domestic 30D; imports eligible on the same terms (credit under caps, pay delta x kWh)
Decomposition of 2022 -> 2024 (small share 86% -> 73% in the data):
  D0 R22 calibrated; D1 + battery price $100; D2 + 2024 import availability (fringe markup); D3 = E1 (+ 2024 policy).
usage: fringe_experiments.py <lam> <mu> <b0> <gap> <m22> <m24> [ell]  -> results/fringe_experiments_v5.csv (resumable)"""
import os, sys, csv, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duopoly_v1 as D
from calib_v5 import params, moments
from checkpoint import Checkpoint
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def cases(lam, mu, b0, gap, m22, m24, ell=0.5):
  def P24(fr_credit, dom_tau=7.5, comp_cost=0.0, cap=True, m=m24, pb=0.10):
    P = params(lam, mu, b0, "R24", m, gap, ell)
    P.update(pb=pb, tau=dom_tau); P["fringe"] = dict(P["fringe"], credit=fr_credit, cap=cap, comp_cost_per_kwh=comp_cost)
    return P
  return [("D0_R22", lambda: params(lam, mu, b0, "R22", m22, gap)),
         ("D1_R22_battery100", lambda: dict(params(lam, mu, b0, "R22", m22, gap), pb=0.10)),
         ("D2_battery100_imports2024", lambda: dict(params(lam, mu, b0, "R22", m24, gap), pb=0.10)),
         ("E0_no_credit", lambda: P24(0.0, dom_tau=0.0)),
         ("E1_actual", lambda: P24(ell * 7.5)),
         ("E2_no_lease", lambda: P24(0.0)),
         ("E3_full_lease", lambda: P24(7.5)),
         ("E4_no_assembly", lambda: P24(7.5, comp_cost=D.BASE["delta"]))]

if __name__ == "__main__":
    lam, mu, b0, gap, m22, m24 = map(float, sys.argv[1:7]); ell = float(sys.argv[7]) if len(sys.argv) > 7 and not sys.argv[7].startswith("--") else 0.5
    CASES = cases(lam, mu, b0, gap, m22, m24, ell)
    ck = Checkpoint(os.path.join(ROOT, "results", "fringe_experiments_v5.csv")); t = time.time()
    for name, mk in CASES:
        if ck.done(name): continue
        res = moments(mk())
        rows = [dict(case=name, lam=lam, mu=mu, b0=b0, gap=gap, m22=m22, m24=m24, ell=ell, n_eq=len(res), **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}) for r in res] \
               or [dict(case=name, n_eq=0, eq="none")]
        ck.save(name, rows)
        print(name, "; ".join(f"{r['eq']} {r['code']} small {r['small']:.3f} dom_small {r['dom_small']:.3f} imp {r['imp']:.3f} imp_small {r['imp_small']:.3f} price {r['price']:.1f}" for r in res), f"({time.time()-t:.0f}s)", flush=True)
    ck.finish(); print("DONE", flush=True)
