"""Policy experiments under calibration v5 (2024 regime R24, import fringe), for the paper (2026-10-09).
Groups: (a) cap class and cap level: small EV under the $80k SUV cap or the $55k car cap, large-EV cap $65-80k;
(b) sourcing scarcity: compliance premium rising in market compliant kWh (K_bar {50,25,12} x g {1,3}), actual policy;
(c) battery price at the 2022 level ($130/kWh) with 2024 import availability: no credit vs actual policy.
usage: v5_policy.py <part> <nparts>  -> results/v5_policy.csv (resumable per case)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duopoly_v1 as D
from calib_v5 import params, moments
from calib_v4 import CALIBS, V5_FRINGE
from checkpoint import Checkpoint
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
c = CALIBS["v5"]; F = V5_FRINGE

def base(**kw):
    P = params(c["lam"], c["mu"], c["b0"], "R24", F["m24"], F["gap"], F["ell"])
    fr = P["fringe"]
    for k, v in kw.items():
        if k == "fr_credit": P["fringe"] = dict(fr, credit=v)
        else: P[k] = v
    return P

CASES = []
for capS in (80.0, 55.0):
    for capL in (65.0, 70.0, 75.0, 80.0):
        CASES.append((f"cap_S{int(capS)}_L{int(capL)}", dict(capS=capS, capL=capL)))
    CASES.append((f"nocredit_S{int(capS)}", dict(capS=capS, tau=0.0, fr_credit=0.0)))
for K in (50, 25, 12):
    for g in (1, 3):
        CASES.append((f"scar_K{K}_g{g}", dict(scar_mode="internal", scar_K=float(K), scar_s=0.10, scar_g=float(g))))
CASES += [("pb130_nocredit", dict(pb=0.13, tau=0.0, fr_credit=0.0)), ("pb130_actual", dict(pb=0.13))]

if __name__ == "__main__":
    part, nparts = int(sys.argv[1]), int(sys.argv[2])
    ck = Checkpoint(os.path.join(ROOT, "results", f"v5_policy_part{part}.csv")); t = time.time()
    for i, (name, kw) in enumerate(CASES):
        if i % nparts != part or ck.done(name): continue
        P = base(**kw); res = moments(P); prod = D.setup(P)
        rows = []
        for r in res:
            row = dict(case=name, **{k: v for k, v in kw.items()}, **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
            rows.append(row)
        if not res: rows = [dict(case=name, eq="none")]
        ck.save(name, rows)
        print(name, "; ".join(f"{r['eq']} {r['code']} small {r['small']:.3f} dom {r['dom_small']:.3f} imp {r['imp']:.3f} price {r['price']:.1f} robust {r['robust']} conv {r['conv']}" for r in res) or "NO PURE EQ", f"({time.time()-t:.0f}s)", flush=True)
    ck.finish(); print("DONE", flush=True)
