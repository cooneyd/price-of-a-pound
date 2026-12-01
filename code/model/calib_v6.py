"""Calibration v6 (2026-11-25) = v5 with four changes (each a flag in the October draft):
 (1) product specs from the rebuilt MY2024 configuration file (build_bev_my2024.py): zS 4.518, RS 2.887, zL 6.174,
     RL 2.993; kWh per 100 label mi k(z) = 6.42 z - 2.2 (kwh_per_label_mile.py, clean unweighted fit);
 (2) GHG standards credits in both regimes for every seller: small 35.0 Mg, large 50.1 Mg (MY2024 BEV means,
     ghg_credit_gradient.py) at $40/Mg = $1.40k and $2.00k (no multiplier; MY2022 credits valued at MY2024 targets);
 (3) lease pass-through ell = 0.7 (Allcott et al. 2024: relative lease prices of excluded vehicles fell >= $5,000);
 (4) range-need segment removed (mR = 0): both products clear the 280-mile threshold, so it was inert.
 Untargeted R24 small-share check is now 0.71 (rebuilt file and EPA Trends agree).
--- v5 docstring follows ---
Calibration v5 (2026-10-09): v4 + competitive import fringe, two regimes.
R22 (MY2022): pb 0.13; domestic firms no credit (Tesla and GM, most domestic sales, had none); fringe (imports,
  assembled outside North America) gets the full pre-IRA credit ($7.5k, no MSRP cap, no sourcing rule).
R24 (MY2024): pb 0.10 (BNEF -24%); domestic 30D credit with sourcing (compliance premium delta, plentiful cells) and
  MSRP caps; fringe gets lease-route credit ell x $7.5k (45W; no pass-through requirement; ell = 0.5 baseline).
Fringe: one logit brand, products S and L priced at cost x 1.025 (tariff) + markup; markup level is YEAR-SPECIFIC
(import availability grew 2022 -> 2024; calibrated, not explained); gap = L markup - S markup.
TARGETS. R22: small share (all EVs) 0.86 [EPA Trends A2]; avg sticker price $61.4k [KBB Dec 2022]; domestic gross
margin 0.262 [Tesla FY2022 10-K]; import share 0.18 [KBB 2022 model sales x DOE N.A.-assembly list].
R24: import share 0.22 [KBB 2024 x plant locations]; small share of imports 0.80 [EPA MY2024, CAFE import code].
UNTARGETED R24 checks: small share 0.73 [EPA MY2024]; avg price $55.5k [KBB Dec 2024].
Stage 1 (this file, mode 'grid'): grid over (lam, mu, b0); for each point the R22 fringe markup is solved by
bisection to hit the import share; R22 loss on the other three moments.
usage: calib_v5.py grid <part> <nparts>   -> results/calib_v6_stage1.csv (appends; skips done points)"""
import os, sys, csv, time, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duopoly_v1 as D
SPECS = dict(zS=4.518, RS=2.887, zL=6.174, RL=2.993)
REG = {"S": 1.40, "L": 2.00}
ELL = 0.7
LEASE = 0.4   # 2026-11-28: lease share of EV acquisitions, 2023-24 (Experian: 9% Q4 2022, ~31% 2023, >50% Q4 2024)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T22 = dict(small=0.86, price=61.4, margin=0.262, imp=0.18); T24 = dict(imp=0.22, imp_small=0.80, small=0.71, price=55.5)
GAP0 = 1.8

def params(lam, mu, b0, regime, mS, gap, ell=ELL, reg=REG, lease=None):
    P = dict(D.BASE, **SPECS, lam=lam, mu=mu, b0=b0, theta_max=14.0, capS=80.0, k1=6.42, k0=-2.2, mR=0.0, reg_credit=dict(reg))
    if regime == "R22": P.update(pb=0.13, tau=0.0, fringe=dict(types=("S", "L"), markup={"S": mS, "L": mS + gap}, tariff=0.025, credit=7.5, cap=False))
    else:
        # 2026-11-28 (v6b): 45W has no MSRP cap, so the import lease credit is uncapped (was cap=True), and non-compliant
        # domestic vehicles get the lease route too: dom_lease = ell x lease share x tau (lease=None -> LEASE).
        lease = LEASE if lease is None else lease
        P.update(pb=0.10, tau=7.5, dom_lease=ell * lease * 7.5,
                 fringe=dict(types=("S", "L"), markup={"S": mS, "L": mS + gap}, tariff=0.025, credit=ell * 7.5, cap=False))
    return P

