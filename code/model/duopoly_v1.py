"""Duopoly v1 (2026-10-08). Two domestic firms (A, B) with the model_v3 primitives (normalized quality, sourcing-
rule credit, MSRP caps, compliant-capacity limits). ILLUSTRATIVE calibration except the energy relation.
Demand: buyer type theta ~ theta_max * Beta(a,1) (discretized, N points). Brand-level logit shocks with scale mu
($k): a buyer picks the best product WITHIN each brand (pure vertical choice, as in model_v3), then chooses among
{outside, brand A, brand B} by logit on those best utilities. No within-brand variety effect. mu -> 0 recovers
the vertical model (checked). Range-needy buyers (share mR) only consider products with label range >= Rbar.
Game: stage 1 each firm picks a lineup in {S}, {L}, {S,L} (fixed cost F per line); stage 2 each firm picks
compliance per product and prices; stage-2 equilibrium by best-response iteration. Compliant capacity is
firm-level K/2 each (assumption). Stage-1 equilibria: all pure-strategy Nash equilibria of the 3x3 lineup game.
Speed (2026-10-08): demand() runs a numba kernel (parallel over price points); demand_numpy() is the original and
the reference. check_kernel() compares them (max abs diff 1.2e-15 over 500 random cases); rerunning the committed
plentiful cells (mu 1 and 3) with the kernel reproduces both results CSVs byte for byte. One cell: ~240 s -> ~35 s.
Scarcity (2026-10-09): premium(Q) per compliant kWh rising in market compliant kWh (scar_mode 'internal' = firms
see their own effect, baseline; 'taker' = competitive cell market, mostly no pure equilibrium; 'off' = constant
delta, the default, reproduces earlier results). solve_duopoly(P, timing): 'joint' (default) = lineup in stage 1,
compliance with prices; 'commit' = lineup and compliance in stage 1. The hard cap K is kept but cycles (L17).
"""
import itertools, warnings, numpy as np
from scipy.optimize import minimize
from model_v3 import BASE as V3BASE, setup
warnings.filterwarnings("ignore")
BASE = dict(V3BASE, normalize=True, mu=1.0, F=0.1, N=300)
LINEUPS = [("S",), ("L",), ("S", "L")]
# With P["trim"] (2026-10-09): 'B' = standard-range trim of the large EV (model_v3 trim_mode 'pack': same body, range
# rb_ratio x R_L, smaller pack, same MSRP cap as L). Offered only alongside L (it is a trim of that body).
LINEUPS_TRIM = LINEUPS + [("L", "B"), ("S", "L", "B")]
def lineups(P): return LINEUPS_TRIM if P.get("trim") else LINEUPS

# 2026-11-28 (referee point 4): domestic lease route. A domestic vehicle that does not comply with the 30D sourcing
# rules (or is priced above its cap) can still carry the 45W commercial credit when leased: no sourcing rule, no MSRP
# cap, no income limit. P['dom_lease'] = ell x lease share x tau ($k) is the expected credit reaching its buyer; it is
# applied to every non-compliant domestic vehicle, uncapped, with no compliance premium. Default 0 (earlier versions).
def setup_reg(P):
    """setup() plus GHG/CAFE standards credits (2026-11-25): P['reg_credit'] = {type: $k per vehicle} earned by every
    seller (domestic firms and importers are both regulated manufacturers) and treated as a reduction in marginal cost.
    Values come from code/analysis/ghg_credit_gradient.py (target x lifetime VMT x credit price)."""
    prod = setup(P)
    for j, r in (P.get("reg_credit") or {}).items():
        if j in prod: prod[j] = dict(prod[j], c=prod[j]["c"] - r)
    return prod

def theta_grid(P):
    edges = np.linspace(0, P["theta_max"], P["N"] + 1); mid = 0.5 * (edges[1:] + edges[:-1])
    w = (edges[1:] / P["theta_max"]) ** P["a"] - (edges[:-1] / P["theta_max"]) ** P["a"]
    return mid, w

from numba import njit, prange

