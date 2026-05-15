#!/usr/bin/env python3
"""
patch_streamlit_fintech_demo_ui.py

Add this file to:
    scripts/patch_streamlit_fintech_demo_ui.py

Run:
    python scripts/patch_streamlit_fintech_demo_ui.py

Then restart:
    streamlit run app.py

Rollback:
    Copy-Item app.py.fintech_ui_backup app.py -Force
"""

from pathlib import Path
import re

APP = Path("app.py")

FINTECH_CSS = r'''
# -------------------------------------------------------------------
# Fintech demo UI refinement
# -------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

    :root {
        --vm-purple: #534AB7;
        --vm-purple-dark: #3C3489;
        --vm-purple-soft: #F5F4FF;
        --vm-purple-border: #AFA9EC;
        --vm-ink: #17171F;
        --vm-muted: #888888;
        --vm-line: #E7E5F4;
        --vm-bg: #FAFAFC;
    }

    html, body, .stApp, [class*="css"] {
        font-family: 'DM Sans', sans-serif !important;
    }

    .stat-number, .data-value, .score, .big-score, .mini-score .mini-value,
    .metric-card .value, .bar-score, .grade-badge, code, pre {
        font-family: 'IBM Plex Mono', monospace !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 0%, rgba(83,74,183,0.08), transparent 28%),
            linear-gradient(180deg, #FAFAFC 0%, #F4F3F8 100%) !important;
        color: var(--vm-ink) !important;
    }

    .block-container { max-width: 1360px !important; padding-top: 1.5rem !important; }

    .hero {
        padding: 26px 28px !important;
        border-radius: 26px !important;
        background: rgba(255,255,255,0.88) !important;
        border: 1px solid var(--vm-line) !important;
        box-shadow: 0 16px 40px rgba(23,23,31,0.045) !important;
        margin-bottom: 24px !important;
    }

    .eyebrow {
        background: var(--vm-purple-soft) !important;
        color: var(--vm-purple-dark) !important;
        border: 0.5px solid var(--vm-purple-border) !important;
        border-radius: 999px !important;
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 10px !important;
        font-weight: 500 !important;
        letter-spacing: 0.08em !important;
        text-transform: uppercase !important;
        padding: 6px 10px !important;
    }

    .hero h1 {
        font-family: 'DM Sans', sans-serif !important;
        font-size: 28px !important;
        font-weight: 600 !important;
        line-height: 1.2 !important;
        letter-spacing: -0.03em !important;
        max-width: 760px !important;
        color: var(--vm-ink) !important;
        margin-top: 14px !important;
    }

    .hero p { font-size: 14px !important; line-height: 1.65 !important; color: #696975 !important; max-width: 760px !important; }

    .stat-grid { margin-bottom: 24px !important; gap: 12px !important; }

    .metric-card {
        border-radius: 18px !important;
        background: rgba(255,255,255,0.9) !important;
        border: 1px solid var(--vm-line) !important;
        box-shadow: 0 10px 26px rgba(23,23,31,0.035) !important;
        min-height: 86px !important;
        padding: 15px !important;
    }

    .metric-card .label {
        font-size: 10px !important;
        letter-spacing: 0.07em !important;
        text-transform: uppercase !important;
        color: var(--vm-muted) !important;
        font-weight: 600 !important;
    }

    .metric-card .value {
        font-size: 22px !important;
        font-weight: 500 !important;
        letter-spacing: -0.02em !important;
        color: var(--vm-ink) !important;
        margin-top: 6px !important;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        max-width: 100%;
    }

    .metric-card .note { color: #8C8C96 !important; font-size: 11px !important; margin-top: 2px !important; }

    div[data-baseweb="tab-list"] {
        background: #FAFAFA !important;
        border-radius: 14px !important;
        border: 1px solid #EEEEF3 !important;
        padding: 4px !important;
        gap: 4px !important;
        margin-bottom: 24px !important;
    }

    button[data-baseweb="tab"] {
        border-radius: 10px !important;
        color: #888888 !important;
        font-size: 13px !important;
        font-weight: 500 !important;
        padding: 8px 14px !important;
        border-bottom: 2px solid transparent !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background: white !important;
        color: var(--vm-purple-dark) !important;
        border-bottom: 2px solid var(--vm-purple) !important;
        box-shadow: 0 4px 12px rgba(23,23,31,0.04) !important;
    }

    div[data-testid="stTextArea"] textarea {
        min-height: 120px !important;
        border-radius: 18px !important;
        border: 1px solid #DAD7EC !important;
        background: white !important;
        color: var(--vm-ink) !important;
        font-family: 'DM Sans', sans-serif !important;
        font-size: 14px !important;
        line-height: 1.6 !important;
        box-shadow: 0 10px 26px rgba(23,23,31,0.035) !important;
    }

    div[data-testid="stTextArea"] textarea:focus {
        border-color: var(--vm-purple) !important;
        box-shadow: 0 0 0 3px rgba(83, 74, 183, 0.15) !important;
    }

    .vm-text-count {
        margin-top: -8px;
        margin-bottom: 18px;
        text-align: right;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 11px;
        color: #8C8C96;
    }

    div[data-testid="stButton"] button {
        background: var(--vm-purple) !important;
        color: white !important;
        border: none !important;
        padding: 10px 24px !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
        font-size: 14px !important;
        cursor: pointer !important;
        transition: background 0.15s ease, transform 0.1s ease, box-shadow 0.15s ease !important;
        box-shadow: 0 10px 22px rgba(83,74,183,0.18) !important;
    }

    div[data-testid="stButton"] button:hover { background: var(--vm-purple-dark) !important; transform: translateY(-1px); }
    div[data-testid="stButton"] button:active { transform: scale(0.98); }

    .vm-field-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin: 18px 0 24px; }
    .vm-field-chip { background: var(--vm-purple-soft); border: 0.5px solid var(--vm-purple-border); border-radius: 18px; padding: 13px 14px; }
    .vm-field-label { font-size: 10px; letter-spacing: 0.07em; text-transform: uppercase; color: #7B759F; font-weight: 600; }
    .vm-field-value { margin-top: 5px; font-family: 'IBM Plex Mono', monospace; font-size: 17px; font-weight: 500; color: var(--vm-purple-dark); }

    .vm-theme-pills { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 24px; }
    .vm-theme-pill {
        background: var(--vm-purple-soft); color: var(--vm-purple-dark); border: 0.5px solid var(--vm-purple-border);
        border-radius: 20px; padding: 4px 10px; font-size: 11px; font-family: 'IBM Plex Mono', monospace; font-weight: 500;
    }

    .vm-results-table {
        border: 1px solid var(--vm-line); border-radius: 20px; overflow: hidden; background: white;
        box-shadow: 0 12px 32px rgba(23,23,31,0.035); margin-top: 12px; margin-bottom: 24px;
    }

    .vm-results-header, .vm-results-row {
        display: grid; grid-template-columns: 52px minmax(190px, 1.4fr) 150px 120px 120px 120px 110px;
        gap: 12px; align-items: center; padding: 12px 16px;
    }

    .vm-results-header {
        background: #FAFAFA; border-bottom: 1px solid #EEEEF3; font-size: 10px; letter-spacing: 0.07em;
        text-transform: uppercase; color: var(--vm-muted); font-weight: 600;
    }

    .vm-results-row { border-bottom: 1px solid #F1F1F5; transition: background 0.12s ease; font-size: 13px; }
    .vm-results-row:last-child { border-bottom: none; }
    .vm-results-row:hover { background: #FAFAFA; }

    .vm-rank { font-family: 'IBM Plex Mono', monospace; font-weight: 600; color: #777; }
    .vm-rank.gold { color: #B8860B; }
    .vm-rank.silver { color: #888888; }
    .vm-rank.bronze { color: #8B5A2B; }

    .vm-firm-name { font-weight: 500; color: var(--vm-ink); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .vm-score-cell { display: flex; align-items: center; gap: 8px; font-family: 'IBM Plex Mono', monospace; font-weight: 500; }
    .vm-score-bar { width: 60px; height: 6px; border-radius: 999px; background: #ECEAF8; overflow: hidden; }
    .vm-score-fill { height: 100%; border-radius: 999px; background: var(--vm-purple); }
    .vm-mono { font-family: 'IBM Plex Mono', monospace; color: #333; }

    .vm-confidence { display: inline-flex; align-items: center; justify-content: center; border-radius: 999px; padding: 3px 9px; font-size: 10px; font-weight: 600; letter-spacing: 0.04em; font-family: 'IBM Plex Mono', monospace; }
    .vm-confidence.high { background: #ECFDF5; color: #047857; border: 0.5px solid #A7F3D0; }
    .vm-confidence.med { background: #FFFBEB; color: #B45309; border: 0.5px solid #FDE68A; }
    .vm-confidence.low { background: #FEF2F2; color: #B91C1C; border: 0.5px solid #FECACA; }

    .match-card { border-radius: 22px !important; background: white !important; border: 1px solid var(--vm-line) !important; box-shadow: 0 12px 32px rgba(23,23,31,0.04) !important; }
    .grade-badge { border-radius: 14px !important; background: var(--vm-purple) !important; color: white !important; font-family: 'IBM Plex Mono', monospace !important; box-shadow: 0 12px 22px rgba(83,74,183,0.18) !important; }
    .pill { background: var(--vm-purple-soft) !important; color: var(--vm-purple-dark) !important; border: 0.5px solid var(--vm-purple-border) !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 10px !important; }
    .gap-pill { font-family: 'IBM Plex Mono', monospace !important; font-size: 10px !important; }

    .fade-in-results { animation: vmFadeIn 300ms ease-out both; }
    @keyframes vmFadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: translateY(0); } }

    @media (max-width: 1000px) {
        .vm-results-header, .vm-results-row { grid-template-columns: 44px 1fr 100px; }
        .vm-hide-mobile { display: none; }
        .vm-field-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
</style>
""", unsafe_allow_html=True)
'''


