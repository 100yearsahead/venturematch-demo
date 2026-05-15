#!/usr/bin/env python3
"""
patch_matcher_stricter_fit.py

Add this file to:

    scripts/patch_matcher_stricter_fit.py

Purpose:
    Make the matcher stricter and less generic.

Why:
    Your tests showed the pipeline works, but a few results are still too broad:
    - Generic B2B/SaaS funds can rank high for health/fintech/deeptech pitches.
    - Global investors can outrank regional UAE/MENA investors.
    - Stage and geo are often 100, so the real differentiator should be theme/thesis fit.

This patch does three things:

1. Makes theme_fit more like "founder theme coverage"
   Old:
      70% cosine + 30% weighted recall
   New:
      35% cosine + 65% weighted recall

   This penalizes investors that only match one generic theme like B2B SaaS
   while missing the founder's main domain theme.

2. Lowers "Global" geography fit
   Old:
      Global = 0.70
   New:
      Global = 0.55

   This helps UAE/MENA, UK, Europe, and US-specific investors beat generic global funds.

3. Adds hard caps
   If theme fit, geo fit, or stage fit is weak, the final score cannot be too high.

Run once:

    python scripts/patch_matcher_stricter_fit.py

Then restart:

    streamlit run app.py
"""

from pathlib import Path

MATCHER = Path("src/matcher.py")

def main():
    text = MATCHER.read_text(encoding="utf-8")
    changed = False

    old_theme_return = """    return clamp(0.7 * cosine + 0.3 * dot_intensity)
"""
    new_theme_return = """    # Stricter theme fit:
    # Cosine rewards general direction.
    # Weighted recall asks: "does the VC cover the founder's actual important themes?"
    # This prevents generic B2B investors from over-ranking for health/fintech/deeptech pitches.
    blended = 0.35 * cosine + 0.65 * dot_intensity

    # Extra penalty if the VC misses the founder's strongest theme.
    strongest_idx = int(np.argmax(founder_vector))
    if founder_vector[strongest_idx] >= 0.5 and vc_vector[strongest_idx] < 0.5:
        blended *= 0.75

    return clamp(blended)
"""
    if old_theme_return in text:
        text = text.replace(old_theme_return, new_theme_return)
        changed = True
        print("Patched theme_fit blend.")
    elif "Stricter theme fit:" in text:
        print("theme_fit already patched.")
    else:
        print("Could not find theme_fit return block.")

    old_global = """    if "global" in vc_geos:
        return 0.7
"""
    new_global = """    if "global" in vc_geos:
        # Global is useful, but should not beat a true regional fit.
        return 0.55
"""
    if old_global in text:
        text = text.replace(old_global, new_global)
        changed = True
        print("Patched global geography score.")
    elif "should not beat a true regional fit" in text:
        print("global geography score already patched.")
    else:
        print("Could not find global geography block.")

    old_final = """        # Keep most of the final score explainable.
        # Rank fusion helps, but should not overpower the structured fit.
        final_score = 0.82 * float(match_row["structured_score"]) + 0.18 * fusion_score
"""
    new_final = """        # Keep most of the final score explainable.
        # Rank fusion helps, but should not overpower the structured fit.
        final_score = 0.82 * float(match_row["structured_score"]) + 0.18 * fusion_score

        # Hard caps:
        # These stop weak thematic, geographic, or stage matches from receiving inflated grades.
        if score_dict["theme_fit"] < 0.45:
            final_score = min(final_score, 0.58)

        if score_dict["geo_fit"] < 0.50:
            final_score = min(final_score, 0.62)

        if score_dict["stage_fit"] < 0.20:
            final_score = min(final_score, 0.58)
"""
    if old_final in text:
        text = text.replace(old_final, new_final)
        changed = True
        print("Patched final score caps.")
    elif "Hard caps:" in text:
        print("final score caps already patched.")
    else:
        print("Could not find final score block.")

    if changed:
        MATCHER.write_text(text, encoding="utf-8")
        print("Done. src/matcher.py has been patched.")
    else:
        print("No changes made.")

if __name__ == "__main__":
    main()
