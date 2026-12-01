"""Figures for the paper draft (2026-10-09). Static print figures; palette = validated categorical slots 1-3.
Inputs: data/processed/bev_by_weight_class_year.csv, data/processed/kwh_per_label_mile.csv,
code/analysis/import_share_by_size.py (EPA MY2024), results/fringe_experiments_v5.csv. Output: paper/figures/*.pdf"""
import os, io, runpy, contextlib, collections as C
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "paper", "figures")
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"; INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "axes.axisbelow": True, "lines.linewidth": 2.0, "legend.frameon": False})

# Figure 1: BEVs by weight band over time and mean weight vs fleet
d = pd.read_csv(os.path.join(ROOT, "data/processed/bev_by_weight_class_year.csv")); d = d[(d.year >= 2013) & (d.year <= 2024)]
g = d.groupby("year")
bev = g.bev.sum(); allp = g.prod_all.sum()
band = lambda lo, hi: d[(d.wclass >= lo) & (d.wclass <= hi)].groupby("year").bev.sum().reindex(bev.index, fill_value=0) / bev
s_light, s_mid, s_heavy = band(0, 4500), band(5000, 5000), band(5500, 99999)
mw_bev = d.assign(x=d.bev * d.wclass).groupby("year").x.sum() / bev
mw_all = d.assign(x=d.prod_all * d.wclass).groupby("year").x.sum() / allp
fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.6))
for s, col, lab in ((s_light, BLUE, "$\\leq$4,500 lb"), (s_mid, AQUA, "5,000 lb"), (s_heavy, ORANGE, "$\\geq$5,500 lb")):
    ax[0].plot(s.index, 100 * s.values, color=col); ax[0].annotate(lab, (s.index[-1], 100 * s.values[-1]), xytext=(4, 0), textcoords="offset points", va="center", color=INK, fontsize=8)
ax[0].set_ylim(0, 100); ax[0].set_ylabel("Share of BEV production (%)"); ax[0].set_title("(a) BEV production by inertia-weight class", fontsize=9, loc="left")
ax[0].set_xlim(2013, 2027.5); ax[0].set_xticks([2013, 2016, 2019, 2022])
ax[1].plot(mw_bev.index, mw_bev.values, color=BLUE); ax[1].plot(mw_all.index, mw_all.values, color=INK2, linewidth=1.5, linestyle="--")
ax[1].annotate("BEVs", (2024, mw_bev.values[-1]), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8)
ax[1].annotate("All vehicles", (2024, mw_all.values[-1]), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8)
ax[1].set_ylabel("Mean inertia weight (lb)"); ax[1].set_title("(b) Production-weighted mean weight", fontsize=9, loc="left")
ax[1].set_xlim(2013, 2028.5); ax[1].set_xticks([2013, 2016, 2019, 2022])
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig1_weight_trend.pdf")); plt.close(fig)
print("fig1 2024 bands", round(s_light.iloc[-1], 3), round(s_mid.iloc[-1], 3), round(s_heavy.iloc[-1], 3), "mean", round(mw_bev.iloc[-1]), round(mw_all.iloc[-1]))
print("fig1 2022 bands", round(s_light.loc[2022], 3), round(s_mid.loc[2022], 3), round(s_heavy.loc[2022], 3))

# Figure 2: import share by weight band, MY2024 (CAFE domestic/import code), all makers vs excluding Tesla
buf = io.StringIO()
with contextlib.redirect_stdout(buf): gv = runpy.run_path(os.path.join(ROOT, "code/analysis/import_share_by_size.py"))
units = gv["units"]
bands = [("$\\leq$4,500", 0, 4500), ("5,000", 5000, 5000), ("5,500", 5500, 5500), ("6,000-6,500", 6000, 6500), ("$\\geq$7,000", 7000, 99999)]
def shares(excl):
    out = []
    for lab, lo, hi in bands:
        u = [x for x in units if lo <= x[0] <= hi and not (excl and "Tesla" in x[2])]
        tot = sum(x[5] for x in u); imp = sum(x[5] for x in u if x[4] == "import")
        out.append(imp / tot if tot else np.nan)
    return np.array(out)
sa, se = shares(False), shares(True)
fig, ax = plt.subplots(figsize=(3.3, 2.5)); x = np.arange(len(bands)); w = 0.38
ax.bar(x - w / 2 - 0.01, 100 * sa, w, color=BLUE, label="All manufacturers"); ax.bar(x + w / 2 + 0.01, 100 * se, w, color=ORANGE, label="Excluding Tesla")
for i in range(len(bands)):
    ax.text(x[i] - w / 2 - 0.01, 100 * sa[i] + 1.5, f"{100*sa[i]:.0f}", ha="center", fontsize=7, color=INK2)
    ax.text(x[i] + w / 2 + 0.01, 100 * se[i] + 1.5, f"{100*se[i]:.0f}", ha="center", fontsize=7, color=INK2)
