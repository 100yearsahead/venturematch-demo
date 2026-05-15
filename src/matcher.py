
"""
matcher.py

This file contains the core matching algorithm.

Simple explanation:

The founder has:
    - stage
    - themes
    - geography
    - raise amount
    - ARR / traction
    - description

Each VC has:
    - stage focus
    - theme scorecard
    - geography focus
    - cheque size range
    - revenue requirement
    - thesis text

The matching engine compares them and creates:
    - a match score from 0 to 100
    - reasons why the match is good
    - gaps where the fit may be weak

This is intentionally explainable.
A founder or incubator should be able to understand why a VC was recommended.
"""

from typing import Dict, List

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.schemas import FounderProfile
from src.theme_taxonomy import THEME_KEYS, DISPLAY_NAMES
from src.utils import clamp, parse_pipe_list

# Theme importance weights.
# Vertical/domain themes get more influence than generic horizontal themes.
THEME_IMPORTANCE = {
    "ai_ml": 0.85,
    "climate_sustainability": 1.25,
    "fintech": 1.25,
    "health_biotech": 1.30,
    "b2b_saas": 0.75,
    "consumer": 0.90,
    "deep_tech": 1.25,
    "web3_crypto": 0.90,
    "marketplace": 0.90,
    "edtech": 1.00,
    "proptech": 1.00,
    "govtech_legaltech": 1.10,
    "future_of_work": 0.75,
    "defence_security": 1.25,
    "space": 1.25,
}



def _stage_bucket(stage: str) -> str:
    """
    Convert detailed stage into a broad scoring bucket.

    Example:
        "Pre-seed" -> "pre_seed"
        "Series B" -> "series_b_plus"
    """
    if stage in ["Idea", "Stealth", "Pre-seed"]:
        return "pre_seed"
    if stage == "Seed":
        return "seed"
    if stage == "Series A":
        return "series_a"
    if stage in ["Series B", "Series C", "Growth", "Late"]:
        return "series_b_plus"
    return "unknown"


def stage_fit(founder_stage: str, vc_row: pd.Series) -> float:
    """
    Score how well the VC's stage focus matches the founder's stage.

    Returns a value from 0 to 1.

    Example:
        Founder is Pre-seed.
        VC strongly invests pre-seed.
        Score should be close to 1.
    """
    bucket = _stage_bucket(founder_stage)

    if bucket == "unknown":
        return 0.5

    # CSV columns are named like:
    #   stage_pre_seed
    #   stage_seed
    #   stage_series_a
    #   stage_series_b_plus
    score_from_scorecard = float(vc_row.get(f"stage_{bucket}", 0) or 0) / 10.0

    # Also check explicit stage list from CSV.
    stage_focus = parse_pipe_list(vc_row.get("stage_focus", ""))

    if founder_stage in stage_focus:
        score_from_scorecard = max(score_from_scorecard, 1.0)

    return clamp(score_from_scorecard)


def geography_fit(founder_geo: str, vc_row: pd.Series) -> float:
    """
    Score geography fit.

    Example:
        Founder geography: UK
        VC geo focus: UK|Europe
        Score: high
    """
    geo = (founder_geo or "").lower()

    vc_geos = [
        g.lower()
        for g in parse_pipe_list(vc_row.get("geo_focus", ""))
        + parse_pipe_list(vc_row.get("region", ""))
    ]

    if not geo or geo == "unknown":
        return 0.5

    if geo in vc_geos:
        return 1.0

    # Soft regional logic.
    # UK is often included in Europe-focused funds.
    if geo == "uk" and any(g in vc_geos for g in ["europe", "global", "uk"]):
        return 0.85

    # UAE often fits MENA / Middle East / Global funds.
    if geo == "uae" and any(g in vc_geos for g in ["mena", "middle east", "gcc", "uae", "dubai", "abu dhabi"]):
        return 0.95

    # US often fits North America / Global funds.
    if geo == "us" and any(g in vc_geos for g in ["north america", "global", "us"]):
        return 0.85

    if "global" in vc_geos:
        # Global is useful, but should not beat a true regional fit.
        return 0.55

    return 0.2


