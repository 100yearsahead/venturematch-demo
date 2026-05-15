#!/usr/bin/env python3
# patch_uae_mena_regional_priority.py
#
# Add this file to:
#     scripts/patch_uae_mena_regional_priority.py
#
# Purpose:
#     Make UAE / Dubai / Abu Dhabi startup matches prioritize real UAE/MENA/GCC investors.
#
# Why:
#     In your UAE fintech test, broad global funds like Cherry Ventures still ranked above
#     regional MENA investors because their theme/stage/check scores were strong enough.
#
# Product logic:
#     A global fintech fund can still be relevant, but if the founder is based in Dubai/UAE,
#     a fund without UAE/MENA/Middle East/GCC focus should not outrank a real regional fund
#     unless the theme fit is exceptionally strong.
#
# Run:
#     python scripts/patch_uae_mena_regional_priority.py
#
# Then restart:
#     streamlit run app.py

from pathlib import Path

MATCHER_PATH = Path("src/matcher.py")

PATCH_BLOCK = '''        # UAE/MENA regional priority cap:
        # For Dubai/UAE startups, true UAE/MENA/GCC investors should rank above
        # generic global funds unless the non-regional fund is a dramatically better thesis match.
        founder_geo = str(founder.geography or "").lower()

        if founder_geo in ["uae", "dubai", "abu dhabi"]:
            vc_geo_blob = (
                str(vc_source_row.get("geo_focus", ""))
                + "|"
                + str(vc_source_row.get("region", ""))
                + "|"
                + str(vc_source_row.get("headquarters", ""))
            ).lower()

            has_mena_focus = any(
                term in vc_geo_blob
                for term in ["uae", "dubai", "abu dhabi", "mena", "middle east", "gcc"]
            )

            if not has_mena_focus:
                final_score = min(final_score, 0.58)

'''

def main():
    text = MATCHER_PATH.read_text(encoding="utf-8")

    if "UAE/MENA regional priority cap" in text:
        print("UAE/MENA regional priority cap already exists. No change needed.")
        return

    marker = '''        if score_dict["stage_fit"] < 0.20:
            final_score = min(final_score, 0.58)

'''
    if marker not in text:
        print("Could not find the hard-cap marker in src/matcher.py.")
        print("Manual insertion needed after the existing final_score hard caps.")
        return

    text = text.replace(marker, marker + PATCH_BLOCK, 1)
    MATCHER_PATH.write_text(text, encoding="utf-8")

    print("Patched src/matcher.py with UAE/MENA regional priority cap.")
    print("Now restart Streamlit:")
    print("    streamlit run app.py")


if __name__ == "__main__":
    main()
