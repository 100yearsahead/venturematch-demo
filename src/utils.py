
"""
utils.py

Small helper functions used by the rest of the project.

The idea is to keep boring repeated logic in one place.

Example:
- Clean messy whitespace.
- Clamp a score between 0 and 1.
- Convert "$1.5m" into 1500 because our app stores cheque sizes in USD thousands.
"""

import re
from typing import Any, List


def clean_text(text: str) -> str:
    """
    Make text easier to process.

    Web pages and pitchbooks often contain messy spacing:
        "hello       world\n\nnew line"

    This turns it into:
        "hello world new line"
    """
    text = text or ""
    return re.sub(r"\s+", " ", text).strip()


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    """
    Keep a number inside a safe range.

    Example:
        clamp(1.4) -> 1.0
        clamp(-0.2) -> 0.0
        clamp(0.7) -> 0.7
    """
    return max(lo, min(hi, x))


def parse_pipe_list(value: Any) -> List[str]:
    """
    Our demo CSV stores list values like this:
        "UK|Europe|Global"

    This function converts it into:
        ["UK", "Europe", "Global"]

    In production, Postgres would store these as arrays instead.
    """
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [v.strip() for v in str(value).split("|") if v.strip()]


def money_to_usd_k(value: Any) -> float:
    """
    Convert common money strings into thousands.

    We store money in USD thousands for simplicity.

    Examples:
        "$1.5m" -> 1500
        "£750k" -> 750
        "8k MRR" -> 8
        "300000" -> 300000

    Important:
        This MVP does NOT do FX conversion.
        £750k and $750k both become 750.
        For the demo, magnitude is enough.
        Production should add currency handling.
    """
    if value is None:
        return 0.0

    s = str(value).lower().replace(",", "").strip()

    # Remove common currency labels/symbols.
    s = s.replace("usd", "").replace("$", "").replace("£", "").replace("€", "")

    # Remove labels that might appear near numbers.
    s = s.replace("mrr", "").replace("arr", "").strip()

    if not s:
        return 0.0

    multiplier = 1.0

    # "1.2bn" or "1.2b" means 1,200,000 thousands.
    if s.endswith("bn") or s.endswith("b"):
        multiplier = 1_000_000.0
        s = s.replace("bn", "").replace("b", "")

    # "1.5m" means 1,500 thousands.
    elif s.endswith("m"):
        multiplier = 1_000.0
        s = s[:-1]

    # "750k" means 750 thousands.
    elif s.endswith("k"):
        multiplier = 1.0
        s = s[:-1]

    try:
        return float(s) * multiplier
    except ValueError:
        return 0.0