@njit(cache=True, parallel=True)
def _demand_kernel(E, q, brand, Rok, nb, mid, w, mu, mR):
    """Compiled demand (2026-10-08). Same logic as demand_numpy: within each brand the best feasible product
    (first index wins ties, as numpy argmax), then logit over {outside, brands} with scale mu (mu = 0: hard choice).
    E: (G, n) effective prices for n products; returns (G, n) demands."""
    G, n = E.shape; N = mid.shape[0]
    out = np.zeros((G, n))
    for g in prange(G):                      # price points are independent: parallel, results bit-identical
        vb = np.empty(nb); jb = np.empty(nb, np.int64)
        for seg in range(2):
            share = (1.0 - mR) if seg == 0 else mR
            if share == 0.0: continue
            for k in range(N):
                th = mid[k]
                for b in range(nb):
                    vb[b] = -1e300; jb[b] = -1
                for j in range(n):
                    if seg == 1 and not Rok[j]: continue
                    u = th * q[j] - E[g, j]; b = brand[j]
                    if jb[b] < 0 or u > vb[b]:
                        vb[b] = u; jb[b] = j
                m = 0.0
                for b in range(nb):
                    if jb[b] >= 0 and vb[b] > m: m = vb[b]
                if mu > 0.0:
                    den = np.exp(-m / mu)
                    for b in range(nb):
                        if jb[b] >= 0: den += np.exp((vb[b] - m) / mu)
                    for b in range(nb):
                        if jb[b] >= 0: out[g, jb[b]] += share * w[k] * np.exp((vb[b] - m) / mu) / den
                else:
                    for b in range(nb):
                        if jb[b] >= 0 and vb[b] > 0.0: out[g, jb[b]] += share * w[k]
    return out

def demand(brands, prod, P, th):
    """brands: {firm: {type: effective price (scalar or array)}}. Returns {firm: {type: demand}}. Numba-compiled;
    demand_numpy is the reference implementation (agreement checked in check_kernel())."""
    mid, w = th
    keys = [(f, t) for f, b in brands.items() for t in b]
    arrs = [np.asarray(brands[f][t], float) for f, t in keys]
    shape = np.broadcast(*arrs).shape
    E = np.stack([np.broadcast_to(a, shape).ravel() for a in arrs], axis=-1) if shape else np.array([[float(a) for a in arrs]])
    firms = list(brands); brand = np.array([firms.index(f) for f, _ in keys], np.int64)
    q = np.array([prod[t]["q"] for _, t in keys]); Rok = np.array([prod[t]["R"] >= P["Rbar"] for _, t in keys])
    out = _demand_kernel(np.ascontiguousarray(E), q, brand, Rok, len(firms), mid, w, float(P["mu"]), float(P["mR"]))
    D = {f: {} for f in brands}
    for i, (f, t) in enumerate(keys):
        D[f][t] = out[:, i].reshape(shape) if shape else out[0, i]
    return D

def check_kernel(trials=200, seed=0):
    """Compare compiled demand with demand_numpy on random prices and lineups. Returns max abs difference."""
    rng = np.random.default_rng(seed); worst = 0.0
    for _ in range(trials):
        P = dict(BASE, mu=float(rng.choice([0.0, 0.05, 1.0, 3.0])), mR=float(rng.choice([0.0, 0.3])))
        prod = setup(P); th = theta_grid(P)
        brands = {}; shp = tuple(rng.integers(1, 5, size=int(rng.integers(0, 3))))   # one shape per trial
        for f in ("A", "B")[: int(rng.integers(1, 3))]:
            ts = [t for t in ("S", "L") if rng.random() < 0.7] or ["L"]
            arr = rng.random() < 0.6                       # within a brand: all grids or all scalars (as in the model)
            brands[f] = {t: (rng.uniform(prod[t]["c"] - 10, prod[t]["c"] + 40, size=shp) if arr
                             else float(rng.uniform(prod[t]["c"] - 10, prod[t]["c"] + 40))) for t in ts}
        a, b = demand(brands, prod, P, th), demand_numpy(brands, prod, P, th)
        for f in a:
            for t in a[f]: worst = max(worst, float(np.max(np.abs(np.asarray(a[f][t]) - np.asarray(b[f][t])))))
    return worst

