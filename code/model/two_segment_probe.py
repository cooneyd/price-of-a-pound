"""Two-segment Mussa-Rosen probe (first pass, 2026-10-07). Single multiproduct firm, products L (quality 1) and
S (quality a_S by segment), theta ~ U[0, b] per segment. Grid-searched prices. Used by audit_closed_form.py."""
import numpy as np
def cdf(x, b): return np.clip(x / b, 0, 1)
def demands(pL, pS, segs):
    DL = np.zeros_like(pL); DS = np.zeros_like(pL)
    for m, a, b in segs:
        th1 = pS / a; th2 = (pL - pS) / (1 - a); buyS = th2 > th1
        DS += np.where(buyS, m * (cdf(th2, b) - cdf(th1, b)), 0.0)
        DL += np.where(buyS, m * (1 - cdf(th2, b)), m * (1 - cdf(pL, b)))
    return DL, DS
def gain(segs, cL=0.2, cS=0.1, n=600):
    """Profit gain from adding S. segs = [(share, quality of S, WTP upper bound), ...]; first seg = range-needy."""
    pL = np.linspace(cL, 1.4, n)[:, None]; pS = np.linspace(cS, 1.4, n)[None, :]
    PL, PS = np.broadcast_arrays(pL, pS); DL, DS = demands(PL, PS, segs)
    both = (PL - cL) * DL + (PS - cS) * DS; i = np.unravel_index(np.argmax(both), both.shape)
    lonly = max((p - cL) * sum(m * (1 - cdf(p, b)) for m, a, b in segs) for p in np.linspace(cL, 1.4, 4000))
    pLs, pSs = PL[i], PS[i]; buyR = (pLs - pSs) / (1 - segs[0][1]) > pSs / segs[0][1]
    return both[i] - lonly, pLs, pSs, bool(buyR), DS[i]
