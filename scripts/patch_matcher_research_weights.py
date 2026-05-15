#!/usr/bin/env python3
"""
patch_matcher_research_weights.py

Add this file to:

    scripts/patch_matcher_research_weights.py

Purpose:
    Update src/matcher.py with sharper research-informed weights.

Why:
    Your screenshots show stage_fit and geo_fit are often 100, so they were giving
    too much free score. Theme fit and thesis fit should carry more of the ranking,
    because this app is specifically an investor-thesis matching engine.

New structured score:

    42% theme investment intent
    15% stage fit
    10% geography fit
    11% cheque size fit
     8% revenue / traction fit
    14% thesis semantic similarity

Then final score becomes:

    82% structured score
    18% rank fusion

This keeps rank fusion useful but stops it from lifting weak thematic matches too much.

Run once:

    python scripts/patch_matcher_research_weights.py

Then restart Streamlit:

    streamlit run app.py
"""

from pathlib import Path

MATCHER_PATH = Path("src/matcher.py")

OLD_BLOCK = """        structured_score = (
            0.25 * scores["stage_fit"]
            + 0.32 * scores["theme_fit"]
            + 0.17 * scores["geo_fit"]
            + 0.12 * scores["check_fit"]
            + 0.06 * scores["revenue_fit"]
            + 0.08 * scores["semantic_fit"]
        )"""

NEW_BLOCK = """        # Research-informed matching weights:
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
        )"""

OLD_FINAL = """        final_score = 0.72 * float(match_row["structured_score"]) + 0.28 * fusion_score"""

NEW_FINAL = """        # Keep most of the final score explainable.
        # Rank fusion helps, but should not overpower the structured fit.
        final_score = 0.82 * float(match_row["structured_score"]) + 0.18 * fusion_score"""

def main():
    text = MATCHER_PATH.read_text(encoding="utf-8")
    changed = False

    if OLD_BLOCK in text:
        text = text.replace(OLD_BLOCK, NEW_BLOCK)
        changed = True
    elif "0.42 * scores[\"theme_fit\"]" in text:
        print("Structured weights already appear to be patched.")
    else:
        print("Could not find the exact structured_score block. Please patch src/matcher.py manually.")

    if OLD_FINAL in text:
        text = text.replace(OLD_FINAL, NEW_FINAL)
        changed = True
    elif "0.82 * float(match_row[\"structured_score\"])" in text:
        print("Final score blend already appears to be patched.")
    else:
        print("Could not find the exact final_score block. Please patch final score manually.")

    if changed:
        MATCHER_PATH.write_text(text, encoding="utf-8")
        print("Patched src/matcher.py with research-informed weights.")
    else:
        print("No changes made.")

if __name__ == "__main__":
    main()
