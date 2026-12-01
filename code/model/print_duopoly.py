"""Summarize duopoly results vs the single-firm benchmark under the same demand."""
import csv, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for f in sorted(glob.glob(os.path.join(ROOT, "results", "duopoly_mu*_equilibria.csv"))):
    rows = list(csv.DictReader(open(f))); mu = rows[0]["mu"]
    print(f"\nmu = ${float(mu):.0f}k brand-preference scale. Small-EV share of units: duopoly equilibria vs single firm (same demand)")
    print(f"{'cell':14s} {'#eq':>3} {'lineups A | B':>16} {'compliance':>18} {'small':>6} {'units':>6} | {'mono':>6} {'mono units':>10} {'mono comp':>10}  conv")
    for r in rows:
        ss = f"{float(r['small_share'])*100:4.0f}%" if r.get("small_share") not in (None, "") else "  -  "
        ms = f"{float(r['mono_small_share'])*100:4.0f}%" if r.get("mono_small_share") not in (None, "") else "  -  "
        print(f"{r['cell']:14s} {r['n_equilibria']:>3} {r['lineup_A']+' | '+r['lineup_B']:>16} {r.get('code',''):>18} {ss:>6} "
              f"{float(r.get('units') or 0):6.3f} | {ms:>6} {float(r['mono_units']):10.3f} {r['mono_code']:>10}  {r.get('converged','')}")
