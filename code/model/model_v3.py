"""Model v3 (2026-10-07). Same economics as rebuild_v1, plus:
 - exact, vectorized demand for any number of vertically differentiated products (upper envelope of utility lines);
 - vectorized starting grid + SLSQP polish (fast enough for full maps in one call);
 - optional quality NORMALIZATION: q_L held at qL_ref so lam changes only q_S/q_L (= sigma in the audit formula);
 - optional stripped large-EV trim 'B' that can be priced under the cap. trim_mode="flat": same pack as L,
   quality q_L - dq, cost c_L - dc (arbitrary). trim_mode="pack": standard-range variant, same body, range
   rb_ratio * R_L; quality, kWh, cost and range-need feasibility all follow from the model (rb_ratio median 0.77 in
   EPA 2024 same-body pairs).
ILLUSTRATIVE parameters except the energy relation (2024 EPA data). Units as in rebuild_v1.
"""
import itertools, warnings, numpy as np
from scipy.optimize import minimize
warnings.filterwarnings("ignore")
BASE = dict(zS=4.2, RS=2.6, zL=6.5, RL=3.0, capS=55.0, capL=80.0, lam=0.5, pb=0.13, b0=18.0, b1=3.0,
            theta_max=14.0, a=2.0, mR=0.3, Rbar=2.8, tau=7.5, delta=0.02, K=np.inf,
            normalize=False, qL_ref=6.25, trim=False, dq=0.3, dc=2.0, trim_mode="flat", rb_ratio=0.77)

def setup(P):
    k = lambda z: P.get("k1", 6.39) * z + P.get("k0", -2.0)   # 2026-11-25: parametrized (v6 uses the rebuilt-data fit)
    raw = {j: P["R" + j] + P["lam"] * P["z" + j] for j in ("S", "L")}
    scale = P["qL_ref"] / raw["L"] if P["normalize"] else 1.0
    prod = {}
    for j in ("S", "L"):
        z, R = P["z" + j], P["R" + j]; kwh = k(z) * R
        prod[j] = dict(q=raw[j] * scale, kwh=kwh, c=P["b0"] + P["b1"] * z + P["pb"] * kwh, cap=P["cap" + j], R=R)
    if P["trim"] and P["trim_mode"] == "flat":     # arbitrary trim: same pack, quality -dq, cost -dc
        prod["B"] = dict(prod["L"], q=prod["L"]["q"] - P["dq"], c=prod["L"]["c"] - P["dc"])
    elif P["trim"] and P["trim_mode"] == "pack":   # standard-range trim: same body as L, range = rb_ratio * R_L
        zL, RB = P["zL"], P["rb_ratio"] * P["RL"]; kwhB = k(zL) * RB   # (2026-10-08) pack and range scale together,
        prod["B"] = dict(q=(RB + P["lam"] * zL) * scale, kwh=kwhB,      # as in EPA 2024 same-body pairs
                         c=P["b0"] + P["b1"] * zL + P["pb"] * kwhB, cap=P["capL"], R=RB)
    return prod

def G(t, P):
    return np.clip(t / P["theta_max"], 0, 1) ** P["a"]

def demand(menu, eff, prod, P):
    """Exact demand. eff[j]: arrays (same shape). Returns {j: array}. Each segment buys the utility-maximizing
    feasible product or nothing; computed from the breakpoints of the upper envelope of theta*q_j - e_j."""
    shape = np.shape(eff[menu[0]]); D = {j: np.zeros(shape) for j in menu}
    for share, feas in ((1 - P["mR"], list(menu)), (P["mR"], [j for j in menu if prod[j]["R"] >= P["Rbar"]])):
        if not feas or share == 0: continue
        q = np.array([0.0] + [prod[j]["q"] for j in feas])                                  # option 0 = outside
        e = np.stack([np.zeros(shape)] + [np.asarray(eff[j], float) * np.ones(shape) for j in feas], axis=-1)
        bps = [np.zeros(shape), np.full(shape, P["theta_max"])]
        for i, j in itertools.combinations(range(len(q)), 2):
            if q[j] != q[i]: bps.append(np.clip((e[..., j] - e[..., i]) / (q[j] - q[i]), 0, P["theta_max"]))
        b = np.sort(np.stack(bps, axis=-1), axis=-1)
        lo, hi = b[..., :-1], b[..., 1:]; mid = 0.5 * (lo + hi)
        u = mid[..., None] * q - e[..., None, :]                                              # (..., intervals, options)
        choice = np.argmax(u, axis=-1); w = G(hi, P) - G(lo, P)
        for n, j in enumerate(feas, start=1):
            D[j] = D[j] + share * np.sum(np.where(choice == n, w, 0.0), axis=-1)
    return D

def _eval(prices, menu, cmap, prod, P):
    eff = {j: prices[j] - (P["tau"] if cmap[j] else 0.0) for j in menu}
    D = demand(menu, eff, prod, P)
    prof = sum((prices[j] - prod[j]["c"] - (P["delta"] * prod[j]["kwh"] if cmap[j] else 0.0)) * D[j] for j in menu)
    ck = sum(prod[j]["kwh"] * D[j] for j in menu if cmap[j]) if any(cmap.values()) else np.zeros(np.shape(prof))
    return prof, ck, D