def demand_numpy(brands, prod, P, th):
    """brands: {firm: {type: effective price (scalar or array)}}. Returns {firm: {type: demand}} (arrays broadcast)."""
    mid, w = th; shape = np.broadcast(*[np.asarray(e) for b in brands.values() for e in b.values()]).shape
    D = {f: {t: np.zeros(shape) for t in b} for f, b in brands.items()}
    for share, feas in ((1 - P["mR"], lambda t: True), (P["mR"], lambda t: prod[t]["R"] >= P["Rbar"])):
        if share == 0: continue
        vb, choice = {}, {}
        for f, b in brands.items():
            ts = [t for t in b if feas(t)]
            if not ts: continue
            u = np.stack([mid * prod[t]["q"] - np.asarray(b[t], float)[..., None] for t in ts], axis=-1)   # (..., N, n)
            vb[f] = u.max(-1); choice[f] = (ts, u.argmax(-1))
        if not vb: continue
        m = 0.0
        for v in vb.values(): m = np.maximum(m, v)          # broadcasts own-price grids against rival scalars
        if P["mu"] > 0:
            ex = {f: np.exp((v - m) / P["mu"]) for f, v in vb.items()}; den = np.exp(-m / P["mu"]) + sum(ex.values())
            prob = {f: ex[f] / den for f in vb}
        else:
            prob = {f: (v > 0).astype(float) for f, v in vb.items()}
        for f in vb:
            ts, idx = choice[f]
            for n, t in enumerate(ts):
                D[f][t] = D[f][t] + share * np.sum(np.where(idx == n, prob[f], 0.0) * w, axis=-1)
    return D

def premium(Q, P):
    """Compliance premium per kWh ($k/kWh) as a function of total compliant kWh Q (2026-10-09).
    scar_mode 'off': constant delta (as before). Otherwise rising supply price of compliant cells:
        delta(Q) = delta + scar_s * (Q / scar_K) ** scar_g
    scar_K = scarcity scale (kWh-units of the hard-cap K it replaces), scar_s = premium added at Q = scar_K,
    scar_g = curvature (g -> infinity approaches a hard cap at scar_K)."""
    if P.get("scar_mode", "off") == "off": return P["delta"]
    return P["delta"] + P["scar_s"] * (np.maximum(Q, 0.0) / P["scar_K"]) ** P["scar_g"]

def _rival_ck(rivals, Dall, prod):
    return sum(prod[t]["kwh"] * Dall[g][t] for g, st in rivals.items() for t, (p, c) in st.items() if c)

def _profit(f, types, comp, prices, rivals, prod, P, th, K, dmkt=None):
    """Firm f's variable profit. Compliance cost = premium * own compliant kWh, premium from scar_mode:
    'off' constant delta; 'internal' delta(own + rival compliant kWh) -- the firm sees that its own purchases
    (and the demand shift its prices cause at the rival) move the common cell price; 'taker' premium dmkt
    given (competitive cell market; cleared by the outer loop in price_equilibrium)."""
    brands = {f: {t: prices[t] - (P["tau"] if comp[t] else P.get("dom_lease", 0.0)) for t in types}}
    for g, st in rivals.items(): brands[g] = {t: p - (P["tau"] if c else P.get("dom_lease", 0.0)) for t, (p, c) in st.items()}
    Dall = demand(brands, prod, P, th); D = Dall[f]
    ck = sum(prod[t]["kwh"] * D[t] for t in types if comp[t]) if any(comp.values()) else 0.0
    mode = P.get("scar_mode", "off")
    d = premium(ck + _rival_ck(rivals, Dall, prod), P) if mode == "internal" else (dmkt if mode == "taker" else P["delta"])
    prof = sum((prices[t] - prod[t]["c"]) * D[t] for t in types) - d * ck
    return prof, ck, D

