"""Brute-force check of Proposition prop:regular (2026-11-28; referee point 1). Run: python check_prop_regular.py"""
# Brute-force check of Proposition prop:regular: monopolist, qualities sigma and 1, F(t)=t^a on [0,1].
import numpy as np
from scipy.optimize import minimize
a, sig = 2.0, 0.8
F = lambda t: np.clip(t, 0, 1) ** a; f = lambda t: a * t ** (a - 1)
phi = lambda t: t - (1 - F(t)) / f(t); dphi = lambda t: 1 + 1 / a + (a - 1) / (a * t ** a)
def sales(cS, cL):
    def neg(p):
        pS, pL = p; tS = pS / sig; tSL = (pL - pS) / (1 - sig)
        if not (0 < tS < tSL < 1): return 1e3
        return -((pS - cS) * (F(tSL) - F(tS)) + (pL - cL) * (1 - F(tSL)))
    best = min((minimize(neg, x0, method="Nelder-Mead", options=dict(xatol=1e-12, fatol=1e-14, maxiter=20000)) for x0 in [(0.5, 0.75), (0.45, 0.7), (0.55, 0.8)]), key=lambda r: r.fun)
    pS, pL = best.x; tS, tSL = pS / sig, (pL - pS) / (1 - sig); return F(tSL) - F(tS), 1 - F(tSL), tS, tSL
cS, cL = 0.25, 0.35
xS0, xL0, tS, tSL = sales(cS, cL)
print("thresholds vs FOC:", round(sig * phi(tS) - cS, 5), round((1 - sig) * phi(tSL) - (cL - cS), 5))
A, B = f(tS) / dphi(tS), f(tSL) / dphi(tSL); rho = sig * B / ((1 - sig) * A + sig * B)
print(f"A {A:.4f} B {B:.4f} rho {rho:.4f} sigma {sig}")
h = 1e-3
for sS, sL in ((1, 1), (1, 0.5), (0.5, 1), (rho, 1), (0.9 * rho, 1)):
    xS1, xL1, _, _ = sales(cS - h * sS, cL - h * sL)
    num = ((xS1 - xS0) / h, (xL1 - xL0) / h)
    ana = (A * sS / sig - B * (sL - sS) / (1 - sig), B * (sL - sS) / (1 - sig))
    print(f"s=({sS:.3f},{sL}) numeric dxS {num[0]:+.3f} dxL {num[1]:+.3f} | formula dxS {ana[0]:+.3f} dxL {ana[1]:+.3f}")
