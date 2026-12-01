"""v6b (2026-11-28): + domestic lease route (dom_lease = ell x lease share x tau for non-compliant domestic vehicles,
uncapped), uncapped import lease credit, Shapley decomposition cells and lease-share sensitivity. Output
results/experiments_v6b_part<k>.csv. --- v6 docstring follows ---
All model experiments for calibration v6 (2026-11-25), 2024 regime unless noted. Standards credits at $40/Mg
(small 35.0 Mg, large 50.1 Mg) are part of the baseline in both regimes (calib_v6.REG).
  D0..D2   decomposition 2022 -> 2024 (R22 calibrated; + battery $100/kWh; + 2024 import availability)
  E0..E4   clean vehicle credit cases (none / actual / assembly rule without lease route / full lease pass-through /
           imports eligible on domestic terms)
  S*       standards credit price 0, 40 (=E1), 80 $/Mg with the IRA credit; 0 and 80 without it; 'flat' gives both
           products the small-EV credit (level without gradient)
  B*       battery at the 2022 price ($130/kWh) under 2024 policy and with no credit
usage: experiments_v6.py <lam> <mu> <b0> <gap> <m22> <m24> <part> <nparts>  -> results/experiments_v6_part<k>.csv"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duopoly_v1 as D
from calib_v6 import params, moments, REG, ELL, LEASE
from checkpoint import Checkpoint
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MG = {"S": 35.0, "L": 50.1}
def cases(lam, mu, b0, gap, m22, m24):
    def P24(fr_credit=ELL * 7.5, dom_tau=7.5, comp_cost=0.0, cap=False, pb=0.10, pc=40.0, flat=False, dom_lease=None, m=None):
        reg = {j: pc * (MG["S"] if flat else MG[j]) / 1000 for j in ("S", "L")}
        P = params(lam, mu, b0, "R24", m24 if m is None else m, gap, ELL, reg)
        P.update(pb=pb, tau=dom_tau); P["fringe"] = dict(P["fringe"], credit=fr_credit, cap=cap, comp_cost_per_kwh=comp_cost)
        if dom_lease is not None: P["dom_lease"] = dom_lease
        if dom_tau == 0.0 and dom_lease is None: P["dom_lease"] = 0.0     # no credit at all
        return P
    return [("D0_R22", lambda: params(lam, mu, b0, "R22", m22, gap)),
            ("D1_R22_battery100", lambda: dict(params(lam, mu, b0, "R22", m22, gap), pb=0.10)),
            ("D2_battery100_imports2024", lambda: dict(params(lam, mu, b0, "R22", m24, gap), pb=0.10)),
            ("E0_no_credit", lambda: P24(0.0, dom_tau=0.0)),
            ("E1_actual", lambda: P24()),
            ("E2_no_lease", lambda: P24(0.0, dom_lease=0.0)),
            ("E3_full_lease", lambda: P24(7.5, dom_lease=LEASE * 7.5)),
            ("E4_no_assembly", lambda: P24(7.5, comp_cost=D.BASE["delta"], cap=True)),
            ("L_dom_lease0", lambda: P24(dom_lease=0.0)),
            ("L_dom_lease_share60", lambda: P24(dom_lease=ELL * 0.6 * 7.5)),
            ("H_imports_only", lambda: params(lam, mu, b0, "R22", m24, gap)),
            ("H_credit_only", lambda: P24(pb=0.13, m=m22)),
            ("H_battery_credit", lambda: P24(m=m22)),
            ("S_pc0_ira", lambda: P24(pc=0.0)),
            ("S_pc80_ira", lambda: P24(pc=80.0)),
            ("S_flat40_ira", lambda: P24(flat=True)),
            ("S_flat80_ira", lambda: P24(pc=80.0, flat=True)),
            ("S_pc0_noira", lambda: P24(0.0, dom_tau=0.0, pc=0.0)),
            ("S_pc80_noira", lambda: P24(0.0, dom_tau=0.0, pc=80.0)),
            ("B_pb130_actual", lambda: P24(pb=0.13)),
            ("B_pb130_nocredit", lambda: P24(0.0, dom_tau=0.0, pb=0.13))]
if __name__ == "__main__":
    lam, mu, b0, gap, m22, m24 = map(float, sys.argv[1:7]); part, nparts = int(sys.argv[7]), int(sys.argv[8])
    ck = Checkpoint(os.path.join(ROOT, "results", f"experiments_v6b_part{part}.csv")); t = time.time()
    for i, (name, mk) in enumerate(cases(lam, mu, b0, gap, m22, m24)):
        if i % nparts != part or ck.done(name): continue
        res = moments(mk())
        rows = [dict(case=name, lam=lam, mu=mu, b0=b0, gap=gap, m22=m22, m24=m24, n_eq=len(res), **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}) for r in res] \
               or [dict(case=name, n_eq=0, eq="none")]
        ck.save(name, rows)
        print(name, "; ".join(f"{r['eq']} {r['code']} small {r['small']:.3f} dom {r['dom_small']:.3f} imp {r['imp']:.3f} imp_small {r['imp_small']:.3f} price {r['price']:.1f} robust {r['robust']} conv {r['conv']}" for r in res) or "NO PURE EQ", f"({time.time()-t:.0f}s)", flush=True)
    ck.finish(); print("DONE", flush=True)
