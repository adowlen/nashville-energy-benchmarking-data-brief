# Reviewer notes - Nashville Metro Energy Benchmarking, 2026-12-15

## Thesis (story gate 13.1, recorded BEFORE the analysis run, before pull_data / audit / build_stats were executed)
Metro Nashville's published building energy benchmarking records show energy use intensity concentrated in a subset of buildings and departments, with a measurable share of buildings sitting above the CBECS 2018 national benchmark for their building category, and total energy cost concentrated in the departments that operate the largest floor area.

Post-analysis note: the findings serve the thesis in substance, with one refinement the brief states: cost concentration follows floor area (MNPS, 65.68 percent of valid-basis floor area and 58.09 percent of recorded costs, derived), while intensity concentration sits in different departments (General Services median EUI 91.2, Library 62.50 percent of rows above benchmark, derived).

## Claims most likely to be challenged
- The published percent-difference fields: a reader comparing this brief's recomputed differences against National_EUI_Percent_Diff in the source will find different numbers. The audit establishes that the published fields use the symmetric percent difference (665 of 674 rows within 0.2pp under that definition; values to -200.0), and the brief documents this in its own section before presenting any difference. This is the package's most challengeable and most documented point.
- The top-EUI list: all 10 highest rows are radio tower sites of 280 to 459 sq ft. The brief prints square footage beside every named row and adds a separate 10,000+ sq ft list so the small-denominator arithmetic is visible rather than hidden.
- The row unit: 675 rows are 340 buildings in two years, not 675 buildings. The brief states this in its second paragraph and never sums the two years as if they were distinct buildings; department cost totals are labeled as both-years-combined building-year sums.
- Any trend reading: Year holds only 2021 and 2022, the 2022 panel adds 5 buildings, and the service data was last edited in October 2024. The brief reports the years side by side and states that two observations do not establish a trend.
- Findings name departments (General Services, Library, Fire Dept., MNPS): flagged here for extra care per the standards. All department figures are matched-basis medians and shares with row counts printed.

## Checks that could not be completed
- No reconciliation against Metro utility bills, the CBECS 2018 microdata, or building operating schedules was performed; the benchmark values are used exactly as published on each row.
- ECI (energy cost intensity) fields are published but were not analyzed; the brief covers EUI and total costs only.
- Cold reader: COMPLETED 2026-12-15, PASS (point matched thesis, memorable number was the headline 253 of 674). Hero: PASS 2026-12-15, viewed legible.

## Surprises
- The published percent-difference definition: the fields look like standard percent differences but are symmetric percent differences, including values (-191.6, -200.0) that are impossible under the standard definition. Found by the pre-flight audit's recomputation check, before any prose was written.
- The mean-median gap in General Services (mean EUI 176.23 against median 91.2) is driven by 14 radio tower rows with recorded floor areas of 459 sq ft or less and EUI values above 1,000.
- MNPS, the largest cost holder, has the lowest above-benchmark share of any large department (19.78 percent, derived); cost and intensity concentrate in different departments.
- Chilled water and steam are recorded on only 10 rows each, and one 2022 row (Police - Aviation / K9) records zero energy use, zero EUI, and zero costs across 9,466 sq ft.