ax.set_xticks(x); ax.set_xticklabels(["$\\leq$4.5", "5.0", "5.5", "6.0-6.5", "$\\geq$7.0"]); ax.set_xlabel("Inertia-weight class (1,000 lb)"); ax.set_ylabel("Import share (%)")
ax.set_ylim(0, 92); ax.legend(loc="upper right", fontsize=7.5); ax.grid(axis="x", visible=False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2_imports_by_weight.pdf")); plt.close(fig)
print("fig2 all", np.round(sa, 3), "exTesla", np.round(se, 3))

# Figure 3: usable kWh per 100 label miles vs weight (top-25 packs, MY2024)
k = pd.read_csv(os.path.join(ROOT, "data/processed/kwh_per_label_mile.csv")); k = k[~k.mis.astype(bool)]
b1, b0 = np.polyfit(k.w / 1000, k.k100, 1, w=np.sqrt(k.q))
fig, ax = plt.subplots(figsize=(3.3, 2.5))
ax.scatter(k.w / 1000 + np.random.default_rng(0).uniform(-0.06, 0.06, len(k)), k.k100, s=8 + 60 * k.q / k.q.max(), color=BLUE, alpha=0.55, edgecolor="white", linewidth=0.6)
xx = np.linspace(3.8, 9.2, 50); ax.plot(xx, b0 + b1 * xx, color=INK2, linewidth=1.2)
ax.plot(xx, 6.42 * xx - 2.2, color=ORANGE, linewidth=1.5, linestyle="--")
ax.annotate("weighted fit", (8.3, b0 + b1 * 8.3), xytext=(2, -14), textcoords="offset points", ha="left", fontsize=7.5, color=INK2)
ax.annotate("model: $k(z)=6.42z-2.2$", (6.6, 6.42 * 6.6 - 2.2), xytext=(-4, 12), textcoords="offset points", ha="right", fontsize=7.5, color=INK)
ax.set_xlabel("Inertia weight (1,000 lb)"); ax.set_ylabel("Usable kWh per 100 label mi")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3_kwh_per_mile.pdf")); plt.close(fig)
print("fig3 fit slope per 1000 lb", round(b1, 2), "intercept", round(b0, 2), "n", len(k))

# Figure 4: benchmark small share vs compliance premium. Exact solution: interior Mussa-Rosen prices
# p_j = (q_j + c_hat_j)/2 with q_S = sigma, q_L = 1, theta ~ U[0,1], plus the single-product corners; compliance per
# vehicle chosen to maximize profit. (Checked against brute force in code/model/benchmark_props.py.)
def solve_bench(sig, chS, chL):
    cands = []
    xS = (sig * chL - chS) / (2 * sig * (1 - sig)); xL = ((1 - sig) - (chL - chS)) / (2 * (1 - sig))
    if xS > 0 and xL > 0:
        pS, pL = (sig + chS) / 2, (1 + chL) / 2; cands.append(((pS - chS) * xS + (pL - chL) * xL, xS, xL))
    if chL < 1: cands.append(((1 - chL) ** 2 / 4, 0.0, (1 - chL) / 2))
    if chS < sig: cands.append(((sig - chS) ** 2 / (4 * sig), (sig - chS) / (2 * sig), 0.0))
    return max(cands) if cands else (0.0, 0.0, 0.0)
sig, aS_, aL_, kS_, kL_, tau_, pb_ = 0.877, 0.22, 0.26, 0.774, 1.120, 0.075, 0.10   # v6 (2026-11-25): sigma and packs from calibration v6
cs, cl = aS_ + pb_ * kS_, aL_ + pb_ * kL_
ds = np.arange(0, 0.1201, 0.0005); sh = []
for dd in ds:
    best = max(solve_bench(sig, cs - (tau_ - dd * kS_) * c1, cl - (tau_ - dd * kL_) * c2) for c1 in (0, 1) for c2 in (0, 1))
    sh.append(best[1] / (best[1] + best[2]))
_, xs0, xl0 = solve_bench(sig, cs, cl); base = xs0 / (xs0 + xl0)
fig, ax = plt.subplots(figsize=(4.6, 2.8))
ax.plot(1000 * ds, 100 * np.array(sh), color=BLUE)
ax.axhline(100 * base, color=INK2, linestyle=":", linewidth=1.2)
for v, lab in ((tau_ / kL_, "$\\delta_L=\\tau/e_L$"), (tau_ / kS_, "$\\delta_S=\\tau/e_S$")):
    ax.axvline(1000 * v, color=ORANGE, linestyle="--", linewidth=1.2); ax.annotate(lab, (1000 * v, 64), xytext=(3, 0), textcoords="offset points", fontsize=8)
ax.annotate("no credit", (118, 100 * base), xytext=(0, 4), textcoords="offset points", ha="right", fontsize=8, color=INK2)
ax.annotate("both comply", (18, 40), fontsize=8, color=INK2); ax.annotate("only small\ncomplies", (70, 40), fontsize=8, color=INK2)
ax.set_xlabel("Compliance premium $\\delta$ (\\$ per kWh)"); ax.set_ylabel("Small-vehicle share (%)"); ax.set_ylim(30, 75); ax.set_xlim(0, 120)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig4_benchmark.pdf")); plt.close(fig)
print("fig4 share at 0, peak, base:", round(sh[0], 3), round(max(sh), 3), "at", round(1000 * ds[int(np.argmax(sh))], 1), round(base, 3))


# Figure 5: GHG credit per MY2024 BEV vs inertia weight, by compliance class (2026-11-25)
g = pd.read_csv(os.path.join(ROOT, "data/processed/bev_ghg_credit_my2024.csv")); g = g[g["prod"] > 0]
fig, ax = plt.subplots(figsize=(4.6, 2.8)); rng = np.random.default_rng(1)
for tr, col, lab in ((False, BLUE, "Cars"), (True, ORANGE, "Light trucks")):
    q = g[g.truck == tr]
    ax.scatter(q.w / 1000 + rng.uniform(-0.07, 0.07, len(q)), q.usd40, s=8 + 70 * q["prod"] / g["prod"].max(), color=col, alpha=0.6, edgecolor="white", linewidth=0.6, label=lab)
ax.set_xlabel("Inertia weight (1,000 lb)"); ax.set_ylabel("GHG credit per vehicle (\\$, at \\$40/t)")
ax.legend(loc="lower right", fontsize=8); ax.set_ylim(1000, 2900)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig5_ghg_credit.pdf")); plt.close(fig)
print("fig5 done")

# Figure 6 (2026-11-25): the regulatory price of a pound. (a) slopes per 1,000 lb next to the cost of weight;
# (b) notches in $ per vehicle. Inputs: results/size_wedges.csv, results/depreciation_notch.csv (code/analysis/size_wedges.py)
w = pd.read_csv(os.path.join(ROOT, "results/size_wedges.csv")).set_index("item")["per1000"]
dn = pd.read_csv(os.path.join(ROOT, "results/depreciation_notch.csv"))
fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.9), gridspec_kw=dict(width_ratios=[1.25, 1]))
items = [("Battery cost of weight, 2024", w["Battery cost of weight (2024, $100/kWh)"], None, INK2),
         ("Fall in battery cost, 2022-24", w["Battery price fall 2022-2024 (relative subsidy to weight)"], None, AQUA),
         ("GHG credit, \\$40/t (x1.5 mult.)", w["GHG standards credit ($40/Mg)"], w["GHG standards credit ($40/Mg, x1.5 multiplier)"], BLUE),
         ("GHG credit, \\$100/t bound (x1.5)", w["GHG standards credit ($100/Mg)"], w["GHG standards credit ($100/Mg, x1.5 multiplier)"], "#9cc2ee"),
         ("30D sourcing, \\$20/kWh (\\$67/kWh)", w["30D credit, sourcing cost $20/kWh"], w["30D credit, sourcing cost $67/kWh"], ORANGE)]
