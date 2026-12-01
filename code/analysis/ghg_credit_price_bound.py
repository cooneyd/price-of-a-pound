"""Upper bound on the average price of an EPA light-duty GHG credit, from Tesla (2026-11-25).
Tesla generated far more GHG credits than any other manufacturer and sold almost all of them; every dollar of its
'automotive regulatory credits' revenue (which also covers ZEV, CAFE, European pooling and other credits worldwide)
divided by the GHG tons it sold therefore bounds the average GHG price it received from ABOVE.
INPUTS (all transcribed by hand; sources in literature/sources.md, 2026-11-25 entry):
  Tesla 10-K revenue, automotive regulatory credits ($M): 2019 594, 2020 1,580, 2021 1,465 (FY2021 10-K);
    2022 1,776, 2023 1,790 (FY2023 10-K); 2024 2,763 (FY2024 10-K, XBRL R31). 2016-2018 302/360/419 from YCharts
    (not checked against filings; used only in the cumulative variant).
  EPA Automotive Trends (Tesla GHG credits, Mg, multipliers included): early credits 2009-2011 49,772; net 2012-2020
    53,565,158 and MY2021 22,003,557 (2022 report, Tables 5.19/5.11); net 2012-2022 94,733,320 (2024 report, Table 5.19,
    column read through misaligned text; implies MY2022 = 19.16 M, matching Reuters' 19.1 M); MY2023 33,896,698 (2024
    report, Table 5.11); final balance after MY2023 275,635 (2024 report, Table 5.20)."""
rev = {2016: 302, 2017: 360, 2018: 419, 2019: 594, 2020: 1580, 2021: 1465, 2022: 1776, 2023: 1790, 2024: 2763}
early, n12_20, my21, n12_22, my23, bal23 = 49_772, 53_565_158, 22_003_557, 94_733_320, 33_896_698, 275_635
my22 = n12_22 - n12_20 - my21
print(f"implied MY2022 Tesla credits: {my22/1e6:.2f} M Mg")
# (a) window: credits generated MY2021-2023, less what Tesla still held after MY2023, were sold by late 2024 (EPA balance
# as of Oct 2024); revenue 2021-2024. Credits banked before MY2021 and sold in the window would only lower the bound.
sold_a = my21 + my22 + my23 - bal23; rev_a = sum(rev[y] for y in range(2021, 2025))
print(f"(a) 2021-2024: revenue ${rev_a:,}M / {sold_a/1e6:.1f}M Mg  =>  average GHG price <= ${rev_a*1e6/sold_a:.0f}/Mg")
# (b) cumulative: all credits ever generated less the final balance (expiry ignored; it would raise the bound slightly)
sold_b = early + n12_22 + my23 - bal23; rev_b = sum(rev.values())
print(f"(b) 2016-2024: revenue ${rev_b:,}M / {sold_b/1e6:.1f}M Mg  =>  <= ${rev_b*1e6/sold_b:.0f}/Mg "
      "(excludes pre-2016 revenue, not reported separately in this source)")
