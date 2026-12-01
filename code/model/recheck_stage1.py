"""Recompute stage-1 lineup equilibria from stored payoff tables with the 2026-10-09 rule (duopoly_v1.stage1_equilibria:
asymmetric same-lineup price games have two role-swapped equilibria). Compares with the stored equilibrium sets.
usage: recheck_stage1.py <payoff csv> [<payoff csv> ...]   (joint timing; equilibria file = name without _payoffs)"""
import os, sys, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duopoly_v1 as D
L = ["S", "L", "S+L"]
for f in sys.argv[1:]:
    p = pd.read_csv(f); e = pd.read_csv(f.replace("_payoffs", ""))
    for c in p.cell.unique():
        q = p[p.cell == c]
        table = {(r.lineup_A, r.lineup_B): ({}, {"A": r.profit_A, "B": r.profit_B}, {}, r.converged, 0) for _, r in q.iterrows()}
        new = sorted({tuple(sorted((a, b))) + (rob,) for a, b, o, rob in D.stage1_equilibria(table, L)})
        old = sorted({tuple(sorted((a, b))) for a, b in zip(e[e.cell == c].lineup_A, e[e.cell == c].lineup_B) if a != "none"})
        same = sorted({x[:2] for x in new}) == old
        print(f"{os.path.basename(f):42s} {c:13s} {'same' if same else 'CHANGED'} "
              + "; ".join(f"{a}|{b} {'robust' if r else 'selection-dependent'}" for a, b, r in new))