def moments(P):
    """All pure equilibria (mirror pairs collapsed) with their moments."""
    prod, table, eqs = D.solve_duopoly(P); _, sticker = D.fringe_state(prod, P); out = []; seen = set()
    for a, b in eqs:
        k = tuple(sorted(["+".join(a), "+".join(b)]))
        if k in seen: continue
        seen.add(k)
        st, pf, Dd, cv, n = table[(a, b)]; sm = D.summarize(st, Dd)
        dom_units = sm["S"] + sm["L"]; F_units = sm["S_F"] + sm["L_F"]
        dom_rev = sum(st[f][t][0] * Dd[f][t] for f in ("A", "B") if f in st for t in st[f])
        dom_cost = sum(prod[t]["c"] * Dd[f][t] for f in ("A", "B") if f in st for t in st[f])
        rev = dom_rev + sum(sticker[t] * Dd["F"][t] for t in sticker)
        out.append(dict(eq=f"{k[0]}|{k[1]}", code=sm["code"], small=sm["small_share_all"], dom_small=sm["small_share"],
                        imp=sm["import_share"], imp_small=sm["S_F"] / F_units if F_units else None,
                        price=rev / (dom_units + F_units), margin=(dom_rev - dom_cost) / dom_rev if dom_rev else None,
                        units=dom_units + F_units, robust=D.solve_duopoly.robust[(a, b)], conv=all(v[3] for v in table.values())))
    return out

def loss22(m):
    return ((m["small"] - T22["small"]) / 0.05) ** 2 + ((m["price"] - T22["price"]) / 3.0) ** 2 + ((m["margin"] - T22["margin"]) / 0.03) ** 2

def solve_markup(lam, mu, b0, regime, target_imp, gap, lo=-5.0, hi=40.0, tol=0.004, maxit=10, ell=ELL, guess=None):
    """Bisection on the fringe S markup for the import share (uses the first equilibrium; import share falls in m).
    guess: start from a bracket of +-4 around a previous solution, widening until it brackets the target."""
    cache = {}
    def f(m):
        if m not in cache: cache[m] = moments(params(lam, mu, b0, regime, m, gap, ell))
        r = cache[m]
        return (r[0]["imp"] if r else np.nan), r
    if guess is not None:
        lo2, hi2 = guess - 4.0, guess + 4.0
        for _ in range(4):
            a, _ = f(lo2); b, _ = f(hi2)
            if a >= target_imp >= b: lo, hi = lo2, hi2; break
            if a < target_imp: lo2 -= 8.0
            if b > target_imp: hi2 += 8.0
    flo, _ = f(lo); fhi, _ = f(hi)
    if not (flo >= target_imp >= fhi): return (lo if abs(flo - target_imp) < abs(fhi - target_imp) else hi), cache[lo if abs(flo - target_imp) < abs(fhi - target_imp) else hi], False
    for _ in range(maxit):
        mid = 0.5 * (lo + hi); fm, r = f(mid)
        if np.isnan(fm): break
        if abs(fm - target_imp) < tol: return mid, r, True
        if fm > target_imp: lo = mid
        else: hi = mid
    mid = 0.5 * (lo + hi); fm, r = f(mid)
    return mid, r, abs(fm - target_imp) < 2 * tol

