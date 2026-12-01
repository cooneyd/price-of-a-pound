"""Tables and in-text numbers for the paper (v6b, 2026-11-28; v6 2026-11-25), generated from result files.
Inputs: results/calib_v6b_choice.json (calibrated parameters), results/experiments_v6b_part*.csv (code/model/experiments_v6.py).
Outputs: paper/tables/tab_{calib,policy,standards,decomp,accounting}.tex and paper/numbers.tex.
(Tables tab_price, tab_280f and tab_sizes are written from results/size_wedges.csv and depreciation_notch.csv by hand-checked
code in code/analysis/size_wedges.py; their numbers are typed in the .tex files and checked against those CSVs.)"""
import os, sys, glob, json, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "code", "model"))
import duopoly_v1 as D
from calib_v6 import params, REG
T = os.path.join(ROOT, "paper", "tables"); os.makedirs(T, exist_ok=True)
C = json.load(open(os.path.join(ROOT, "results", "calib_v6b_choice.json")))
ex = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(ROOT, "results", "experiments_v6b_part*.csv")))])
def row(case):
    q = ex[ex.case == case]
    if len(q) != 1: print(f"NOTE: {case} has {len(q)} equilibria; using the first")
    return q.iloc[0]
pct = lambda x: f"{100*x:.1f}"
macros = {}
def M(name, val): macros[name] = val

for reg in ("R22", "R24"):
    P = params(C["lam"], C["mu"], C["b0"], reg, C["m22"] if reg == "R22" else C["m24"], C["gap"]); prod = D.setup_reg(P)
    _, st = D.fringe_state(prod, P); tag = "A" if reg == "R22" else "B"
    M(f"cS{tag}", f"{prod['S']['c']:.1f}"); M(f"cL{tag}", f"{prod['L']['c']:.1f}"); M(f"fpS{tag}", f"{st['S']:.1f}"); M(f"fpL{tag}", f"{st['L']:.1f}")
M("kwhS", f"{prod['S']['kwh']:.1f}"); M("kwhL", f"{prod['L']['kwh']:.1f}"); sig = prod["S"]["q"] / prod["L"]["q"]; M("sigmaval", f"{sig:.3f}")
M("perkwhS", f"{7500/prod['S']['kwh']:.0f}"); M("perkwhL", f"{7500/prod['L']['kwh']:.0f}")
for k in ("lam", "mu", "b0", "m22", "m24", "gap"): M({"lam": "lamval", "mu": "muval", "b0": "bzeroval", "m22": "mtwotwo", "m24": "mtwofour", "gap": "gapval"}[k], f"{C[k]:g}")

d0, e1 = row("D0_R22"), row("E1_actual")
cal = [("Small-EV share of BEV units, 2022", "0.86", f"{d0.small:.2f}", "EPA Automotive Trends, MY2022"),
       ("Average EV transaction price, 2022 (\\$1,000)", "61.4", f"{d0.price:.1f}", "Kelley Blue Book, Dec.\\ 2022"),
       ("Domestic gross margin, 2022", "0.262", f"{d0.margin:.3f}", "Tesla FY2022 10-K"),
       ("Import share of BEV sales, 2022", "0.18", f"{d0.imp:.2f}", "KBB model sales; DOE assembly list"),
       ("Import share of BEV sales, 2024", "0.22", f"{e1.imp:.2f}", "KBB model sales; plant locations"),
       ("Small share of imports, 2024", "0.80", f"{e1.imp_small:.2f}", "EPA MY2024 (CAFE import code)"),
       ("\\emph{Not targeted:} small-EV share, 2024", "0.71", f"{e1.small:.2f}", "EPA Trends and MY2024 file"),
       ("\\emph{Not targeted:} average EV price, 2024 (\\$1,000)", "55.5", f"{e1.price:.1f}", "Kelley Blue Book, Dec.\\ 2024")]
