#!/usr/bin/env python3
"""
patch_founder_vertical_normalization.py

Add this file to:

    scripts/patch_founder_vertical_normalization.py

Purpose:
    Stop generic themes like B2B SaaS from overpowering vertical themes
    in the founder pitch extraction step.

Run:

    python scripts/patch_founder_vertical_normalization.py

Then restart Streamlit.
"""

from pathlib import Path

EXTRACTOR = Path("src/extractor.py")

NORMALIZER = """
def normalize_vertical_vs_generic_scores(scores):
    \"""
    Keep founder theme vectors sharp.

    If the pitch has a strong vertical theme, generic horizontal themes should not
    dominate the vector.
    \"""
    vertical_keys = [
        "health_biotech",
        "fintech",
        "climate_sustainability",
        "deep_tech",
        "defence_security",
        "space",
        "govtech_legaltech",
    ]

    strongest_vertical = max([scores.get(k, 0) for k in vertical_keys] or [0])

    if strongest_vertical >= 6:
        scores["b2b_saas"] = min(scores.get("b2b_saas", 0), 8)
        scores["ai_ml"] = min(scores.get("ai_ml", 0), 7)
        scores["future_of_work"] = min(scores.get("future_of_work", 0), 6)

    return scores

"""

def main():
    text = EXTRACTOR.read_text(encoding="utf-8")
    changed = False

    if "def normalize_vertical_vs_generic_scores" not in text:
        marker = "\ndef infer_sector_tags"
        if marker in text:
            text = text.replace(marker, NORMALIZER + marker)
            changed = True
            print("Added normalize_vertical_vs_generic_scores.")
        else:
            print("Could not find infer_sector_tags marker.")

    old = "    return scores\n\n\ndef infer_sector_tags"
    new = "    return normalize_vertical_vs_generic_scores(scores)\n\n\ndef infer_sector_tags"

    if old in text:
        text = text.replace(old, new, 1)
        changed = True
        print("Patched extract_theme_vector return.")
    elif "return normalize_vertical_vs_generic_scores(scores)" in text:
        print("extract_theme_vector already patched.")
    else:
        print("Could not patch extract_theme_vector automatically.")

    if changed:
        EXTRACTOR.write_text(text, encoding="utf-8")
        print("Done. Restart Streamlit.")
    else:
        print("No changes made.")


if __name__ == "__main__":
    main()
