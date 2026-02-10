#!/usr/bin/env python3
"""Simple CSV-to-Markdown report generator (no external dependencies).

NOTE: github.dev cannot execute code (no terminal/compute). This file is included
for later use in Codespaces, VS Code, or another compute-enabled environment.

Usage:
  python src/analyze_csv.py data/sample_dea.csv

Outputs:
  report.md (in repo root)
"""

import csv
import sys
from collections import defaultdict


def to_int(x):
    try:
        return int(x)
    except Exception:
        return None


def to_float(x):
    try:
        return float(x)
    except Exception:
        return None


def main(path: str) -> None:
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            r["year"] = to_int(r.get("year"))
            r["population"] = to_int(r.get("population"))
            r["employment"] = to_int(r.get("employment"))
            r["gdp_millions"] = to_float(r.get("gdp_millions"))
            rows.append(r)

    if not rows:
        raise SystemExit("No rows found.")

    counties = sorted({r["county"] for r in rows if r.get("county")})
    years = sorted({r["year"] for r in rows if r.get("year") is not None})

    by_county = defaultdict(list)
    for r in rows:
        by_county[r["county"]].append(r)
    for c in by_county:
        by_county[c] = sorted(by_county[c], key=lambda x: x["year"] or 0)

    # Year-over-year population change per county
    yoy = defaultdict(list)
    for c, rs in by_county.items():
        prev = None
        for r in rs:
            if prev and prev["population"] and r["population"]:
                yoy[c].append((r["year"], r["population"] - prev["population"]))
            prev = r

    out = []
    out.append("# DEA Sample Report (Mock Data)

")
    out.append(f"Source file: `{path}`

")
    out.append(f"Counties: {', '.join(counties)}

")
    out.append(f"Years: {', '.join(str(y) for y in years)}

")

    out.append("## Snapshot table

")
    out.append("| County | Year | Population | Employment | GDP (Millions) |
")
    out.append("|---|---:|---:|---:|---:|
")
    for r in rows:
        out.append(f"| {r['county']} | {r['year']} | {r['population']} | {r['employment']} | {r['gdp_millions']} |
")

    out.append("
## Year-over-year population change (by county)

")
    for c in counties:
        out.append(f"### {c}

")
        if not yoy[c]:
            out.append("_Not enough years to compute change._

")
            continue
        out.append("| Year | Δ Population |
|---:|---:|
")
        for year, delta in yoy[c]:
            out.append(f"| {year} | {delta:+d} |
")
        out.append("
")

    with open("report.md", "w", encoding="utf-8") as f:
        f.writelines(out)

    print("Wrote report.md")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python src/analyze_csv.py <csv_path>")
    main(sys.argv[1])
