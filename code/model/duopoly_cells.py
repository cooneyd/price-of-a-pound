"""Run duopoly_v1 over the finding cells for one brand-preference scale mu.
usage: duopoly_cells.py <mu> [plentiful] [--fresh] [--outdir DIR] [--only CELL[,CELL]]
  -> DIR/duopoly_mu<mu>[_plentiful]_equilibria.csv and _payoffs.csv   (DIR defaults to results/)
'plentiful' runs only no-policy and K=inf cells. Resumable: rows are appended as each cell finishes (payoffs first,
then equilibria), and a rerun skips cells already in the equilibria file; payoff rows of a half-written cell are
dropped on restart. --fresh deletes both files and starts over. --only restricts to the named cells.
NOTE (2026-10-08): with a hard compliant-capacity cap (finite K), duopoly price competition can cycle (Edgeworth-type,
firms alternating compliant-high / non-compliant-low prices); those cells have no pure-strategy price equilibrium in
this formulation and must not be reported. Use 'plentiful' until scarcity is modeled as a compliant-cell price.
Cells: lam=0.5 (sigma 0.752), SUV cap {65,70,75,80} x K {inf,25,12}, plus no policy (tau=0).
For each cell: all pure-strategy Nash equilibria of the 3x3 lineup game (stage 1), and a single-firm benchmark
under the same brand-logit demand (no rival, full K). K is market total; each duopolist gets K/2."""
import os, sys, csv, time, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duopoly_v1 as D
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
args = sys.argv[1:]
def opt(name):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
fresh = "--fresh" in args
if fresh: args.remove("--fresh")
OUT = opt("--outdir") or os.path.join(ROOT, "results"); only = opt("--only")
mu = float(args[0]); plentiful = len(args) > 1 and args[1] == "plentiful"
cells = [("no policy", 80.0, np.inf, 0.0)] + [(f"cap{int(c)}_K{'inf' if not np.isfinite(K) else int(K)}", c, K, 7.5)
                                              for c in (65.0, 70.0, 75.0, 80.0) for K in (np.inf, 25, 12)]
if plentiful: cells = [c for c in cells if not np.isfinite(c[2])]
if only: cells = [c for c in cells if c[0] in only.split(",")]
tag = f"duopoly_mu{mu}" + ("_plentiful" if plentiful else "")
def append(fname, rows):
    path = os.path.join(OUT, fname); new = not os.path.exists(path)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(path, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        if new: w.writeheader()
        w.writerows(rows)
EQ, PAY = os.path.join(OUT, f"{tag}_equilibria.csv"), os.path.join(OUT, f"{tag}_payoffs.csv")
os.makedirs(OUT, exist_ok=True)
if fresh:
    for f_ in (EQ, PAY):
        if os.path.exists(f_): os.remove(f_)
done = set()
if os.path.exists(EQ):
    with open(EQ, newline="") as fh: done = {r["cell"] for r in csv.DictReader(fh)}
if os.path.exists(PAY):                       # drop payoff rows from a cell interrupted before its equilibria row
    with open(PAY, newline="") as fh:
        rd = csv.DictReader(fh); hdr = rd.fieldnames; keep = [r for r in rd if r["cell"] in done]
    with open(PAY, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=hdr); w.writeheader(); w.writerows(keep)
if done: print(f"resuming: {len(done)} cells already done: {sorted(done)}", flush=True)
cells = [c for c in cells if c[0] not in done]
t0 = time.time()
PRICE_KEYS = [f"{f}_{t}_{k}" for f in ("A", "B") for t in ("S", "L") for k in ("price", "comp")]
for name, cap, K, tau in cells:
    eq_rows, pay_rows = [], []
    P = dict(D.BASE, mu=mu, capL=cap, K=K, tau=tau)
    prod, table, eqs = D.solve_duopoly(P)
    for (la, lb), (st, pf, Dd, cv, n) in table.items():
        sm = D.summarize(st, Dd)
        pay_rows.append(dict(mu=mu, cell=name, lineup_A="+".join(la), lineup_B="+".join(lb), profit_A=round(pf.get("A") or 0, 4),
                             profit_B=round(pf.get("B") or 0, 4), code=sm["code"], S=round(sm["S"], 4), L=round(sm["L"], 4),
                             small_share=round(sm["small_share"], 4) if sm["small_share"] is not None else None, converged=cv, iters=n,
                             **{f"{f}_{t}_{k}": (round(st[f][t][0], 2) if k == "price" else st[f][t][1]) if f in st and t in st[f] else ""
                                for f in ("A", "B") for t in ("S", "L") for k in ("price", "comp")}))
    _, (mla, (mst, mpf, mD, mcv, mn)) = D.solve_monopoly(P); msm = D.summarize(mst, mD)
    for la, lb in eqs or [(None, None)]:
        row = dict(mu=mu, cell=name, n_equilibria=len(eqs), lineup_A="+".join(la) if la else "none", lineup_B="+".join(lb) if lb else "none")
        if la:
            st, pf, Dd, cv, n = table[(la, lb)]; sm = D.summarize(st, Dd)
            row.update(code=sm["code"], S=round(sm["S"], 4), L=round(sm["L"], 4), units=round(sm["S"] + sm["L"], 4),
                       small_share=round(sm["small_share"], 4) if sm["small_share"] is not None else None,
                       profit_A=round(pf["A"], 4), profit_B=round(pf["B"], 4), converged=cv)
        row.update(mono_lineup="+".join(mla), mono_code=msm["code"], mono_units=round(msm["S"] + msm["L"], 4),
                   mono_small_share=round(msm["small_share"], 4) if msm["small_share"] is not None else None)
        eq_rows.append(row)
        if la: row.update({k: next(r for r in pay_rows if r["lineup_A"] == "+".join(la) and r["lineup_B"] == "+".join(lb))[k] for k in PRICE_KEYS})
    append(f"{tag}_payoffs.csv", pay_rows); append(f"{tag}_equilibria.csv", eq_rows)
    print(f"mu={mu} {name}: {len(eqs)} equilibria {[('+'.join(a), '+'.join(b)) for a, b in eqs]} ({time.time()-t0:.0f}s)", flush=True)
print("DONE", flush=True)