def _main():
    mode = sys.argv[1]
    if mode == "grid":
        part, nparts = int(sys.argv[2]), int(sys.argv[3])
        OUT = os.path.join(ROOT, "results", "calib_v6_stage1.csv")
        done = set()
        if os.path.exists(OUT):
            with open(OUT, newline="") as fh: done = {(float(r["lam"]), float(r["mu"]), float(r["b0"])) for r in csv.DictReader(fh)}
        # 2026-10-09: first grid (lam 0.30-0.40, mu 6-10, b0 18-22) showed lam 0.30 all-small and margins 17-22% at
        # mu 6-8, prices $53-57k: retargeted to higher mu and b0, lam from 0.34 up (4 points of the first grid kept).
        # Second retarget: lam 0.34 -> all-small, 0.36 -> ~56% (S+L|S+L); the intermediate regime lies in between.
        grid = list(itertools.product([0.336, 0.33, 0.325, 0.32, 0.31, 0.30, 0.29, 0.28, 0.298, 0.296, 0.294, 0.292], [11.0], [19.0]))
        # v6: S+L|S+L (61%) at 0.30 jumps to S|S (100%) at 0.29; the S|S+L regime, if any, lies between.
        # 2026-11-25 v6: lam 0.336 already gave S+L|S+L (52% small): the standards gradient favors L, so the grid moves down.
        keys = ["lam", "mu", "b0", "mS22", "hit", "n_eq", "eq", "code", "small", "dom_small", "imp", "imp_small", "price", "margin", "units", "robust", "conv", "loss22"]
        prev = {}
        if os.path.exists(OUT):
            with open(OUT, newline="") as fh:
                for r in csv.DictReader(fh): prev[float(r["mu"])] = float(r["mS22"])
        for i, (lam, mu, b0) in enumerate(grid):
            if i % nparts != part or (lam, mu, b0) in done: continue
            t = time.time(); m, res, hit = solve_markup(lam, mu, b0, "R22", T22["imp"], GAP0, guess=prev.get(mu, 20.0)); prev[mu] = m
            rows = [dict(lam=lam, mu=mu, b0=b0, mS22=round(m, 3), hit=hit, n_eq=len(res), **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()},
                         loss22=round(loss22(r), 3)) for r in res] or [dict(lam=lam, mu=mu, b0=b0, mS22=round(m, 3), hit=hit, n_eq=0, eq="none")]
            new = not os.path.exists(OUT)
            with open(OUT, "a", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
                if new: w.writeheader()
                w.writerows(rows)
            print(f"[{part}] lam {lam} mu {mu} b0 {b0}: m {m:.2f} hit {hit} " + "; ".join(f"{r['eq']} small {r['small']:.2f} price {r['price']:.1f} margin {r['margin']:.3f} imp {r['imp']:.2f} loss {loss22(r):.1f}" for r in res) + f" ({time.time()-t:.0f}s)", flush=True)
        print("DONE", flush=True)

def stage2(lam, mu, b0, gaps=(0.5, 1.0, 1.5, 2.0, 2.5, 3.0), ell=ELL, log=print):
    """R24: for each gap, solve the 2024 fringe S markup for import share 0.22; record the small share of imports.
    Returns rows; the caller picks the gap whose import small share is closest to 0.80 (interpolating if needed)."""
    rows, guess = [], 15.0
    for gap in gaps:
        m, res, hit = solve_markup(lam, mu, b0, "R24", T24["imp"], gap, ell=ell, guess=guess); guess = m
        for r in res: rows.append(dict(lam=lam, mu=mu, b0=b0, gap=gap, mS24=round(m, 3), hit=hit, ell=ell, **r))
        log(f"stage2 lam {lam} mu {mu} b0 {b0} gap {gap}: m24 {m:.2f} hit {hit} " + "; ".join(
            f"{r['eq']} imp {r['imp']:.3f} imp_small {r['imp_small']:.3f} small {r['small']:.3f} price {r['price']:.1f}" for r in res))
    return rows

def _stage2_main():
    lam, mu, b0 = map(float, sys.argv[2:5])
    gaps = tuple(float(x) for x in sys.argv[5].split(",")) if len(sys.argv) > 5 else (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)
    OUT = os.path.join(ROOT, "results", "calib_v6b_stage2.csv")
    rows = stage2(lam, mu, b0, gaps=gaps, log=lambda x: print(x, flush=True))
    keys = list(rows[0].keys()) if rows else []
    new = not os.path.exists(OUT)
    with open(OUT, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        if new: w.writeheader()
        w.writerows(rows)
    print("DONE", flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "stage2": _stage2_main()
    else: _main()