with open(os.path.join(T, "tab_calib.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lccl}\n\\toprule\nMoment & Data & Model & Source \\\\\n\\midrule\n")
    for i, r in enumerate(cal):
        if i == 6: fh.write("\\midrule\n")
        fh.write(" & ".join(r) + " \\\\\n")
    fh.write("\\bottomrule\n\\end{tabular}\n")
M("smallcalA", f"{d0.small:.2f}"); M("pricecalA", f"{d0.price:.1f}"); M("margincalA", f"{d0.margin:.3f}")
M("smallcalB", f"{e1.small:.2f}"); M("pricecalB", f"{e1.price:.1f}")

code = lambda s: s.replace("A:", "").replace("B:", "").replace(" ", "\\,|\\,")
cases = [("No credit", "E0_no_credit", "NC"), ("Actual 2024 policy ($\\ell=0.7$)", "E1_actual", "ACT"),
         ("No lease route ($\\ell=0$)", "E2_no_lease", "NL"), ("Full lease pass-through ($\\ell=1$)", "E3_full_lease", "FL"),
         ("No assembly rule", "E4_no_assembly", "NA")]
with open(os.path.join(T, "tab_policy.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lcccccc}\n\\toprule\n & \\multicolumn{2}{c}{Small-EV share (\\%)} & \\multicolumn{2}{c}{Imports (\\%)} & Domestic & Avg.\\ price \\\\\n\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\n")
    fh.write("Policy (2024 regime) & All EVs & Domestic & Share & Small & lineups & (\\$1,000) \\\\\n\\midrule\n")
    for lab, case, key in cases:
        r = row(case)
        fh.write(f"{lab} & {pct(r.small)} & {pct(r.dom_small)} & {pct(r.imp)} & {pct(r.imp_small)} & {code(r.code)} & {r.price:.1f} \\\\\n")
        M(f"small{key}", pct(r.small)); M(f"dom{key}", pct(r.dom_small)); M(f"imp{key}", pct(r.imp)); M(f"impsmall{key}", pct(r.imp_small)); M(f"price{key}", f"{r.price:.1f}")
    fh.write("\\bottomrule\n\\end{tabular}\n")

rows_st = [("None", "S_pc0_ira", "S_pc0_noira"), ("Gradient at \\$40/t (baseline)", "E1_actual", "E0_no_credit"),
           ("Gradient at \\$80/t", "S_pc80_ira", "S_pc80_noira"), ("Flat at \\$40/t (control)", "S_flat40_ira", None),
           ("Flat at \\$80/t (control)", "S_flat80_ira", None)]
with open(os.path.join(T, "tab_standards.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lcccc}\n\\toprule\n & \\multicolumn{2}{c}{With IRA credit} & \\multicolumn{2}{c}{Without IRA credit} \\\\\n\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\n")
    fh.write("Standards credit & All EVs & Domestic & All EVs & Domestic \\\\\n\\midrule\n")
    for lab, a, b_ in rows_st:
        ra = row(a); cells = [pct(ra.small), pct(ra.dom_small)]
        cells += [pct(row(b_).small), pct(row(b_).dom_small)] if b_ else ["--", "--"]
        fh.write(f"{lab} & " + " & ".join(cells) + " \\\\\n")
    fh.write("\\bottomrule\n\\end{tabular}\n")
for key, case in (("STzero", "S_pc0_ira"), ("STforty", "E1_actual"), ("STeighty", "S_pc80_ira"), ("STflat", "S_flat40_ira"),
                  ("STflateighty", "S_flat80_ira"), ("STzeroNI", "S_pc0_noira"), ("STfortyNI", "E0_no_credit"), ("STeightyNI", "S_pc80_noira")):
    r = row(case); M(f"small{key}", pct(r.small)); M(f"dom{key}", pct(r.dom_small))

# Shapley decomposition over three changes: battery price (B), 2024 import availability (I), 2024 credit policy (C)
cell = {"": "D0_R22", "B": "D1_R22_battery100", "I": "H_imports_only", "C": "H_credit_only", "BI": "D2_battery100_imports2024",
        "BC": "H_battery_credit", "IC": "B_pb130_actual", "BIC": "E1_actual"}
from itertools import permutations
def shapley(var):
    v = {k: getattr(row(c), var) for k, c in cell.items()}; key = lambda S: "".join(x for x in "BIC" if x in S)
    out = {j: 0.0 for j in "BIC"}
    for order in permutations("BIC"):
        S = set()
        for j in order: out[j] += (v[key(S | {j})] - v[key(S)]) / 6; S |= {j}
    return out, v
labels = {"B": "Battery price \\$130 $\\to$ \\$100/kWh", "I": "2024 import availability", "C": "2024 credit policy"}
sh = {var: shapley(var) for var in ("small", "dom_small", "imp", "price")}
with open(os.path.join(T, "tab_decomp.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lcccc}\n\\toprule\n & \\multicolumn{2}{c}{Small-EV share (pp)} & Import & Avg.\\ price \\\\\n\\cmidrule(lr){2-3}\n & All EVs & Domestic & share (pp) & (\\$1,000) \\\\\n\\midrule\n")
    v0 = {var: sh[var][1][""] for var in sh}; v1 = {var: sh[var][1]["BIC"] for var in sh}
    fh.write(f"2022 regime (calibrated), level & {pct(v0['small'])} & {pct(v0['dom_small'])} & {pct(v0['imp'])} & {v0['price']:.1f} \\\\\n\\midrule\n")
    fh.write("\\multicolumn{5}{l}{\\emph{Shapley contribution of each change}} \\\\\n")
    for j in "BIC":
        sg = lambda x: f"{x:+.1f}".replace("-", "$-$")
        fh.write(f"\\quad {labels[j]} & {sg(100*sh['small'][0][j])} & {sg(100*sh['dom_small'][0][j])} & {sg(100*sh['imp'][0][j])} & {sg(sh['price'][0][j])} \\\\\n")
    fh.write(f"\\midrule\n2024 regime (all three), level & {pct(v1['small'])} & {pct(v1['dom_small'])} & {pct(v1['imp'])} & {v1['price']:.1f} \\\\\n")
    fh.write("\\midrule\nData: MY2022 $\\to$ MY2024 & 86 $\\to$ 71 & -- & 18 $\\to$ 22 & 61.4 $\\to$ 55.5 \\\\\n\\bottomrule\n\\end{tabular}\n")
    fh.write("% cells: " + "; ".join(f"{k or '0'}={cell[k]} small {100*sh['small'][1][k]:.1f}" for k in cell) + "\n")
for j, key in (("B", "Bat"), ("I", "Imp"), ("C", "Cred")):
    M(f"shSmall{key}", f"{100*sh['small'][0][j]:+.1f}".replace("-", "$-$")); M(f"shDom{key}", f"{100*sh['dom_small'][0][j]:+.1f}".replace("-", "$-$"))
    M(f"shImp{key}", f"{100*sh['imp'][0][j]:+.1f}".replace("-", "$-$"))
for k, name in (("B", "cellB"), ("I", "cellI"), ("C", "cellC"), ("BI", "cellBI"), ("BC", "cellBC"), ("IC", "cellIC")):
    M(name, pct(row(cell[k]).small)); M(name + "imp", pct(row(cell[k]).imp))
for key, case in (("Dzero", "D0_R22"), ("Done", "D1_R22_battery100"), ("Dtwo", "D2_battery100_imports2024")):
    r = row(case); M(f"small{key}", pct(r.small)); M(f"dom{key}", pct(r.dom_small)); M(f"imp{key}", pct(r.imp))
for key, case in (("LzeroD", "L_dom_lease0"), ("Lsixty", "L_dom_lease_share60")):
    r = row(case); M(f"small{key}", pct(r.small)); M(f"dom{key}", pct(r.dom_small)); M(f"imp{key}", pct(r.imp))
M("smallHIact", pct(row("B_pb130_actual").small)); M("smallHInc", pct(row("B_pb130_nocredit").small))

P = params(C["lam"], C["mu"], C["b0"], "R24", C["m24"], C["gap"]); prod = D.setup(P)
eS, eL = prod["S"]["kwh"], prod["L"]["kwh"]
inst = [("IRA credit, plentiful cells ($\\tau=7.5$, $\\delta_0=\\$20$/kWh)", 7.5 - 0.02 * eS, 7.5 - 0.02 * eL),
        ("Standards credit at \\$40/t (MY2024 BEV means)", 0.040 * 35.0, 0.040 * 50.1),
        ("Standards credit at \\$60/t (\\$40/t $\\times$ 1.5 multiplier)", 0.060 * 35.0, 0.060 * 50.1),
        ("Standards credit at \\$100/t (upper bound on trade price)", 0.100 * 35.0, 0.100 * 50.1),
        ("Battery price \\$130 $\\to$ \\$100/kWh", 0.03 * eS, 0.03 * eL)]
with open(os.path.join(T, "tab_accounting.tex"), "w") as fh:
    fh.write("\\begin{tabular}{lcccccc}\n\\toprule\nInstrument & $s_S$ & $s_L$ & $s_S/s_L$ & $s_S-\\sigma s_L$ & $s_L-s_S$ & Index \\\\\n\\midrule\n")
    for i, (lab, sS_, sL_) in enumerate(inst):
        idx = (sS_ - sig * sL_) / (sig * (1 - sig)) - (sL_ - sS_) / (1 - sig)
        fh.write(f"{lab} & {sS_:.2f} & {sL_:.2f} & {sS_/sL_:.2f} & {sS_-sig*sL_:+.2f} & {sL_-sS_:+.2f} & {idx:+.1f} \\\\\n".replace("-", "$-$").replace("$-$m", "-m"))
        M("idx" + "abcde"[i], f"{idx:+.1f}".replace("-", "$-$"))
    fh.write("\\bottomrule\n\\end{tabular}\n")
M("stratio", f"{35.0/50.1:.2f}")
# sign-robustness map (code/model/robustness_v6b.py): 5 x 3 grid of (lam, mu); a sign "holds" at a grid point if it
# holds for every combination of equilibria of the two experiments compared, "fails" if it fails for every one
rb_files = sorted(glob.glob(os.path.join(ROOT, "results", "robustness_v6b_part*.csv")))
if rb_files:
    rb = pd.concat([pd.read_csv(f) for f in rb_files]); rb = rb[rb.n_eq > 0]
    tests = [("Clean vehicle credit raises domestic small share", "E1_actual", "E0_no_credit", "dom_small", lambda a, b: a > b + 1e-3),
             ("Assembly rule (no lease route) lowers small share", "E2_no_lease", "E4_no_assembly", "small", lambda a, b: a < b - 1e-3),
             ("Lease route raises small share", "E1_actual", "E2_no_lease", "small", lambda a, b: a > b + 1e-3),
             ("Standards gradient lowers small share vs.\\ flat credit", "E1_actual", "S_flat40_ira", "small", lambda a, b: a < b - 1e-3),
             ("Flat standards credit leaves share unchanged ($\\pm$1 pt)", "S_flat40_ira", "S_pc0_ira", "small", lambda a, b: abs(a - b) <= 0.01),
             ("Cheaper batteries lower small share (2022 regime)", "D1_R22_battery100", "D0_R22", "small", lambda a, b: a < b - 1e-3)]
    pts = sorted(set(zip(rb.lam, rb.mu))); rows_rb = []
    for lab, a, b_, var, f in tests:
        h = fl = amb = 0
        for lam, mu in pts:
            A = rb[(rb.lam == lam) & (rb.mu == mu) & (rb.name == a)][var].tolist(); B = rb[(rb.lam == lam) & (rb.mu == mu) & (rb.name == b_)][var].tolist()
            if not A or not B: amb += 1; continue
            res = [f(x, y) for x in A for y in B]
            if all(res): h += 1
            elif not any(res): fl += 1
            else: amb += 1
        rows_rb.append((lab, h, fl, amb)); 
    with open(os.path.join(T, "tab_robust.tex"), "w") as fh:
        fh.write("\\begin{tabular}{lccc}\n\\toprule\nSign & Holds & Fails & Depends on equilibrium \\\\\n\\midrule\n")
        for lab, h, fl, amb in rows_rb: fh.write(f"{lab} & {h} & {fl} & {amb} \\\\\n")
        fh.write("\\bottomrule\n\\end{tabular}\n")
    M("rbN", str(len(pts)))
    for i, (lab, h, fl, amb) in enumerate(rows_rb): M("rbHold" + "abcdef"[i], str(h)); M("rbFail" + "abcdef"[i], str(fl)); M("rbAmb" + "abcdef"[i], str(amb))
    rb.to_csv(os.path.join(ROOT, "results", "robustness_v6b_all.csv"), index=False)
with open(os.path.join(ROOT, "paper", "numbers.tex"), "w") as fh:
    fh.write("% generated by code/paper_tables.py -- do not edit by hand\n")
    for k, v in macros.items(): fh.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
print(open(os.path.join(ROOT, "paper", "numbers.tex")).read())
for f in [x for x in ("tab_calib.tex", "tab_policy.tex", "tab_standards.tex", "tab_decomp.tex", "tab_accounting.tex", "tab_robust.tex") if os.path.exists(os.path.join(T, x))]: print("==", f); print(open(os.path.join(T, f)).read())