def check_size_fit(raise_k: float, vc_row: pd.Series) -> float:
    """
    Score whether the founder's raise amount fits the VC's cheque size.

    Values are in USD thousands.

    Example:
        Founder raising 750k.
        VC writes 100k-1000k cheques.
        Score: 1.0
    """
    if not raise_k:
        return 0.5

    min_k = pd.to_numeric(vc_row.get("check_size_min_usd_k", 0), errors="coerce")
    max_k = pd.to_numeric(vc_row.get("check_size_max_usd_k", 0), errors="coerce")
    min_k = 0 if pd.isna(min_k) else float(min_k)
    max_k = 0 if pd.isna(max_k) else float(max_k)

    if min_k <= 0 and max_k <= 0:
        return 0.5

    if min_k <= raise_k <= max_k:
        return 1.0

    # If the raise is below the VC's range, it may still be close enough.
    if raise_k < min_k and min_k > 0:
        return clamp(0.35 + 0.55 * (raise_k / min_k))

    # If the raise is above the VC's range, the VC may not be able to write enough.
    if raise_k > max_k and raise_k > 0:
        return clamp(0.25 + 0.55 * (max_k / raise_k))

    return 0.35


def revenue_fit(founder: FounderProfile, vc_row: pd.Series) -> float:
    """
    Score whether the founder's revenue maturity fits the VC.

    Example:
        VC says "Pre-revenue ok"
        Founder has no ARR
        Score: high

        VC says "Some traction"
        Founder has ARR or pilot customers
        Score: high
    """
    requirement = str(vc_row.get("revenue_requirement", "")).lower()
    arr = founder.arr_usd_k or 0

    if "pre-revenue" in requirement or "pre revenue" in requirement:
        return 1.0

    if "some traction" in requirement:
        return 1.0 if arr > 0 or founder.traction_signals else 0.55

    if "profitable" in requirement:
        return 0.65 if arr > 0 else 0.2

    return 0.5


def theme_fit(founder: FounderProfile, vc_row: pd.Series) -> float:
    """
    Score sector/theme alignment.

    The founder has a sector vector:
        ai_ml: 8
        health_biotech: 6
        b2b_saas: 5

    The VC has a scorecard:
        ai_ml: 9
        health_biotech: 10
        b2b_saas: 7

    If both point in the same direction, the score is high.

    We blend:
        - cosine similarity: direction of theme fit
        - dot intensity: how strongly both care about the same themes
    """
    founder_vector = np.array(
        [founder.sector_vector.get(key, 0) / 10.0 for key in THEME_KEYS],
        dtype=float,
    )

    vc_vector = np.array(
        [float(vc_row.get(key, 0) or 0) / 10.0 for key in THEME_KEYS],
        dtype=float,
    )

    # Apply theme importance.
    # This reduces over-ranking from generic themes like B2B SaaS alone
    # and increases the importance of vertical themes like fintech/health/climate/deeptech.
    importance = np.array(
        [THEME_IMPORTANCE.get(key, 1.0) for key in THEME_KEYS],
        dtype=float,
    )

    founder_vector = founder_vector * importance
    vc_vector = vc_vector * importance

    if np.linalg.norm(founder_vector) == 0 or np.linalg.norm(vc_vector) == 0:
        return 0.0

    cosine = float(
        np.dot(founder_vector, vc_vector)
        / (np.linalg.norm(founder_vector) * np.linalg.norm(vc_vector))
    )

    # Dot intensity rewards VCs that score highly in the founder's strongest themes.
    dot_intensity = float(np.dot(founder_vector, vc_vector) / max(1.0, np.sum(founder_vector)))

    # Stricter theme fit:
    # Cosine rewards general direction.
    # Weighted recall asks: "does the VC cover the founder's actual important themes?"
    # This prevents generic B2B investors from over-ranking for health/fintech/deeptech pitches.
    blended = 0.35 * cosine + 0.65 * dot_intensity

    # Extra penalty if the VC misses the founder's strongest theme.
    strongest_idx = int(np.argmax(founder_vector))
    if founder_vector[strongest_idx] >= 0.5 and vc_vector[strongest_idx] < 0.5:
        blended *= 0.75

    return clamp(blended)


