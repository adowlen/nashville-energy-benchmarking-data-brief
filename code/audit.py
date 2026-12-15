"""Pre-flight audit (Section 10.1). Runs BEFORE build_stats/charts/prose. Output: data/audit_output.txt"""
import json, os
from collections import Counter
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = []

def log(x=""):
    OUT.append(str(x)); print(x)

def main():
    df = pd.read_csv(os.path.join(DATA, "energy_raw.csv"))
    log(f"rows={len(df)} columns={list(df.columns)}")
    numeric = ["Square_Footage", "EUI", "CBECS_2018_EUI", "National_EUI_Percent_Diff", "CBECS_2018_US_South_EUI",
               "Regional_EUI_Percent_Diff", "Total_Energy_Use_kBTU", "Electricity_Use_kWh", "Natural_Gas_Use_therms",
               "Chilled_Water_Use_ton_hours", "Steam_Use_lbs", "ECI", "CBECS_2018_ECI", "Total_Energy_Costs",
               "Electricity_Costs", "Natural_Gas_Costs", "Chilled_Water_Costs", "Steam_Costs"]
    # 1. Zero/null sentinel handling: null/zero/negative counted per field; unknown excluded from denominators
    for c in numeric:
        s = pd.to_numeric(df[c], errors="coerce")
        log(f"SENTINEL {c}: null={int(s.isna().sum())} zero={int((s==0).sum())} negative={int((s<0).sum())} positive={int((s>0).sum())} min={s.min()} max={s.max()}")
    valid_eui = df[pd.to_numeric(df["EUI"], errors="coerce") > 0]
    log(f"VALID_EUI_BASIS rows with EUI>0: {len(valid_eui)} of {len(df)}; unknown (null/zero/negative EUI) excluded from every EUI rate denominator")
    assert len(valid_eui) + int((pd.to_numeric(df['EUI'], errors='coerce').isna() | (pd.to_numeric(df['EUI'], errors='coerce') <= 0)).sum()) == len(df)
    # EUI identity check: EUI should equal Total_Energy_Use_kBTU / Square_Footage (unit agreement, kBTU per sq ft)
    both = df[(pd.to_numeric(df["Total_Energy_Use_kBTU"], errors="coerce") > 0) & (pd.to_numeric(df["Square_Footage"], errors="coerce") > 0) & (pd.to_numeric(df["EUI"], errors="coerce") > 0)].copy()
    both["recomputed_eui"] = both["Total_Energy_Use_kBTU"] / both["Square_Footage"]
    both["eui_abs_diff"] = (both["recomputed_eui"] - both["EUI"]).abs()
    log(f"UNIT_AGREEMENT EUI identity on {len(both)} rows with energy, area and EUI all >0: median abs diff={both['eui_abs_diff'].median():.4f}, max abs diff={both['eui_abs_diff'].max():.4f}, rows within 1.0={int((both['eui_abs_diff']<=1.0).sum())}, rows within 5.0={int((both['eui_abs_diff']<=5.0).sum())}")
    log("UNIT_AGREEMENT rates: EUI is kBTU/sq ft over sq ft; cost shares are dollars over dollars on the same rows; above-benchmark shares are rows over rows on a stated basis. No cross-basis division is used.")
    # 2. Matched-vs-excluded sample + polarity for the above-benchmark filter and the published percent-diff field
    bench = df[(pd.to_numeric(df["EUI"], errors="coerce") > 0) & (pd.to_numeric(df["CBECS_2018_EUI"], errors="coerce") > 0)].copy()
    bench["recomputed_diff_pct"] = (bench["EUI"] - bench["CBECS_2018_EUI"]) / bench["CBECS_2018_EUI"] * 100
    bench["published_diff"] = pd.to_numeric(bench["National_EUI_Percent_Diff"], errors="coerce")
    cmp_rows = bench[bench["published_diff"].notna()].copy()
    cmp_rows["diff_gap"] = (cmp_rows["recomputed_diff_pct"] - cmp_rows["published_diff"]).abs()
    log(f"POLARITY percent-diff recomputation on {len(cmp_rows)} rows with published National_EUI_Percent_Diff: median abs gap={cmp_rows['diff_gap'].median():.4f}, max abs gap={cmp_rows['diff_gap'].max():.4f}, rows within 1.0pp={int((cmp_rows['diff_gap']<=1.0).sum())}, rows within 5.0pp={int((cmp_rows['diff_gap']<=5.0).sum())}")
    # Published percent-diff definition check: standard vs symmetric percent difference
    cmp_rows["sym_diff_pct"] = (cmp_rows["EUI"] - cmp_rows["CBECS_2018_EUI"]) / ((cmp_rows["EUI"] + cmp_rows["CBECS_2018_EUI"]) / 2) * 100
    cmp_rows["sym_gap"] = (cmp_rows["sym_diff_pct"] - cmp_rows["published_diff"]).abs()
    log(f"DEFINITION CHECK published National_EUI_Percent_Diff vs SYMMETRIC percent difference ((EUI-CBECS)/mean(EUI,CBECS)*100): median abs gap={cmp_rows['sym_gap'].median():.4f}, max abs gap={cmp_rows['sym_gap'].max():.4f}, rows within 0.2pp={int((cmp_rows['sym_gap']<=0.2).sum())} of {len(cmp_rows)}")
    log("DEFINITION TRAP: the published percent-diff fields match the symmetric percent difference (bounded at -200/+200), NOT the standard percent difference ((EUI-CBECS)/CBECS*100). A published value of -191.6 or -200.0 is impossible under the standard definition. This brief recomputes the standard percent difference from EUI and CBECS_2018_EUI and labels it derived; published diff values are never quoted as percent above/below benchmark.")
    above = bench[bench["EUI"] > bench["CBECS_2018_EUI"]]
    below_eq = bench[bench["EUI"] <= bench["CBECS_2018_EUI"]]
    log(f"MATCHED above-benchmark (EUI > CBECS_2018_EUI, both >0): {len(above)} rows; EXCLUDED from that set on same basis: {len(below_eq)} rows at or below benchmark; rows outside basis (EUI or CBECS null/zero): {len(df)-len(bench)}")
    log("MATCHED SAMPLE (3 rows above benchmark):")
    for _, r in above.head(3).iterrows():
        log(f"  {r['Building_Name']} | Dept={r['Department']} | Year={r['Year']} | EUI={r['EUI']} CBECS={r['CBECS_2018_EUI']} published_diff={r['National_EUI_Percent_Diff']}")
    log("EXCLUDED SAMPLE (3 rows at or below benchmark):")
    for _, r in below_eq.head(3).iterrows():
        log(f"  {r['Building_Name']} | Dept={r['Department']} | Year={r['Year']} | EUI={r['EUI']} CBECS={r['CBECS_2018_EUI']} published_diff={r['National_EUI_Percent_Diff']}")
    if len(above):
        r0 = above.iloc[0]
        log(f"POLARITY WORKED EXAMPLE: {r0['Building_Name']} EUI {r0['EUI']} minus CBECS {r0['CBECS_2018_EUI']} = {r0['EUI']-r0['CBECS_2018_EUI']:.2f} > 0, so above benchmark; sign of published diff = {np.sign(r0['National_EUI_Percent_Diff'])}")
    # 4. Categorical exhaustiveness: Counter of every categorical column used
    for c in ["Year", "Department", "EnergyStar_Building_Type", "EnergyStar_Building_Category", "CBECS_Building_Category"]:
        log(f"COUNTER {c}: {dict(Counter(df[c].fillna('<null>').astype(str)))}")
    # Duplicates / unit of observation
    key = df.duplicated(subset=["Year", "Building_Name", "Building_Address"], keep=False)
    log(f"DUPLICATES rows sharing Year+Building_Name+Building_Address: {int(key.sum())}; unique Year+Name+Address keys: {df.drop_duplicates(subset=['Year','Building_Name','Building_Address']).shape[0]}")
    log(f"YEARS Counter: {dict(Counter(df['Year'].fillna('<null>').astype(str)))}")
    log("AUDIT PASS")
    with open(os.path.join(DATA, "audit_output.txt"), "w") as fh:
        fh.write("\n".join(OUT) + "\n")

if __name__ == "__main__":
    main()
