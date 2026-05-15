#!/usr/bin/env python3
"""
merge_vc_profile_files.py

Merge several VentureMatch app-compatible VC CSVs into one master file.

Example:
    python scripts/merge_vc_profile_files.py \
      --inputs data/vc_profiles_master_approved.csv data/vc_profiles_imported_normalized.csv \
      --output data/vc_profiles_mega.csv
"""

from __future__ import annotations
import argparse, csv, re
from pathlib import Path
from urllib.parse import urlparse

def clean(x):
    return re.sub(r"\s+", " ", str(x or "")).strip()

def domain(url):
    url = clean(url)
    if not url:
        return ""
    if not url.startswith("http"):
        url = "https://" + url
    try:
        return urlparse(url).netloc.lower().replace("www.", "")
    except Exception:
        return ""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", nargs="+", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    rows = []
    fieldnames = None
    seen = set()

    for input_file in args.inputs:
        path = Path(input_file)
        if not path.exists():
            print(f"Skipping missing file: {path}")
            continue
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if fieldnames is None:
                fieldnames = reader.fieldnames
            for row in reader:
                key = domain(row.get("website","")) or clean(row.get("firm_name","")).lower()
                if not key or key in seen:
                    continue
                seen.add(key)
                rows.append(row)

    if fieldnames is None:
        raise RuntimeError("No input rows found.")

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Merged rows: {len(rows)}")
    print(f"Saved: {out}")

if __name__ == "__main__":
    main()
