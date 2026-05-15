"""
vc_intent_scorer.py

Add this file to:

    src/vc_intent_scorer.py

Purpose:
    Better VC theme "sentiment" scoring.

This is not generic sentiment analysis.

Generic sentiment:
    "Is the text positive or negative?"

Venture intent scoring:
    "Is this theme an active investment thesis, a passive mention,
     a cautious area, or an explicit anti-thesis?"

That is much more useful for founder-to-VC matching.

Simple idea:
    A VC saying "we invest in AI infrastructure" should score much higher than
    a VC saying "we wrote a blog post about AI" or "we avoid AI wrappers."

The output can be used to populate your existing scorecard columns:

    ai_ml
    climate_sustainability
    fintech
    health_biotech
    b2b_saas
    consumer
    deep_tech
    web3_crypto
    marketplace
    edtech
    proptech
    govtech_legaltech
    future_of_work
    defence_security
    space

Design principles:
    1. Explicit thesis > portfolio evidence > thought leadership > generic mention.
    2. Negative/avoid language should penalize strongly.
    3. Cautious language should not kill the score, but should reduce confidence.
    4. Multiple weak signals can become a moderate score.
    5. One weak mention should not become a high score.
    6. Always return evidence snippets so humans can inspect why the score exists.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple
import re


# ---------------------------------------------------------------------
# Theme taxonomy
# ---------------------------------------------------------------------
# Keep the same internal keys as the rest of your app.
# This makes the file easy to plug into the current codebase.

THEME_KEYWORDS: Dict[str, List[str]] = {
    "ai_ml": [
        "ai", "artificial intelligence", "machine learning", "ml", "deep learning",
        "generative ai", "genai", "llm", "large language model", "foundation model",
        "computer vision", "nlp", "automation", "agents", "agentic", "copilot",
        "ai infrastructure", "applied ai"
    ],
    "climate_sustainability": [
        "climate", "sustainability", "carbon", "decarbonisation", "decarbonization",
        "renewable", "energy transition", "clean energy", "grid", "battery",
        "net zero", "circular economy", "carbon removal"
    ],
    "fintech": [
        "fintech", "payments", "banking", "lending", "credit", "wealth",
        "insurance", "insurtech", "regtech", "financial infrastructure",
        "capital markets", "embedded finance"
    ],
    "health_biotech": [
        "health", "healthcare", "clinical", "hospital", "patient", "medical",
        "biotech", "bio", "life sciences", "genomics", "diagnostics",
        "therapeutics", "drug discovery", "medtech", "nhs"
    ],
    "b2b_saas": [
        "b2b", "saas", "enterprise software", "workflow", "productivity",
        "subscription", "cloud software", "api", "vertical software",
        "business software", "software infrastructure"
    ],
    "consumer": [
        "consumer", "b2c", "creator", "community", "social", "commerce",
        "brand", "retail", "media", "entertainment", "gaming"
    ],
    "deep_tech": [
        "deep tech", "deeptech", "frontier", "hardware", "robotics",
        "semiconductor", "quantum", "materials", "scientific", "r&d",
        "research-led", "university spinout", "spin-out"
    ],
    "web3_crypto": [
        "web3", "crypto", "blockchain", "token", "defi", "nft",
        "wallet", "dao", "on-chain", "digital assets"
    ],
    "marketplace": [
        "marketplace", "two-sided", "supply and demand", "network effects",
        "buyers and sellers", "platform marketplace"
    ],
    "edtech": [
        "edtech", "education", "learning", "training", "upskilling",
        "school", "university", "course", "skills", "workforce learning"
    ],
    "proptech": [
        "proptech", "property", "real estate", "construction",
        "built environment", "housing", "mortgage", "landlord", "tenant"
    ],
    "govtech_legaltech": [
        "govtech", "legaltech", "legal tech", "government", "public sector",
        "civic", "law", "contract", "policy", "procurement", "compliance"
    ],
    "future_of_work": [
        "future of work", "workforce", "workplace", "hr", "talent",
        "recruitment", "employee", "productivity", "collaboration", "admin"
    ],
    "defence_security": [
        "defence", "defense", "security", "cybersecurity", "cyber",
        "fraud", "identity", "threat", "intelligence", "resilience"
    ],
    "space": [
        "space", "spacetech", "satellite", "aerospace", "orbital",
        "launch", "earth observation", "new space"
    ],
}


# ---------------------------------------------------------------------
# Venture-specific intent cues
# ---------------------------------------------------------------------
# These are weighted because not all positive language is equal.

INTENT_CUES: Dict[str, Dict[str, float]] = {
    # Strongest evidence.
    # Usually means the fund explicitly wants to invest in this area.
    "active_thesis": {
        "we invest in": 3.0,
        "we back": 3.0,
        "we fund": 3.0,
        "we lead": 2.7,
        "we partner with": 2.5,
        "our thesis": 2.8,
        "investment thesis": 2.8,
        "we focus on": 2.5,
        "focused on": 2.2,
        "dedicated to": 2.2,
        "we are looking for": 2.4,
        "we seek": 2.2,
        "we support founders building": 2.4,
    },

    # Good evidence, but slightly weaker.
    # A portfolio page tells you what they have done, not always what they will do next.
    "portfolio_evidence": {
        "portfolio": 1.6,
        "our companies": 1.5,
        "companies include": 1.4,
        "backed companies": 1.6,
        "investments include": 1.7,
        "case study": 1.2,
    },

    # Moderate evidence.
    # Blog posts, insight pages, and research content show interest,
    # but not necessarily current deployment of capital.
    "thought_leadership": {
        "insights": 0.8,
        "research": 0.8,
        "blog": 0.5,
        "report": 0.8,
        "article": 0.5,
        "perspective": 0.7,
        "we believe": 1.0,
        "we are excited by": 1.2,
        "opportunity in": 1.0,
    },

    # Cautious evidence.
    # This should reduce confidence or final score a little.
    "cautious": {
        "selective": -0.8,
        "cautious": -1.0,
        "careful": -0.7,
        "only when": -0.7,
        "must have": -0.5,
        "deep expertise required": -0.8,
        "regulated": -0.4,
        "hard to scale": -0.8,
    },

    # Strong negative evidence.
    # This should heavily penalize the theme.
    "anti_thesis": {
        "we avoid": -3.5,
        "do not invest in": -4.0,
        "don't invest in": -4.0,
        "not interested in": -3.5,
        "outside our scope": -3.0,
        "not a fit": -3.0,
        "we pass on": -3.0,
        "no longer invest": -4.0,
        "too crowded": -2.0,
        "generic": -1.4,
        "wrapper": -1.2,
    },
}


# ---------------------------------------------------------------------
# Evidence model
# ---------------------------------------------------------------------

@dataclass
class ThemeIntent:
    theme: str
    mention_count: int
    positive_intent: float
    portfolio_evidence: float
    thought_leadership: float
    cautious_signal: float
    anti_thesis: float
    conviction_score: int
    confidence_score: int
    label: str
    evidence_snippets: List[str]


def clean_text(text: str) -> str:
    """Normalize whitespace."""
    return re.sub(r"\s+", " ", text or "").strip()


def sentence_split(text: str) -> List[str]:
    """
    Split text into rough sentences.

    This does not need to be perfect.
    It is only used to find evidence snippets.
    """
    text = clean_text(text)
    pieces = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p.strip() for p in pieces if len(p.strip()) > 20]


def keyword_present(sentence: str, keyword: str) -> bool:
    """
    Safer keyword matching.

    Short keywords like "AI" are tricky.
    We use a word boundary where possible.
    """
    sentence_l = sentence.lower()
    keyword_l = keyword.lower()

    if len(keyword_l) <= 3 and keyword_l.isalnum():
        return re.search(rf"\b{re.escape(keyword_l)}\b", sentence_l) is not None

    return keyword_l in sentence_l


def score_sentence_intent(sentence: str) -> Dict[str, float]:
    """
    Score a sentence based on venture intent cues.

    Example:
        "We invest in AI infrastructure"
        -> active_thesis gets a strong score.

        "We avoid generic AI wrappers"
        -> anti_thesis gets a strong negative score.
    """
    sentence_l = sentence.lower()

    output = {
        "positive_intent": 0.0,
        "portfolio_evidence": 0.0,
        "thought_leadership": 0.0,
        "cautious_signal": 0.0,
        "anti_thesis": 0.0,
    }

    for cue, weight in INTENT_CUES["active_thesis"].items():
        if cue in sentence_l:
            output["positive_intent"] += weight

    for cue, weight in INTENT_CUES["portfolio_evidence"].items():
        if cue in sentence_l:
            output["portfolio_evidence"] += weight

    for cue, weight in INTENT_CUES["thought_leadership"].items():
        if cue in sentence_l:
            output["thought_leadership"] += weight

    for cue, weight in INTENT_CUES["cautious"].items():
        if cue in sentence_l:
            output["cautious_signal"] += abs(weight)

    for cue, weight in INTENT_CUES["anti_thesis"].items():
        if cue in sentence_l:
            output["anti_thesis"] += abs(weight)

    return output


def classify_label(conviction_score: int, anti_thesis: float, cautious: float, positive: float) -> str:
    """
    Human-readable label for the theme.

    These labels are more useful than generic sentiment.
    """
    if anti_thesis >= 2.5:
        return "Anti-thesis"
    if conviction_score >= 8:
        return "Active thesis"
    if conviction_score >= 5:
        return "Investable fit"
    if cautious >= 1.5 and positive > 0:
        return "Cautious / selective"
    if conviction_score >= 2:
        return "Passive mention"
    return "No clear signal"


def score_theme_intent(text: str, theme: str, keywords: List[str], max_snippets: int = 4) -> ThemeIntent:
    """
    Score one theme against the whole VC page text.

    The score is intentionally simple:
        base keyword mentions
        + explicit investment intent
        + portfolio evidence
        + thought leadership
        - cautious language
        - anti-thesis language
    """
    sentences = sentence_split(text)

    mention_count = 0
    positive_intent = 0.0
    portfolio_evidence = 0.0
    thought_leadership = 0.0
    cautious_signal = 0.0
    anti_thesis = 0.0
    snippets: List[str] = []

    for sentence in sentences:
        matched = any(keyword_present(sentence, kw) for kw in keywords)

        if not matched:
            continue

        mention_count += 1

        scores = score_sentence_intent(sentence)
        positive_intent += scores["positive_intent"]
        portfolio_evidence += scores["portfolio_evidence"]
        thought_leadership += scores["thought_leadership"]
        cautious_signal += scores["cautious_signal"]
        anti_thesis += scores["anti_thesis"]

        if len(snippets) < max_snippets:
            snippets.append(sentence[:280])

    # Base mention score.
    # Mentions alone should not dominate.
    base = min(2.5, mention_count * 0.45)

    raw_score = (
        base
        + positive_intent * 1.1
        + portfolio_evidence * 0.75
        + thought_leadership * 0.45
        - cautious_signal * 0.7
        - anti_thesis * 1.25
    )

    # Convert to 0-10.
    conviction_score = round(max(0.0, min(10.0, raw_score)))

    # Confidence is different from conviction.
    # Confidence means "do we have enough evidence to trust this score?"
    confidence_raw = (
        min(4.0, mention_count * 0.8)
        + min(3.0, positive_intent * 0.8)
        + min(2.0, portfolio_evidence * 0.8)
        + (1.0 if snippets else 0.0)
    )
    confidence_score = round(max(0.0, min(10.0, confidence_raw)))

    label = classify_label(
        conviction_score=conviction_score,
        anti_thesis=anti_thesis,
        cautious=cautious_signal,
        positive=positive_intent,
    )

    return ThemeIntent(
        theme=theme,
        mention_count=mention_count,
        positive_intent=round(positive_intent, 2),
        portfolio_evidence=round(portfolio_evidence, 2),
        thought_leadership=round(thought_leadership, 2),
        cautious_signal=round(cautious_signal, 2),
        anti_thesis=round(anti_thesis, 2),
        conviction_score=conviction_score,
        confidence_score=confidence_score,
        label=label,
        evidence_snippets=snippets,
    )


def score_all_theme_intents(text: str) -> Dict[str, Dict]:
    """
    Score all themes.

    Returns a dictionary that can be saved as JSON.
    """
    text = clean_text(text)
    result = {}

    for theme, keywords in THEME_KEYWORDS.items():
        result[theme] = asdict(score_theme_intent(text, theme, keywords))

    return result


def scorecard_from_intents(intent_result: Dict[str, Dict]) -> Dict[str, int]:
    """
    Convert detailed intent results into the app's simple scorecard.

    This output plugs directly into your existing matcher.
    """
    return {
        theme: int(values.get("conviction_score", 0))
        for theme, values in intent_result.items()
    }


def evidence_summary(intent_result: Dict[str, Dict], min_score: int = 4) -> List[Dict]:
    """
    Return a compact summary of the strongest theme signals.

    Useful for UI debugging and human review.
    """
    rows = []

    for theme, values in intent_result.items():
        if int(values.get("conviction_score", 0)) >= min_score or values.get("label") == "Anti-thesis":
            rows.append({
                "theme": theme,
                "score": values.get("conviction_score", 0),
                "confidence": values.get("confidence_score", 0),
                "label": values.get("label", ""),
                "evidence": values.get("evidence_snippets", [])[:2],
            })

    return sorted(rows, key=lambda r: (r["score"], r["confidence"]), reverse=True)


# ---------------------------------------------------------------------
# Example use
# ---------------------------------------------------------------------

if __name__ == "__main__":
    example = """
    We invest in AI infrastructure, applied machine learning, and B2B SaaS companies.
    Our portfolio includes workflow automation and data infrastructure companies.
    We are selective about healthcare because regulated markets require deep expertise.
    We do not invest in crypto token projects or generic AI wrappers.
    """

    intents = score_all_theme_intents(example)
    scorecard = scorecard_from_intents(intents)
    summary = evidence_summary(intents)

    print("Scorecard:")
    print(scorecard)

    print("\nEvidence summary:")
    for row in summary:
        print(row)
