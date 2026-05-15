
"""
Tests for the matching engine.

These tests check that good investors are ranked higher than bad investors.
"""

import pandas as pd

from src.extractor import extract_founder_profile
from src.matcher import rank_vcs, check_size_fit, geography_fit


DEMO_PITCH = """
We are building an AI agent platform for hospital operations.
Our product helps clinical teams automate admin workflows, triage patient requests,
and reduce waiting times while keeping humans in the loop for safety critical decisions.
We are currently pre-seed, based in London, and have £8k MRR from two pilot hospitals.
We are raising £750k to expand engineering and run more NHS pilots.
"""


def test_matching_returns_ranked_results():
    vc_df = pd.read_csv("data/vc_profiles_demo.csv")
    founder = extract_founder_profile(DEMO_PITCH)

    ranked = rank_vcs(founder, vc_df)

    assert len(ranked) == len(vc_df)
    assert ranked.iloc[0]["match_score"] >= ranked.iloc[-1]["match_score"]

    # For this health AI pitch, a health/AI/UK investor should rank near the top.
    top_three = ranked.head(3)["firm_name"].tolist()
    assert any(name in top_three for name in ["Health AI Catalyst", "London Seed Collective"])


def test_check_size_fit():
    row = pd.Series({
        "check_size_min_usd_k": 100,
        "check_size_max_usd_k": 1000,
    })

    assert check_size_fit(750, row) == 1.0
    assert check_size_fit(50, row) < 1.0
    assert check_size_fit(5000, row) < 1.0


def test_geography_fit():
    row = pd.Series({
        "geo_focus": "UK|Europe",
        "region": "UK|Europe",
    })

    assert geography_fit("UK", row) == 1.0
    assert geography_fit("UAE", row) < 1.0
