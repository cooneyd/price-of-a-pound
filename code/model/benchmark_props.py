"""Analytical benchmark for the paper (2026-10-09): single-firm Mussa-Rosen, theta ~ U[0,1], qualities q_S = sigma < q_L = 1,
unit costs c_j, per-unit net subsidies s_j (credit minus compliance cost) on compliant products. Derive interior
two-product optimum symbolically, then verify numerically by brute force, and check the propositions."""
import sympy as sp, numpy as np, itertools
sg, cS, cL, sS, sL, pS, pL, th = sp.symbols("sigma c_S c_L s_S s_L p_S p_L theta", real=True)
# buyers: theta in [0,1]; indifferent between S and nothing at tS = pS/sigma; between S and L at tSL = (pL - pS)/(1 - sigma)
tS = pS / sg; tSL = (pL - pS) / (1 - sg)
prof = (pS - (cS - sS)) * (tSL - tS) + (pL - (cL - sL)) * (1 - tSL)
sol = sp.solve([sp.diff(prof, pS), sp.diff(prof, pL)], [pS, pL], dict=True)[0]
xS = sp.simplify((tSL - tS).subs(sol)); xL = sp.simplify((1 - tSL).subs(sol))
print("small units x_S =", sp.factor(xS)); print("large units x_L =", sp.factor(xL))
print("dxS/dsS =", sp.simplify(sp.diff(xS, sS)), "| dxS/dsL =", sp.simplify(sp.diff(xS, sL)))
print("dxL/dsS =", sp.simplify(sp.diff(xL, sS)), "| dxL/dsL =", sp.simplify(sp.diff(xL, sL)))
s = sp.symbols("s", real=True)
print("flat subsidy s_S = s_L = s: dxS/ds =", sp.simplify(sp.diff(xS.subs({sS: s, sL: s}), s)), " dxL/ds =", sp.simplify(sp.diff(xL.subs({sS: s, sL: s}), s)))
tau, dl, kS, kL, pb = sp.symbols("tau delta k_S k_L p_b", positive=True)
both = {sS: tau - dl * kS, sL: tau - dl * kL}
print("both comply: dxS/ddelta =", sp.simplify(sp.diff(xS.subs(both), dl)), " dxL/ddelta =", sp.simplify(sp.diff(xL.subs(both), dl)))
only_s = {sS: tau - dl * kS, sL: 0}
print("only S complies: dxS/ddelta =", sp.simplify(sp.diff(xS.subs(only_s), dl)), " dxL/ddelta =", sp.simplify(sp.diff(xL.subs(only_s), dl)))
# battery price: c_j = a_j + p_b k_j
aS, aL = sp.symbols("a_S a_L", real=True)
xSb = xS.subs({cS: aS + pb * kS, cL: aL + pb * kL, sS: 0, sL: 0}); xLb = xL.subs({cS: aS + pb * kS, cL: aL + pb * kL, sS: 0, sL: 0})
print("no policy: dxS/dpb =", sp.factor(sp.diff(xSb, pb)), " dxL/dpb =", sp.factor(sp.diff(xLb, pb)))
print("no policy share small: d/dpb sign = sign of", sp.factor(sp.simplify(sp.diff(xSb / (xSb + xLb), pb) * (xSb + xLb) ** 2)))

# numeric brute-force verification
f = sp.lambdify((sg, cS, cL, sS, sL), (xS, xL))
def brute(sig, cs, cl, ss, sl, n=1601):
    best = None
    ps = np.linspace(0, 1.2, n)
    for pS_ in ps[::4]:
        pL_ = ps[ps > pS_]
        if pL_.size == 0: continue
        tS_ = pS_ / sig; tSL_ = (pL_ - pS_) / (1 - sig)
        ok = (tSL_ >= tS_) & (tSL_ <= 1) & (tS_ <= 1)
        pr = np.where(ok, (pS_ - cs + ss) * (tSL_ - tS_) + (pL_ - cl + sl) * (1 - tSL_), -np.inf)
        i = np.argmax(pr)
        if best is None or pr[i] > best[0]: best = (pr[i], tSL_[i] - tS_, 1 - tSL_[i])
    return best[1], best[2]
rng = np.random.default_rng(1); worst = 0
for _ in range(25):
    sig = rng.uniform(0.6, 0.9); cl = rng.uniform(0.2, 0.4); cs = sig * cl - rng.uniform(0.01, 0.05); ss, sl = rng.uniform(0, 0.03, 2)
    a = f(sig, cs, cl, ss, sl); b = brute(sig, cs, cl, ss, sl)
    if min(a) > 0.02: worst = max(worst, abs(a[0] - b[0]), abs(a[1] - b[1]))
print("closed form vs brute force, max abs diff in units:", round(worst, 4))
# Proposition (scarcity): small share vs delta, thresholds tau/kL and tau/kS. Brute force (handles corners).
def brute_full(sig, cs, cl, ss, sl, n=1201):
    ps = np.linspace(0, 1.2, n); best = (-np.inf, 0, 0)
    for pS_ in ps[::3]:
        tS_ = min(pS_ / sig, 1.0); pL_ = ps
        tSL_ = np.clip((pL_ - pS_) / (1 - sig), tS_, 1.0)       # S sold to [tS, tSL]; L to [tSL, 1] (tSL >= tS)
        tL_only = np.clip(pL_, 0, 1)                             # if S priced out, L sold to [pL, 1]
        prS = (pS_ - cs + ss) * (tSL_ - tS_) + (pL_ - cl + sl) * (1 - tSL_)
        prL = (pL_ - cl + sl) * (1 - tL_only)
        for pr, xs, xl in ((prS, tSL_ - tS_, 1 - tSL_), (prL, 0 * pL_, 1 - tL_only)):
            i = np.argmax(pr)
            if pr[i] > best[0]: best = (pr[i], xs[i], xl[i])
    return best
sig, aS_, aL_, kS_, kL_, tau_, pb_ = 0.868, 0.22, 0.26, 0.775, 1.12, 0.075, 0.10
cs, cl = aS_ + pb_ * kS_, aL_ + pb_ * kL_
print("sigma*kL - kS =", round(sig * kL_ - kS_, 3), "(> 0: per-kWh costs tilt toward S while both comply)")
for d in np.linspace(0, 0.12, 13):
    best = None
    for c1 in (0, 1):
        for c2 in (0, 1):
            ss = (tau_ - d * kS_) * c1; sl = (tau_ - d * kL_) * c2
            pr, xs, xl = brute_full(sig, cs, cl, ss, sl)
            if best is None or pr > best[0]: best = (pr, c1, c2, xs, xl)
    pr, c1, c2, xs, xl = best
    print(f"delta {d*1000:5.0f} $/kWh (thresholds L {tau_/kL_*1000:.0f}, S {tau_/kS_*1000:.0f}): comply S={c1} L={c2}  x_S {xs:.3f} x_L {xl:.3f} small share {xs/(xs+xl):.3f}")
