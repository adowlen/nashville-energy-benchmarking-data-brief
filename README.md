# Nashville Metro Energy Benchmarking - 253 of 674 Rows Above the CBECS 2018 Benchmark (Machine Readable brief, 2026-12-15)

Analysis of Metro Nashville's Energy Use Intensity Benchmarking view (675 records pulled 2026-12-15; 340 buildings across 2021 and 2022): 253 of 674 rows with EUI above zero (37.54 percent, derived) sit above the CBECS 2018 national benchmark for their building category; MNPS accounts for $39,412,635.30 of $67,851,995.23 in recorded energy costs. The published percent-difference fields use the symmetric percent-difference definition, so every percent difference in the brief is recomputed under the standard definition and labeled derived.

## Contents
- brief-draft.md - the brief
- stats.json - every figure in the brief
- sources.md - per-figure source audit
- verification.md - pre-flight audit record, methods checklist, verification ledger, story gate
- reviewer-notes.md - thesis (recorded before the analysis) and challenge list
- charts/ - three data charts (matplotlib)
- hero.png - generated illustration (Metro buildings glowing at different intensities, benchmark yardstick, energy meter) with the headline composited over a dark scrim; generated via code/hero_composite.py from hero-headline.txt
- code/ - pull_data.py, audit.py, build_stats.py, charts.py, verify_independent.py, hero_composite.py
- data/ - energy_raw.csv and energy_raw.csv.gz (675 rows), audit_output.txt, pull_log.json, verify_independent_output.json

## Dependencies (matches code imports, sync gate section 10.3)
- pull_data.py: requests (plus standard library csv, gzip, json, os, shutil, time)
- audit.py: pandas, numpy (plus standard library json, os, collections)
- build_stats.py: pandas, numpy (plus standard library json, os, collections)
- charts.py: matplotlib (plus standard library json, os, textwrap)
- verify_independent.py: standard library only (csv, json, os, collections)
- hero_composite.py: Pillow (plus standard library glob, os)

## Reproduce
python3 code/pull_data.py && python3 code/audit.py && python3 code/build_stats.py && python3 code/verify_independent.py && python3 code/charts.py

## License
Brief text and derived data products: CC BY 4.0 (see LICENSE). Underlying records are Metro Nashville government open data.

## Reuse and citation
Please cite: Machine Readable, "Nashville Metro buildings: 253 of 674 benchmarked rows sit above the CBECS 2018 benchmark" (2026-12-15)

Part of Machine Readable: https://adowlen.github.io/machine-readable/