for i, (lab, v, hi, col) in enumerate(items):
    y = len(items) - 1 - i
    ax[0].barh(y, v, color=col, height=0.55)
    if hi is not None: ax[0].plot([v, hi], [y, y], color=col, linewidth=1.2); ax[0].plot([hi], [y], marker="|", color=col, markersize=8)
    ax[0].annotate(f"{v:+,.0f}" if i else f"{v:,.0f}", (v, y), xytext=(4 if v >= 0 else -4, 7), textcoords="offset points",
                   ha="left" if v >= 0 else "right", fontsize=7.5, color=INK)
ax[0].set_yticks(range(len(items))); ax[0].set_yticklabels([x[0] for x in items][::-1], fontsize=7.5)
ax[0].axvline(0, color=INK2, linewidth=0.8); ax[0].set_xlabel("\\$ per 1,000 lb of inertia weight")
ax[0].set_title("(a) Slopes", fontsize=9, loc="left"); ax[0].grid(axis="y", visible=False); ax[0].set_xlim(-1600, 2900)
d24 = dn[(dn.regime.str.startswith("2024")) & (dn.price == 70000)].set_index("tax_rate").pv_gain
d25 = dn[(~dn.regime.str.startswith("2024")) & (dn.price == 70000)].set_index("tax_rate").pv_gain
gs = float(w.attrs.get("x", 0)) if False else None
notches = [("GHG light-truck class, \\$40-100/t", 558, 1395), ("280F, GVWR > 6,000 lb, 2024", d24[0.21], d24[0.37]),
           ("280F, GVWR > 6,000 lb, 2025", d25[0.21], d25[0.37]), ("30D cap class, price \\$55-80k", 7500, 7500)]
