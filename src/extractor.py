
"""
extractor.py

This file turns messy founder pitch text into a structured FounderProfile.

This is the MVP extraction layer.

In production, you could use:
- a local open-source LLM
- Claude/OpenAI/Gemini
- a fine-tuned model later
- rule-based extraction for fields that must be reliable

But the output should stay the same:
    FounderProfile

That way the matching engine does not care which model produced the data.
"""

import re
from typing import Dict, List

from src.schemas import FounderProfile
from src.theme_taxonomy import KEYWORDS, DISPLAY_NAMES
from src.utils import clean_text, clamp, money_to_usd_k


def extract_theme_vector(text: str) -> Dict[str, int]:
    """
    Turn founder text into theme scores from 0 to 10.

    Simple logic:
    - Look for keywords for each theme.
    - More keyword hits means a higher score.
    - Cap the score at 10.

    Example:
        "AI agents for hospital workflows"

    Likely scores:
        ai_ml: high
        health_biotech: high
        b2b_saas: medium
        future_of_work: medium

    This is deliberately simple for the MVP.
    It is easy to explain and debug.
    """
    text_l = clean_text(text).lower()
    scores = {}

    for theme_key, keywords in KEYWORDS.items():
        hits = 0

        for keyword in keywords:
            if keyword.lower() in text_l:
                hits += 1

        # We divide by 5 because one keyword should not create a perfect 10/10.
        # The founder needs multiple signals for a high theme score.
        score_0_to_1 = clamp(hits / 5.0)
        scores[theme_key] = int(round(score_0_to_1 * 10))

    # FINAL_CALIBRATION_VERTICAL_CAP
    # If a pitch has a strong vertical theme, generic horizontal themes
    # should not overpower the founder vector.
    vertical_keys = [
        "health_biotech",
        "fintech",
        "climate_sustainability",
        "deep_tech",
        "defence_security",
        "space",
        "govtech_legaltech",
    ]

    strongest_vertical = max([scores.get(k, 0) for k in vertical_keys] or [0])

    if strongest_vertical >= 6:
        scores["b2b_saas"] = min(scores.get("b2b_saas", 0), 8)
        scores["ai_ml"] = min(scores.get("ai_ml", 0), 7)
        scores["future_of_work"] = min(scores.get("future_of_work", 0), 6)

    return scores


def infer_sector_tags(vector: Dict[str, int]) -> List[str]:
    """
    Convert the numeric theme vector into human-readable tags.

    Example:
        {"ai_ml": 8, "health_biotech": 6}

    Becomes:
        ["AI/ML", "Health/Biotech"]
    """
    pairs = sorted(vector.items(), key=lambda item: item[1], reverse=True)

    # Only keep themes with a meaningful signal.
    # A threshold of 3 avoids noisy matches.
    return [DISPLAY_NAMES[key] for key, score in pairs if score >= 3][:6]


def extract_stage(text: str) -> str:
    """
    Extract the startup stage from text.

    We check later stages first because "Series A" includes the word "series",
    while "seed" can appear in "pre-seed".
    """
    text_l = clean_text(text).lower()

    stage_patterns = [
        ("Series C", r"series\s*c"),
        ("Series B", r"series\s*b"),
        ("Series A", r"series\s*a"),
        ("Pre-seed", r"pre[-\s]?seed|preseed"),
        ("Seed", r"\bseed\b"),
        ("Stealth", r"\bstealth\b"),
        ("Idea", r"\bidea stage\b|\bidea\b"),
        ("Growth", r"\bgrowth\b"),
    ]

    for stage, pattern in stage_patterns:
        if re.search(pattern, text_l):
            return stage

    return "Unknown"


def extract_geography(text: str) -> str:
    """
    Extract a simple geography label.

    This MVP uses broad labels:
    - UK
    - UAE
    - US
    - Europe
    - Global
    - Unknown

    Production version should support city, country, region, and valuation market.
    """
    text_l = clean_text(text).lower()

    if "london" in text_l:
        return "UK"
    if "uk" in text_l or "united kingdom" in text_l or "britain" in text_l:
        return "UK"
    if "uae" in text_l or "dubai" in text_l or "abu dhabi" in text_l:
        return "UAE"
    if "us" in text_l or "usa" in text_l or "united states" in text_l:
        return "US"
    if "europe" in text_l or "eu " in text_l:
        return "Europe"
    if "global" in text_l:
        return "Global"

    return "Unknown"


def extract_money_near_labels(text: str, labels: List[str]) -> float:
    """
    Extract money values near important labels.

    Example:
        Text: "We have £8k MRR"
        Label: "MRR"
        Result: 8

    Example:
        Text: "We are raising £750k"
        Label: "raising"
        Result: 750

    The result is always in thousands.

    Important bug this avoids:
        In the sentence below, the extractor must not treat £750k as MRR:

        "We have £8k MRR from two pilots. We are raising £750k."

    The nearest money value to "MRR" is £8k, not £750k.
    So this function finds all money values near each label and picks the closest one.
    """
    text_c = clean_text(text)

    # This captures values like:
    # $1.5m
    # £750k
    # 8000
    # 2m
    money_pattern = r"(?:\$|£|€)?\s*([0-9]+(?:\.[0-9]+)?)\s*(k|m|bn|b)?"

    candidates = []

    for label in labels:
        # Find every occurrence of the label.
        for label_match in re.finditer(label, text_c, flags=re.I):
            label_start = label_match.start()
            label_end = label_match.end()

            # Look in a small local window around the label.
            # 40 characters before and after is enough for:
            #   "$8k MRR"
            #   "ARR is $1m"
            #   "raising £750k"
            window_start = max(0, label_start - 40)
            window_end = min(len(text_c), label_end + 40)
            window = text_c[window_start:window_end]

            for money_match in re.finditer(money_pattern, window, flags=re.I):
                number, suffix = money_match.group(1), money_match.group(2) or ""

                # Convert money match position back into full-text position.
                money_start = window_start + money_match.start()
                money_end = window_start + money_match.end()

                # Distance between label and money value.
                # Smaller distance means more likely to be the correct value.
                if money_end <= label_start:
                    distance = label_start - money_end
                elif money_start >= label_end:
                    distance = money_start - label_end
                else:
                    distance = 0

                candidates.append((distance, money_to_usd_k(f"{number}{suffix}")))

    if not candidates:
        return 0.0

    # Pick the closest money value to the label.
    candidates.sort(key=lambda item: item[0])
    return candidates[0][1]


