"""Summarize the standard-range trim sensitivity: small-EV share per (battery price, range ratio)."""
import csv, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
rows = []
for f in sorted(glob.glob(os.path.join(ROOT, "results", "packtrim_sens_pb*.csv"))): rows += list(csv.DictReader(open(f)))
idx = {(r["pb"], r["rb_ratio"], r["lam"], r["capL"], r["K"]): r for r in rows}
pbs = sorted({r["pb"] for r in rows}, key=float); ratios = ["none", "0.7", "0.73", "0.77", "0.8", "0.85"]
def fmt(r):
    s = f"{float(r['small_share'] or 0)*100:3.0f}%"
    return s + (f" B{float(r['D_B']):.2f}{'c' if r['trim_compliant']=='1' else ' '}" if float(r["D_B"]) > 1e-3 else "       ")
def table(title, lam, cap, K):
    print(f"\n{title}  (lam={lam}, SUV cap ${int(float(cap))}k, K={K})")
    print(f"  {'battery $/kWh':>14} " + "".join(f"{('no trim' if x=='none' else 'ratio '+x):>14}" for x in ratios))
    for pb in pbs:
        print(f"  {int(float(pb)*1000):>14} " + "".join(f"{fmt(idx[(pb,x,lam,cap,K)]):>14}" for x in ratios))
table("R1 crowd-out, plentiful capacity", "0.5", "80.0", "inf")
for cap in ("65.0", "70.0", "75.0"): table("R2 cap threshold, plentiful capacity", "0.5", cap, "inf")
for K in ("25", "12"): table("N1 scarcity", "0.5", "80.0", K)
for K in ("25", "12"): table("N1 scarcity, high sigma", "0.25", "80.0", K)
r = idx[("0.13", "0.77", "0.5", "80.0", "inf")]
print(f"\nStandard-range trim at ratio 0.77, $130/kWh: quality {r['B_q']} (L 6.25), {r['B_kwh']} kWh (L 118.6), cost ${r['B_cost']}k (L $52.92k)")
print("Legend: small-EV share of units; 'B0.15c' = standard-range trim sells 0.15 units, c = carries the credit.")
