"""Three data charts. Bases labeled on every chart. Brand palette: charcoal / amber / teal."""
import json, os, textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, ".."); CH = os.path.join(ROOT, "charts")
CHAR, AMBER, TEAL = "#2b2b2b", "#e8a33d", "#1f7a6d"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#888888", "text.color": CHAR, "axes.labelcolor": CHAR, "xtick.color": CHAR, "ytick.color": CHAR})

def main():
    os.makedirs(CH, exist_ok=True)
    s = json.load(open(os.path.join(ROOT, "stats.json")))
    dept = [d for d in s["by_department"] if d["rows"] >= 30]
    # 1: median EUI by department (n>=30 only, base printed)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    labels = [textwrap.fill(d["department"], 18) for d in dept]
    ax.barh(labels[::-1], [d["median_eui"] for d in dept][::-1], color=TEAL)
    for i, d in enumerate(dept[::-1]):
        ax.text(d["median_eui"] + 1.5, i, f"{d['median_eui']:.1f} (n={d['rows']})", va="center", fontsize=8)
    ax.set_xlim(0, 115)
    ax.set_xlabel("Median EUI, kBTU per sq ft (basis: rows with EUI > 0)")
    ax.set_title("Median energy use intensity by department\nDepartments with 30+ rows only; base = valid-EUI rows", loc="left", fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(CH, "chart_median_eui_by_department.png"), dpi=200); plt.close(fig)
    # 2: share above CBECS benchmark by department (n>=30)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh(labels[::-1], [d["above_share_pct"] for d in dept][::-1], color=AMBER)
    for i, d in enumerate(dept[::-1]):
        ax.text(d["above_share_pct"] + 1, i, f"{d['above_share_pct']:.2f}% ({d['above_rows']} of {d['rows']})", va="center", fontsize=8)
    ax.set_xlim(0, 82)
    ax.set_xlabel("Share of rows with EUI above CBECS 2018 EUI for the building category (%)")
    ax.set_title("Share above the CBECS 2018 national benchmark, by department\nBasis: rows with EUI > 0 and CBECS 2018 EUI > 0; departments with 30+ rows", loc="left", fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(CH, "chart_above_benchmark_by_department.png"), dpi=200); plt.close(fig)
    # 3: total energy cost by department (all departments, dollars)
    alldept = s["by_department"]
    fig, ax = plt.subplots(figsize=(8, 5.0))
    names = [textwrap.fill(d["department"], 18) for d in alldept]
    ax.barh(names[::-1], [d["total_costs"] / 1e6 for d in alldept][::-1], color=CHAR)
    for i, d in enumerate(alldept[::-1]):
        ax.text(d["total_costs"] / 1e6 + 0.6, i, f"${d['total_costs']/1e6:.2f}M (n={d['rows']})", va="center", fontsize=8)
    ax.set_xlim(0, 48)
    ax.set_xlabel("Total energy costs, $ millions (basis: rows with EUI > 0, both years combined)")
    ax.set_title("Total recorded energy cost by department, 2021 + 2022 rows combined\nRow counts printed; small departments included, read shares with row counts", loc="left", fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(CH, "chart_total_cost_by_department.png"), dpi=200); plt.close(fig)
    print("charts written:", sorted(os.listdir(CH)))

if __name__ == "__main__":
    main()