def best_response(f, types, rivals, prod, P, th, K, ngrid=None, dmkt=None, comp_fixed=None):
    """comp_fixed: {type: 0/1} -> optimize prices only, for that compliance (timing='commit')."""
    best = None
    for ct in ([tuple(comp_fixed[t] for t in types)] if comp_fixed else itertools.product((0, 1), repeat=len(types))):
        comp = dict(zip(types, ct))
        lo = np.array([prod[t]["c"] for t in types])
        hi = np.array([min(prod[t]["cap"], prod[t]["c"] + 80) if comp[t] else prod[t]["c"] + 80 for t in types])
        if np.any(hi < lo): continue
        n = ngrid or {1: 300, 2: 100}.get(len(types), 40)
        mesh = np.meshgrid(*[np.linspace(l, h, n) for l, h in zip(lo, hi)], indexing="ij")
        prof, ck, _ = _profit(f, types, comp, dict(zip(types, mesh)), rivals, prod, P, th, K, dmkt)
        prof = np.where(np.asarray(ck) <= K + 1e-9, prof, -np.inf) if np.isfinite(K) else prof
        if not np.isfinite(np.max(prof)): continue
        flat = np.asarray(prof).ravel(); top = np.argsort(-flat)[:6]
        starts = [np.array([m.ravel()[i] for m in mesh]) for i in top if np.isfinite(flat[i])]
        capped = [k for k, t in enumerate(types) if comp[t] and hi[k] == prod[t]["cap"]]   # cap-corner starts
        for k in capped:
            sl = tuple(-1 if j == k else slice(None) for j in range(len(types))); sub = np.asarray(prof)[sl]
            if np.isfinite(np.max(sub)):
                idx = np.unravel_index(np.argmax(sub), np.shape(sub)); x = hi.copy(); free = [j for j in range(len(types)) if j != k]
                for nn, j in enumerate(free): x[j] = np.linspace(lo[j], hi[j], n)[idx[nn]]
                starts.append(x)
        if len(capped) == len(types) and len(types) > 1: starts.append(hi.copy())
        fun = lambda x: _profit(f, types, comp, dict(zip(types, x)), rivals, prod, P, th, K, dmkt)
        cons = [{"type": "ineq", "fun": lambda x: K - float(fun(x)[1])}] if np.isfinite(K) else []
        x, pr = starts[0], float(fun(starts[0])[0])
        def zoom(x0, rounds=4, m=31):
            """Re-grid finely around x0 (handles steep, nearly non-smooth demand near capacity/cap boundaries)."""
            step = (hi - lo) / (n - 1); xb = np.asarray(x0, float); pb = None
            for _ in range(rounds):
                L, H = np.maximum(lo, xb - 2 * step), np.minimum(hi, xb + 2 * step)
                zm = np.meshgrid(*[np.linspace(a, b, m) for a, b in zip(L, H)], indexing="ij")
                zp, zk, _ = _profit(f, types, comp, dict(zip(types, zm)), rivals, prod, P, th, K, dmkt)
                zp = np.where(np.asarray(zk) <= K + 1e-9, zp, -np.inf) if np.isfinite(K) else zp
                if not np.isfinite(np.max(zp)): break
                j = np.unravel_index(np.argmax(zp), np.shape(zp)); xb = np.array([g[j] for g in zm]); pb = float(np.asarray(zp)[j])
                step = (H - L) / (m - 1)
            return xb, pb
        starts = starts + [zoom(s0)[0] for s0 in starts[:4]]
        for x0 in starts:
            r = minimize(lambda x: -float(fun(x)[0]), x0, method="SLSQP", bounds=list(zip(lo, hi)), constraints=cons,
                         options={"ftol": 1e-10, "maxiter": 200})
            for cand in (r.x, x0):
                pc, kc, _ = fun(cand)
                if (not np.isfinite(K) or float(kc) <= K + 1e-6) and float(pc) > pr: x, pr = np.asarray(cand, float), float(pc)
        if best is None or pr > best[0]: best = (pr, comp, dict(zip(types, map(float, x))))
    return best

def fringe_state(prod, P):
    """Competitive import fringe (2026-10-09). P['fringe'] = dict(types, markup ($k per vehicle, or {type: $k}), tariff (ad valorem,
    on cost), credit ($k the buyer receives), cap (credit only if sticker <= the product's MSRP cap)).
    The fringe is one more logit brand whose products are priced at cost x (1 + tariff) + markup, not strategically.
    Returns ({type: (EFFECTIVE price, 0)}, {type: sticker}); compliance flag 0 so the fringe neither enters the
    domestic compliant-cell market nor pays the premium (its credit, if any, comes via the lease route or the
    pre-IRA credit, which had no sourcing rule)."""
    fr = P["fringe"]; st, sticker = {}, {}
    for t in fr["types"]:
        mk = fr["markup"]; p = prod[t]["c"] * (1 + fr.get("tariff", 0.0)) + (mk[t] if isinstance(mk, dict) else mk)
        p += fr.get("comp_cost_per_kwh", 0.0) * prod[t]["kwh"]   # counterfactual: imports eligible, pay compliance cost
        cr = fr.get("credit", 0.0) if (not fr.get("cap", True) or p <= prod[t]["cap"]) else 0.0
        st[t] = (p - cr, 0); sticker[t] = p
    return st, sticker

def market_ck(state, D, prod):
    """Total compliant kWh in the market."""
    return sum(prod[t]["kwh"] * D[f][t] for f, st in state.items() for t, (p, c) in st.items() if c)

