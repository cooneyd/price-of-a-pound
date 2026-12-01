"""Rebuild v1 (2026-10-07): multiproduct monopolist, small (S) and large (L) BEV, sourcing-rule subsidy with
scarce compliant battery capacity. ILLUSTRATIVE parameters except the energy relation (2024 EPA data).
Units: money in $1,000; size z in 1,000 lb; label range R in 100 mi; kWh absolute; market mass = 1 consumer.
Consumers: theta ~ theta_max * Beta(a,1) (a>1: density rising, i.e. weighted toward high willingness to pay).
Utility: theta * q_j - effective price, q_j = R_j + lam * z_j. Outside option 0.
Range-needy share mR can only buy products with R_j >= Rbar (feasibility, in label miles).
Unit cost: body(z) + p_b * kWh_j (+ delta * kWh_j if compliant), kWh_j = k(z_j) * R_j, k(z) = 6.39 z - 2
  (usable kWh per 100 label mi; slope from data/processed/kwh_per_label_mile.csv, clean unweighted fit).
Sourcing rule: compliant product's buyers get credit tau if price <= cap_j; firm pays compliance premium delta/kWh;
total compliant kWh sold <= K (scarcity). Firm chooses menu, compliance per product, and prices (grid search).
"""
import itertools, numpy as np
BASE = dict(zS=4.2, RS=2.6, zL=6.5, RL=3.0, capS=55.0, capL=80.0, lam=0.5, pb=0.13, b0=18.0, b1=3.0,
            theta_max=14.0, a=2.0, mR=0.3, Rbar=2.8, tau=7.5, delta=0.02, K=np.inf)
def setup(P):
    k = lambda z: 6.39 * z - 2.0
    prod = {}
    for j in ("S", "L"):
        z, R = P["z" + j], P["R" + j]; kwh = k(z) * R
        prod[j] = dict(q=R + P["lam"] * z, kwh=kwh, c=P["b0"] + P["b1"] * z + P["pb"] * kwh, cap=P["cap" + j], R=R)
    return prod
def G(t, P):  # CDF of theta
    return np.clip(t / P["theta_max"], 0, 1) ** P["a"]
def demand(menu, eff, prod, P):
    """eff: effective prices; returns dict of quantities (arrays broadcastable)."""
    D = {j: 0.0 for j in menu}
    for seg_share, feasible in ((1 - P["mR"], set(menu)), (P["mR"], {j for j in menu if prod[j]["R"] >= P["Rbar"]})):
        if not feasible: continue
        if feasible == {"S", "L"}:
            qS, qL = prod["S"]["q"], prod["L"]["q"]; eS, eL = eff["S"], eff["L"]
            t1 = eS / qS; t2 = (eL - eS) / (qL - qS); ok = t2 > t1
            DS = np.where(ok, G(t2, P) - G(t1, P), 0.0)
            DL = np.where(ok, 1 - G(t2, P), 1 - G(eL / qL, P))
            D["S"] = D["S"] + seg_share * DS; D["L"] = D["L"] + seg_share * DL
        else:
            (j,) = feasible; D[j] = D[j] + seg_share * (1 - G(eff[j] / prod[j]["q"], P))
    return D
def solve(P, n=260):
    prod = setup(P); best = {}
    for menu in (("S",), ("L",), ("S", "L")):
        for comp in itertools.product((0, 1), repeat=len(menu)):
            cmap = dict(zip(menu, comp))
            grids = [np.linspace(prod[j]["c"], prod[j]["c"] + 60, n) for j in menu]
            mesh = np.meshgrid(*grids, indexing="ij"); price = dict(zip(menu, mesh))
            eff = {j: price[j] - (P["tau"] if (cmap[j] and True) else 0) for j in menu}
            valid = np.ones_like(mesh[0], dtype=bool)
            for j in menu:
                if cmap[j]: valid &= price[j] <= prod[j]["cap"]
            D = demand(menu, eff, prod, P)
            profit = sum((price[j] - prod[j]["c"] - (P["delta"] * prod[j]["kwh"] if cmap[j] else 0)) * D[j] for j in menu)
            ckwh = sum(prod[j]["kwh"] * D[j] for j in menu if cmap[j]) if any(comp) else 0 * profit
            valid &= ckwh <= P["K"]
            profit = np.where(valid, profit, -np.inf)
            i = np.unravel_index(np.argmax(profit), profit.shape)
            if not np.isfinite(profit[i]): continue
            res = dict(menu=menu, comp=cmap, profit=float(profit[i]), p={j: float(price[j][i]) for j in menu},
                       D={j: float(np.asarray(D[j])[i] if np.ndim(D[j]) else D[j]) for j in menu}, ckwh=float(np.asarray(ckwh)[i]) if np.ndim(ckwh) else 0.0)
            key = "+".join(menu)
            if key not in best or res["profit"] > best[key]["profit"]: best[key] = res
    return prod, best
def report(P, label):
    prod, best = solve(P)
    s = f"{label:34s}"
    for key in ("L", "S", "S+L"):
        r = best.get(key)
        if not r: s += f" | {key}: infeasible"; continue
        comp = "".join(j if r["comp"][j] else j.lower() for j in r["menu"])
        q = " ".join(f"{j}={r['D'][j]:.3f}@{r['p'][j]:.1f}" for j in r["menu"])
        s += f" | {key}: pi={r['profit']:.3f} [{comp}] {q}"
    gainS = best["S+L"]["profit"] - best["L"]["profit"] if "S+L" in best and "L" in best else float("nan")
    print(s + f" | gain from adding S = {gainS:.3f}")
    return prod, best
if __name__ == "__main__":
    prod = setup(BASE)
    for j, v in prod.items(): print(f"{j}: q={v['q']:.2f} kWh={v['kwh']:.1f} unit cost=${v['c']:.1f}k cap=${v['cap']:.0f}k")
    print("Notation: [..] compliance, UPPER = compliant, lower = not. D@p = quantity @ price ($k).\n")
    report(dict(BASE, tau=0.0), "A. no sourcing-rule subsidy")
    report(BASE, "B. subsidy, no scarcity")
    for K in (40, 25, 15, 8, 3):
        report(dict(BASE, K=K), f"C. subsidy, compliant kWh cap K={K}")
