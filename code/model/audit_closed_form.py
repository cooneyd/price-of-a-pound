"""Audit (2026-10-07): closed-form gain from launching S when the range-needy segment is captive.
Symbolic derivation (sympy) + check against the grid-search probe. Run from repo root:
  python3 code/model/audit_closed_form.py   (needs numpy, sympy)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from two_segment_probe import gain
pS, d, pL, cS, cL, s, mN = sp.symbols('pS d pL cS cL sigma mN', positive=True)
Nsplit = (mN*(pS-cS)*(1-pS/s) + mN*(d-(cL-cS))*(1-d/(1-s))).subs(d, pL-pS)   # N buyers: S margin + upgrade margin
Nboth = sp.simplify(Nsplit.subs(pS, sp.solve(sp.diff(Nsplit, pS), pS)[0]))     # optimal split given pL
diff = sp.factor(sp.simplify(Nboth - mN*(pL-cL)*(1-pL)))
print("Gain (N profit with S minus L only):", diff, "| depends on pL:", sp.diff(diff, pL) != 0)
GAIN = lambda mN_, s_, cL_, cS_: mN_*max(s_*cL_-cS_, 0)**2/(4*s_*(1-s_))
cases = [(0.5,0.5,1.0,0.9,0.2,0.10),(0.2,0.5,1.0,0.9,0.2,0.10),(0.8,0.5,1.0,0.9,0.2,0.10),(0.5,0.5,0.6,0.9,0.2,0.10),
         (0.5,0.3,1.0,0.7,0.2,0.10),(0.5,0.5,1.0,0.9,0.2,0.15),(0.5,0.5,1.4,0.9,0.2,0.10),(0.5,0.9,1.0,0.9,0.2,0.10)]
print(" mR  rho  bR  sig  cS |  grid    formula  R buys S")
for mR, rho, bR, s_, cL_, cS_ in cases:
    g, *_rest = gain([(mR, rho, bR), (1-mR, s_, 1.0)], cL=cL_, cS=cS_, n=900); buyR = _rest[2]
    print(f"{mR:.1f} {rho:.1f} {bR:.1f} {s_:.1f} {cS_:.2f} | {g:.5f}  {GAIN(1-mR, s_, cL_, cS_):.5f}  {buyR}")
