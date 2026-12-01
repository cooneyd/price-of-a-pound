import numpy as np

def demands(pL, pS, mR, rho, sig):
    """Two segments. theta~U[0,1] in each. a_L=1 for both; a_S = rho (R seg), sig (N seg)."""
    DL = np.zeros_like(pL); DS = np.zeros_like(pL)
    for m, a in ((mR, rho), (1-mR, sig)):
        th1 = pS / a
        th2 = (pL - pS) / (1 - a)
        buyS = th2 > th1
        c1 = np.clip(th1, 0, 1); c2 = np.clip(th2, 0, 1)
        dS = np.where(buyS, m*(c2 - c1), 0.0)
        dL = np.where(buyS, m*(1 - c2), m*np.clip(1 - pL, 0, 1))
        DL += dL; DS += dS
    return DL, DS

def best_both(mR, rho, sig, cL, cS, n=500):
    pL = np.linspace(cL, 1.0, n)[:, None]
    pS = np.linspace(cS, 1.0, n)[None, :]
    PL, PS = np.broadcast_arrays(pL, pS)
    DL, DS = demands(PL, PS, mR, rho, sig)
    prof = (PL - cL)*DL + (PS - cS)*DS
    i = np.unravel_index(np.argmax(prof), prof.shape)
    return prof[i], PL[i], PS[i], DL[i], DS[i]

def L_only(cL):
    return ((1 - cL)/2)**2

def L_with_fringe(mR, rho, sig, cL, pF):
    """foreign S at price pF (same quality as domestic S); domestic sells only L."""
    best = 0
    for pL in np.linspace(cL, 1, 2000):
        PL = np.array([pL]); PS = np.array([pF])
        DL, DS = demands(PL, PS, mR, rho, sig)
        best = max(best, (pL - cL)*DL[0])
    return best

if __name__ == "__main__":
    cL, cS = 0.20, 0.10
    print("L-only profit:", round(L_only(cL), 4))
    print("\nGain from launching S (blocked foreign), before fixed cost F")
    print("mR   rho  sig | gain   pL    pS   DS")
    for mR in (0.2, 0.5, 0.8):
        for rho, sig in ((0.5, 0.9), (0.5, 0.7), (0.3, 0.7), (0.7, 0.9)):
            pi, pL, pS, DL, DS = best_both(mR, rho, sig, cL, cS)
            print(f"{mR:.1f}  {rho:.1f}  {sig:.1f} | {pi - L_only(cL):.4f} {pL:.2f} {pS:.2f} {DS:.2f}")
    print("\nWith foreign fringe at pF=cS (domestic S then earns ~0 extra): L-only profit vs blocked L-only")
    for mR, rho, sig in ((0.5, 0.5, 0.9), (0.5, 0.5, 0.7), (0.2, 0.5, 0.9)):
        print(mR, rho, sig, "L profit w/ fringe:", round(L_with_fringe(mR, rho, sig, cL, cS), 4), " L-only blocked:", round(L_only(cL), 4))
    print("\nWedge w raises cS: gain at mR=.5 rho=.5 sig=.9")
    for w in (0, 0.05, 0.1, 0.15):
        pi, *_ = best_both(0.5, 0.5, 0.9, cL, cS + w)
        print(w, round(pi - L_only(cL), 4))
