"""Optimizer-based solver for the rebuild_v1 model (same primitives: setup(), demand(), BASE).
For each menu and compliance configuration: coarse grid for starting points, then SLSQP from the best few,
keeping the best feasible result (never worse than the grid). MSRP caps are price bounds for compliant products;
compliant-kWh scarcity K is an inequality constraint.
"""
import os, sys, itertools, warnings, numpy as np
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rebuild_v1 import BASE, setup, demand
warnings.filterwarnings("ignore")

def _parts(x, menu, cmap, prod, P):
    price = dict(zip(menu, x))
    eff = {j: price[j] - (P["tau"] if cmap[j] else 0.0) for j in menu}
    D = demand(menu, eff, prod, P); D = {j: float(np.asarray(D[j])) for j in menu}
    prof = sum((price[j] - prod[j]["c"] - (P["delta"] * prod[j]["kwh"] if cmap[j] else 0.0)) * D[j] for j in menu)
    ck = sum(prod[j]["kwh"] * D[j] for j in menu if cmap[j])
    return prof, ck, D

def optimize(P, menu, cmap, prod=None, ngrid=140, nstarts=8):
    prod = prod or setup(P)
    lo = [prod[j]["c"] for j in menu]
    hi = [min(prod[j]["cap"], prod[j]["c"] + 80) if cmap[j] else prod[j]["c"] + 80 for j in menu]
    if any(h < l for l, h in zip(lo, hi)): return None
    grids = [np.linspace(l, h, ngrid) for l, h in zip(lo, hi)]
    cands = []
    for x in itertools.product(*grids):
        pr, ck, _ = _parts(x, menu, cmap, prod, P)
        if ck <= P["K"] + 1e-9: cands.append((pr, x))
    if not cands: return None
    cands.sort(key=lambda t: -t[0]); best = (cands[0][0], np.array(cands[0][1]))
    cons = [] if not np.isfinite(P["K"]) else [{"type": "ineq", "fun": lambda x: P["K"] - _parts(x, menu, cmap, prod, P)[1]}]
    for _, x0 in cands[:nstarts]:
        r = minimize(lambda x: -_parts(x, menu, cmap, prod, P)[0], np.array(x0), method="SLSQP",
                     bounds=list(zip(lo, hi)), constraints=cons, options={"ftol": 1e-10, "maxiter": 300})
        pr, ck, _ = _parts(r.x, menu, cmap, prod, P)
        if ck <= P["K"] + 1e-6 and pr > best[0]: best = (pr, r.x)
    pr, ck, D = _parts(best[1], menu, cmap, prod, P)
    return dict(menu=menu, comp=cmap, profit=pr, p=dict(zip(menu, map(float, best[1]))), D=D, ckwh=ck)

def solve(P):
    prod = setup(P); best = {}
    for menu in (("S",), ("L",), ("S", "L")):
        for comp in itertools.product((0, 1), repeat=len(menu)):
            r = optimize(P, menu, dict(zip(menu, comp)), prod)
            if r and (("+".join(menu)) not in best or r["profit"] > best["+".join(menu)]["profit"]): best["+".join(menu)] = r
    return prod, best

def code(r):
    return "".join(j if r["comp"][j] else j.lower() for j in r["menu"])

if __name__ == "__main__":
    import rebuild_v1 as V1
    print("Verification vs rebuild_v1 grid (S+L menu): optimizer profit should be >= grid profit")
    for label, P in (("A no policy", dict(BASE, tau=0.0)), ("B no scarcity", BASE), ("K=25", dict(BASE, K=25)),
                     ("K=15", dict(BASE, K=15)), ("K=8", dict(BASE, K=8)), ("capL=65", dict(BASE, capL=65.0))):
        _, g = V1.solve(P, n=260); _, o = solve(P)
        gr, orr = g["S+L"], o["S+L"]
        print(f" {label:14s} grid {gr['profit']:.4f} [{''.join(j if gr['comp'][j] else j.lower() for j in gr['menu'])}] | "
              f"opt {orr['profit']:.4f} [{code(orr)}] S={orr['D']['S']:.3f}@{orr['p']['S']:.2f} L={orr['D']['L']:.3f}@{orr['p']['L']:.2f}"
              f" | L-only opt {o['L']['profit']:.4f}")
