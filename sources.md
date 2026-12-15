# Sources - Nashville Metro Energy Benchmarking, 2026-12-15

Per-figure source audit. Every figure in brief-draft.md traces to stats.json, which reproduces from data/energy_raw.csv via code/build_stats.py; code/verify_independent.py recomputes the decisive figures from the CSV with a separate standard-library implementation (9 checks, all PASS).

## Primary dataset
- Metro Energy Use Intensity Benchmarking view, Metro_Energy_Use_Intensity_Benchmarking_view, ArcGIS FeatureServer layer 0 (Table), Metropolitan Government of Nashville and Davidson County (NashvilleOpenData org, services2.arcgis.com/HdTo6HJqh92wn4D8). Pulled 2026-12-15 with code/pull_data.py via REST pagination; server count 675 matches pulled rows 675 (data/pull_log.json). Service metadata in the pull log records dataLastEditDate 1729094655332 (October 2024).
- Fields used: Year, Department, Building_Name, Building_Address, Square_Footage, EUI, CBECS_2018_EUI, CBECS_2018_US_South_EUI, National_EUI_Percent_Diff and Regional_EUI_Percent_Diff (audit definition check only, never quoted), Total_Energy_Use_kBTU, Electricity_Use_kWh, Natural_Gas_Use_therms, Total_Energy_Costs, Electricity_Costs, Natural_Gas_Costs, CBECS_Building_Category, EnergyStar_Building_Type, EnergyStar_Building_Category. The service also publishes chilled water, steam, and ECI fields; chilled water and steam are recorded on 10 rows each and ECI is not analyzed in this brief.

## Figure-by-figure
- Rows, years, buildings: 675 rows; Year Counter 2021: 335, 2022: 340; 340 distinct Building_Name values, 331 distinct Building_Address values; 335 buildings in both years, 5 only in 2022, 0 only in 2021 (stats.json rows_total, years, unique_buildings_by_name, unique_addresses, buildings_both_years, buildings_only_2022, buildings_only_2021).
- Valid-EUI basis: 674 rows with EUI above zero; the one zero row is Police - Aviation / K9, General Services, 2022, 9,466 sq ft (stats.json valid_eui_rows, zero_eui_rows, zero_eui_record; audit sentinel counts in data/audit_output.txt).
- Overall EUI: median 60.8, mean 93.56, min 0.6, max 1,297.9 (stats.json overall_eui). Area-weighted EUI 65.95 is derived (total energy over total square footage on the same 674 rows).
- Benchmark: 253 of 674 rows above CBECS_2018_EUI (37.54 percent, derived); median recomputed standard percent difference -12.99 percent overall and +33.18 percent among above-benchmark rows (derived); regional South benchmark: 258 of 674 above (38.28 percent, derived) (stats.json benchmark_national, benchmark_regional_south).
- Published percent-difference definition: audit recomputation in data/audit_output.txt (symmetric definition matches on 665 of 674 rows within 0.2pp, median gap 0.04; standard definition median gap 4.16pp, max 871.81pp).
- By year and by department and by CBECS category: stats.json by_year, by_department, by_cbecs_category; every share is computed on the stated basis in that block.
- Top rows: stats.json top10_by_eui (all Radio Tower sites, 280-459 sq ft), top10_by_std_diff_pct, top8_by_cost (Main Library 2022 $1,021,927.14 highest), top10_by_eui_min_10000_sqft, radio_tower_rows (14) and radio_tower_max_sqft (459).
- Totals: square footage 40,692,923; total energy 2,682,980,776 kBTU; total costs $67,851,995.23; electricity costs $55,791,423.87; natural gas costs $8,504,660.46 (stats.json totals_all_rows, all 675 rows).

## Derived figures
Labeled derived in the brief and computed in stats.json: all percent differences against CBECS benchmarks (standard definition), above-benchmark shares, area-weighted EUI values, department floor-area and cost shares, the electricity / natural gas / other cost mix (82.23 / 12.53 / 5.24 percent), the human-scale conversions (1 in 2.66 building-years above benchmark; $1.67 recorded cost per square foot across all rows).
