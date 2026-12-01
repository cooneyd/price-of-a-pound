"""The regulatory price of vehicle size: what each MY2024-era rule paid per 1,000 lb of BEV inertia weight, next to
what a pound costs (2026-11-25). Writes results/size_wedges.csv and results/depreciation_notch.csv.

SLOPES (continuous schedules; $ per 1,000 lb at the MY2024 specifications, range R ~ 2.94 hundred label miles):
  battery cost of weight     p_b * k' * R, k' = 6.42 usable kWh per 100 label mi per 1,000 lb (kwh_per_label_mile.py,
                             clean unweighted); p_b $100/kWh (2024), $130 (2022).
  non-battery cost of weight b1 = $3k per 1,000 lb: ILLUSTRATIVE (model parameter, no direct source), range 2-4.
  30D sourcing               -delta * k' * R: the credit is flat but compliance costs delta per kWh (model; delta0
                             $20/kWh plentiful; $67-97/kWh is the level at which compliance exhausts the credit).
  GHG standards credit       production-weighted slope of credit on inertia weight among MY2024 BEVs
                             (ghg_credit_gradient.py), $ at $40/Mg (illustrative; range 0-80), x1.5 multiplier MY23-24.
                             $100/Mg: upper bound on the average price Tesla received (ghg_credit_price_bound.py:
                             2021-24 credit revenue / MY2021-23 GHG credits sold <= $104/Mg). An earlier $200 sensitivity
                             (Linn-implied compliance-cost value) was dropped: it exceeds what the market paid. Trade prices: ~$36-63 (2012-13, Leard & McConnell 2017), ~$35
                             (MY2016, Ori 2018 from Tesla 10-Ks). Linn (2023) values 2022 incentives at $2,700 for 45->55
                             sq ft and $3,100 for car->truck, which at MY2024 curves imply roughly $230-410/Mg.
NOTCHES (discrete):
  GHG car -> light truck      at the BEV mean footprint, target_truck(f)*VMT_t - target_car(f)*VMT_c, Mg x $/Mg.
  30D MSRP cap class          $7,500 for a vehicle priced in ($55k, $80k] if classed SUV/van/pickup instead of car.
  280F 6,000-lb GVWR          PV of tax saving from escaping the luxury-auto depreciation caps (business buyer,
                             100% business use), computed below."""
import os, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
kp, R = 6.42, 2.94
rows = []
add = lambda **k: rows.append(k)
for pb, yr in ((0.130, "2022"), (0.100, "2024")):
    add(item=f"Battery cost of weight ({yr}, ${pb*1000:.0f}/kWh)", kind="cost", per1000=1000 * pb * kp * R)
add(item="Non-battery cost of weight (b1, illustrative)", kind="cost", per1000=3000.0)
add(item="Battery price fall 2022-2024 (relative subsidy to weight)", kind="technology", per1000=1000 * 0.03 * kp * R)
for d in (0.020, 0.067):
    add(item=f"30D credit, sourcing cost ${d*1000:.0f}/kWh", kind="regulation", per1000=-1000 * d * kp * R)
b = pd.read_csv(os.path.join(ROOT, "data/processed/bev_ghg_credit_my2024.csv"))
X = np.column_stack([np.ones(len(b)), b.w / 1000]); s = np.sqrt(b["prod"].values)[:, None]
slopeMg = np.linalg.lstsq(X * s, b.Mg.values * s[:, 0], rcond=None)[0][1]
for price, mult in ((40, 1.0), (40, 1.5), (80, 1.0), (100, 1.0), (100, 1.5)):
    add(item=f"GHG standards credit (${price}/Mg{', x1.5 multiplier' if mult > 1 else ''})", kind="regulation", per1000=slopeMg * price * mult)
f = np.average(b.f, weights=b["prod"])
car = min(max(3.39 * f - 0.4, 138.6), 189.5) * 195264 / 1e6; trk = min(max(3.77 * f + 17.4, 172.1), 296.5) * 225865 / 1e6
notch_ghg = (trk - car) * 40
print(f"Linn (2023) implied $/Mg: footprint 45->55 car: {2700/(3.39*10*195264/1e6):.0f}; car->truck at 50 sq ft: "
      f"{3100/((3.77*50+17.4)*225865/1e6-(3.39*50-0.4)*195264/1e6):.0f}; class step at $100/Mg: ${(trk-car)*100:,.0f}")
t = pd.DataFrame(rows); t["share_of_2024_MC"] = t.per1000 / (1000 * 0.10 * kp * R + 3000)
print(f"GHG slope {slopeMg:.2f} Mg per 1,000 lb; mean BEV footprint {f:.1f} sq ft: car {car:.1f} Mg, truck {trk:.1f} Mg, "
      f"class step {trk-car:.1f} Mg = ${notch_ghg:,.0f} at $40/Mg (${1.5*notch_ghg:,.0f} with multiplier)")
print(t.to_string(index=False, formatters={"per1000": "{:,.0f}".format, "share_of_2024_MC": "{:+.1%}".format}))
t.to_csv(os.path.join(ROOT, "results/size_wedges.csv"), index=False)

# --- 280F notch: present value of escaping the luxury-auto caps at > 6,000 lb GVWR -------------------------------
# Caps (Rev. Proc. 2024-13, placed in service 2024): yr1 $12,400 (+$8,000 if bonus claimed = $20,400), yr2 $19,800,
# yr3 $11,900, later $7,160/yr until the basis is recovered. Bonus % for 2024 placements: 60 (Rev. Proc. 2024-13 s.2.02).
# Above 6,000 lb GVWR: no caps; bonus 60% + 5-year MACRS (half-year) on the rest. 179 SUV limit ($30,500, 2024) does
# not bind because bonus depreciation is not subject to it. 100% business use; no 45W basis reduction (shown separately).
MACRS5 = [0.20, 0.32, 0.192, 0.1152, 0.1152, 0.0576]
def schedule(P, capped, bonus):
    if not capped:
        dep = [bonus * P] + [0.0] * 5; rest = (1 - bonus) * P
        for i, m in enumerate(MACRS5): dep[i] += m * rest
        return dep
    caps = [20400 if bonus > 0 else 12400, 19800, 11900] + [7160] * 40
    base = [bonus * P + MACRS5[0] * (1 - bonus) * P] + [m * (1 - bonus) * P for m in MACRS5[1:]]
    dep, left = [], P
    for i, cap in enumerate(caps):
        want = base[i] if i < len(base) else left
        d = min(cap, want, left); dep.append(d); left -= d
        if left <= 1e-6: break
    return dep
pv = lambda xs, r: sum(x / (1 + r) ** i for i, x in enumerate(xs))   # first deduction at t = 0 (year of purchase)
out = []
for P in (60000, 70000, 80000, 100000):
    for bonus, lab in ((0.6, "2024 placement (60% bonus)"), (1.0, "after Jan 19, 2025 (100% bonus, P.L. 119-21)")):
        for tax in (0.21, 0.37):
            for r in (0.05,):
                gain = tax * (pv(schedule(P, False, bonus), r) - pv(schedule(P, True, bonus), r))
                out.append(dict(price=P, regime=lab, tax_rate=tax, disc=r, pv_gain=round(gain)))
o = pd.DataFrame(out); print("\nPV of tax saving from GVWR > 6,000 lb (business buyer, 100% business use):")
print(o.pivot_table(index="price", columns=["regime", "tax_rate"], values="pv_gain").to_string())
o.to_csv(os.path.join(ROOT, "results/depreciation_notch.csv"), index=False)
