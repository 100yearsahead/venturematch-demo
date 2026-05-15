
"""
vc_sentiment.py

Theme sentiment tagging for scraped VC pages.

Why this exists:
    A VC page can mention "AI" in multiple ways.

    Positive:
        "We back AI infrastructure companies."

    Negative:
        "We avoid generic AI wrappers."

    Cautious:
        "We are selective about AI applications."

Plain keyword matching would treat all three as "AI interest."
This file makes the matching layer smarter.

For the MVP:
    - rule-based tagging works immediately
    - optional local LLM extraction can be added later
"""

from typing import Dict, List
import re

from src.theme_taxonomy import THEME_KEYS, KEYWORDS
from src.utils import clean_text, clamp


POSITIVE_CUES = [
    "invest", "investing", "investment", "back", "backing", "fund", "funding",
    "focus", "focused", "thesis", "support", "partner with", "looking for",
    "seek", "seeking", "excited", "opportunity", "believe", "conviction",
    "lead", "specialize", "specialise", "dedicated to"
]

NEGATIVE_CUES = [
    "avoid", "avoids", "not interested", "no longer", "do not invest",
    "don't invest", "pass on", "outside our scope", "not a fit",
    "too crowded", "generic", "wrapper"
]

CAUTIOUS_CUES = [
    "selective", "careful", "cautious", "only when", "where there is",
    "must have", "strong evidence", "deep expertise", "regulated"
]


def _nearest_cue_score(text: str, keyword: str, cues: List[str], window: int = 95) -> float:
    """
    Look near a theme keyword for cue words.

    Example:
        "We back AI infrastructure"
        keyword = AI
        cue = back
        positive score increases.
    """
    text_l = text.lower()
    keyword_l = keyword.lower()
    total = 0.0

    for match in re.finditer(re.escape(keyword_l), text_l):
        start = max(0, match.start() - window)
        end = min(len(text_l), match.end() + window)
        context = text_l[start:end]

        for cue in cues:
            if cue in context:
                total += 1.0

    return total


def tag_theme_sentiment(text: str) -> Dict[str, Dict[str, float]]:
    """
    Return per-theme sentiment signals.

    Output example:
        {
          "ai_ml": {
            "mention_score": 8,
            "positive": 0.7,
            "negative": 0.1,
            "cautious": 0.2,
            "final_score": 7
          }
        }
    """
    text_c = clean_text(text)
    text_l = text_c.lower()

    result = {}

    for theme_key in THEME_KEYS:
        keywords = KEYWORDS[theme_key]

        mentions = 0
        positive = 0.0
        negative = 0.0
        cautious = 0.0

        for keyword in keywords:
            if keyword.lower() in text_l:
                mentions += len(re.findall(re.escape(keyword.lower()), text_l))
                positive += _nearest_cue_score(text_c, keyword, POSITIVE_CUES)
                negative += _nearest_cue_score(text_c, keyword, NEGATIVE_CUES)
                cautious += _nearest_cue_score(text_c, keyword, CAUTIOUS_CUES)

        mention_score = int(round(clamp(mentions / 6.0) * 10))

        # The final score should reward positive conviction and penalize negative sentiment.
        raw = mention_score + (1.2 * positive) - (1.8 * negative) - (0.4 * cautious)
        final_score = int(round(clamp(raw / 10.0) * 10))

        result[theme_key] = {
            "mention_score": mention_score,
            "positive": round(clamp(positive / 5.0), 2),
            "negative": round(clamp(negative / 5.0), 2),
            "cautious": round(clamp(cautious / 5.0), 2),
            "final_score": final_score,
        }

    return result


def scorecard_from_sentiment(sentiment: Dict[str, Dict[str, float]]) -> Dict[str, int]:
    """
    Convert sentiment dictionary into the VC scorecard fields used by the matcher.
    """
    return {
        theme_key: int(values.get("final_score", 0))
        for theme_key, values in sentiment.items()
    }


def top_positive_themes(sentiment: Dict[str, Dict[str, float]], min_score: int = 5) -> List[str]:
    """
    Return theme keys where final score is strong enough.
    """
    pairs = sorted(
        [(theme, vals["final_score"]) for theme, vals in sentiment.items()],
        key=lambda item: item[1],
        reverse=True,
    )
    return [theme for theme, score in pairs if score >= min_score]