def insert_css(text: str) -> str:
    if "Fintech demo UI refinement" in text:
        return text
    marker = '</style>\n""", unsafe_allow_html=True)'
    idx = text.find(marker)
    if idx == -1:
        return FINTECH_CSS + "\n" + text
    insert_at = idx + len(marker)
    return text[:insert_at] + "\n\n" + FINTECH_CSS + "\n" + text[insert_at:]


def add_time_import(text: str) -> str:
    if re.search(r"^import time$", text, flags=re.MULTILINE):
        return text
    if "import json" in text:
        return text.replace("import json", "import json\nimport time", 1)
    return "import time\n" + text


def patch_word_count(text: str) -> str:
    if "pitch_word_count" in text:
        return text
    target = '    pitch_text = st.text_area("Startup pitch", value=default_pitch, height=220)\n'
    replacement = '''    pitch_text = st.text_area("Startup pitch", value=default_pitch, height=220)
    pitch_word_count = len(pitch_text.split())
    pitch_char_count = len(pitch_text)
    st.markdown(
        f'<div class="vm-text-count">{pitch_word_count} words · {pitch_char_count} characters</div>',
        unsafe_allow_html=True,
    )
'''
    return text.replace(target, replacement, 1) if target in text else text


def patch_spinner(text: str) -> str:
    if "Scoring investor fit" in text:
        return text
    old = '''    if run:
        founder = extract_with_optional_ollama(pitch_text)
        ranked = rank_vcs(founder, vc_df)

        st.session_state["founder_profile"] = founder.model_dump()
        st.session_state["ranked_matches"] = ranked.to_dict(orient="records")
'''
    new = '''    if run:
        with st.spinner("Scoring investor fit..."):
            time.sleep(1.2)
            founder = extract_with_optional_ollama(pitch_text)
            ranked = rank_vcs(founder, vc_df)

        st.session_state["founder_profile"] = founder.model_dump()
        st.session_state["ranked_matches"] = ranked.to_dict(orient="records")
'''
    return text.replace(old, new, 1) if old in text else text


