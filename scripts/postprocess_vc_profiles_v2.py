#!/usr/bin/env python3
"""
postprocess_vc_profiles_v2.py

Add this file to:

    scripts/postprocess_vc_profiles_v2.py

Purpose:
    Clean your enriched VC candidate file WITHOUT dropping rows.

Why this exists:
    The previous postprocessor deduped by domain/name and collapsed your 471-row file
    down to around 222 rows.

    That is too aggressive.

This V2 script:
    - keeps every row
    - caps each VC to a maximum number of strong themes
    - trims geography explosion
    - keeps app-compatible columns
    - writes a postprocessed CSV with roughly the same row count as input

Recommended command:

    python scripts\postprocess_vc_profiles_v2.py --input data\vc_profiles_candidates.csv --output data\vc_profiles_postprocessed_full.csv

Then validate:

    python scripts\validate_vc_profiles_v2.py --input data\vc_profiles_postprocessed_full.csv

Then promote:

    Copy-Item data\vc_profiles_approved.csv data\vc_profiles_generated.csv -Force
    streamlit run app.py
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from typing import Any, Dict, List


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

APP_FIELDS = [
    "firm_name", "website", "region", "headquarters", "fund_size_usd_m",
    "stage_focus", "check_size_min_usd_k", "check_size_max_usd_k",
    "thesis_themes", "sector_blacklist", "geo_focus", "founder_profile_preference",
    "revenue_requirement", "lead_investor", "portfolio_companies",
    "notable_partners", "lp_type_signals",
    *THEME_KEYS,
    "stage_pre_seed", "stage_seed", "stage_series_a", "stage_series_b_plus",
    "confidence_score", "data_gaps", "thesis_text",
]

MAX_GEOS = 5
MAX_STRONG_THEMES = 6


def clean(x: Any) -> str:
    return re.sub(r"\s+", " ", str(x or "")).strip()


def pipe_split(x: Any) -> List[str]:
    text = clean(x)
    if not text:
        return []
    return [p.strip() for p in text.split("|") if p.strip()]


def pipe_join(values: List[str]) -> str:
    out = []
    seen = set()
    for v in values:
        v = clean(v)
        if v and v.lower() not in seen:
            out.append(v)
            seen.add(v.lower())
    return "|".join(out)


def to_int(x: Any) -> int:
    try:
        return int(round(float(x)))
    except Exception:
        return 0


def clamp_score(x: Any, low: int = 0, high: int = 10) -> int:
    return max(low, min(high, to_int(x)))


def read_csv(path: Path) -> List[Dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=APP_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def choose_core_themes(row: Dict[str, Any], max_themes: int = MAX_STRONG_THEMES) -> List[str]:
    """
    Choose strongest themes from numeric scores.

    If the LLM tagged too many themes as high, keep only the top max_themes.
    """
    scored = [(theme, clamp_score(row.get(theme, 0))) for theme in THEME_KEYS]
    scored.sort(key=lambda item: item[1], reverse=True)

    strong = [theme for theme, score in scored if score >= 5][:max_themes]

    if strong:
        return strong

    weak = [theme for theme, score in scored if score > 0][:3]
    return weak


def clean_theme_scores(row: Dict[str, Any]) -> Dict[str, Any]:
    """
    Cap over-broad theme tagging.

    Strong selected themes stay 5-10.
    Everything else is reduced to 0-2.
    """
    keep = choose_core_themes(row)

    original_strong_count = sum(1 for t in THEME_KEYS if clamp_score(row.get(t, 0)) >= 5)

    for theme in THEME_KEYS:
        score = clamp_score(row.get(theme, 0))
        if theme in keep:
            row[theme] = str(max(5, min(10, score)))
        else:
            row[theme] = str(min(2, score))

    row["thesis_themes"] = pipe_join([THEME_DISPLAY[t] for t in keep])

    if original_strong_count > MAX_STRONG_THEMES:
        row["data_gaps"] = pipe_join(pipe_split(row.get("data_gaps", "")) + ["theme_explosion_trimmed"])

    return row


def clean_geography(row: Dict[str, Any]) -> Dict[str, Any]:
    """
    Trim geography lists that became too broad.

    Keep the first few useful geos. If Global is present, keep it but avoid
    huge region lists like Africa|Europe|Global|LATAM|UAE|UK|US.
    """
    geos = pipe_split(row.get("geo_focus", "")) or pipe_split(row.get("region", ""))

    if len(geos) > MAX_GEOS:
        preferred_order = ["UK", "Europe", "US", "UAE", "MENA", "Middle East", "Global", "North America", "Africa", "LATAM", "Asia"]
        selected = []
        lower_geos = {g.lower(): g for g in geos}

        for pref in preferred_order:
            if pref.lower() in lower_geos and len(selected) < MAX_GEOS:
                selected.append(lower_geos[pref.lower()])

        for g in geos:
            if len(selected) >= MAX_GEOS:
                break
            if g not in selected:
                selected.append(g)

        geos = selected
        row["data_gaps"] = pipe_join(pipe_split(row.get("data_gaps", "")) + ["geo_explosion_trimmed"])

    row["geo_focus"] = pipe_join(geos)
    row["region"] = pipe_join(geos or pipe_split(row.get("region", ""))[:MAX_GEOS])

    return row


def ensure_app_fields(row: Dict[str, Any]) -> Dict[str, Any]:
    out = {field: row.get(field, "") for field in APP_FIELDS}

    for theme in THEME_KEYS:
        out[theme] = str(clamp_score(out.get(theme, 0)))

    for stage_key in ["stage_pre_seed", "stage_seed", "stage_series_a", "stage_series_b_plus"]:
        out[stage_key] = str(clamp_score(out.get(stage_key, 0)))

    conf = clamp_score(out.get("confidence_score", 0), 0, 10)
    if conf == 0 and clean(out.get("thesis_text", "")):
        conf = 4
    out["confidence_score"] = str(conf)

    return out


def clean_row(row: Dict[str, Any]) -> Dict[str, Any]:
    row = ensure_app_fields(row)
    row = clean_theme_scores(row)
    row = clean_geography(row)
    row = ensure_app_fields(row)
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/vc_profiles_candidates.csv")
    parser.add_argument("--output", default="data/vc_profiles_postprocessed_full.csv")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    rows = read_csv(input_path)
    cleaned = [clean_row(row) for row in rows]

    write_csv(output_path, cleaned)

    print(f"Input rows: {len(rows)}")
    print(f"Output rows: {len(cleaned)}")
    print(f"Saved: {output_path}")

    exploded = sum(1 for r in cleaned if "theme_explosion_trimmed" in str(r.get("data_gaps", "")))
    geo = sum(1 for r in cleaned if "geo_explosion_trimmed" in str(r.get("data_gaps", "")))
    print(f"Theme explosions trimmed: {exploded}")
    print(f"Geo explosions trimmed: {geo}")


if __name__ == "__main__":
    main()