for i, (lab, lo, hi) in enumerate(notches):
    y = len(notches) - 1 - i
    ax[1].plot([lo, hi], [y, y], color=BLUE if i == 0 else (ORANGE if i == 3 else AQUA), linewidth=6, solid_capstyle="butt")
    if lo == hi: ax[1].plot([lo], [y], marker="s", color=ORANGE, markersize=6)
    ax[1].annotate(f"{lo/1000:.1f}" + (f"-{hi/1000:.1f}" if hi != lo else "") + "k", (hi, y), xytext=(5, 0), textcoords="offset points", va="center", fontsize=7.5)
ax[1].set_yticks(range(len(notches))); ax[1].set_yticklabels([x[0] for x in notches][::-1], fontsize=7.5)
ax[1].set_xlabel("\\$ per vehicle"); ax[1].set_xlim(0, 10500); ax[1].grid(axis="y", visible=False)
ax[1].set_title("(b) Notches", fontsize=9, loc="left")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig6_price_of_a_pound.pdf")); plt.close(fig)
print("fig6 notches", notches)

# Figure 7 (2026-11-25): SUVs/pickups/vans above 6,000 lb GVWR and mean inertia weight by footprint, BEV vs other.
# Input: results/gvwr_by_footprint.csv (code/analysis/gvwr_lines.py)
t = pd.read_csv(os.path.join(ROOT, "results/gvwr_by_footprint.csv")); t = t[t.bev_prod > 0]
x = np.arange(len(t)); fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.6))
for col, lab, c, dx in (("bev", "BEVs", BLUE, -0.17), ("ice", "Other vehicles", INK2, 0.17)):
    ax[0].bar(x + dx, 100 * t[f"{col}_agree"], width=0.3, color=c, label=lab)
    ax[0].errorbar(x + dx, 100 * t[f"{col}_agree"], yerr=[np.zeros(len(t)), 100 * (t[f"{col}_either"] - t[f"{col}_agree"])], fmt="none", ecolor=c, elinewidth=1, capsize=2)
    ax[1].plot(x, t[f"{col}_w"], color=c, marker="o", markersize=3, label=lab)
for a in ax: a.set_xticks(x); a.set_xticklabels(t.band.str.replace("[", "").str.replace(")", ""), fontsize=7); a.set_xlabel("Footprint (sq ft)")
ax[0].set_ylabel("GVWR > 6,000 lb (%)"); ax[0].set_title("(a) Above the 6,000-lb GVWR line", fontsize=9, loc="left"); ax[0].legend(fontsize=7.5)
ax[1].set_ylabel("Mean inertia weight (lb)"); ax[1].set_title("(b) Weight at a given footprint", fontsize=9, loc="left")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig7_gvwr_footprint.pdf")); plt.close(fig)

# Figure 8 (2026-11-25): GVWR histogram around 6,000 lb, hand-collected MY2024 ratings (results/gvwr_histogram.csv,
# code/analysis/gvwr_bunching.py). Right-closed 100-lb bins; the line is drawn at 6,000.
h = pd.read_csv(os.path.join(ROOT, "results/gvwr_histogram.csv"))
fig, ax = plt.subplots(figsize=(6.5, 2.6))
x = h.bin_lower_exclusive + 50
ax.bar(x, h.cmp, width=90, color=INK2, alpha=0.55, label="Comparison SUVs, pickups, vans (non-BEV)")
ax.bar(x, h.bev, width=90, bottom=h.cmp, color=BLUE, label="BEV SUVs and pickups")
ax.axvline(6000, color=ORANGE, linestyle="--", linewidth=1.3)
ax.annotate("Section 280F caps apply\nat or below 6,000 lb", (6000, ax.get_ylim()[1] * 0.80), xytext=(-6, 0), ha="right", textcoords="offset points", fontsize=7.5, color=INK)
ax.set_xlabel("Gross vehicle weight rating (lb), 100-lb bins"); ax.set_ylabel("Model-ratings")
ax.legend(fontsize=7.5, loc="upper left"); ax.set_xlim(5000, 7000)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig8_gvwr_bunching.pdf")); plt.close(fig)
