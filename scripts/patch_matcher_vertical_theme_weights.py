#!/usr/bin/env python3
"""
patch_matcher_vertical_theme_weights.py

Add this file to:

    scripts/patch_matcher_vertical_theme_weights.py

Purpose:
    Make vertical/domain themes matter more than generic themes.

Why:
    Your screenshots show that B2B SaaS is often very high in the founder vector.
    That makes broad SaaS funds rank well even when the pitch is really about:
        - healthcare
        - fintech
        - climate
        - robotics/deeptech
        - cybersecurity
        - space
        - biotech

This patch adds theme importance weights inside theme_fit.

Idea:
    Vertical themes should carry more matching weight:
        Health/Biotech, Fintech, Climate, Deep Tech, Defence/Security, Space

    Generic themes should still matter, but less:
        B2B SaaS, AI/ML, Future of Work

Run:
    python scripts/patch_matcher_vertical_theme_weights.py

Then:
    streamlit run app.py
"""

from pathlib import Path

MATCHER_PATH = Path("src/matcher.py")

def main():
    text = MATCHER_PATH.read_text(encoding="utf-8")
    changed = False

    if "THEME_IMPORTANCE = {" not in text:
        insert_after = "from src.utils import clamp, parse_pipe_list\n"
        theme_weights = """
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

"""
        text = text.replace(insert_after, insert_after + theme_weights)
        changed = True
        print("Added THEME_IMPORTANCE weights.")
    else:
        print("THEME_IMPORTANCE already present.")

    old = """    founder_vector = np.array(
        [founder.sector_vector.get(key, 0) / 10.0 for key in THEME_KEYS],
        dtype=float,
    )

    vc_vector = np.array(
        [float(vc_row.get(key, 0) or 0) / 10.0 for key in THEME_KEYS],
        dtype=float,
    )
"""
    new = """    founder_vector = np.array(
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
"""
    if old in text:
        text = text.replace(old, new)
        changed = True
        print("Patched theme vectors with importance weights.")
    elif "Apply theme importance" in text:
        print("Theme vector importance already patched.")
    else:
        print("Could not find theme vector block. Manual patch may be needed.")

    if changed:
        MATCHER_PATH.write_text(text, encoding="utf-8")
        print("Done. Restart Streamlit.")
    else:
        print("No changes made.")

if __name__ == "__main__":
    main()
