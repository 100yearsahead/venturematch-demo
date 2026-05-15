#!/usr/bin/env python3
"""
patch_mena_geo_overrides.py

Add this file to:

    scripts/patch_mena_geo_overrides.py

Purpose:
    Fix known UAE/MENA investor rows after scraping/enrichment.

Why:
    Your UAE fintech test showed BEK, Plus VC, VentureSouq, etc. appearing,
    but some had weak geo fit or weak region signals.

For known UAE/MENA firms, set:
    region = UAE|MENA|Middle East|Global
    geo_focus = UAE|MENA|Middle East|GCC|Global

Run:

    python scripts/patch_mena_geo_overrides.py --input data/vc_profiles_generated.csv --output data/vc_profiles_generated_geo_fixed.csv

Then validate/promote:

    python scripts/validate_vc_profiles_v2.py --input data/vc_profiles_generated_geo_fixed.csv
    Copy-Item data\\vc_profiles_approved.csv data\\vc_profiles_generated.csv -Force
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path


MENA_FIRM_KEYWORDS = [
    "BECO",
    "Shorooq",
    "Wamda",
    "VentureSouq",
    "Nuwa",
    "MEVP",
    "Middle East Venture Partners",
    "Global Ventures",
    "Plus VC",
    "Iliad Partners",
    "Flat6Labs",
    "Hub71",
    "Mubadala",
    "Further Ventures",
    "DIFC",
    "FinTech Hive",
    "Dubai Angel Investors",
    "Womena",
    "Dtec",
    "in5",
    "Sheraa",
    "startAD",
    "Outliers VC",
    "EQ2 Ventures",
]


def clean(x):
    return re.sub(r"\s+", " ", str(x or "")).strip()


def is_mena_firm(name: str, website: str) -> bool:
    blob = f"{name} {website}".lower()
    return any(k.lower() in blob for k in MENA_FIRM_KEYWORDS)


def merge_pipe(existing: str, additions: list[str]) -> str:
    out = []
    seen = set()

    for part in str(existing or "").split("|") + additions:
        part = clean(part)
        if part and part.lower() not in seen:
            out.append(part)
            seen.add(part.lower())

    return "|".join(out)


def safe_score(value) -> int:
    try:
        return int(round(float(value)))
    except Exception:
        return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/vc_profiles_generated.csv")
    parser.add_argument("--output", default="data/vc_profiles_generated_geo_fixed.csv")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    with input_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fields = reader.fieldnames

    patched = 0
    for row in rows:
        if is_mena_firm(row.get("firm_name", ""), row.get("website", "")):
            row["region"] = merge_pipe(row.get("region", ""), ["UAE", "MENA", "Middle East", "Global"])
            row["geo_focus"] = merge_pipe(row.get("geo_focus", ""), ["UAE", "MENA", "Middle East", "GCC", "Global"])

            thesis = f"{row.get('thesis_text','')} {row.get('thesis_themes','')}".lower()
            if any(x in thesis for x in ["fintech", "financial", "bank", "payments", "lending", "sme"]):
                row["fintech"] = str(max(safe_score(row.get("fintech", 0)), 7))
            if any(x in thesis for x in ["saas", "software", "platform", "enterprise", "b2b"]):
                row["b2b_saas"] = str(max(safe_score(row.get("b2b_saas", 0)), 6))

            patched += 1

    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Input rows: {len(rows)}")
    print(f"Patched MENA/UAE rows: {patched}")
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
