#!/usr/bin/env python3
"""
normalize_investor_import.py

Use this script when you have an export from OpenVC, Dealroom, Crunchbase,
UK Private Capital, Innovate UK, LVCN, or a manually built CSV.

It converts a broad investor import CSV into the VentureMatch app schema.

Input can use these friendly columns:
    firm_name
    website
    region
    headquarters
    geo_focus
    stage_focus
    theme_hint
    check_size_min_usd_k
    check_size_max_usd_k
    fund_size_usd_m
    lead_investor
    portfolio_companies
    notable_partners
    source_url
    evidence_snippet

Output:
    data/vc_profiles_imported_normalized.csv

Then validate:
    python scripts/validate_vc_profiles.py --input data/vc_profiles_imported_normalized.csv

Then merge/use approved:
    copy data\\vc_profiles_approved.csv data\\vc_profiles_generated.csv
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from typing import Any, Dict, List
from urllib.parse import urlparse


THEME_KEYS = [
    "ai_ml", "climate_sustainability", "fintech", "health_biotech", "b2b_saas",
    "consumer", "deep_tech", "web3_crypto", "marketplace", "edtech",
    "proptech", "govtech_legaltech", "future_of_work", "defence_security", "space",
]

PROFILE_FIELDS = [
    "firm_name", "website", "region", "headquarters", "fund_size_usd_m",
    "stage_focus", "check_size_min_usd_k", "check_size_max_usd_k",
    "thesis_themes", "sector_blacklist", "geo_focus", "founder_profile_preference",
    "revenue_requirement", "lead_investor", "portfolio_companies",
    "notable_partners", "lp_type_signals",
    *THEME_KEYS,
    "stage_pre_seed", "stage_seed", "stage_series_a", "stage_series_b_plus",
    "confidence_score", "data_gaps", "thesis_text",
]

THEME_MAP = {
    "ai": "ai_ml",
    "ai/ml": "ai_ml",
    "artificial intelligence": "ai_ml",
    "machine learning": "ai_ml",
    "generative ai": "ai_ml",
    "genai": "ai_ml",
    "ai agents": "ai_ml",
    "robotics": "deep_tech",
    "robots": "deep_tech",
    "deep tech": "deep_tech",
    "deeptech": "deep_tech",
    "medtech": "health_biotech",
    "healthtech": "health_biotech",
    "health": "health_biotech",
    "healthcare": "health_biotech",
    "biotech": "health_biotech",
    "life sciences": "health_biotech",
    "climate": "climate_sustainability",
    "climate tech": "climate_sustainability",
    "energy": "climate_sustainability",
    "sustainability": "climate_sustainability",
    "fintech": "fintech",
    "b2b saas": "b2b_saas",
    "enterprise saas": "b2b_saas",
    "saas": "b2b_saas",
    "cybersecurity": "defence_security",
    "cyber": "defence_security",
    "defence": "defence_security",
    "defense": "defence_security",
    "security": "defence_security",
    "space": "space",
    "spacetech": "space",
    "proptech": "proptech",
    "legaltech": "govtech_legaltech",
    "govtech": "govtech_legaltech",
    "edtech": "edtech",
    "marketplace": "marketplace",
    "consumer": "consumer",
    "future of work": "future_of_work",
    "mobility": "deep_tech",
    "transport": "deep_tech",
    "industrial tech": "deep_tech",
    "semiconductor": "deep_tech",
    "semiconductors": "deep_tech",
    "quantum": "deep_tech",
    "materials": "deep_tech",
    "gaming": "consumer",
    "creator economy": "consumer",
    "web3": "web3_crypto",
    "crypto": "web3_crypto",
}

def clean(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()

def pipe_split(value: Any) -> List[str]:
    text = clean(value)
    if not text:
        return []
    parts = re.split(r"[|,;/]+", text)
    return [p.strip() for p in parts if p.strip()]

def pipe_join(values: List[str]) -> str:
    out, seen = [], set()
    for v in values:
        v = clean(v)
        if v and v.lower() not in seen:
            out.append(v)
            seen.add(v.lower())
    return "|".join(out)

def valid_domain(url: str) -> str:
    url = clean(url)
    if not url:
        return ""
    if not url.startswith("http"):
        url = "https://" + url
    parsed = urlparse(url)
    return parsed.netloc.lower().replace("www.", "")

def score_theme_hints(theme_hint: str) -> Dict[str, int]:
    scores = {k: 0 for k in THEME_KEYS}
    for theme in pipe_split(theme_hint):
        key = THEME_MAP.get(theme.lower())
        if key:
            scores[key] = max(scores[key], 6)
    if scores["deep_tech"]:
        scores["ai_ml"] = max(scores["ai_ml"], 3)
    if scores["health_biotech"]:
        scores["ai_ml"] = max(scores["ai_ml"], 2)
    if scores["b2b_saas"]:
        scores["future_of_work"] = max(scores["future_of_work"], 2)
    return scores

def stage_scores(stage_focus: str) -> Dict[str, int]:
    text = stage_focus.lower()
    return {
        "stage_pre_seed": 10 if any(x in text for x in ["angel", "idea", "stealth", "pre-seed", "pre seed", "preseed", "accelerator", "incubator"]) else 3,
        "stage_seed": 10 if "seed" in text or "angel" in text else 4,
        "stage_series_a": 10 if "series a" in text else 4,
        "stage_series_b_plus": 10 if any(x in text for x in ["series b", "series c", "growth", "late"]) else 2,
    }

def normalize_row(row: Dict[str, Any]) -> Dict[str, Any]:
    out = {field: "" for field in PROFILE_FIELDS}
    theme_hint = clean(row.get("theme_hint") or row.get("themes") or row.get("sector") or row.get("sectors") or row.get("industry") or "")
    stage_focus = clean(row.get("stage_focus") or row.get("stage") or row.get("stages") or "")
    evidence = clean(row.get("evidence_snippet") or row.get("description") or row.get("thesis") or row.get("about") or "")
    source_url = clean(row.get("source_url") or row.get("profile_url") or "")

    out.update({
        "firm_name": clean(row.get("firm_name") or row.get("name") or row.get("investor_name") or ""),
        "website": clean(row.get("website") or row.get("url") or row.get("site") or ""),
        "region": pipe_join(pipe_split(row.get("region") or row.get("location") or "")),
        "headquarters": clean(row.get("headquarters") or row.get("hq") or ""),
        "fund_size_usd_m": clean(row.get("fund_size_usd_m") or row.get("fund_size") or ""),
        "stage_focus": pipe_join(pipe_split(stage_focus)),
        "check_size_min_usd_k": clean(row.get("check_size_min_usd_k") or row.get("min_check") or row.get("min_ticket") or ""),
        "check_size_max_usd_k": clean(row.get("check_size_max_usd_k") or row.get("max_check") or row.get("max_ticket") or ""),
        "thesis_themes": pipe_join(pipe_split(theme_hint)),
        "geo_focus": pipe_join(pipe_split(row.get("geo_focus") or row.get("geography") or row.get("markets") or row.get("region") or "")),
        "lead_investor": clean(row.get("lead_investor") or row.get("lead") or ""),
        "portfolio_companies": pipe_join(pipe_split(row.get("portfolio_companies") or row.get("portfolio") or "")),
        "notable_partners": pipe_join(pipe_split(row.get("notable_partners") or row.get("partners") or "")),
        "confidence_score": "5",
        "data_gaps": "imported|needs_validation|needs_source_review",
        "thesis_text": f"Imported investor profile. Theme hints: {theme_hint}. Stage hints: {stage_focus}. Evidence: {evidence}. Source URL: {source_url}",
    })
    for k, v in score_theme_hints(theme_hint).items():
        out[k] = str(v)
    for k, v in stage_scores(stage_focus).items():
        out[k] = str(v)
    return out

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Investor export CSV to normalize.")
    parser.add_argument("--output", default="data/vc_profiles_imported_normalized.csv")
    parser.add_argument("--dedupe-with", default="", help="Optional existing app CSV to dedupe against.")
    args = parser.parse_args()

    input_path = Path(args.input)
    rows = list(csv.DictReader(input_path.open(encoding="utf-8-sig", newline="")))

    existing_domains = set()
    if args.dedupe_with and Path(args.dedupe_with).exists():
        for r in csv.DictReader(Path(args.dedupe_with).open(encoding="utf-8-sig", newline="")):
            d = valid_domain(r.get("website", ""))
            if d:
                existing_domains.add(d)

    out_rows = []
    seen = set()
    for row in rows:
        norm = normalize_row(row)
        domain = valid_domain(norm["website"])
        key = domain or norm["firm_name"].lower()
        if not key or key in seen or key in existing_domains:
            continue
        seen.add(key)
        out_rows.append(norm)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=PROFILE_FIELDS)
        writer.writeheader()
        writer.writerows(out_rows)

    print(f"Input rows: {len(rows)}")
    print(f"Output normalized rows: {len(out_rows)}")
    print(f"Saved: {output_path}")

if __name__ == "__main__":
    main()