def extract_arr_usd_k(text: str) -> float:
    """
    Extract annual recurring revenue in thousands.

    If we find MRR but not ARR, we annualize it:
        £8k MRR -> 8 * 12 = 96k ARR

    This is useful because investors often think in ARR.
    """
    mrr_k = extract_money_near_labels(text, [r"\bmrr\b", r"monthly recurring revenue"])
    arr_k = extract_money_near_labels(
        text,
        [r"\barr\b", r"annual recurring revenue", r"annualised revenue", r"annualized revenue"],
    )

    if arr_k <= 0 and mrr_k > 0:
        return mrr_k * 12

    return arr_k


def extract_raise_usd_k(text: str) -> float:
    """
    Extract raise amount in thousands.

    Example:
        "raising £750k" -> 750
        "seeking $1.5m" -> 1500
    """
    return extract_money_near_labels(text, [r"raising", r"raise", r"seeking", r"round", r"funding"])


def extract_business_model(text: str) -> List[str]:
    """
    Detect the business model from keywords.

    This helps because a B2B SaaS investor might not want consumer apps,
    even if both mention AI.
    """
    text_l = clean_text(text).lower()
    models = []

    checks = {
        "B2B SaaS": ["b2b", "saas", "enterprise", "subscription"],
        "Marketplace": ["marketplace", "two-sided"],
        "API / Usage-based": ["api", "usage-based", "pay as you go"],
        "Consumer": ["consumer", "b2c", "creator"],
        "Hardware": ["hardware", "device", "robotics"],
        "Services-enabled software": ["managed service", "done for you", "services-enabled"],
    }

    for model_name, keywords in checks.items():
        if any(keyword in text_l for keyword in keywords):
            models.append(model_name)

    return models


def extract_traction(text: str) -> List[str]:
    """
    Find simple traction signals.

    Examples:
    - "2 pilots"
    - "10 customers"
    - "LOI"
    - "waitlist"
    - "ARR"
    """
    patterns = [
        r"[0-9]+\s+(?:paid\s+)?(?:pilot|pilots)",
        r"[0-9]+\s+(?:customer|customers|clients)",
        r"[0-9]+\s+(?:user|users)",
        r"[0-9]+\s+(?:partner|partners)",
        r"letter[s]?\s+of\s+intent",
        r"\bLOI\b",
        r"waitlist",
        r"revenue",
        r"\bMRR\b",
        r"\bARR\b",
    ]

    found = []

    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.I):
            value = match.group(0)
            if value not in found:
                found.append(value)

    return found[:8]


def extract_risk_flags(text: str) -> List[str]:
    """
    Detect simple investor risk flags.

    These are not "bad."
    They are useful context.

    Example:
        Healthcare startups may be very valuable,
        but they often have regulatory and sales-cycle complexity.
    """
    text_l = clean_text(text).lower()
    flags = []

    checks = {
        "regulated market": ["clinical", "healthcare", "financial services", "regulated", "compliance", "government"],
        "long enterprise sales cycle": ["hospital", "enterprise", "public sector", "government", "procurement"],
        "technical execution risk": ["hardware", "robotics", "deeptech", "clinical trial", "foundation model"],
        "crowded AI wrapper risk": ["generic ai", "ai wrapper"],
        "sensitive data": ["patient data", "personal data", "financial data", "privacy"],
    }

    for flag_name, keywords in checks.items():
        if any(keyword in text_l for keyword in keywords):
            flags.append(flag_name)

    return flags


def extract_founder_profile(text: str) -> FounderProfile:
    """
    Main function for founder extraction.

    Input:
        messy founder pitch text

    Output:
        clean FounderProfile object

    This is the function used by the Streamlit app and tests.
    """
    text_c = clean_text(text)

    theme_vector = extract_theme_vector(text_c)
    arr_k = extract_arr_usd_k(text_c)
    raise_k = extract_raise_usd_k(text_c)

    return FounderProfile(
        company_name=None,
        stage=extract_stage(text_c),
        sector_tags=infer_sector_tags(theme_vector),
        sector_vector=theme_vector,
        raise_amount_usd_k=raise_k if raise_k > 0 else None,
        geography=extract_geography(text_c),
        revenue=("Some traction" if arr_k > 0 else "Unknown"),
        arr_usd_k=arr_k if arr_k > 0 else None,
        description=text_c,
        business_model=extract_business_model(text_c),
        traction_signals=extract_traction(text_c),
        risk_flags=extract_risk_flags(text_c),
        founder_signals=[],
        human_in_loop_relevance=("human in the loop" in text_c.lower() or "human-in-the-loop" in text_c.lower()),
    )
