#!/usr/bin/env python3
"""
clean_vc_database.py

Add this file to:

    scripts/clean_vc_database.py

Purpose:
    Remove obvious junk rows from the VC database after scraping/enrichment.

Why:
    Scrapers sometimes discover navigation labels like:
        Portfolio
        Learn More
        Press
        News
        About
        Careers

    These are not investor firms and should not appear in match results.

Recommended command:

    python scripts/clean_vc_database.py --input data/vc_profiles_generated.csv --output data/vc_profiles_generated_clean.csv

Then validate:

    python scripts/validate_vc_profiles_v2.py --input data/vc_profiles_generated_clean.csv

Then promote:

    Copy-Item data\vc_profiles_approved.csv data\vc_profiles_generated.csv -Force
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from urllib.parse import urlparse


BAD_EXACT_NAMES = {
    "portfolio",
    "learn more",
    "press",
    "news",
    "blog",
    "about",
    "about us",
    "team",
    "people",
    "careers",
    "jobs",
    "contact",
    "contact us",
    "terms",
    "privacy",
    "apply",
    "faq",
    "events",
    "resources",
    "companies",
    "startups",
    "founders",
    "investors",
    "funds",
    "home",
    "menu",
    "more",
    "read more",
    "view more",
    "see more",
}

BAD_NAME_CONTAINS = [
    "summit",
    "newsletter",
    "privacy policy",
    "cookie",
    "terms of",
    "all rights reserved",
]

GOOD_NAME_HINTS = [
    "capital",
    "ventures",
    "venture",
    "vc",
    "partners",
    "fund",
    "angel",
    "angels",
    "accelerator",
    "incubator",
    "labs",
    "studio",
    "factory",
    "capital partners",
]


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


def is_bad_name(name: str) -> bool:
    n = clean(name).lower()

    if not n:
        return True

    if n in BAD_EXACT_NAMES:
        return True

    if len(n) <= 2:
        return True

    if any(bad in n for bad in BAD_NAME_CONTAINS):
        return True

    # Single generic words are usually nav labels, not firms.
    if len(n.split()) == 1 and not any(hint in n for hint in GOOD_NAME_HINTS):
        generic_single_words = {
            "portfolio", "press", "news", "blog", "team", "careers",
            "jobs", "contact", "events", "resources", "companies"
        }
        if n in generic_single_words:
            return True

    return False


def is_probably_navigation_row(row) -> bool:
    name = clean(row.get("firm_name", ""))
    website = clean(row.get("website", ""))
    thesis = clean(row.get("thesis_text", "")).lower()

    if is_bad_name(name):
        return True

    # If name is not firm-like and the website is a deep path, be suspicious.
    name_l = name.lower()
    firm_like = any(hint in name_l for hint in GOOD_NAME_HINTS)
    url_l = website.lower()

    if not firm_like and any(path_bit in url_l for path_bit in ["/blog", "/news", "/press", "/portfolio", "/events"]):
        return True

    # If title is generic and text contains lots of navigation fragments.
    nav_fragments = ["subscribe", "cookie", "privacy", "newsletter", "read more", "learn more"]
    if not firm_like and sum(1 for frag in nav_fragments if frag in thesis) >= 2:
        return True

    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/vc_profiles_generated.csv")
    parser.add_argument("--output", default="data/vc_profiles_generated_clean.csv")
    parser.add_argument("--removed", default="data/vc_profiles_removed_junk.csv")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    removed_path = Path(args.removed)

    with input_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fields = reader.fieldnames

    kept = []
    removed = []

    seen = set()
    for row in rows:
        key = (domain(row.get("website", "")), clean(row.get("firm_name", "")).lower())
        if key in seen:
            continue
        seen.add(key)

        if is_probably_navigation_row(row):
            removed.append(row)
        else:
            kept.append(row)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(kept)

    with removed_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(removed)

    print(f"Input rows: {len(rows)}")
    print(f"Kept rows: {len(kept)}")
    print(f"Removed junk rows: {len(removed)}")
    print(f"Saved clean file: {output_path}")
    print(f"Saved removed rows: {removed_path}")


if __name__ == "__main__":
    main()
