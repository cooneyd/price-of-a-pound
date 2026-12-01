"""Summary across mu of duopoly scarcity results (duopoly_scarcity.py, joint timing) against the plentiful-capacity
benchmark (duopoly_cells.py <mu> plentiful). Small share per equilibrium; '*' = not reliable (rests on a
non-converged pricing game); '-' = no pure-strategy equilibrium. Compliance code in brackets: upper case =
compliant, per firm. usage: print_duopoly_scarcity.py [mu,mu,...]"""
import os, sys, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = lambda f: os.path.join(ROOT, "results", f)
mus = [float(m) for m in (sys.argv[1] if len(sys.argv) > 1 else "1,2,3,5").split(",")]
def fmt(rows, rel=None):
    out = []
    seen = set()
    for _, r in rows.iterrows():
        if r["lineup_A"] == "none": return "-"
        key = tuple(sorted([r["lineup_A"], r["lineup_B"]]))
        if key in seen: continue                                   # mirror equilibria
        seen.add(key)
        star = "" if rel is None or bool(r[rel]) else "*"
        out.append(f"{r['lineup_A']}|{r['lineup_B']} {100 * float(r['small_share']):.0f}%{star} [{r['code']}]")
    return "; ".join(out)
for mu in mus:
    print(f"\n=== mu = {mu} ===")
    pf = R(f"duopoly_mu{mu}_plentiful_equilibria.csv")
    if os.path.exists(pf):
        p = pd.read_csv(pf)
        for c in p.cell.unique(): print(f"  plentiful {c:14s} {fmt(p[p.cell == c])}")
    sf = R(f"duopoly_scarcity_mu{mu}.csv")
    if os.path.exists(sf):
        s = pd.read_csv(sf)
        for c in s.cell.unique():
            q = s[s.cell == c]; prem = q.premium_per_kwh.dropna()
            pr = f"  premium ${1000 * prem.iloc[0]:.0f}/kWh" if len(prem) and c != "no policy" else ""
            print(f"  scarcity  {c:14s} {fmt(q, 'eq_reliable' if 'eq_reliable' in q else None)}{pr}")
