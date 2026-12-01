# Data sources

## Confirmed to exist (seen this project)
- MacKenzie (2020), 2019 EV infrastructure and purchase choice survey. Stated-choice data on price,
  range, charging access. doi 10.7910/DVN/MOT6PN. Not yet downloaded.

## Status of candidate sources (updated 2026-10-07)
- OBTAINED: fueleconomy.gov all-years vehicle data (see log).
- OBTAINED: EPA Trends detailed dashboard, table A2 by weight class (see log). Tables A1 (manufacturer) and A3
  (drive type) are aggregate; no model-level weight/production before MY2024 exists in public EPA files found.
- SALES: public model-level figures are KBB/Cox ESTIMATES by calendar quarter (embedded in
  code/analysis/production_vs_sales.py). Argonne model-level reporting ended Nov 2019.
- STILL NEEDED: MSRP by model and model year (the 'expensive' half of the stylized fact). No source yet.
- STILL NEEDED: DOE/IRS lists of 30D-eligible vehicles by period (not yet located).
- Not obtained: MacKenzie (2020) stated-choice data.

## Needed before any empirical claim
- Same-firm lineups in US vs Europe (tests trade/standards channels against fixed-cost and demand channels).
- Small ICE car exits vs small EV absence (is this EV-specific?).

## Log
(Record each download: source, date, URL/DOI, file name in data/raw/, any cleaning in data/processed/.)
- 2026-10-07: EPA Automotive Trends, MY2024 Fuel Economy and Technology Data (model-type level, 1,978 rows,
  164 cols) -> data/raw/model-year-2024-fuel-economy-and-technology-data.csv. Downloaded by Derek from
  https://www.epa.gov/system/files/other-files/2026-05/model-year-2024-fuel-economy-and-technology-data.csv
  Useful fields: unadjusted and label kWh/100 mi, label approach (2-cycle vs 5-cycle), inertia weight
  (500 lb bins), driving range, production volume, carline class. 'Batt Energy Capacity' is NOT kWh:
  it is amp-hours, CONFIRMED by manufacturer text in the file's 'HEV-EV Comments' column (BMW: "Battery Energy
  Capacity 210,6 Ah, Total Voltage of Battery Pack(s) 398,5 V, Battery Specific Energy 149 Wh/kg"; Volvo/Polestar:
  "404 Volt, 202 Ah capacity, 166 Whr/kg"). Hybrids and 48V mild hybrids give plausible Ah x V products
  (Honda CR-V hybrid 4.1 Ah x 263 V = 1.08 kWh). No public data dictionary found (searched EPA Trends docs,
  49 CFR 537.7, NHTSA CAFE PIC FAQ). Energy = Ah x 'Ttl Volt Batt Pk' / 1000, but the voltage basis
  (nominal vs maximum) varies by maker; one comment notes pack voltage "can vary from 450 to 850".
  Some rows broken (Audi Q4, Maserati, VinFast). Usable vs gross unknown.
  'Batt Specific Energy' (Wh/kg) present for many rows: possible route to pack mass; cell vs pack basis unknown.
- 2026-10-07: EPA MY2024 Footprint Data (2,085 rows; wheelbase, track width, footprint, CAFE/GHG targets,
  production) -> data/raw/model-year-2024-footprint-data.csv. Same source page. Not yet merged.
- 2026-10-07: fueleconomy.gov all-years vehicle data -> data/raw/vehicles.csv (50,407 rows, 84 cols; MY1984-2027,
  2027 preliminary) and data/raw/'vehicles csv data dictionary.txt'. Downloaded by Derek from
  https://www.fueleconomy.gov/feg/download.shtml ('Unzipped CSV File' + 'Documentation'). 1,608 BEV rows.
  evMotor = motor power (kW), NOT battery; no weight, production, price or battery fields.
- 2026-10-07: EPA Trends detailed dashboard, table A2 'by weight class', exported unfiltered by Derek ->
  data/raw/epa_trends_A2_weight_class_export.csv (3,570 rows; vehicle type x weight class x MY1975-2025;
  MY2025 preliminary without BEV shares). Dashboard:
  https://edap.epa.gov/public/single/?appid=18c705d2-35a3-4410-9428-0eb9dfd64c4f&sheet=c4b6306c-cb22-4995-a834-744c8d892076&opt=currsel&select=clearall
  Cells contain thousands separators (e.g. '1,286'). 2024 BEV production 1,070,140.

## Processed files (all rebuilt from raw by scripts in code/analysis/)
- bev_my2024_model_types.csv: 258 BEV model types, 1,072,071 units (Maserati/VinFast excluded; Q4 40 unit swap
  fixed; separate-compliance-category production summed) <- consumption_weight_slope.py
- pack_review_base.csv / pack_review.csv: top-25 packs, 85.2% of production <- pack_review_base.py, pack_review.py
- kwh_per_label_mile.csv <- kwh_per_label_mile.py
- bev_lineup_by_year.csv <- lineup_by_year.py
- bev_by_weight_class_year.csv <- bev_weight_by_year.py
- production_vs_kbb_sales_2024.csv <- production_vs_sales.py
- (import shares printed only) <- import_share_by_size.py