def semantic_scores(founder: FounderProfile, vc_df: pd.DataFrame) -> List[float]:
    """
    Compare founder description with each VC thesis text.

    MVP method:
        TF-IDF cosine similarity.

    Why not embeddings here?
        TF-IDF runs locally, fast, no API key needed.
        Production can replace this with embeddings + pgvector.

    The rest of the matching system does not need to change.
    """
    texts = [founder.description] + vc_df["thesis_text"].fillna("").astype(str).tolist()

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        min_df=1,
    )

    matrix = vectorizer.fit_transform(texts)
    similarities = cosine_similarity(matrix[0:1], matrix[1:]).flatten()

    return [float(score) for score in similarities]


def blacklist_penalty(founder: FounderProfile, vc_row: pd.Series) -> float:
    """
    Penalize VCs that explicitly avoid the founder's sector.

    Example:
        VC blacklist contains "Consumer".
        Founder appears to be a consumer startup.
        Apply a penalty.
    """
    blacklist = [b.lower() for b in parse_pipe_list(vc_row.get("sector_blacklist", ""))]
    founder_text = " ".join(founder.sector_tags + founder.description.split()[:80]).lower()

    if any(item and item in founder_text for item in blacklist):
        return 0.30

    return 0.0


def confidence_multiplier(vc_row: pd.Series) -> float:
    """
    Downweight VC profiles with weak data confidence.

    Example:
        If we scraped very little useful data from a VC site,
        we should not over-trust the match.

    We do not completely remove low-confidence VCs.
    We just gently reduce their score.
    """
    confidence = float(vc_row.get("confidence_score", 5) or 5) / 10.0
    return 0.85 + 0.15 * confidence


def reciprocal_rank_fusion(rank_lists: List[List[int]], k: int = 60) -> Dict[int, float]:
    """
    Combine multiple rankings into one ranking.

    Why this helps:

    A VC might rank highly by theme fit but not by text similarity.
    Another might rank highly by text similarity but not cheque size.

    Rank fusion combines multiple signals without needing all scores
    to be perfectly calibrated.

    Formula:
        score += 1 / (k + rank_position)

    Higher score means better combined rank.
    """
    scores = {}

    for ranking in rank_lists:
        for rank_position, row_index in enumerate(ranking, start=1):
            scores[row_index] = scores.get(row_index, 0.0) + 1.0 / (k + rank_position)

    if not scores:
        return {}

    max_score = max(scores.values())

    return {row_index: score / max_score for row_index, score in scores.items()}


def top_theme_names(founder: FounderProfile, vc_row: pd.Series, min_vc_score: int = 5) -> List[str]:
    """
    Show the main overlapping themes between founder and VC.
    """
    names = []

    for key in THEME_KEYS:
        founder_score = founder.sector_vector.get(key, 0)
        vc_score = float(vc_row.get(key, 0) or 0)

        if founder_score >= 3 and vc_score >= min_vc_score:
            names.append(DISPLAY_NAMES[key])

    return names[:5]


def match_reasons(founder: FounderProfile, vc_row: pd.Series, scores: Dict[str, float]) -> List[str]:
    """
    Create human-readable reasons for why a match is good.

    This is important for trust.
    """
    reasons = []

    themes = top_theme_names(founder, vc_row)

    if themes:
        reasons.append("Theme fit: " + ", ".join(themes))

    if scores["stage_fit"] >= 0.8:
        reasons.append(f"Stage fit: {founder.stage}")

    if scores["geo_fit"] >= 0.8:
        reasons.append(f"Geography fit: {founder.geography}")

    if scores["check_fit"] >= 0.8:
        reasons.append("Raise amount sits inside or near cheque range")

    if scores["semantic_fit"] >= 0.25:
        reasons.append("VC thesis language is close to founder description")

    if vc_row.get("lead_investor") in [True, "true", "True", 1, "1"]:
        reasons.append("Can potentially lead rounds")

    return reasons or ["Weak match; included for comparison"]


