
"""
Tests for data validation.

These tests make sure invalid scorecard values are rejected.
"""

import pytest
from pydantic import ValidationError

from src.schemas import Scorecard


def test_scorecard_rejects_score_above_10():
    with pytest.raises(ValidationError):
        Scorecard(ai_ml=11)


def test_scorecard_accepts_valid_scores():
    scorecard = Scorecard(ai_ml=9, b2b_saas=8)
    assert scorecard.ai_ml == 9
    assert scorecard.b2b_saas == 8
