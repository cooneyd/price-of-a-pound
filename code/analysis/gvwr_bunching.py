"""Bunching of manufacturer-rated GVWR at 6,000 lb, MY2024 SUVs/pickups/vans (2026-11-25).
Pre-specification: notes/project-log.md, '2026-11-25 - PRE-SPECIFICATION: bunching at 6,000 lb GVWR'.
Data: data/hand/gvwr_my2024.csv, hand-collected from iseecars.com 'Weight Rating' (= GVWR; checked against the
Washington State DES vehicle-specifications database for the Blazer EV AWD, 6,504 lb), one row per model x distinct
GVWR. group: bev = BEV SUVs/pickups with MY2024 EPA production >= 1,000 (missing: Mach-E, ZDX, EQE/EQS SUV, Solterra,
I-Pace, XC40/C40 Recharge, Macan Electric, Fisker Ocean, Wagoneer S -- no GVWR found); cmp = non-BEV SUV/pickup/van
families with footprint 52-62 sq ft and production >= 15,000 (missing: Acura MDX). Under 280F(d)(5) a truck/van/SUV
'rated at 6,000 pounds ... or less' is capped, so 6,000 itself counts as at or below the line.
Tests (pre-specified): share of units above 6,000 in [5,700, 6,300] and [5,850, 6,150], one-sided exact binomial vs
0.5; Fisher exact test BEV vs comparison. Post hoc (labelled as such in the paper): (6,000, 6,050] vs [5,950, 6,000]."""
import os, pandas as pd, numpy as np
from scipy.stats import binomtest, fisher_exact
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = pd.read_csv(os.path.join(ROOT, "data/hand/gvwr_my2024.csv"))
twins = d[d.group == "twin"]; d = d[d.group != "twin"].drop_duplicates(["group", "make", "model", "gvwr"])  # twins: gasoline counterparts, descriptive only
print(f"units: {len(d)} ({(d.group=='bev').sum()} BEV, {(d.group=='cmp').sum()} comparison); models: "
      f"{d[d.group=='bev'].model.nunique()} BEV, {d[d.group=='cmp'].model.nunique()} comparison")
rows = []
def test(q, lo, hi, lab, win):
    w = q[(q.gvwr >= lo) & (q.gvwr <= hi)]; a = int((w.gvwr > 6000).sum()); n = len(w)
    p = binomtest(a, n, 0.5, alternative="greater").pvalue if n else np.nan
    rows.append(dict(sample=lab, window=win, above=a, below=n - a, share_above=a / n if n else np.nan, p_one_sided=p))
    return a, n
for win, (lo, hi) in (("[5,700, 6,300]", (5700, 6300)), ("[5,850, 6,150]", (5850, 6150)), ("[5,950, 6,050] (post hoc)", (5950, 6050))):
    out = {}
    for lab, q in (("BEV", d[d.group == "bev"]), ("Comparison", d[d.group == "cmp"]), ("Pooled", d)):
        out[lab] = test(q, lo, hi, lab, win)
    (a1, n1), (a2, n2) = out["BEV"], out["Comparison"]
    rows.append(dict(sample="BEV vs comparison (Fisher, two-sided)", window=win, above=np.nan, below=np.nan,
                     share_above=np.nan, p_one_sided=fisher_exact([[a1, n1 - a1], [a2, n2 - a2]])[1]))
# model-level version: each model counts once per side if it has any unit on that side within the window
for win, (lo, hi) in (("[5,850, 6,150] model-level", (5850, 6150)),):
    for lab, q in (("BEV", d[d.group == "bev"]), ("Comparison", d[d.group == "cmp"]), ("Pooled", d)):
        w = q[(q.gvwr >= lo) & (q.gvwr <= hi)]
        up = set(w[w.gvwr > 6000].model); dn = set(w[w.gvwr <= 6000].model)
        a, n = len(up), len(up) + len(dn)
        rows.append(dict(sample=lab, window=win, above=a, below=len(dn), share_above=a / n if n else np.nan,
                         p_one_sided=binomtest(a, n, 0.5, alternative="greater").pvalue if n else np.nan))
r = pd.DataFrame(rows); print(r.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
r.to_csv(os.path.join(ROOT, "results/gvwr_bunching.csv"), index=False)
# histogram, 100-lb bins, 5,000-7,000
bins = np.arange(5000, 7100, 100) + 0.5          # right-closed bins (5,000, 5,100], ..., so 6,000 itself is 'at or below'
h = pd.DataFrame({lab: np.histogram(q.gvwr, bins)[0] for lab, q in (("bev", d[d.group == "bev"]), ("cmp", d[d.group == "cmp"]))}, index=(bins[:-1] - 0.5).astype(int))
h.index.name = "bin_lower_exclusive"
tot = h.bev + h.cmp
cf = tot.loc[[5700, 5800, 6200, 6300]].mean()
print(f"pooled count in (6,000, 6,100]: {tot.loc[6000]}; in (5,900, 6,000]: {tot.loc[5900]}; mean of (5,700-5,900] and (6,200-6,400] bins: {cf:.1f}")
print(h.T.to_string())
h.to_csv(os.path.join(ROOT, "results/gvwr_histogram.csv"))
# exact kilogram values just above the line (European/Asian ratings are set in kg)
near = d[(d.gvwr > 6000) & (d.gvwr <= 6050)].assign(kg=lambda x: (x.gvwr * 0.45359237).round(0))
print("\nunits rated 6,001-6,050 lb:"); print(near[["group", "make", "model", "config", "gvwr", "kg"]].to_string(index=False))
print("\nunits rated 5,950-6,000 lb:"); print(d[(d.gvwr >= 5950) & (d.gvwr <= 6000)][["group", "make", "model", "config", "gvwr"]].to_string(index=False))
print("\ngasoline counterparts (descriptive):"); print(twins[["make", "model", "config", "gvwr", "curb"]].to_string(index=False))
