"""Side-by-side scarcity duopoly results for the v4 calibrations (calib_v4.CALIBS; duopoly_scarcity.py 8.0 --calib X).
Per cell: equilibria (mirror pairs collapsed), small share, '(sel)' = selection-dependent, compliance code
(upper case = compliant). Then prices for v4."""
import os, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
CELLS = ["no policy", "plentiful", "K50_g1", "K50_g3", "K25_g1", "K25_g3", "K12_g1", "K12_g3", "K25_g1_cap65"]
out = []
for cal in ["v4", "v4car", "v4lo", "v4hi"]:
    e = pd.read_csv(os.path.join(ROOT, "results", f"duopoly_scarcity_{cal}_mu8.0.csv"))
    for c in e.cell.unique():
        q = e[e.cell == c]; seen = set(); parts = []
        for _, r in q.iterrows():
            if r.lineup_A == "none": parts.append("none"); continue
            k = tuple(sorted([r.lineup_A, r.lineup_B]))
            if k in seen: continue
            seen.add(k)
            parts.append(f"{k[0]}|{k[1]} {100 * r.small_share:.0f}%" + ("" if r.eq_robust_selection else "(sel)") + f" [{r.code}]")
        out.append((c, cal, "; ".join(parts)))
d = pd.DataFrame(out, columns=["cell", "calib", "eq"]).pivot(index="cell", columns="calib", values="eq")
print(d.reindex(CELLS)[["v4", "v4car", "v4lo", "v4hi"]].to_string())
e = pd.read_csv(os.path.join(ROOT, "results", "duopoly_scarcity_v4_mu8.0.csv"))
print("\nv4 prices ($k), units, premium ($k/kWh), first listed equilibrium per cell")
print(e[["cell", "lineup_A", "lineup_B", "A_S_price", "A_L_price", "B_S_price", "B_L_price", "units", "premium_per_kwh"]].drop_duplicates("cell").to_string(index=False))
