#!/usr/bin/env python3
"""
fix_streamlit_results_html_render.py

Add this file to:

    scripts/fix_streamlit_results_html_render.py

Purpose:
    Fix the issue where the custom Top 10 investor results table appears as raw HTML:

        <div class="vm-results-row fade-in-results">

Why it happened:
    The results table is generated as HTML, but the st.markdown call is missing:

        unsafe_allow_html=True

Run:

    python scripts/fix_streamlit_results_html_render.py

Then restart:

    streamlit run app.py
"""

from pathlib import Path
import re

APP = Path("app.py")


def main():
    if not APP.exists():
        raise FileNotFoundError("app.py not found. Run this from your project root.")

    text = APP.read_text(encoding="utf-8")
    original = text

    # Find st.markdown(f"""...vm-results-table...""") and force unsafe_allow_html=True.
    pattern = re.compile(
        r'(st\.markdown\(f"""[\s\S]*?<div class="vm-results-table">[\s\S]*?</div>\s*""")(\s*\))',
        re.MULTILINE,
    )

    def repl(match):
        block = match.group(1)
        if "unsafe_allow_html=True" in block:
            return match.group(0)
        return block + ", unsafe_allow_html=True)"

    text, count = pattern.subn(repl, text, count=1)

    # Backup fallback: if regex did not catch the block, patch the exact closing near vm-results-table.
    if count == 0 and 'vm-results-table' in text:
        marker = '        </div>\n        """)'
        replacement = '        </div>\n        """, unsafe_allow_html=True)'
        idx = text.find('vm-results-table')
        close_idx = text.find(marker, idx)
        if close_idx != -1:
            text = text[:close_idx] + replacement + text[close_idx + len(marker):]
            count = 1

    if count == 0:
        print("Could not find the vm-results-table st.markdown block.")
        print("Open app.py, search for vm-results-table, and add unsafe_allow_html=True to that st.markdown call.")
        return

    backup = APP.with_suffix(".py.html_fix_backup")
    backup.write_text(original, encoding="utf-8")
    APP.write_text(text, encoding="utf-8")

    print("Fixed results table HTML rendering.")
    print(f"Backup saved to: {backup}")
    print("Restart Streamlit:")
    print("    streamlit run app.py")


if __name__ == "__main__":
    main()
