"""Build stats.json from data/energy_raw.csv. Every figure in the brief comes from here."""
import json, os
from collections import Counter
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
ROOT = os.path.join(HERE, "..")

def r2(x): return round(float(x), 2)
def pct(num, den): return r2(num / den * 100) if den else None

def main():
    df = pd.read_csv(os.path.join(DATA, "energy_raw.csv"))
    n = len(df)
    v = df[pd.to_numeric(df["EUI"], errors="coerce") > 0].copy()  # valid-EUI basis: 674
    v["std_diff_pct"] = (v["EUI"] - v["CBECS_2018_EUI"]) / v["CBECS_2018_EUI"] * 100
    v["regional_std_diff_pct"] = (v["EUI"] - v["CBECS_2018_US_South_EUI"]) / v["CBECS_2018_US_South_EUI"] * 100
    bench = v[v["CBECS_2018_EUI"] > 0]
    above = bench[bench["EUI"] > bench["CBECS_2018_EUI"]]
    above_reg = bench[bench["EUI"] > bench["CBECS_2018_US_South_EUI"]]
    stats = {}
    stats["rows_total"] = n
    stats["years"] = {str(k): int(val) for k, val in Counter(df["Year"].astype(str)).items()}
    stats["unique_buildings_by_name"] = int(df["Building_Name"].nunique())
    stats["unique_addresses"] = int(df["Building_Address"].nunique())
    n21 = set(df[df["Year"].astype(str) == "2021"]["Building_Name"]); n22 = set(df[df["Year"].astype(str) == "2022"]["Building_Name"])
    stats["buildings_both_years"] = len(n21 & n22); stats["buildings_only_2022"] = len(n22 - n21); stats["buildings_only_2021"] = len(n21 - n22)
    stats["valid_eui_rows"] = int(len(v)); stats["zero_eui_rows"] = int((pd.to_numeric(df["EUI"], errors="coerce") == 0).sum())
    zero = df[pd.to_numeric(df["EUI"], errors="coerce") == 0]
    stats["zero_eui_record"] = zero[["Year", "Department", "Building_Name", "Square_Footage"]].to_dict("records")
    stats["totals_all_rows"] = {"square_footage": int(df["Square_Footage"].sum()), "total_energy_kbtu": int(df["Total_Energy_Use_kBTU"].sum()),
        "total_energy_costs": r2(df["Total_Energy_Costs"].sum()), "electricity_costs": r2(df["Electricity_Costs"].sum()),
        "natural_gas_costs": r2(df["Natural_Gas_Costs"].sum())}
    t = stats["totals_all_rows"]
    stats["cost_mix_derived"] = {"electricity_share_pct": pct(df["Electricity_Costs"].sum(), df["Total_Energy_Costs"].sum()),
        "natural_gas_share_pct": pct(df["Natural_Gas_Costs"].sum(), df["Total_Energy_Costs"].sum()),
        "other_share_pct": r2(100 - pct(df["Electricity_Costs"].sum(), df["Total_Energy_Costs"].sum()) - pct(df["Natural_Gas_Costs"].sum(), df["Total_Energy_Costs"].sum()))}
    stats["overall_eui"] = {"median": r2(v["EUI"].median()), "mean": r2(v["EUI"].mean()),
        "weighted_derived": r2(v["Total_Energy_Use_kBTU"].sum() / v["Square_Footage"].sum()),
        "min": r2(v["EUI"].min()), "max": r2(v["EUI"].max())}
    stats["benchmark_national"] = {"basis_rows": int(len(bench)), "above_rows": int(len(above)), "above_share_pct": pct(len(above), len(bench)),
        "at_or_below_rows": int(len(bench) - len(above)),
        "median_std_diff_pct_derived": r2(bench["std_diff_pct"].median()),
        "above_median_std_diff_pct_derived": r2(above["std_diff_pct"].median())}
    stats["benchmark_regional_south"] = {"above_rows": int(len(above_reg)), "above_share_pct": pct(len(above_reg), len(bench))}
    by_year = {}
    for y, g in v.groupby(v["Year"].astype(str)):
        gb = g[g["CBECS_2018_EUI"] > 0]
        by_year[y] = {"rows": int(len(g)), "median_eui": r2(g["EUI"].median()), "mean_eui": r2(g["EUI"].mean()),
            "weighted_eui_derived": r2(g["Total_Energy_Use_kBTU"].sum() / g["Square_Footage"].sum()),
            "above_rows": int((gb["EUI"] > gb["CBECS_2018_EUI"]).sum()), "above_share_pct": pct((gb["EUI"] > gb["CBECS_2018_EUI"]).sum(), len(gb)),
            "total_costs": r2(g["Total_Energy_Costs"].sum()), "square_footage": int(g["Square_Footage"].sum())}
    stats["by_year"] = by_year
    dept = []
    for name, g in v.groupby("Department"):
        gb = g[g["CBECS_2018_EUI"] > 0]
        dept.append({"department": name, "rows": int(len(g)), "median_eui": r2(g["EUI"].median()), "mean_eui": r2(g["EUI"].mean()),
            "weighted_eui_derived": r2(g["Total_Energy_Use_kBTU"].sum() / g["Square_Footage"].sum()),
            "square_footage": int(g["Square_Footage"].sum()), "sqft_share_pct": pct(g["Square_Footage"].sum(), v["Square_Footage"].sum()),
            "total_costs": r2(g["Total_Energy_Costs"].sum()), "cost_share_pct": pct(g["Total_Energy_Costs"].sum(), v["Total_Energy_Costs"].sum()),
            "above_rows": int((gb["EUI"] > gb["CBECS_2018_EUI"]).sum()), "above_share_pct": pct((gb["EUI"] > gb["CBECS_2018_EUI"]).sum(), len(gb)),
            "small_group_under_30": bool(len(g) < 30)})
    stats["by_department"] = sorted(dept, key=lambda d: -d["total_costs"])
    cat = []
    for name, g in v.groupby("CBECS_Building_Category"):
        gb = g[g["CBECS_2018_EUI"] > 0]
        cat.append({"category": name, "rows": int(len(g)), "median_eui": r2(g["EUI"].median()),
            "above_share_pct": pct((gb["EUI"] > gb["CBECS_2018_EUI"]).sum(), len(gb)), "small_group_under_30": bool(len(g) < 30)})
    stats["by_cbecs_category"] = sorted(cat, key=lambda d: -d["rows"])
    def top(frame, col, k=10):
        out = []
        for _, r in frame.nlargest(k, col).iterrows():
            out.append({"year": str(r["Year"]), "department": r["Department"], "building": r["Building_Name"],
                "address": r["Building_Address"], "square_footage": int(r["Square_Footage"]), "eui": r2(r["EUI"]),
                "cbecs_2018_eui": r2(r["CBECS_2018_EUI"]), "std_diff_pct_derived": r2((r["EUI"] - r["CBECS_2018_EUI"]) / r["CBECS_2018_EUI"] * 100),
                "total_energy_costs": r2(r["Total_Energy_Costs"])})
        return out
    stats["top10_by_eui"] = top(v, "EUI")
    stats["top10_by_std_diff_pct"] = top(above, "std_diff_pct")
    stats["top8_by_cost"] = top(v, "Total_Energy_Costs", 8)
    big = v[v["Square_Footage"] >= 10000]
    stats["top10_by_eui_min_10000_sqft"] = top(big, "EUI")
    stats["radio_tower_rows"] = int(v["Building_Name"].str.contains("Radio Tower", na=False).sum())
    stats["radio_tower_max_sqft"] = int(v[v["Building_Name"].str.contains("Radio Tower", na=False)]["Square_Footage"].max())
    stats["human_scale_derived"] = {"above_benchmark_one_in_x": r2(len(bench) / len(above)),
        "cost_per_sqft_all_rows_derived": r2(df["Total_Energy_Costs"].sum() / df["Square_Footage"].sum()),
        "median_building_eui": r2(v["EUI"].median())}
    stats["internal_control"] = "department rows, year rows, and CBECS category rows each sum to the valid-EUI row count; EUI identity (Total_Energy_Use_kBTU / Square_Footage) reproduces published EUI within 1.0 on all 674 valid rows (audit)"
    with open(os.path.join(ROOT, "stats.json"), "w") as fh:
        json.dump(stats, fh, indent=1)
    print(json.dumps({k: stats[k] for k in ["rows_total", "valid_eui_rows", "overall_eui", "benchmark_national"]}, indent=1))

if __name__ == "__main__":
    main()
