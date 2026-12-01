"""Robustness checks for rebuild_v1.py: all compliance configurations, grid refinement, parameter sensitivity."""
import os, sys, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rebuild_v1 as M
def all_configs(P, n=260):
    prod = M.setup(P); out = []
    menu = ("S", "L")
    for comp in itertools.product((0, 1), repeat=2):
        cmap = dict(zip(menu, comp))
        g = [np.linspace(prod[j]["c"], prod[j]["c"] + 60, n) for j in menu]
        PS, PL = np.meshgrid(*g, indexing="ij"); price = {"S": PS, "L": PL}
        eff = {j: price[j] - (P["tau"] if cmap[j] else 0) for j in menu}
        valid = np.ones_like(PS, dtype=bool)
        for j in menu:
            if cmap[j]: valid &= price[j] <= prod[j]["cap"]
        D = M.demand(menu, eff, prod, P)
        prof = sum((price[j] - prod[j]["c"] - (P["delta"] * prod[j]["kwh"] if cmap[j] else 0)) * D[j] for j in menu)
        ck = sum(prod[j]["kwh"] * D[j] for j in menu if cmap[j]) if any(comp) else 0 * prof
        prof = np.where(valid & (ck <= P["K"]), prof, -np.inf); i = np.unravel_index(np.argmax(prof), prof.shape)
        out.append(("".join(j if cmap[j] else j.lower() for j in menu), float(prof[i]),
                    {j: round(float(D[j][i]), 3) for j in menu}, {j: round(float(price[j][i]), 1) for j in menu}))
    return out
print("All S+L compliance configurations (UPPER = compliant):")
for K in (np.inf, 25, 15):
    print(f" K={K}:", "; ".join(f"{c} pi={p:.3f} D={d} p={pr}" for c, p, d, pr in all_configs(dict(M.BASE, K=K))))
print("\nGrid refinement (gain from adding S):")
for n in (180, 260, 400):
    row = []
    for K in (np.inf, 25, 15):
        _, b = M.solve(dict(M.BASE, K=K), n=n); row.append(b["S+L"]["profit"] - b["L"]["profit"])
    print(f" n={n}: K=inf {row[0]:.3f}  K=25 {row[1]:.3f}  K=15 {row[2]:.3f}")
def outcome(P):
    _, b = M.solve(P, n=220); r = b["S+L"]
    comp = "".join(j if r["comp"][j] else j.lower() for j in r["menu"])
    return f"{comp} S={r['D']['S']:.2f} L={r['D']['L']:.2f}"
print("\nSensitivity (S+L menu outcome at K = inf / 25 / 15):")
for name, vals in (("lam", (0.0, 0.5, 1.0)), ("a", (1.0, 2.0, 3.0)), ("pb", (0.10, 0.13, 0.16)),
                   ("delta", (0.0, 0.02, 0.05)), ("mR", (0.0, 0.3, 0.5)), ("capL", (80.0, 65.0))):
    for v in vals:
        print(f" {name}={v}: " + " | ".join(outcome(dict(M.BASE, **{name: v}, K=K)) for K in (np.inf, 25, 15)))