def patch_field_cards(text: str) -> str:
    old = '''        st.markdown(f"""
        <div class="stat-grid">
          <div class="metric-card"><div class="label">Stage</div><div class="value">{founder_data.get("stage")}</div><div class="note">Extracted from pitch</div></div>
          <div class="metric-card"><div class="label">Geography</div><div class="value">{founder_data.get("geography")}</div><div class="note">Market context</div></div>
          <div class="metric-card"><div class="label">Raise</div><div class="value">${founder_data.get("raise_amount_usd_k") or 0:,.0f}k</div><div class="note">Cheque fit input</div></div>
          <div class="metric-card"><div class="label">ARR</div><div class="value">${founder_data.get("arr_usd_k") or 0:,.0f}k</div><div class="note">MRR annualised if needed</div></div>
        </div>
        """, unsafe_allow_html=True)
'''
    new = '''        st.markdown(f"""
        <div class="vm-field-grid">
          <div class="vm-field-chip"><div class="vm-field-label">Stage</div><div class="vm-field-value">{founder_data.get("stage")}</div></div>
          <div class="vm-field-chip"><div class="vm-field-label">Geography</div><div class="vm-field-value">{founder_data.get("geography")}</div></div>
          <div class="vm-field-chip"><div class="vm-field-label">Raise</div><div class="vm-field-value">${founder_data.get("raise_amount_usd_k") or 0:,.0f}k</div></div>
          <div class="vm-field-chip"><div class="vm-field-label">ARR</div><div class="vm-field-value">${founder_data.get("arr_usd_k") or 0:,.0f}k</div></div>
        </div>
        """, unsafe_allow_html=True)
'''
    return text.replace(old, new, 1) if old in text else text


