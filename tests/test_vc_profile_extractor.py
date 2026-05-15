
from src.vc_profile_extractor import extract_vc_profile_row


def test_extract_vc_profile_row():
    text = """
    We invest in AI-first B2B SaaS companies from pre-seed to seed.
    We focus on UK and Europe and usually write checks from $100k to $1m.
    Our portfolio includes workflow automation and healthcare software.
    """
    row = extract_vc_profile_row("Test VC", "https://example.com", "UK", text)

    assert row["firm_name"] == "Test VC"
    assert row["ai_ml"] >= 3
    assert "Pre-seed" in row["stage_focus"]
    assert row["check_size_min_usd_k"] == 100
    assert row["check_size_max_usd_k"] == 1000
