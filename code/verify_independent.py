"""Independent verifier: stdlib csv only, separate implementation. Recomputes decisive figures vs stats.json."""
import csv, json, os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data"); ROOT = os.path.join(HERE, "..")

def f(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def med(vals):
    s = sorted(vals); m = len(s)
    return s[m // 2] if m % 2 else (s[m // 2 - 1] + s[m // 2]) / 2

def main():
    with open(os.path.join(DATA, "energy_raw.csv"), newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    stats = json.load(open(os.path.join(ROOT, "stats.json")))
    valid = [r for r in rows if (f(r["EUI"]) or 0) > 0]
    above = [r for r in valid if f(r["EUI"]) > f(r["CBECS_2018_EUI"])]
    dept_cost = defaultdict(float)
    for r in valid: dept_cost[r["Department"]] += f(r["Total_Energy_Costs"]) or 0
    top_dept = max(dept_cost, key=dept_cost.get)
    top_eui = max(valid, key=lambda r: f(r["EUI"]))
    recomputed = {"rows": len(rows), "valid_eui_rows": len(valid),
        "unique_buildings": len({r["Building_Name"] for r in rows}),
        "median_eui": round(med([f(r["EUI"]) for r in valid]), 2),
        "above_rows": len(above), "above_share_pct": round(len(above) / len(valid) * 100, 2),
        "total_costs": round(sum(f(r["Total_Energy_Costs"]) or 0 for r in rows), 2),
        "top_department_by_cost": top_dept, "top_eui_building": top_eui["Building_Name"], "top_eui": f(top_eui["EUI"])}
    checks = {
        "rows": recomputed["rows"] == stats["rows_total"],
        "valid_eui_rows": recomputed["valid_eui_rows"] == stats["valid_eui_rows"],
        "unique_buildings": recomputed["unique_buildings"] == stats["unique_buildings_by_name"],
        "median_eui": abs(recomputed["median_eui"] - stats["overall_eui"]["median"]) < 0.01,
        "above_rows": recomputed["above_rows"] == stats["benchmark_national"]["above_rows"],
        "above_share_pct": abs(recomputed["above_share_pct"] - stats["benchmark_national"]["above_share_pct"]) < 0.01,
        "total_costs": abs(recomputed["total_costs"] - stats["totals_all_rows"]["total_energy_costs"]) < 0.01,
        "top_department_by_cost": recomputed["top_department_by_cost"] == stats["by_department"][0]["department"],
        "top_eui_building": recomputed["top_eui_building"] == stats["top10_by_eui"][0]["building"],
    }
    out = {"checks": checks, "pass": all(checks.values()), "recomputed": recomputed}
    with open(os.path.join(DATA, "verify_independent_output.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
