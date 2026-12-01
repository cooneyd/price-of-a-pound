"""Calibration v4 (2026-10-09). Product specs from data; two demand parameters fitted to no-policy moments.
DATA-BASED (EPA MY2024 model-type file, production-weighted; data/processed/bev_my2024_model_types.csv):
  small = inertia weight class <= 5,000 lb (73% of BEV units), large = >= 5,500 lb.
  zS 4.525, RS 2.88 (288 label mi); zL 6.212, RL 2.97 (297 label mi). kWh = k(z) R as before.
MOMENTS (no-policy approximation = MY2022: Tesla and GM, the bulk of sales, had no 30D credit; others had the
uncapped pre-IRA credit):
  M1 small share of BEV units 0.86 (EPA Trends A2, MY2022, classes <= 5,000 lb; data/processed).
  M2 average EV transaction price $61.4k (Kelley Blue Book, Dec 2022, $61,448).
FITTED: lam (size taste; sets sigma) and theta_max (WTP scale). Everything else as BASE (illustrative).
usage: calib_v4.py <mu> <lam,lam,..> <theta_max,theta_max,..> [b0]  -> appends results/calib_v4_grid.csv (skips done)."""
import os, sys, csv, time, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duopoly_v1 as D
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPECS = dict(zS=4.525, RS=2.88, zL=6.212, RL=2.97)
TARGET = dict(small_share=0.86, avg_price=61.4, margin=0.262)   # margin: Tesla FY2022 10-K, automotive sales
# (67,210) vs cost of automotive sales (49,599), $M; Tesla was > 65% of EV sales (KBB Dec 2022).
# Calibrations (2026-10-09). Pure-strategy lineup equilibria jump between regimes as lam moves (mu 8: S|S 100% small
# for lam <= 0.338; S|S+L 75-76% for 0.342-0.345; S+L|S+L ~51% at 0.35), so 86% cannot be hit exactly. v4 sits in
# the S|S+L regime (76%, inside the MY2022-2024 data range 86% -> 73%); v4lo / v4hi bracket it.
# Moments at v4: small 0.76 (target 0.86), avg price $58.8k (61.4), margin 0.22 (0.262). b0 = 20 from the implied
# average cost 61.4 x (1 - 0.262) = $45.3k. capS = 80: 73% of MY2024 small-group units are SUVs on the EPA label,
# which sets the 30D cap class (IRS Notice 2023-16) -> $80k cap; v4car keeps the $55k car cap for the small EV.
CALIBS = {
    "v4":    dict(SPECS, mu=8.0, lam=0.342, theta_max=14.0, b0=20.0, capS=80.0),
    "v4car": dict(SPECS, mu=8.0, lam=0.342, theta_max=14.0, b0=20.0, capS=55.0),
    "v4lo":  dict(SPECS, mu=8.0, lam=0.33,  theta_max=14.0, b0=20.0, capS=80.0),
    "v4hi":  dict(SPECS, mu=8.0, lam=0.35,  theta_max=14.0, b0=20.0, capS=80.0),
}
OUT = os.path.join(ROOT, "results", "calib_v4_grid.csv")

def nopolicy(mu, lam, tmax, extra=None):
    P = dict(D.BASE, **SPECS, mu=mu, lam=lam, theta_max=tmax, tau=0.0, K=np.inf, **(extra or {}))
    prod, table, eqs = D.solve_duopoly(P)
    rows = []
    seen = set()
    for la, lb in eqs or [(None, None)]:
        if la is None:
            rows.append(dict(mu=mu, lam=lam, theta_max=tmax, n_eq=0, eq="none")); continue
        key = tuple(sorted(["+".join(la), "+".join(lb)]))
        if key in seen: continue
        seen.add(key)
        st, pf, Dd, cv, n = table[(la, lb)]; sm = D.summarize(st, Dd)
        units = sm["S"] + sm["L"]
        rev = sum(st[f][t][0] * Dd[f][t] for f in st for t in st[f])
        rows.append(dict(mu=mu, lam=lam, theta_max=tmax, sigma=round(prod["S"]["q"] / prod["L"]["q"], 4), n_eq=len(eqs),
                         eq=f"{'+'.join(la)}|{'+'.join(lb)}", small_share=round(sm["small_share"], 4) if sm["small_share"] is not None else None,
                         units=round(units, 4), avg_price=round(rev / units, 2) if units else None,
                         pS=round(np.mean([st[f]["S"][0] for f in st if "S" in st[f]]), 2) if any("S" in st[f] for f in st) else None,
                         pL=round(np.mean([st[f]["L"][0] for f in st if "L" in st[f]]), 2) if any("L" in st[f] for f in st) else None,
                         cS=round(prod["S"]["c"], 2), cL=round(prod["L"]["c"], 2), converged=cv,
                         all_conv=all(v[3] for v in table.values())))
    return rows

if __name__ == "__main__":
    b0 = float(sys.argv[4]) if len(sys.argv) > 4 else D.BASE["b0"]
    mu = float(sys.argv[1]); lams = [float(x) for x in sys.argv[2].split(",")]; tms = [float(x) for x in sys.argv[3].split(",")]
    done = set()
    if os.path.exists(OUT):
        with open(OUT, newline="") as fh: done = {(float(r["mu"]), float(r["lam"]), float(r["theta_max"]), float(r["b0"])) for r in csv.DictReader(fh)}
    keys = ["mu", "lam", "theta_max", "b0", "sigma", "n_eq", "eq", "small_share", "units", "avg_price", "pS", "pL", "cS", "cL", "converged", "all_conv"]
    t = time.time()
    for lam, tm in itertools.product(lams, tms):
        if (mu, lam, tm, b0) in done: continue
        rows = [dict(r, b0=b0) for r in nopolicy(mu, lam, tm, dict(b0=b0))]
        new = not os.path.exists(OUT)
        with open(OUT, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
            if new: w.writeheader()
            w.writerows(rows)
        print(f"mu {mu} lam {lam} tmax {tm} b0 {b0}: " + "; ".join(f"{r['eq']} small {r.get('small_share')} price {r.get('avg_price')} units {r.get('units')}" for r in rows) + f" ({time.time()-t:.0f}s)", flush=True)
    print("DONE", flush=True)

# Calibration v5 (2026-10-09; calib_v5.py, with the import fringe; see findings C2). Domestic parameters below; the
# fringe enters through calib_v5.params(lam, mu, b0, regime, markup, gap, ell): gap 1.9, markup 31.0 (2022 regime
# R22) / 18.7 (2024 regime R24), lease pass-through ell 0.5.
CALIBS["v5"] = dict(SPECS, mu=11.0, lam=0.346, theta_max=14.0, b0=19.0, capS=80.0)
V5_FRINGE = dict(gap=1.9, m22=31.0, m24=18.7, ell=0.5)