def price_equilibrium(lineups, prod, P, th, Ks, maxit=60, tol=2e-3, damp=0.5, comps=None):
    """lineups: {firm: tuple of types (may be empty)}. Returns state, profits, demands, converged flag, iterations.
    scar_mode 'taker': the common premium dmkt is updated after each round toward premium(total compliant kWh)
    (damped); convergence requires prices AND the premium to settle (premium change scaled by 100 kWh).
    comps: {firm: {type: 0/1}} compliance committed before pricing (timing='commit'); None = chosen with prices."""
    state = {f: {t: (prod[t]["c"] + 12.0, comps[f][t] if comps else 0) for t in ts} for f, ts in lineups.items() if ts}
    if P.get("fringe"): state["F"] = fringe_state(prod, P)[0]      # fixed, never best-responds
    taker = P.get("scar_mode", "off") == "taker"; dmkt = P["delta"]
    conv = False
    for it in range(maxit):
        moved = 0.0
        for f, ts in lineups.items():
            if not ts: continue
            rivals = {g: st for g, st in state.items() if g != f}
            br = best_response(f, ts, rivals, prod, P, th, Ks[f], dmkt=dmkt, comp_fixed=comps[f] if comps else None)
            if br is None: state.pop(f, None); continue
            new = {t: (br[2][t], br[1][t]) for t in ts}
            moved = max(moved, max(abs(new[t][0] - state[f][t][0]) + 10 * (new[t][1] != state[f][t][1]) for t in ts))
            state[f] = new
        if taker:
            brands = {f: {t: p - (P["tau"] if c else P.get("dom_lease", 0.0)) for t, (p, c) in st.items()} for f, st in state.items()}
            target = float(premium(market_ck(state, demand(brands, prod, P, th), prod), P))
            step = damp * (target - dmkt); dmkt += step; moved = max(moved, 100 * abs(step))
        if moved < tol: conv = True; break
    brands = {f: {t: p - (P["tau"] if c else P.get("dom_lease", 0.0)) for t, (p, c) in st.items()} for f, st in state.items()}
    D = demand(brands, prod, P, th)
    d = dmkt if taker else float(premium(market_ck(state, D, prod), P))   # 'internal'/'off': premium at total kWh
    prof = {f: sum((state[f][t][0] - prod[t]["c"] - (d * prod[t]["kwh"] if state[f][t][1] else 0.0)) * float(D[f][t])
                   for t in state[f]) - P["F"] * len(state[f]) for f in state if f != "F"}
    return state, prof, {f: {t: float(v) for t, v in d_.items()} for f, d_ in D.items()}, conv, it + 1

def actions(timing, P=None):
    """Stage-1 actions. 'joint': lineup only (compliance chosen with prices in stage 2).
    'commit': (lineup, compliance tuple) -- sourcing committed before pricing (2026-10-09)."""
    LU = lineups(P) if P else LINEUPS
    if timing == "joint": return list(LU)
    return [(la, c) for la in LU for c in itertools.product((0, 1), repeat=len(la))]

def act_label(a, timing):
    if timing == "joint": return "+".join(a)
    la, c = a; return "+".join(la) + ":" + "".join(t if ci else t.lower() for t, ci in zip(la, c))

def solve_duopoly(P, timing="joint", cache=None):
    """All pure-strategy NE of the stage-1 game over actions(timing); stage 2 prices (and compliance if 'joint')
    by best-response iteration. Returns prod, table {(actA, actB): price-game result}, list of NE action pairs.
    cache: optional path; each solved price game is appended there (pickle) and reused on rerun, so a cell whose
    games take longer than one command can be finished in several (2026-10-09; trim lineups)."""
    import pickle, os
    done = {}
    if cache and os.path.exists(cache):
        with open(cache, "rb") as fh:
            while True:
                try: k, v = pickle.load(fh); done[k] = v
                except EOFError: break
                except Exception: break
    prod = setup_reg(P); th = theta_grid(P); Ks = {"A": P["K"] / 2, "B": P["K"] / 2}; A = actions(timing, P)
    table = {}
    for aa, ab in itertools.product(A, A):
        if (ab, aa) in table:                      # symmetric firms: mirror the solved case
            table[(aa, ab)] = _swap(table[(ab, aa)]); continue
        if (aa, ab) in done: table[(aa, ab)] = done[(aa, ab)]; continue
        if timing == "joint": table[(aa, ab)] = price_equilibrium({"A": aa, "B": ab}, prod, P, th, Ks)
        else:
            table[(aa, ab)] = price_equilibrium({"A": aa[0], "B": ab[0]}, prod, P, th, Ks,
                                                comps={"A": dict(zip(*aa)), "B": dict(zip(*ab))})
        if cache:
            with open(cache, "ab") as fh: pickle.dump(((aa, ab), table[(aa, ab)]), fh)
    # A diagonal profile's role-swapped option is its own mirror image and an equilibrium iff the as-solved one is,
    # so only option 0 is returned. solve_duopoly.robust[(aA, aB)]: holds whatever continuation follows a deviation.
    eqs = stage1_equilibria(table, A)
    solve_duopoly.robust = {(aa, ab): rob for aa, ab, o, rob in eqs if o == 0}
    return prod, table, [(aa, ab) for aa, ab, o, rob in eqs if o == 0]

