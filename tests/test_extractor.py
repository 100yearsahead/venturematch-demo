
"""
Tests for the founder extractor.

Run with:
    pytest -q

These tests make sure the system understands the basic founder pitch.
"""

from src.extractor import extract_founder_profile, extract_arr_usd_k, extract_raise_usd_k


DEMO_PITCH = """
We are building an AI agent platform for hospital operations.
Our product helps clinical teams automate admin workflows, triage patient requests,
and reduce waiting times while keeping humans in the loop for safety critical decisions.
We are currently pre-seed, based in London, and have £8k MRR from two pilot hospitals.
We are raising £750k to expand engineering and run more NHS pilots.
"""


def test_extract_stage_geography_and_money():
    profile = extract_founder_profile(DEMO_PITCH)

    assert profile.stage == "Pre-seed"
    assert profile.geography == "UK"

    # £8k MRR should annualize to 96k ARR.
    assert profile.arr_usd_k == 96

    # Raising £750k should become 750 in thousands.
    assert profile.raise_amount_usd_k == 750


def test_extract_themes():
    profile = extract_founder_profile(DEMO_PITCH)

    # These should be strong signals for this pitch.
    assert profile.sector_vector["ai_ml"] >= 3
    assert profile.sector_vector["health_biotech"] >= 3
    assert profile.sector_vector["b2b_saas"] >= 2


def test_money_helpers():
    assert extract_arr_usd_k("We have $10k MRR") == 120
    assert extract_raise_usd_k("We are raising $1.5m") == 1500
