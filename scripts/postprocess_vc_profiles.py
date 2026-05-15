#!/usr/bin/env python3
"""
postprocess_vc_profiles.py

Add this file to:

    scripts/postprocess_vc_profiles.py

Purpose:
    Clean up over-broad LLM enriched VC profiles.

Problem it solves:
    Local LLM enrichment can sometimes tag a VC with too many themes.

Example bad output:
    AI/ML|Climate|Fintech|Health/Biotech|B2B SaaS|Consumer|Deep Tech|
    Marketplace|EdTech|PropTech|GovTech|Future of Work|Defence|Space|Web3

That makes the matcher weak because the VC appears to match every startup.

This script:
    1. Merges enriched rows with the original baseline.
    2. Caps each VC to a small number of strongest themes.
    3. Reduces weak/non-core theme scores.
    4. Reduces overly broad geography lists.
    5. Keeps baseline rows that were lost during enrichment.
    6. Writes a cleaner app-ready CSV.

Recommended command:

    python scripts/postprocess_vc_profiles.py --baseline data/vc_profiles_approved.csv --enriched data/vc_profiles_candidates.csv --output data/vc_profiles_postprocessed.csv

Then validate:

    python scripts/validate_vc_profiles_v2.py --input data/vc_profiles_postprocessed.csv

Then promote:

    Copy-Item data\\vc_profiles_approved.csv data\\vc_profiles_generated.csv -Force
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from typing import Any, Dict, List
from urllib.parse import urlparse


THEME_KEYS = [
    "ai_ml",
    "climate_sustainability",
    "fintech",
    "health_biotech",
    "b2b_saas",
    "consumer",
    "deep_tech",
    "web3_crypto",
    "marketplace",
    "edtech",
    "proptech",
    "govtech_legaltech",
    "future_of_work",
    "defence_security",
    "space",
]

THEME_DISPLAY = {
    "ai_ml": "AI/ML",
    "climate_sustainability": "Climate",
    "fintech": "Fintech",
    "health_biotech": "Health/Biotech",
    "b2b_saas": "B2B SaaS",
    "consumer": "Consumer",
    "deep_tech": "Deep Tech",
    "web3_crypto": "Web3/Crypto",
    "marketplace": "Marketplace",
    "edtech": "EdTech",
    "proptech": "PropTech",
    "govtech_legaltech": "Gov/LegalTech",
    "future_of_work": "Future of Work",
    "defence_security": "Defence/Security",
    "space": "Space",
}

CORE_FIELDS = [
    "firm_name", "website", "region", "headquarters", "fund_size_usd_m",
    "stage_focus", "check_size_min_usd_k", "check_size_max_usd_k",
    "thesis_themes", "sector_blacklist", "geo_focus", "founder_profile_preference",
    "revenue_requirement", "lead_investor", "portfolio_companies",
    "notable_partners", "lp_type_signals",
    *THEME_KEYS,
    "stage_pre_seed", "stage_seed", "stage_series_a", "stage_series_b_plus",
    "confidence_score", "data_gaps", "thesis_text"
]


def clean(x: Any) -> str:
    return re.sub(r"\s+", " ", str(x or "")).strip()


def pipe_split(x: Any) -> List[str]:
    text = clean(x)
    if not text:
        return []
    return [p.strip() for p in text.split("|") if p.strip()]


def pipe_join(values: List[str]) -> str:
    out, seen = [], set()
    for v in values:
        v = clean(v)
        if v and v.lower() not in seen:
            out.append(v)
            seen.add(v.lower())
    return "|".join(out)


def domain_key(url: str) -> str:
    url = clean(url)
    if not url:
        return ""
    if not url.startswith("http"):
        url = "https://" + url
    try:
        return urlparse(url).netloc.lower().replace("www.", "").rstrip("/")
    except Exception:
        return ""


def firm_key(row: Dict[str, Any]) -> str:
    return domain_key(row.get("website", "")) or clean(row.get("firm_name", "")).lower()


def to_int(x: Any) -> int:
    try:
        return int(round(float(x)))
    except Exception:
        return 0


def read_csv(path: Path) -> List[Dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: List[Dict[str, Any]], fields: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def theme_count(row: Dict[str, Any], threshold: int = 5) -> int:
    return sum(1 for k in THEME_KEYS if to_int(row.get(k, 0)) >= threshold)


def is_theme_exploded(row: Dict[str, Any]) -> bool:
    """
    Detect profiles that are too broad to be useful.

    A real generalist VC can have several themes, but 10+ strong themes usually means
    the LLM tagged a whole website/nav/page rather than the actual investment thesis.
    """
    if not row:
        return False
    thesis_theme_count = len(pipe_split(row.get("thesis_themes", "")))
    score_theme_count = theme_count(row, threshold=5)
    return thesis_theme_count > 8 or score_theme_count > 8


def choose_theme_source(enriched: Dict[str, Any], baseline: Dict[str, Any]) -> Dict[str, Any]:
    """
    If the enriched row has theme explosion, use baseline score distribution.
    Otherwise use enriched scores.
    """
    if enriched and not is_theme_exploded(enriched):
        return enriched
    return baseline or enriched


def cap_themes(row: Dict[str, Any], source_row: Dict[str, Any], max_themes: int = 6) -> Dict[str, Any]:
    """
    Keep only strongest themes and reduce the rest.

    This makes matching sharper.
    """
    scored = [(k, to_int(source_row.get(k, 0))) for k in THEME_KEYS]
    scored = sorted(scored, key=lambda item: item[1], reverse=True)

    keep = [k for k, score in scored if score >= 5][:max_themes]

    if not keep:
        keep = [k for k, score in scored if score > 0][:3]

    for k in THEME_KEYS:
        score = to_int(source_row.get(k, 0))
        if k in keep:
            row[k] = str(max(5, min(10, score)))
        else:
            row[k] = str(min(2, score))

    row["thesis_themes"] = pipe_join([THEME_DISPLAY[k] for k in keep])

    return row


def clean_geos(row: Dict[str, Any], baseline: Dict[str, Any], enriched: Dict[str, Any], max_geos: int = 5) -> Dict[str, Any]:
    """
    Reduce geography explosion.

    If a VC has Africa|Europe|Global|LATAM|UAE|UK|US, it probably got polluted
    by page nav/footer/global copy. Keep baseline geography when it is tighter.
    """
    enriched_geos = pipe_split(enriched.get("geo_focus", "") or enriched.get("region", "")) if enriched else []
    baseline_geos = pipe_split(baseline.get("geo_focus", "") or baseline.get("region", "")) if baseline else []

    selected = enriched_geos

    if len(enriched_geos) > max_geos and baseline_geos:
        selected = baseline_geos
    elif not selected and baseline_geos:
        selected = baseline_geos

    cleaned = [clean(g) for g in selected if clean(g)]
    cleaned = cleaned[:max_geos]

    row["geo_focus"] = pipe_join(cleaned)
    row["region"] = pipe_join(cleaned or pipe_split(row.get("region", ""))[:max_geos])

    return row


def merge_row(baseline: Dict[str, Any], enriched: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge baseline and enriched profile.

    Philosophy:
        Enriched text summaries are useful.
        Enriched themes can be too broad.
        Baseline keeps row count and prevents lost firms.
    """
    row = {field: "" for field in CORE_FIELDS}

    baseline = baseline or {}
    enriched = enriched or {}

    for field in CORE_FIELDS:
        row[field] = enriched.get(field, "") or baseline.get(field, "")

    row["firm_name"] = baseline.get("firm_name", "") or enriched.get("firm_name", "")
    row["website"] = baseline.get("website", "") or enriched.get("website", "")

    theme_source = choose_theme_source(enriched, baseline)
    row = cap_themes(row, theme_source, max_themes=6)

    row = clean_geos(row, baseline, enriched, max_geos=5)

    base_conf = to_int(baseline.get("confidence_score", 0))
    enr_conf = to_int(enriched.get("confidence_score", 0))
    if is_theme_exploded(enriched):
        conf = min(max(base_conf, 5), 7)
        row["data_gaps"] = pipe_join(pipe_split(row.get("data_gaps", "")) + ["theme_explosion_trimmed"])
    else:
        conf = max(base_conf, enr_conf)
    row["confidence_score"] = str(min(9, max(1, conf)))

    return {field: row.get(field, "") for field in CORE_FIELDS}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", default="data/vc_profiles_approved.csv")
    parser.add_argument("--enriched", default="data/vc_profiles_candidates.csv")
    parser.add_argument("--output", default="data/vc_profiles_postprocessed.csv")
    args = parser.parse_args()

    baseline_path = Path(args.baseline)
    enriched_path = Path(args.enriched)
    output_path = Path(args.output)

    if not baseline_path.exists():
        raise FileNotFoundError(f"Baseline file not found: {baseline_path}")
    if not enriched_path.exists():
        raise FileNotFoundError(f"Enriched file not found: {enriched_path}")

    baseline_rows = read_csv(baseline_path)
    enriched_rows = read_csv(enriched_path)

    baseline_by_key = {firm_key(r): r for r in baseline_rows if firm_key(r)}
    enriched_by_key = {firm_key(r): r for r in enriched_rows if firm_key(r)}

    all_keys = []
    seen = set()
    for r in baseline_rows + enriched_rows:
        k = firm_key(r)
        if k and k not in seen:
            all_keys.append(k)
            seen.add(k)

    output_rows = []
    exploded_count = 0

    for k in all_keys:
        baseline = baseline_by_key.get(k, {})
        enriched = enriched_by_key.get(k, {})
        if enriched and is_theme_exploded(enriched):
            exploded_count += 1
        output_rows.append(merge_row(baseline, enriched))

    write_csv(output_path, output_rows, CORE_FIELDS)

    print(f"Baseline rows: {len(baseline_rows)}")
    print(f"Enriched rows: {len(enriched_rows)}")
    print(f"Output rows: {len(output_rows)}")
    print(f"Theme-exploded enriched rows trimmed/fallbacked: {exploded_count}")
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