def _swap(r):
    """Swap the roles of A and B; any other brand (the fringe 'F') is kept as is."""
    st, pf, D, cv, n = r
    sw = lambda d: {**{k: v for k, v in d.items() if k not in ("A", "B")}, "A": d.get("B", {}), "B": d.get("A", {})}
    return (sw(st), {"A": pf.get("B"), "B": pf.get("A")}, sw(D), cv, n)

def _alts(table, A):
    """Same-action (diagonal) price games with an asymmetric outcome have a second equilibrium, the role swap
    (2026-10-09). Returns {pair: swapped result}."""
    out = {}
    for a in A:
        r = table[(a, a)]
        if abs((r[1].get("A") or 0) - (r[1].get("B") or 0)) > 1e-6: out[(a, a)] = _swap(r)
    return out

def stage1_equilibria(table, A, tol=1e-6):
    """Pure-strategy stage-1 equilibria allowing for multiple stage-2 equilibria in diagonal subgames (2026-10-09).
    Options per pair: [as solved] (+ [role swap] for asymmetric diagonals). A profile with on-path option o is an
    equilibrium (subgame-perfect under SOME selection) if no firm gains by deviating when each deviation subgame is
    assigned the continuation worst for the deviator; 'robust' if it also holds when the deviator gets the best one.
    Returns [(aA, aB, option, robust)]. Option 1 = role-swapped outcome of a diagonal pair."""
    alt = _alts(table, A)
    opts = lambda pair: [table[pair]] + ([alt[pair]] if pair in alt else [])
    pay = lambda r, f: r[1].get(f) if r[1].get(f) is not None else -np.inf
    out = []
    for aa, ab in itertools.product(A, A):
        for o, r in enumerate(opts((aa, ab))):
            pa, pb = pay(r, "A"), pay(r, "B")
            devA = [[pay(x, "A") for x in opts((x_, ab))] for x_ in A if x_ != aa]
            devB = [[pay(x, "B") for x in opts((aa, y_))] for y_ in A if y_ != ab]
            ok = all(pa >= min(d) - tol for d in devA) and all(pb >= min(d) - tol for d in devB)
            if ok:
                rob = all(pa >= max(d) - tol for d in devA) and all(pb >= max(d) - tol for d in devB)
                out.append((aa, ab, o, rob))
    return out

def solve_monopoly(P):
    """Single firm under the same brand-logit demand (no rival), full K. Benchmark for the duopoly."""
    prod = setup_reg(P); th = theta_grid(P); best = None
    for la in lineups(P):
        r = price_equilibrium({"A": la}, prod, P, th, {"A": P["K"]})
        if best is None or r[1]["A"] > best[1][1]["A"]: best = (la, r)
    return prod, best

def summarize(state, D):
    """Domestic firms only in S, L, B, small_share and code (unchanged when there is no fringe). L counts the large
    body including its standard-range trim B. Fringe ('F'): S_F, L_F, import_share, small_share_all (all brands)."""
    dom = {f: d for f, d in D.items() if f != "F"}
    S = sum(d.get("S", 0.0) for d in dom.values()); B = sum(d.get("B", 0.0) for d in dom.values())
    L = sum(d.get("L", 0.0) for d in dom.values()) + B
    code = " ".join(f + ":" + "".join(t if state[f][t][1] else t.lower() for t in sorted(state[f])) for f in sorted(state) if f != "F")
    out = dict(S=S, L=L, B=B, small_share=S / (S + L) if S + L > 0 else None, code=code)
    if "F" in D:
        SF, LF = D["F"].get("S", 0.0), D["F"].get("L", 0.0); tot = S + L + SF + LF
        out.update(S_F=SF, L_F=LF, import_share=(SF + LF) / tot if tot > 0 else None,
                   small_share_all=(S + SF) / tot if tot > 0 else None)
    return out
