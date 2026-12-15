"""Pull ALL records from Metro Energy Use Intensity Benchmarking view, layer 0, via ArcGIS REST pagination."""
import csv, gzip, json, os, shutil, time
import requests

BASE = "https://services2.arcgis.com/HdTo6HJqh92wn4D8/arcgis/rest/services/Metro_Energy_Use_Intensity_Benchmarking_view/FeatureServer/0"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
CSV_PATH = os.path.join(DATA, "energy_raw.csv")

def main():
    os.makedirs(DATA, exist_ok=True)
    s = requests.Session()
    meta = s.get(BASE, params={"f": "json"}, timeout=60).json()
    fields = [f["name"] for f in meta["fields"]]
    count = s.get(BASE + "/query", params={"where": "1=1", "returnCountOnly": "true", "f": "json"}, timeout=60).json()["count"]
    rows, offset, page = [], 0, 2000
    while True:
        r = s.get(BASE + "/query", params={"where": "1=1", "outFields": "*", "orderByFields": "OBJECTID ASC",
                    "resultOffset": offset, "resultRecordCount": page, "f": "json"}, timeout=120)
        r.raise_for_status()
        feats = r.json().get("features", [])
        for f in feats:
            rows.append(f["attributes"])
        offset += len(feats)
        if len(feats) < page:
            break
    assert len(rows) == count, f"pulled {len(rows)} != server count {count}"
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k) for k in fields})
    with open(CSV_PATH, "rb") as fin, gzip.open(CSV_PATH + ".gz", "wb") as fout:
        shutil.copyfileobj(fin, fout)
    log = {"service": BASE, "layer_name": meta.get("name"), "server_count": count, "pulled_rows": len(rows),
           "fields": fields, "editingInfo": meta.get("editingInfo"), "pulled_at_unix": int(time.time())}
    with open(os.path.join(DATA, "pull_log.json"), "w") as fh:
        json.dump(log, fh, indent=1)
    print(f"server_count={count} pulled={len(rows)} fields={len(fields)}")

if __name__ == "__main__":
    main()
