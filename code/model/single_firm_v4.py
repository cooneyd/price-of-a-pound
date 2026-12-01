"""Single-firm findings (R1, R2, N1) rerun under calibration v4 (2026-10-09).
The single firm faces the SAME calibrated demand as the duopoly (duopoly_v1 with one brand: logit scale mu between
the outside option and the firm's best product), so results are comparable with duopoly_scarcity.py --calib.
(model_v3, the original single-firm model, has no brand logit; with v4 specs it is not the calibrated demand.)
Cells per calibration (calib_v4.CALIBS): no policy; credit + plentiful compliant cells at capL {65,70,75,80};
scarcity as a rising cell price (as duopoly_scarcity: K_bar {50,25,12} x g {1,3}, capL 80); and the original
hard compliant-capacity cap K {50,25,12} (capL 80; no cycling with one firm).
Per cell all three lineups are solved; best_gap = profit margin of the chosen lineup over the runner-up (share of
profit) flags near-ties. usage: single_firm_v4.py [--pb X] [--calibs a,b] [--fresh]
  -> results/single_firm_v4.csv (pb at calibration value 0.13) or results/single_firm_v4_pb<X>.csv (resumable per calib)
--pb: battery pack price ($k/kWh) for a battery-price counterfactual (2026-10-09); costs move through pb x kWh."""
import os, sys, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duopoly_v1 as D
from calib_v4 import CALIBS
from checkpoint import Checkpoint
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CELLS = ([("no policy", 80.0, 0.0, "off", None, None, np.inf)]
         + [(f"plentiful_cap{int(c)}", float(c), 7.5, "off", None, None, np.inf) for c in (65, 70, 75, 80)]
         + [(f"prem_K{K}_g{g}", 80.0, 7.5, "internal", K, g, np.inf) for K in (50, 25, 12) for g in (1, 3)]
         + [(f"hardcap_K{K}", 80.0, 7.5, "off", None, None, float(K)) for K in (50, 25, 12)])

PB = float(sys.argv[sys.argv.index("--pb") + 1]) if "--pb" in sys.argv else None
CALS = sys.argv[sys.argv.index("--calibs") + 1].split(",") if "--calibs" in sys.argv else ["v4", "v4car", "v4lo", "v4hi"]

def cell(cal, name, capL, tau, mode, Kb, g, Khard):
    P = dict(D.BASE, **CALIBS[cal])
    if PB is not None: P["pb"] = PB
    P.update(capL=capL, tau=tau, K=Khard, scar_mode=mode, scar_K=Kb or 1.0, scar_s=0.10, scar_g=g or 1)
    prod = D.setup(P); th = D.theta_grid(P); res = {}
    for la in D.lineups(P):
        res[la] = D.price_equilibrium({"A": la}, prod, P, th, {"A": Khard})
    order = sorted(res, key=lambda la: -res[la][1]["A"]); best, second = order[0], order[1]
    st, pf, Dd, cv, n = res[best]; sm = D.summarize(st, Dd); Q = D.market_ck(st, Dd, prod)
    row = dict(calib=cal, pb=P["pb"], cell=name, capS=P["capS"], capL=capL, tau=tau, scar_mode=mode, scar_K=Kb or "", scar_g=g or "",
               K_hard="inf" if not np.isfinite(Khard) else Khard, lineup="+".join(best), code=sm["code"],
               S=round(sm["S"], 4), L=round(sm["L"], 4), small_share=round(sm["small_share"], 4) if sm["small_share"] is not None else None,
               pS=round(st["A"]["S"][0], 2) if "S" in st["A"] else "", pL=round(st["A"]["L"][0], 2) if "L" in st["A"] else "",
               profit=round(pf["A"], 4), runner_up="+".join(second), best_gap=round((pf["A"] - res[second][1]["A"]) / pf["A"], 4),
               Q_comp_kwh=round(Q, 2), premium_per_kwh=round(float(D.premium(Q, P)), 4), converged=cv and all(r[3] for r in res.values()))
    for la in D.lineups(P): row[f"profit_{'+'.join(la)}"] = round(res[la][1]["A"], 4)
    return row

if __name__ == "__main__":
    ck = Checkpoint(os.path.join(ROOT, "results", "single_firm_v4.csv" if PB is None else f"single_firm_v4_pb{PB}.csv")); t = time.time()
    for cal in CALS:
        if ck.done(cal): continue
        rows = [cell(cal, *c) for c in CELLS]
        ck.save(cal, rows)
        print(cal, " | ".join(f"{r['cell']}: {r['lineup']} {r['code']} {100*(r['small_share'] or 0):.0f}%" for r in rows), f"({time.time()-t:.0f}s)", flush=True)
    ck.finish(); print("DONE", flush=True)