def patch_theme_vector(text: str) -> str:
    if "theme_html" in text:
        return text
    old = '''        if theme_rows:
            st.dataframe(pd.DataFrame(theme_rows).sort_values("Score", ascending=False), use_container_width=True, hide_index=True)
        else:
            st.info("No clear themes detected.")
'''
    new = '''        if theme_rows:
            theme_df = pd.DataFrame(theme_rows).sort_values("Score", ascending=False)
            theme_html = "".join(
                f'<span class="vm-theme-pill">{row["Theme"]} · {int(row["Score"])}</span>'
                for _, row in theme_df.iterrows()
            )
            st.markdown(f'<div class="vm-theme-pills">{theme_html}</div>', unsafe_allow_html=True)
        else:
            st.info("No clear themes detected.")
'''
    return text.replace(old, new, 1) if old in text else text


def patch_results_table(text: str) -> str:
    if "confidence_badge" in text:
        return text
    old = '''        st.markdown("#### Top 10 ranked investors")
        df = pd.DataFrame(matches)
        cols = ["grade", "firm_name", "match_score", "theme_fit", "stage_fit", "geo_fit", "check_fit", "confidence_score"]
        st.dataframe(df[cols].head(10), use_container_width=True, hide_index=True)
'''
    new = '''        st.markdown("#### Top 10 ranked investors")
        df = pd.DataFrame(matches).head(10)

        def rank_class(rank):
            if rank == 1:
                return "gold"
            if rank == 2:
                return "silver"
            if rank == 3:
                return "bronze"
            return ""

        def confidence_badge(value):
            try:
                value = float(value)
            except Exception:
                value = 0
            if value >= 8:
                return '<span class="vm-confidence high">HIGH</span>'
            if value >= 5:
                return '<span class="vm-confidence med">MED</span>'
            return '<span class="vm-confidence low">LOW</span>'

        rows_html = ""
        for idx, row in df.iterrows():
            rank = idx + 1
            score = float(row.get("match_score", 0) or 0)
            rows_html += f"""
            <div class="vm-results-row fade-in-results">
              <div class="vm-rank {rank_class(rank)}">#{rank}</div>
              <div class="vm-firm-name">{row.get("firm_name", "")}</div>
              <div class="vm-score-cell">
                <span>{score:.1f}</span>
                <div class="vm-score-bar"><div class="vm-score-fill" style="width:{min(score, 100)}%"></div></div>
              </div>
              <div class="vm-mono vm-hide-mobile">{row.get("theme_fit", "")}</div>
              <div class="vm-mono vm-hide-mobile">{row.get("stage_fit", "")}</div>
              <div class="vm-mono vm-hide-mobile">{row.get("geo_fit", "")}</div>
              <div class="vm-hide-mobile">{confidence_badge(row.get("confidence_score", 0))}</div>
            </div>
            """

        st.markdown(f"""
        <div class="vm-results-table">
          <div class="vm-results-header">
            <div>Rank</div>
            <div>Firm</div>
            <div>Match</div>
            <div class="vm-hide-mobile">Theme</div>
            <div class="vm-hide-mobile">Stage</div>
            <div class="vm-hide-mobile">Geo</div>
            <div class="vm-hide-mobile">Confidence</div>
          </div>
          {rows_html}
        </div>
        """, unsafe_allow_html=True)
'''
    return text.replace(old, new, 1) if old in text else text


def main():
    if not APP.exists():
        raise FileNotFoundError("app.py not found. Run this from your project root.")

    original = APP.read_text(encoding="utf-8")
    text = original

    text = add_time_import(text)
    text = insert_css(text)
    text = patch_word_count(text)
    text = patch_spinner(text)
    text = patch_field_cards(text)
    text = patch_theme_vector(text)
    text = patch_results_table(text)

    backup = APP.with_suffix(".py.fintech_ui_backup")
    backup.write_text(original, encoding="utf-8")
    APP.write_text(text, encoding="utf-8")

    print("Applied fintech demo UI patch to app.py")
    print(f"Backup saved to: {backup}")
    print("Restart Streamlit: streamlit run app.py")


if __name__ == "__main__":
    main()
