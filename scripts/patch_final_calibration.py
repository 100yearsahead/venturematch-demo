#!/usr/bin/env python3
# patch_final_calibration.py
#
# Add this file to:
#     scripts/patch_final_calibration.py
#
# Purpose:
#     Final calibration after your screenshots.
#
# It fixes two remaining issues:
# 1. Founder extractor:
#    B2B SaaS was still overpowering vertical themes.
# 2. Geography matcher:
#    UAE founders were getting high geo fit with generic Global funds.
#
# Run:
#     python scripts/patch_final_calibration.py
#
# Then restart:
#     streamlit run app.py

from pathlib import Path

EXTRACTOR = Path("src/extractor.py")
MATCHER = Path("src/matcher.py")


def patch_extractor():
    text = EXTRACTOR.read_text(encoding="utf-8")

    if "FINAL_CALIBRATION_VERTICAL_CAP" in text:
        print("Extractor already has final vertical calibration.")
        return text, False

    start = text.find("def extract_theme_vector")
    if start == -1:
        print("Could not find extract_theme_vector in src/extractor.py")
        return text, False

    end = text.find("\ndef infer_sector_tags", start)
    if end == -1:
        print("Could not find infer_sector_tags marker in src/extractor.py")
        return text, False

    block = text[start:end]

    old_return = "    return scores\n"
    if old_return not in block:
        print("Could not find 'return scores' inside extract_theme_vector.")
        return text, False

    vertical_cap = '''    # FINAL_CALIBRATION_VERTICAL_CAP
    # If a pitch has a strong vertical theme, generic horizontal themes
    # should not overpower the founder vector.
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
'''

    new_block = block.replace(old_return, vertical_cap, 1)
    new_text = text[:start] + new_block + text[end:]

    print("Patched founder extractor vertical/generic calibration.")
    return new_text, True


def patch_matcher_geo():
    text = MATCHER.read_text(encoding="utf-8")
    changed = False

    old = '''    if geo == "uae" and any(g in vc_geos for g in ["mena", "middle east", "global", "uae"]):
        return 0.9
'''
    new = '''    if geo == "uae" and any(g in vc_geos for g in ["mena", "middle east", "gcc", "uae", "dubai", "abu dhabi"]):
        return 0.95
'''
    if old in text:
        text = text.replace(old, new)
        changed = True
        print("Patched UAE geo logic: Global no longer counts as strong UAE/MENA fit.")
    elif '["mena", "middle east", "gcc", "uae", "dubai", "abu dhabi"]' in text:
        print("UAE geo logic already patched.")
    else:
        print("Could not find old UAE geo block. You may need to inspect geography_fit manually.")

    old_global_70 = '''    if "global" in vc_geos:
        return 0.7
'''
    new_global_55 = '''    if "global" in vc_geos:
        # Global is useful, but should not beat a true regional fit.
        return 0.55
'''
    if old_global_70 in text:
        text = text.replace(old_global_70, new_global_55)
        changed = True
        print("Patched Global geo fit from 0.70 to 0.55.")
    elif "should not beat a true regional fit" in text:
        print("Global geo fit already patched.")
    else:
        print("Could not find Global geo block.")

    return text, changed


def main():
    extractor_text, extractor_changed = patch_extractor()
    if extractor_changed:
        EXTRACTOR.write_text(extractor_text, encoding="utf-8")

    matcher_text, matcher_changed = patch_matcher_geo()
    if matcher_changed:
        MATCHER.write_text(matcher_text, encoding="utf-8")

    print("Done.")
    print("Now restart Streamlit:")
    print("    streamlit run app.py")


if __name__ == "__main__":
    main()
