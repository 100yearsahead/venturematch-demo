#!/usr/bin/env python3
"""
fix_results_table_indentation.py

Add this file to:

    scripts/fix_results_table_indentation.py

Purpose:
    Fix the issue where the custom Top 10 investor rows appear as raw HTML.

Why it happens:
    The generated rows_html string has leading spaces before each <div>.
    Markdown treats indented HTML as a code block, so it prints the tags.

Fix:
    Before st.markdown renders the table, normalize rows_html by stripping
    leading whitespace from each generated row line.

Run:

    python scripts/fix_results_table_indentation.py

Then restart:

    streamlit run app.py
"""

from pathlib import Path
import re

APP = Path("app.py")


def main():
    if not APP.exists():
        raise FileNotFoundError("app.py not found. Run this from the project root.")

    text = APP.read_text(encoding="utf-8")
    original = text

    if "rows_html = \"\\n\".join(line.strip() for line in rows_html.splitlines() if line.strip())" in text:
        print("rows_html indentation fix already exists.")
    else:
        marker = '        st.markdown(f"""\n        <div class="vm-results-table">'
        if marker not in text:
            marker = '        st.markdown(f"""\n        <div class="vm-results-table">'

        if marker in text:
            fix = '        rows_html = "\\n".join(line.strip() for line in rows_html.splitlines() if line.strip())\n\n'
            text = text.replace(marker, fix + marker, 1)
            print("Inserted rows_html indentation normalizer.")
        else:
            # Fallback: insert immediately before the first st.markdown after rows_html loop.
            idx = text.find('vm-results-table')
            if idx == -1:
                print("Could not find vm-results-table in app.py.")
                return

            st_idx = text.rfind('        st.markdown(f"""', 0, idx)
            if st_idx == -1:
                print("Could not find st.markdown block before vm-results-table.")
                return

            fix = '        rows_html = "\\n".join(line.strip() for line in rows_html.splitlines() if line.strip())\n\n'
            text = text[:st_idx] + fix + text[st_idx:]
            print("Inserted rows_html indentation normalizer using fallback.")

    # Force unsafe_allow_html=True on the results table block.
    # Look for a st.markdown f-string containing vm-results-table that closes without unsafe flag.
    pattern = re.compile(
        r'(st\.markdown\(f"""[\s\S]*?<div class="vm-results-table">[\s\S]*?</div>\s*""")\s*\)',
        re.MULTILINE,
    )

    def repl(match):
        block = match.group(1)
        if "unsafe_allow_html=True" in block:
            return match.group(0)
        return block + ", unsafe_allow_html=True)"

    text, count = pattern.subn(repl, text, count=1)

    if count:
        print("Ensured unsafe_allow_html=True for results table.")
    else:
        print("Could not automatically confirm unsafe_allow_html=True. If rows still show raw HTML, add unsafe_allow_html=True manually.")

    backup = APP.with_suffix(".py.results_indent_backup")
    backup.write_text(original, encoding="utf-8")
    APP.write_text(text, encoding="utf-8")

    print(f"Backup saved to: {backup}")
    print("Restart Streamlit:")
    print("    streamlit run app.py")


if __name__ == "__main__":
    main()