def fit_gaps(founder: FounderProfile, vc_row: pd.Series, scores: Dict[str, float]) -> List[str]:
    """
    Create human-readable warnings about where the fit may be weak.

    This makes the tool honest.
    """
    gaps = []

    if scores["stage_fit"] < 0.5:
        gaps.append("Stage may be outside stated focus")

    if scores["geo_fit"] < 0.5:
        gaps.append("Geography may be outside stated focus")

    if scores["check_fit"] < 0.5:
        gaps.append("Raise amount may not fit typical cheque size")

    if scores["theme_fit"] < 0.35:
        gaps.append("Theme alignment is weak")

    if float(vc_row.get("confidence_score", 5) or 5) < 6:
        gaps.append("VC profile has low data confidence")

    if blacklist_penalty(founder, vc_row) > 0:
        gaps.append("Potential sector blacklist conflict")

    return gaps



def score_grade(score: float) -> str:
    """
    Convert numeric score into a card-game style grade.

    This is purely for UI storytelling:
        S = elite fit
        A = strong fit
        B = workable fit
        C = weak fit
        D = poor fit
    """
    if score >= 85:
        return "S"
    if score >= 72:
        return "A"
    if score >= 58:
        return "B"
    if score >= 42:
        return "C"
    return "D"


def rank_vcs(founder: FounderProfile, vc_df: pd.DataFrame) -> pd.DataFrame:
    """
    Main matching function.

    Input:
        FounderProfile
        VC dataframe

    Output:
        Ranked dataframe of VC matches

    Score logic:
        1. Calculate separate fit scores.
        2. Combine them into a structured score.
        3. Add rank fusion across theme/semantic/structured signals.
        4. Generate reasons and gaps.

    Weighting:
        Stage fit:       25%
        Theme fit:       32%
        Geography fit:   17%
        Cheque fit:      12%
        Revenue fit:      6%
        Semantic fit:     8%

    Final score also includes rank fusion.
    """
    semantic_fit_scores = semantic_scores(founder, vc_df)

    match_rows = []

    for row_position, vc_row in vc_df.iterrows():
        scores = {
            "stage_fit": stage_fit(founder.stage, vc_row),
            "theme_fit": theme_fit(founder, vc_row),
            "geo_fit": geography_fit(founder.geography, vc_row),
            "check_fit": check_size_fit(founder.raise_amount_usd_k or 0, vc_row),
            "revenue_fit": revenue_fit(founder, vc_row),
            "semantic_fit": semantic_fit_scores[row_position],
        }

        # This is the explainable structured score.
        # Research-informed matching weights:
        # - theme_fit is highest because this product is matching startup thesis to investor thesis
        # - stage/geography remain important but should not dominate
        # - cheque/revenue help avoid unrealistic matches
        # - semantic thesis similarity helps catch nuanced wording that keyword scores miss
        structured_score = (
            0.15 * scores["stage_fit"]
            + 0.42 * scores["theme_fit"]
            + 0.10 * scores["geo_fit"]
            + 0.11 * scores["check_fit"]
            + 0.08 * scores["revenue_fit"]
            + 0.14 * scores["semantic_fit"]
        )

        # Apply penalty if the VC explicitly avoids the founder's area.
        penalty = blacklist_penalty(founder, vc_row)

        # Apply small multiplier for data confidence.
        confidence = confidence_multiplier(vc_row)

        structured_score = clamp((structured_score - penalty) * confidence)

        match_rows.append({
            "idx": row_position,
            "firm_name": vc_row["firm_name"],
            "website": vc_row.get("website", ""),
            "region": vc_row.get("region", ""),
            "stage_focus": vc_row.get("stage_focus", ""),
            "geo_focus": vc_row.get("geo_focus", ""),
            "check_size": f"${vc_row.get('check_size_min_usd_k', '')}k–${vc_row.get('check_size_max_usd_k', '')}k",
            "lead_investor": vc_row.get("lead_investor", ""),
            "confidence_score": vc_row.get("confidence_score", 0),
            "theme_fit": scores["theme_fit"],
            "stage_fit": scores["stage_fit"],
            "geo_fit": scores["geo_fit"],
            "check_fit": scores["check_fit"],
            "revenue_fit": scores["revenue_fit"],
            "semantic_fit": scores["semantic_fit"],
            "structured_score": structured_score,
        })

    temp = pd.DataFrame(match_rows)

    # Create three separate rankings.
    # This helps avoid over-relying on only one scoring method.
    theme_ranking = temp.sort_values("theme_fit", ascending=False)["idx"].tolist()
    semantic_ranking = temp.sort_values("semantic_fit", ascending=False)["idx"].tolist()
    structured_ranking = temp.sort_values("structured_score", ascending=False)["idx"].tolist()

    # Fuse rankings together.
    fused_ranks = reciprocal_rank_fusion([theme_ranking, semantic_ranking, structured_ranking])

    final_rows = []

    for _, match_row in temp.iterrows():
        row_index = int(match_row["idx"])
        vc_source_row = vc_df.iloc[row_index]

        fusion_score = fused_ranks.get(row_index, 0.0)

        # Final score:
        # Mostly structured score, with some rank fusion.
        # Keep most of the final score explainable.
        # Rank fusion helps, but should not overpower the structured fit.
        score_dict = {
            "theme_fit": float(match_row["theme_fit"]),
            "stage_fit": float(match_row["stage_fit"]),
            "geo_fit": float(match_row["geo_fit"]),
            "check_fit": float(match_row["check_fit"]),
            "revenue_fit": float(match_row["revenue_fit"]),
            "semantic_fit": float(match_row["semantic_fit"]),
        }

        final_score = 0.82 * float(match_row["structured_score"]) + 0.18 * fusion_score

        # Hard caps:
        # These stop weak thematic, geographic, or stage matches from receiving inflated grades.
        if score_dict["theme_fit"] < 0.45:
            final_score = min(final_score, 0.58)

        if score_dict["geo_fit"] < 0.50:
            final_score = min(final_score, 0.62)

        if score_dict["stage_fit"] < 0.20:
            final_score = min(final_score, 0.58)

        # UAE/MENA regional priority cap:
        # For Dubai/UAE startups, true UAE/MENA/GCC investors should rank above
        # generic global funds unless the non-regional fund is a dramatically better thesis match.
        founder_geo = str(founder.geography or "").lower()

        if founder_geo in ["uae", "dubai", "abu dhabi"]:
            vc_geo_blob = (
                str(vc_source_row.get("geo_focus", ""))
                + "|"
                + str(vc_source_row.get("region", ""))
                + "|"
                + str(vc_source_row.get("headquarters", ""))
            ).lower()

            has_mena_focus = any(
                term in vc_geo_blob
                for term in ["uae", "dubai", "abu dhabi", "mena", "middle east", "gcc"]
            )

            if not has_mena_focus:
                final_score = min(final_score, 0.58)

        score_dict = {
            "theme_fit": float(match_row["theme_fit"]),
            "stage_fit": float(match_row["stage_fit"]),
            "geo_fit": float(match_row["geo_fit"]),
            "check_fit": float(match_row["check_fit"]),
            "revenue_fit": float(match_row["revenue_fit"]),
            "semantic_fit": float(match_row["semantic_fit"]),
        }

        final_rows.append({
            **match_row.to_dict(),
            "match_score": round(final_score * 100, 1),
            "grade": score_grade(round(final_score * 100, 1)),
            "match_reasons": match_reasons(founder, vc_source_row, score_dict),
            "fit_gaps": fit_gaps(founder, vc_source_row, score_dict),
            "top_themes": top_theme_names(founder, vc_source_row),
            "thesis_text": vc_source_row.get("thesis_text", ""),
            "portfolio_companies": vc_source_row.get("portfolio_companies", ""),
        })

    output = pd.DataFrame(final_rows).sort_values("match_score", ascending=False).reset_index(drop=True)

    # Convert fit scores to percentages for display.
    percentage_columns = [
        "theme_fit",
        "stage_fit",
        "geo_fit",
        "check_fit",
        "revenue_fit",
        "semantic_fit",
        "structured_score",
    ]

    for column in percentage_columns:
        output[column] = (output[column].astype(float) * 100).round(1)

    return output
