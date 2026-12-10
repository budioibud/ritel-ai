"""Check the public summary tables using only the Python standard library."""
from pathlib import Path
import csv
import hashlib
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "summary"
BRANDS = ("alfamart", "indomaret")
ALGORITHMS = ("xgboost", "geoxgboost")
PAIRS = {(b, a) for b in BRANDS for a in ALGORITHMS}
COUNTS = {"spatial_split": 2, "test_screening": 12, "test_models": 4,
          "validation": 4, "feature_comparison": 4, "candidate_tiers": 12,
          "local_drivers": 12, "connectivity": 4, "sentiment_models": 10,
          "review_counts": 6, "urban_review_signals": 6}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def index(rows, *keys):
    indexed = {tuple(row[k] for k in keys): row for row in rows}
    require(len(indexed) == len(rows), f"Duplicate keys {keys}")
    return indexed


def check():
    raw = (ROOT / "data/checksums.sha256").read_text(encoding="utf-8").splitlines()
    checks = {line.split("  ", 1)[1]: line.split("  ", 1)[0] for line in raw}
    expected = {"data/summary/" + name + ".csv" for name in COUNTS}
    require(set(checks) == expected and len(raw) == len(checks), "Unexpected manifest")
    require({f.relative_to(ROOT).as_posix() for f in DATA.glob("*.csv")} == expected, "CSV inventory mismatch")
    for path, digest in checks.items():
        require(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, f"SHA-256 mismatch for {path}")
    tables = {name: read(name) for name in COUNTS}
    for name, size in COUNTS.items():
        require(len(tables[name]) == size, f"{name} row count")
    single = {name: index(tables[name], "brand", "algorithm") for name in
              ("validation", "feature_comparison", "test_models", "connectivity")}
    for name, tab in single.items():
        require(set(tab) == PAIRS, name + " model coverage")
    tiers = {name: index(tables[name], "brand", "algorithm", "top_percent")
             for name in ("candidate_tiers", "local_drivers", "test_screening")}
    splits = index(tables["spatial_split"], "brand")
    for b in BRANDS:
        split = splits[b,]
        require(int(split["development_grids"]) + int(split["test_grids"]) == 685318, "Grid count")
        require(int(split["development_blocks"]) + int(split["test_blocks"]) == 7278 and int(split["shared_blocks"]) == 0, "Spatial split")
        pol = [r for r in tables["review_counts"] if r["brand"] == b]
        require(sum(int(r["reviews"]) for r in pol) == {"alfamart":118604,"indomaret":74437}[b], "Review count")
        areas = [r for r in tables["urban_review_signals"] if r["brand"] == b]
        require(sum(int(r["grid_count"]) for r in areas) == 685318, "Urban context coverage")
        for r in areas:
            require(sum(int(r[s]) for s in ("positive_signal","negative_signal","balanced_signal","no_signal")) == int(r["grid_count"]), "Urban signal counts")
        sentiment = [r for r in tables["sentiment_models"] if r["brand"] == b]
        tests = [r for r in sentiment if r["evaluation_split"] == "test"]
        vals = [r for r in sentiment if r["evaluation_split"] == "validation"]
        winner = max(vals, key=lambda r: (float(r["macro_f1"]), float(r["accuracy"])))
        require(len(tests) == 1 and len(vals) == 4 and tests[0]["model_key"] == winner["model_key"], "Sentiment selection")
        for a in ALGORITHMS:
            model = single["test_models"][b,a]
            study = single["validation"][b,a]
            require(int(study["completed_trials"]) + int(study["pruned_trials"]) == 20, "Trial budget")
            prev = 0
            for p in (1,5,10):
                key = b,a,str(p)
                s = tiers["test_screening"][key]
                n,m,h,k = [int(s[f]) for f in ("test_grids","positive_grids","hits","screened")]
                require(n == int(split["test_grids"]) and k == math.ceil(n*p/100) and 0 <= h <= min(k,m), "Budget or hit count")
                for field, val in [("precision",h/k),("recall",h/m),("lift",(h/k)/(m/n))]:
                    require(abs(float(s[field]) - val) < 0.00000051, f"{key} {field}")
                if p == 5:
                    require(abs(float(model["precision_top5"]) - h/k) < 0.00000051 and abs(float(model["recall_top5"]) - h/m) < 0.00000051, "Test summary mismatch")
                    print(f"{b:10} {a:10}   {h}/{m} recovered   recall {h/m:.2%}   precision {h/k:.2%}")
                c = int(tiers["candidate_tiers"][key]["candidate_grids"])
                dr = tiers["local_drivers"][key]
                require(c == int(dr["candidate_grids"]) and prev < c and int(dr["reviews_in_top7"]) <= c and int(dr["x26_in_top7"]) <= c, "Candidate or driver count")
                prev = c
            require(c == int(single["connectivity"][b,a]["n_candidates"]), "Connectivity population")
    print(f"OK  {len(checks)} tables, {sum(COUNTS.values())} rows. SHA-256 and aggregate checks passed.")


if __name__ == "__main__":
    try:
        check()
    except (OSError, ValueError, KeyError, ZeroDivisionError, IndexError) as exc:
        sys.exit("Check failed: " + str(exc))
