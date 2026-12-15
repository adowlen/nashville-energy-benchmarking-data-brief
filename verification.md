# Verification - Nashville Metro Energy Benchmarking brief, 2026-12-15

Python environment: system python3 (pandas, numpy, requests, matplotlib, Pillow verified importing together).

## Thesis (story gate 13.1, recorded before the analysis, in reviewer-notes.md)
Metro Nashville's published building energy benchmarking records show energy use intensity concentrated in a subset of buildings and departments, with a measurable share of buildings sitting above the CBECS 2018 national benchmark for their building category, and total energy cost concentrated in the departments that operate the largest floor area.

## Pre-flight audit
Script: code/audit.py. Output: data/audit_output.txt. Result: AUDIT PASS, run before build_stats, charts, and prose (audit was run first; a definition-check addition was made to the audit and it was re-run, still before build_stats was executed for the final stats).

- Zero/null sentinel handling: counted per numeric field in data/audit_output.txt. EUI: null 0 / zero 1 / positive 674; the one zero row (Police - Aviation / K9, General Services, 2022) also records zero energy use and zero costs and is excluded from every EUI rate denominator, so "unknown" never enters a denominator. Square_Footage has no null, zero, or negative values (min 280, max 495,000). Natural gas fields are null on about 104-108 rows and chilled water / steam fields on 665 rows; those nulls are treated as not recorded, never as zero consumption in any rate (no fuel-specific rate is computed).
- Matched-vs-excluded sample (polarity check): the above-benchmark filter (EUI > CBECS_2018_EUI, both above zero) matches 253 rows and excludes 421 at-or-below rows on the same basis, with 1 row outside the basis; the audit prints a 3-row matched sample, a 3-row excluded sample, and a worked polarity example (FIRE ENGINE COMPANY NO. 05A: 116.6 minus 86.5 = +30.10, above benchmark, published difference sign positive). Direction confirmed.
- Numerator/denominator unit agreement: EUI identity verified - Total_Energy_Use_kBTU divided by Square_Footage reproduces published EUI on all 674 valid rows (median absolute difference 0.03, max 0.73), confirming kBTU over square feet. Cost shares are dollars over dollars on the same rows; above-benchmark shares are rows over rows on the stated 674-row basis. No cross-basis division is used.
- Categorical exhaustiveness: the audit records the full Counter of Year (2 values: 2021, 2022), Department (12), EnergyStar_Building_Type (37), EnergyStar_Building_Category (13), and CBECS_Building_Category (11) in data/audit_output.txt. No hardcoded categorical filter is used; groupings print every recorded value with its count.
- Definition trap (found by the audit): the published National_EUI_Percent_Diff and Regional_EUI_Percent_Diff fields match the symmetric percent difference ((EUI - benchmark) / mean(EUI, benchmark) x 100) on 665 of 674 valid rows within 0.2pp (median gap 0.04pp, max 0.81pp), not the standard percent difference (median gap 4.16pp, max 871.81pp). Published values reach -200.0 and -191.6, impossible under the standard definition. The brief recomputes all percent differences under the standard definition, labeled derived, and never quotes the published fields.
- Duplicates: 0 rows share a Year + Building_Name + Building_Address key; all 675 keys are unique. Buildings repeat across years by design (panel): 335 names in both years, 5 only in 2022, 0 only in 2021; 340 distinct names, 331 distinct addresses.

## Join hygiene (Section 10.2)
- No external join and no spatial join is performed; all groupings are internal to the single service. Match-rate and street-snapping items are not applicable.
- Physical scale: 675 rows, 340 buildings, 331 addresses, 40,692,923 sq ft, 12 departments, printed alongside shares in the brief.
- Built-in internal control group: (a) the EUI identity check above reproduces the published EUI from the raw energy and area fields on every valid row; (b) department rows, year rows, and CBECS category rows in stats.json each sum to the valid-EUI count of 674.

## Methods checklist (Section 3)
- Base rates and exposure: EUI is a per-square-foot rate; department comparisons print row counts, floor area, median EUI, and area-weighted EUI. No occupancy, hours, or weather exposure data is published in the dataset; the brief states this and implies no causal pattern.
- Direction of causality: considered; none claimed. Above-benchmark status is a comparison to a category value, not an attribution.
- Category and definition changes: Year holds only 2021 and 2022 and the benchmark is the fixed CBECS 2018 reference for both years; no in-window definition change, except the internal percent-difference definition documented in the audit.
- Time windows: exact range is the two recorded years 2021 and 2022; the service data last-edit date (October 2024, from metadata) is stated in the brief. Two years on substantially the same buildings are reported as a snapshot and panel, not a trend.
- Joins: none; not applicable (see above).
- Small numbers: groups under about 30 rows are printed with counts in stats.json, flagged small_group_under_30, and are not ranked in the brief text.
- Official definitions: the benchmark is the dataset's own CBECS_2018_EUI field per CBECS building category, used as published; EUI is the dataset's own field, cross-validated against its energy and area fields.
- Layering admission test: no added layer; the single dataset supports every claim in the brief.

## Independent verification
Script: code/verify_independent.py (standard library csv only, separate implementation). Output: data/verify_independent_output.json. Result: PASS, 9 of 9 checks (rows 675, valid-EUI rows 674, unique buildings 340, median EUI 60.8, above-benchmark rows 253 and share 37.54 percent, total costs $67,851,995.23, top department by cost MNPS, top EUI building Radio Tower 12 Hermitage at 1,297.9).

## Sync gate (Section 10.3)
- README dependency list matches the imports in code/ (checked file by file at build: requests; pandas and numpy; matplotlib; Pillow; standard library as listed).
- Every number in brief-draft.md was cross-checked against the final stats.json after the final build_stats run; the figures in sources.md carry the same values.

## Story gate (Section 13)
- Thesis: recorded in reviewer-notes.md before pull, audit, and analysis (see above).
- Human-scale conversion: about 1 in every 2.66 benchmarked building-years sits above its CBECS 2018 category benchmark (derived, in stats.json human_scale_derived), plus $1.67 recorded cost per square foot across all rows (derived).
- Cold reader: COMPLETED 2026-12-15 (parent run). Fresh reader, finished brief only: point matched the thesis in substance (about a third / 253 of 674 above benchmark; MNPS largest cost at lowest large-department median EUI; General Services/Library/Fire highest above-benchmark shares). Most memorable number: 253 of 674 rows (37.54 percent) above the CBECS 2018 benchmark - the headline finding. Bored/lost: middle department lists and the symmetric-definition section slowed the reader; those sections carry the audit burden, no figure changed. Story gate PASS.
- Hero: PASS 2026-12-15 (parent run). Generated illustration (hero_source/ webp - Nashville Metro buildings glowing amber at different intensities, benchmark yardstick line, energy meter, Nashville skyline, dark charcoal / amber / teal), headline composited with code/hero_composite.py over a dark scrim at the top; hero.png viewed: headline, subline and source line fully legible on a clean dark field.
- Publication: NOT published in this build (parent handles GitHub publication after QA).
