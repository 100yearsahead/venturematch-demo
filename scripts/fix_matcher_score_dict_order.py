#!/usr/bin/env python3
# fix_matcher_score_dict_order.py
#
# Add this file to:
#     scripts/fix_matcher_score_dict_order.py
#
# Purpose:
#     Fix this error:
#         UnboundLocalError: cannot access local variable 'score_dict'
#
# Why it happened:
#     The stricter matcher patch added hard caps before score_dict was created.
#
# Run:
#     python scripts/fix_matcher_score_dict_order.py
#
# Then restart:
#     streamlit run app.py

from pathlib import Path

MATCHER_PATH = Path("src/matcher.py")

SCORE_DICT_BLOCK = '''        score_dict = {
            "theme_fit": float(match_row["theme_fit"]),
            "stage_fit": float(match_row["stage_fit"]),
            "geo_fit": float(match_row["geo_fit"]),
            "check_fit": float(match_row["check_fit"]),
            "revenue_fit": float(match_row["revenue_fit"]),
            "semantic_fit": float(match_row["semantic_fit"]),
        }

'''

def main():
    text = MATCHER_PATH.read_text(encoding="utf-8")

    final_line = '        final_score = 0.82 * float(match_row["structured_score"]) + 0.18 * fusion_score'

    if final_line not in text:
        print("Could not find the stricter final_score line.")
        print("Open src/matcher.py and look around final_score manually.")
        return

    pos = text.find(final_line)
    before = text[max(0, pos - 900):pos]

    if 'score_dict = {' in before:
        print("score_dict already appears before final_score. No change needed.")
        return

    text = text.replace(final_line, SCORE_DICT_BLOCK + final_line, 1)
    MATCHER_PATH.write_text(text, encoding="utf-8")

    print("Fixed src/matcher.py: score_dict now appears before final_score.")
    print("Now restart Streamlit:")
    print("    streamlit run app.py")

if __name__ == "__main__":
    main()
