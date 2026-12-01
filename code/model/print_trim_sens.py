"""Summarize trim sensitivity: small-EV share (%) per trim (dq, dc), with trim units in brackets when sold."""
import csv, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
rows = []
for f in sorted(glob.glob(os.path.join(ROOT, "results", "trim_sens_dq*.csv"))): rows += list(csv.DictReader(open(f)))
ref = {(r["lam"], r["capL"], r["K"]): r for r in csv.DictReader(open(os.path.join(ROOT, "results", "trim_sens_ref.csv")))}
idx = {(r["dq"], r["dc"], r["lam"], r["capL"], r["K"]): r for r in rows}
dqs = sorted({r["dq"] for r in rows}, key=float); dcs = sorted({r["dc"] for r in rows}, key=float)
def fmt(r):
    s = f"{float(r['small_share'] or 0)*100:3.0f}%"
    return s + (f" B{float(r['D_B']):.2f}{'c' if r['trim_compliant']=='1' else ''}" if float(r["D_B"]) > 1e-3 else "        ")
def table(title, lam, cap, K):
    print(f"\n{title}  (lam={lam}, cap=${cap}k, K={K})   no-trim reference: {float(ref[(lam,cap,K)]['small_share'] or 0)*100:.0f}% small")
    print("  quality cut \\ cost saving " + "".join(f"{'$'+str(int(float(c)))+'k':>16}" for c in dcs))
    for dq in dqs:
        print(f"  dq={float(dq):<4} ({float(dq)/6.25:4.0%})           " + "".join(f"{fmt(idx[(dq,dc,lam,cap,K)]):>16}" for dc in dcs))
table("R1 crowd-out, plentiful capacity", "0.5", "80.0", "inf")
for cap in ("65.0", "70.0", "75.0"):
    table("R2 cap threshold, plentiful capacity", "0.5", cap, "inf")
for K in ("25", "12"):
    table("N1 scarcity", "0.5", "80.0", K)
for K in ("25", "12"):
    table("N1 scarcity, high sigma", "0.25", "80.0", K)
print("\nLegend: small-EV share of units; 'B0.15c' = stripped trim sells 0.15 units, c = compliant (carries credit).")