def optimize(P, menu, cmap, prod, ngrid=None, nstarts=12, extra_starts=()):
    ngrid = ngrid or {1: 400, 2: 140, 3: 64}[len(menu)]
    lo = np.array([prod[j]["c"] for j in menu])
    hi = np.array([min(prod[j]["cap"], prod[j]["c"] + 80) if cmap[j] else prod[j]["c"] + 80 for j in menu])
    if np.any(hi < lo): return None
    mesh = np.meshgrid(*[np.linspace(l, h, ngrid) for l, h in zip(lo, hi)], indexing="ij")
    prof, ck, _ = _eval(dict(zip(menu, mesh)), menu, cmap, prod, P)
    prof = np.where(ck <= P["K"] + 1e-9, prof, -np.inf).ravel()
    if not np.isfinite(prof.max()): return None
    top = np.argsort(-prof)[:nstarts]; starts = [np.array([m.ravel()[i] for m in mesh]) for i in top]
    # Corner starts (added after a monotonicity check failed): compliant products are often priced exactly at
    # their MSRP cap, a corner the grid rarely hits. Pin each subset of compliant products at its cap.
    capped = [i for i, j in enumerate(menu) if cmap[j] and hi[i] == prod[j]["cap"]]
    for rsub in range(1, len(capped) + 1):
        for sub in itertools.combinations(capped, rsub):
            fixed = np.array(sub)
            free = [i for i in range(len(menu)) if i not in sub]
            if not free:
                starts.append(hi.copy()); continue
            sl = tuple(slice(None) if i in free else -1 for i in range(len(menu)))
            sub_prof = prof.reshape(mesh[0].shape)[sl]
            if not np.isfinite(sub_prof.max()): continue
            idx = np.unravel_index(np.argmax(sub_prof), sub_prof.shape); x = hi.copy()
            for n, i in enumerate(free): x[i] = np.linspace(lo[i], hi[i], ngrid)[idx[n]]
            starts.append(x)
    for x in extra_starts:                       # warm starts (e.g. neighbouring map cell), clipped to bounds
        starts.append(np.clip(np.asarray(x, float), lo, hi))
    f = lambda x: _eval(dict(zip(menu, x)), menu, cmap, prod, P)
    best_x, best_p = starts[0], float(prof[top[0]])
    cons = [] if not np.isfinite(P["K"]) else [{"type": "ineq", "fun": lambda x: P["K"] - float(f(x)[1])}]
    for x0 in starts:
        r = minimize(lambda x: -float(f(x)[0]), x0, method="SLSQP", bounds=list(zip(lo, hi)), constraints=cons,
                     options={"ftol": 1e-10, "maxiter": 300})
        pr, c, _ = f(r.x)
        if float(c) <= P["K"] + 1e-6 and float(pr) > best_p: best_x, best_p = r.x, float(pr)
    pr, c, D = f(best_x)
    return dict(menu=menu, comp=cmap, profit=float(pr), p=dict(zip(menu, map(float, best_x))),
                D={j: float(D[j]) for j in menu}, ckwh=float(c))

def solve(P, menus=None, warm=None):
    """warm: optional {menu_key: {comp_code: prices}} from a neighbouring solve, used as extra starting points."""
    prod = setup(P); best = {}; allres = {}
    menus = menus or ([("S",), ("L",), ("S", "L")] + ([("S", "L", "B")] if P["trim"] else []))
    for menu in menus:
        for comp in itertools.product((0, 1), repeat=len(menu)):
            key = "+".join(menu); cmap = dict(zip(menu, comp)); cc = "".join(j if cmap[j] else j.lower() for j in menu)
            ws = []
            if warm and key in warm and cc in warm[key]: ws = [[warm[key][cc][j] for j in menu]]
            r = optimize(P, menu, cmap, prod, extra_starts=ws)
            if r: allres.setdefault(key, {})[cc] = r["p"]
            if r and (key not in best or r["profit"] > best[key]["profit"]): best[key] = r
    solve.last_all = allres                      # per-configuration prices, for warm-starting neighbours
    return prod, best

def code(r):
    return "".join(j if r["comp"][j] else j.lower() for j in r["menu"])

if __name__ == "__main__":
    import time, sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import solve_v2 as V2
    print("Check 1: v3 (normalize off, trim off) vs v2 optimizer, S+L menu")
    for label, kw in (("no policy", dict(tau=0.0)), ("no scarcity", {}), ("K=25", dict(K=25)), ("K=15", dict(K=15)),
                      ("K=8", dict(K=8)), ("capL=65", dict(capL=65.0)), ("lam=0.3,K=18", dict(lam=0.3, K=18))):
        t = time.time(); _, b3 = solve(dict(BASE, **kw)); t3 = time.time() - t
        _, b2 = V2.solve(dict(V2.BASE, **kw)); r3, r2 = b3["S+L"], b2["S+L"]
        print(f" {label:13s} v2 {r2['profit']:.4f} [{V2.code(r2)}] | v3 {r3['profit']:.4f} [{code(r3)}] "
              f"S={r3['D']['S']:.3f} L={r3['D']['L']:.3f}  diff {r3['profit']-r2['profit']:+.4f}  ({t3:.1f}s)")
    print("\nCheck 2: normalization at lam=0.5 is the identity (q_L raw = 6.25)")
    p0, p1 = setup(BASE), setup(dict(BASE, normalize=True)); print("  q:", {j: round(p0[j]['q'], 4) for j in p0}, {j: round(p1[j]['q'], 4) for j in p1})
    print("\nCheck 3: trim option can only weakly raise profit (S+L+B >= S+L)")
    for kw in ({}, dict(K=25)):
        _, b = solve(dict(BASE, trim=True, **kw))
        print(f"  {kw or 'no scarcity'}: S+L {b['S+L']['profit']:.4f} | S+L+B {b['S+L+B']['profit']:.4f} [{code(b['S+L+B'])}] D={ {j: round(v,3) for j,v in b['S+L+B']['D'].items()} }")
