
"""
schemas.py

This file defines the shapes of the data.

Why schemas matter:

LLMs and scrapers can be messy.
A schema forces the system to use clean, predictable fields.

For example:
- confidence_score must be between 0 and 10
- theme scores must be between 0 and 10
- a founder profile must have a stage, geography, description, etc.

In production, this is a major safety and reliability step.
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field

from src.theme_taxonomy import THEME_KEYS


class Scorecard(BaseModel):
    """
    A VC's interest in each theme, from 0 to 10.

    0 means no clear interest.
    10 means strong focus.

    Example:
        a health AI fund might have:
            ai_ml = 9
            health_biotech = 10
            consumer = 1
    """

    ai_ml: int = Field(0, ge=0, le=10)
    climate_sustainability: int = Field(0, ge=0, le=10)
    fintech: int = Field(0, ge=0, le=10)
    health_biotech: int = Field(0, ge=0, le=10)
    b2b_saas: int = Field(0, ge=0, le=10)
    consumer: int = Field(0, ge=0, le=10)
    deep_tech: int = Field(0, ge=0, le=10)
    web3_crypto: int = Field(0, ge=0, le=10)
    marketplace: int = Field(0, ge=0, le=10)
    edtech: int = Field(0, ge=0, le=10)
    proptech: int = Field(0, ge=0, le=10)
    govtech_legaltech: int = Field(0, ge=0, le=10)
    future_of_work: int = Field(0, ge=0, le=10)
    defence_security: int = Field(0, ge=0, le=10)
    space: int = Field(0, ge=0, le=10)

    def vector(self) -> List[float]:
        """
        Convert scorecard into a numeric vector between 0 and 1.

        This is useful for similarity calculations.
        """
        return [float(getattr(self, key)) / 10.0 for key in THEME_KEYS]


class StageScorecard(BaseModel):
    """
    A VC's interest in each broad stage bucket.

    This is slightly simpler than listing every stage individually.
    """

    pre_seed: int = Field(0, ge=0, le=10)
    seed: int = Field(0, ge=0, le=10)
    series_a: int = Field(0, ge=0, le=10)
    series_b_plus: int = Field(0, ge=0, le=10)


class VCProfile(BaseModel):
    """
    Clean structured profile for one VC firm.

    In production, this would be extracted from:
    - VC website pages
    - portfolio pages
    - investment thesis pages
    - partner biographies
    - application criteria
    """

    firm_name: str
    website: str = ""
    region: List[str] = []
    headquarters: str = ""
    fund_size_usd_m: Optional[float] = None
    stage_focus: List[str] = []
    check_size_min_usd_k: Optional[float] = None
    check_size_max_usd_k: Optional[float] = None
    thesis_themes: List[str] = []
    sector_blacklist: List[str] = []
    geo_focus: List[str] = []
    founder_profile_preference: List[str] = []
    revenue_requirement: str = ""
    lead_investor: Optional[bool] = None
    portfolio_companies: List[str] = []
    notable_partners: List[str] = []
    lp_type_signals: List[str] = []
    scorecard: Scorecard
    stage_scorecard: StageScorecard
    thesis_text: str = ""
    confidence_score: int = Field(0, ge=0, le=10)
    data_gaps: List[str] = []


class FounderProfile(BaseModel):
    """
    Clean structured profile for one startup/founder.

    This is what the matching engine uses.
    It should not have to read the whole raw pitchbook every time.
    """

    company_name: Optional[str] = None
    stage: str = "Unknown"
    sector_tags: List[str] = []
    sector_vector: Dict[str, int] = {}
    raise_amount_usd_k: Optional[float] = None
    geography: str = ""
    revenue: str = ""
    arr_usd_k: Optional[float] = None
    description: str = ""
    business_model: List[str] = []
    traction_signals: List[str] = []
    risk_flags: List[str] = []
    founder_signals: List[str] = []
    human_in_loop_relevance: bool = False
