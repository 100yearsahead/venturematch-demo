
"""
vc_profile_extractor.py

Turns scraped VC website text into one row compatible with the matcher.

This is not perfect. It is a strong MVP baseline.

Production improvement:
    - Use local open-source LLM extraction with JSON schema
    - Keep rule-based extraction as fallback
    - Human-review low-confidence records
"""

from typing import Dict, List, Optional
import re

from src.theme_taxonomy import THEME_KEYS, DISPLAY_NAMES
from src.vc_sentiment import tag_theme_sentiment, scorecard_from_sentiment, top_positive_themes
from src.utils import clean_text, money_to_usd_k


def _contains_any(text: str, values: List[str]) -> bool:
    text_l = text.lower()
    return any(value.lower() in text_l for value in values)


def infer_stage_focus(text: str) -> List[str]:
    """
    Extract broad stage focus from website text.
    """
    text_l = text.lower()
    stages = []

    checks = [
        ("Pre-seed", ["pre-seed", "pre seed", "preseed", "first cheque", "first check"]),
        ("Seed", ["seed"]),
        ("Series A", ["series a"]),
        ("Series B", ["series b"]),
        ("Growth", ["growth", "scaleup", "scale-up"]),
        ("Late", ["late stage", "late-stage"]),
    ]

    for stage, keywords in checks:
        if any(keyword in text_l for keyword in keywords):
            stages.append(stage)

    return stages or ["Pre-seed", "Seed", "Series A"]


def infer_region_and_geo(seed_region: str, text: str) -> List[str]:
    """
    Extract geography focus.
    """
    text_l = text.lower()
    geos = set()

    if seed_region:
        geos.add(seed_region)

    checks = {
        "UK": ["uk", "united kingdom", "britain", "london", "england"],
        "Europe": ["europe", "european", "eu"],
        "US": ["us", "usa", "united states", "north america"],
        "UAE": ["uae", "dubai", "abu dhabi"],
        "MENA": ["mena", "middle east", "gcc", "saudi", "riyadh"],
        "Africa": ["africa", "nigeria", "kenya", "ghana", "south africa"],
        "Global": ["global", "worldwide", "international"],
        "LATAM": ["latin america", "latam"],
    }

    for geo, keywords in checks.items():
        if any(keyword in text_l for keyword in keywords):
            geos.add(geo)

    return sorted(geos) or ["Global"]


def infer_check_size(text: str) -> tuple[Optional[float], Optional[float]]:
    """
    Try to infer cheque size from text.

    This is hard because websites phrase it differently.
    We look for money ranges near words like "cheque", "check", "ticket", and "investment".

    Output is in USD thousands.
    """
    text_c = clean_text(text)
    money = r"(?:\$|£|€)?\s*([0-9]+(?:\.[0-9]+)?)\s*(k|m|bn|b)?"
    label = r"(?:cheque|check|ticket|initial investment|investment size|invest)"

    # Range after label, e.g. "check size $100k to $1m"
    pattern = label + r".{0,80}?" + money + r".{0,20}?(?:to|and|–|-|—).{0,20}?" + money
    match = re.search(pattern, text_c, flags=re.I)
    if match:
        a = money_to_usd_k(f"{match.group(1)}{match.group(2) or ''}")
        b = money_to_usd_k(f"{match.group(3)}{match.group(4) or ''}")
        return min(a, b), max(a, b)

    # Fallback based on stage words.
    text_l = text_c.lower()
    if "pre-seed" in text_l or "pre seed" in text_l:
        return 50, 1000
    if "seed" in text_l:
        return 100, 3000
    if "series a" in text_l:
        return 1000, 10000
    if "growth" in text_l:
        return 5000, 50000

    return None, None


def infer_revenue_requirement(text: str) -> str:
    text_l = text.lower()

    if "pre-revenue" in text_l or "pre revenue" in text_l or "idea stage" in text_l:
        return "Pre-revenue ok"

    if "traction" in text_l or "revenue" in text_l or "customers" in text_l:
        return "Some traction"

    if "profitable" in text_l or "profitability" in text_l:
        return "Profitable"

    return ""


def infer_lp_signals(text: str) -> List[str]:
    text_l = text.lower()
    signals = []
    checks = {
        "Corporate": ["corporate", "strategic investor"],
        "Government": ["government", "sovereign", "public sector"],
        "Family Office": ["family office"],
        "University Endowment": ["university", "endowment"],
        "Institutional LP": ["institutional", "pension", "fund of funds"],
    }
    for signal, keywords in checks.items():
        if any(keyword in text_l for keyword in keywords):
            signals.append(signal)
    return signals


def infer_lead_investor(text: str) -> Optional[bool]:
    text_l = text.lower()
    if "lead investor" in text_l or "we lead" in text_l or "leading rounds" in text_l:
        return True
    if "follow-on" in text_l or "co-invest" in text_l or "co invest" in text_l:
        return False
    return None


def confidence_score(text: str, check_min, check_max, themes: List[str], stages: List[str], geos: List[str]) -> int:
    """
    Simple confidence score based on how much useful data we found.
    """
    score = 2

    if len(text) > 1500:
        score += 2
    if themes:
        score += 2
    if stages:
        score += 1
    if geos:
        score += 1
    if check_min is not None or check_max is not None:
        score += 1
    if "portfolio" in text.lower():
        score += 1

    return max(1, min(10, score))


def extract_vc_profile_row(firm_name: str, website: str, seed_region: str, scraped_text: str) -> Dict:
    """
    Main extraction function.

    Input:
        firm name, website, seed region, scraped text

    Output:
        one CSV row compatible with the matching engine
    """
    text = clean_text(scraped_text)
    sentiment = tag_theme_sentiment(text)
    scorecard = scorecard_from_sentiment(sentiment)
    top_theme_keys = top_positive_themes(sentiment)

    thesis_themes = [DISPLAY_NAMES[k] for k in top_theme_keys]
    stages = infer_stage_focus(text)
    geos = infer_region_and_geo(seed_region, text)
    check_min, check_max = infer_check_size(text)

    data_gaps = []
    if check_min is None or check_max is None:
        data_gaps.append("cheque size")
    if not thesis_themes:
        data_gaps.append("clear thesis themes")
    if len(text) < 1000:
        data_gaps.append("limited scraped text")

    row = {
        "firm_name": firm_name,
        "website": website,
        "region": "|".join(sorted(set([seed_region] + geos))),
        "headquarters": "",
        "fund_size_usd_m": "",
        "stage_focus": "|".join(stages),
        "check_size_min_usd_k": check_min if check_min is not None else "",
        "check_size_max_usd_k": check_max if check_max is not None else "",
        "thesis_themes": "|".join(thesis_themes),
        "sector_blacklist": "",
        "geo_focus": "|".join(geos),
        "founder_profile_preference": "",
        "revenue_requirement": infer_revenue_requirement(text),
        "lead_investor": infer_lead_investor(text),
        "portfolio_companies": "",
        "notable_partners": "",
        "lp_type_signals": "|".join(infer_lp_signals(text)),
        **scorecard,
        "stage_pre_seed": 10 if "Pre-seed" in stages else 3,
        "stage_seed": 10 if "Seed" in stages else 4,
        "stage_series_a": 10 if "Series A" in stages else 3,
        "stage_series_b_plus": 8 if any(s in stages for s in ["Series B", "Growth", "Late"]) else 2,
        "confidence_score": confidence_score(text, check_min, check_max, thesis_themes, stages, geos),
        "data_gaps": "|".join(data_gaps),
        "thesis_text": text[:1800],
    }

    return row
