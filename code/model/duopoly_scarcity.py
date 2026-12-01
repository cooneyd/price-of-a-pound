"""Duopoly with scarcity as a RISING PRICE OF COMPLIANT CELLS (2026-10-09; replaces the hard-cap cells, which cycle).
Premium per kWh: delta(Q) = delta + scar_s * (Q / scar_K) ** scar_g, Q = total compliant kWh in the market
(duopoly_v1.premium). scar_mode 'internal': each firm's compliance cost uses the common premium at total Q and the
firm accounts for its own effect on it. ('taker' -- competitive cell market -- has no pure-strategy equilibrium in
most lineup pairs because compliance is discrete per variant; see project log 2026-10-09.)
usage: duopoly_scarcity.py <mu> [commit] [--calib NAME] [--fresh]
  --calib NAME: parameters from calib_v4.CALIBS[NAME] (mu from the command line still applies); adds a
  'plentiful' cell; output names carry _NAME.  --pb X: battery pack price ($k/kWh); names carry _pbX.
  -> results/duopoly_scarcity[_commit]_mu<mu>.csv (equilibria) and ..._payoffs.csv (all stage-1 action pairs)
Timing: default 'joint' = lineup in stage 1, compliance + prices in stage 2 (as duopoly_cells.py).
'commit' = lineup AND compliance (sourcing) committed in stage 1 (8 actions per firm), prices in stage 2. Added
because 'joint' price games can cycle (Edgeworth-type, via the compliance switch) at low brand differentiation.
eq_reliable: the equilibrium's own price game and every unilateral-deviation game converged.
eq_robust_selection: equilibrium whichever continuation follows a deviation into a same-lineup subgame that has
two (role-swapped) price equilibria; False = supported only by the continuation worst for the deviator.
(2026-10-09: before this fix, stage 1 used whichever role assignment the solver happened to reach.)
Resumable (code/model/checkpoint.py): one block per cell; rerun until DONE.
Cells (cap $80k unless noted, scar_s = 0.10 $k/kWh i.e. +$100/kWh at Q = scar_K): no policy; scar_K {50, 25, 12} x
scar_g {1, 3}; plus cap $65k at scar_K 25, g 1. Per cell: all pure-strategy NE of the 3x3 lineup game and a
single-firm benchmark (same demand, monopsonist in the cell market)."""
import os, sys, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duopoly_v1 as D
from checkpoint import Checkpoint
from calib_v4 import CALIBS
CAL = sys.argv[sys.argv.index("--calib") + 1] if "--calib" in sys.argv else None
PB = float(sys.argv[sys.argv.index("--pb") + 1]) if "--pb" in sys.argv else None   # battery price counterfactual
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S_PREM = 0.10
CELLS = [("no policy", 80.0, 0.0, None, None)] + ([("plentiful", 80.0, 7.5, None, None)] if ("commit" in sys.argv or CAL) else []) + [(f"K{K}_g{g}", 80.0, 7.5, K, g) for K in (50, 25, 12) for g in (1, 3)] \
        + [("K25_g1_cap65", 65.0, 7.5, 25, 1)]

def r4(x): return None if x is None else round(float(x), 4)

def solve_cell(mu, name, cap, tau, K, g, timing):
    P = dict(D.BASE, **(CALIBS[CAL] if CAL else {}))
    if PB is not None: P["pb"] = PB
    P.update(mu=mu, capL=cap, K=np.inf, tau=tau, scar_mode="off" if K is None else "internal",
             scar_K=K or 1.0, scar_s=S_PREM, scar_g=g or 1)
    prod, table, eqs = D.solve_duopoly(P, timing); A = D.actions(timing)
    lin = (lambda a: a) if timing == "joint" else (lambda a: a[0])
    base = dict(mu=mu, calib=CAL or "v3", pb=P["pb"], timing=timing, cell=name, capL=cap, tau=tau, scar_K=K if K else "", scar_g=g if g else "",
                scar_s=S_PREM if K else "")
    pay = []
    for (aa, ab), (st, pf, Dd, cv, n) in table.items():
        sm = D.summarize(st, Dd); Q = D.market_ck(st, Dd, prod)
        pay.append(dict(base, action_A=D.act_label(aa, timing), action_B=D.act_label(ab, timing),
                        lineup_A="+".join(lin(aa)), lineup_B="+".join(lin(ab)), code=sm["code"], S=r4(sm["S"]), L=r4(sm["L"]),
                        small_share=r4(sm["small_share"]), Q_comp_kwh=round(Q, 2), premium_per_kwh=r4(D.premium(Q, P)),
                        profit_A=r4(pf.get("A") or 0), profit_B=r4(pf.get("B") or 0), converged=cv, iters=n,
                        **{f"{f}_{t}_{k}": (round(st[f][t][0], 2) if k == "price" else st[f][t][1]) if f in st and t in st[f] else ""
                           for f in ("A", "B") for t in ("S", "L") for k in ("price", "comp")}))
    _, (mla, (mst, mpf, mD, mcv, mn)) = D.solve_monopoly(P); msm = D.summarize(mst, mD); mQ = D.market_ck(mst, mD, prod)
    mono = dict(mono_lineup="+".join(mla), mono_code=msm["code"], mono_units=r4(msm["S"] + msm["L"]),
                mono_small_share=r4(msm["small_share"]), mono_Q=round(mQ, 2), mono_premium=r4(D.premium(mQ, P)), mono_converged=mcv)
    eq = []
    for aa, ab in eqs or [(None, None)]:
        row = dict(base, n_equilibria=len(eqs), action_A=D.act_label(aa, timing) if aa else "none",
                   action_B=D.act_label(ab, timing) if ab else "none")
        if aa:
            p = next(r for r in pay if r["action_A"] == row["action_A"] and r["action_B"] == row["action_B"])
            row.update({k: v for k, v in p.items() if k not in row}); row["units"] = r4(p["S"] + p["L"])
            row["eq_robust_selection"] = bool(D.solve_duopoly.robust[(aa, ab)])
            row["eq_reliable"] = bool(table[(aa, ab)][3] and all(table[(x, ab)][3] for x in A) and all(table[(aa, y)][3] for y in A))
        row.update(mono); eq.append(row)
    n_conv = sum(1 for r in pay if r["converged"])
    return eq, pay, n_conv, len(pay)

if __name__ == "__main__":
    mu = float(sys.argv[1]); timing = "commit" if "commit" in sys.argv else "joint"; t = time.time()
    tag = f"duopoly_scarcity{'_commit' if timing == 'commit' else ''}{'_' + CAL if CAL else ''}{f'_pb{PB}' if PB is not None else ''}_mu{mu}"
    ck_eq = Checkpoint(os.path.join(ROOT, "results", f"{tag}.csv"))
    ck_pay = Checkpoint(os.path.join(ROOT, "results", f"{tag}_payoffs.csv"))
    for name, cap, tau, K, g in CELLS:
        if ck_eq.done(name) and ck_pay.done(name): continue
        eq, pay, n_conv, n_all = solve_cell(mu, name, cap, tau, K, g, timing)
        ck_pay.save(name, pay); ck_eq.save(name, eq)
        print(f"mu={mu} {timing} {name}: {[(r['action_A'], r['action_B'], r.get('small_share'), r.get('eq_reliable')) for r in eq]} "
              f"conv {n_conv}/{n_all} ({time.time()-t:.0f}s)", flush=True)
    ck_pay.finish(); ck_eq.finish(); print("DONE", flush=True)
