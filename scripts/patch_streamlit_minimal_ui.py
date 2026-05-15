#!/usr/bin/env python3
"""
patch_streamlit_minimal_ui.py

Add this file to:
    scripts/patch_streamlit_minimal_ui.py

Run:
    python scripts/patch_streamlit_minimal_ui.py

Then restart:
    streamlit run app.py
"""

from pathlib import Path

APP = Path("app.py")

MINIMAL_UI_CSS = r'''

# -------------------------------------------------------------------
# Minimal premium UI override
# -------------------------------------------------------------------
st.markdown("""
<style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(74, 99, 245, 0.08), transparent 30%),
            linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%) !important;
        color: #0f172a !important;
    }

    .block-container {
        max-width: 1440px !important;
        padding-top: 1.8rem !important;
        padding-bottom: 4rem !important;
    }

    h1, h2, h3, h4, h5, h6 {
        letter-spacing: -0.035em !important;
        color: #0f172a !important;
    }

    section[data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.78) !important;
        backdrop-filter: blur(18px);
        border-right: 1px solid rgba(226, 232, 240, 0.9) !important;
    }

    section[data-testid="stSidebar"] > div {
        padding: 1.25rem 1rem !important;
    }

    .sidebar-card {
        border: 1px solid rgba(226, 232, 240, 0.9) !important;
        border-radius: 24px !important;
        padding: 16px !important;
        background: rgba(255, 255, 255, 0.86) !important;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.04) !important;
        margin-bottom: 14px !important;
    }

    .side-logo {
        color: #0f172a !important;
        font-size: 22px !important;
        font-weight: 900 !important;
        letter-spacing: -0.05em !important;
    }

    .side-sub {
        color: #64748b !important;
        font-size: 12px !important;
    }

    .side-nav-item {
        border-radius: 14px !important;
        color: #64748b !important;
        background: transparent !important;
        padding: 10px 12px !important;
        font-weight: 700 !important;
    }

    .side-nav-item.active {
        background: #0f172a !important;
        color: white !important;
        border: none !important;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.12) !important;
    }

    div[data-testid="stButton"] button {
        border-radius: 999px !important;
        border: 1px solid #0f172a !important;
        background: #0f172a !important;
        color: white !important;
        font-weight: 800 !important;
        padding: 0.68rem 1.1rem !important;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.12) !important;
        transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease !important;
    }

    div[data-testid="stButton"] button:hover {
        transform: translateY(-1px);
        background: #1e293b !important;
        box-shadow: 0 16px 34px rgba(15, 23, 42, 0.16) !important;
    }

    div[data-testid="stTextArea"] textarea,
    div[data-testid="stTextInput"] input {
        border-radius: 24px !important;
        border: 1px solid #e2e8f0 !important;
        background: rgba(255, 255, 255, 0.92) !important;
        color: #0f172a !important;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.04) !important;
    }

    div[data-testid="stTextArea"] textarea:focus,
    div[data-testid="stTextInput"] input:focus {
        border-color: #94a3b8 !important;
        box-shadow: 0 0 0 4px rgba(148, 163, 184, 0.18) !important;
    }

    .hero {
        padding: 32px 34px !important;
        border-radius: 34px !important;
        background: linear-gradient(135deg, rgba(255,255,255,0.96), rgba(248,250,252,0.92)) !important;
        border: 1px solid rgba(226, 232, 240, 0.95) !important;
        box-shadow: 0 24px 80px rgba(15, 23, 42, 0.07) !important;
        margin-bottom: 20px !important;
    }

    .eyebrow {
        background: #eef2ff !important;
        color: #4f46e5 !important;
        border: 1px solid #e0e7ff !important;
        border-radius: 999px !important;
        font-size: 11px !important;
        letter-spacing: 0.12em !important;
    }

    .hero h1 {
        color: #0f172a !important;
        font-size: clamp(2.4rem, 5vw, 4.5rem) !important;
        letter-spacing: -0.075em !important;
        line-height: 0.95 !important;
        max-width: 920px !important;
    }

    .hero p {
        color: #64748b !important;
        font-size: 16px !important;
        max-width: 760px !important;
        line-height: 1.65 !important;
    }

    .stat-grid {
        gap: 12px !important;
        margin: 16px 0 24px !important;
    }

    .metric-card {
        border-radius: 26px !important;
        background: rgba(255, 255, 255, 0.9) !important;
        border: 1px solid rgba(226, 232, 240, 0.95) !important;
        color: #0f172a !important;
        box-shadow: 0 12px 34px rgba(15, 23, 42, 0.045) !important;
        min-height: 96px !important;
    }

    .metric-card .label {
        color: #94a3b8 !important;
        font-size: 11px !important;
        letter-spacing: 0.11em !important;
    }

    .metric-card .value {
        color: #0f172a !important;
        font-size: 28px !important;
        letter-spacing: -0.055em !important;
    }

    .metric-card .note {
        color: #64748b !important;
    }

    .match-card {
        border-radius: 32px !important;
        background: linear-gradient(180deg, rgba(255,255,255,0.98), rgba(248,250,252,0.96)) !important;
        border: 1px solid rgba(226, 232, 240, 0.95) !important;
        color: #0f172a !important;
        box-shadow: 0 18px 60px rgba(15, 23, 42, 0.075) !important;
        margin-bottom: 16px !important;
        transition: transform 170ms ease, box-shadow 170ms ease, border-color 170ms ease !important;
    }

    .match-card:hover {
        transform: translateY(-2px);
        border-color: rgba(148, 163, 184, 0.9) !important;
        box-shadow: 0 26px 80px rgba(15, 23, 42, 0.11) !important;
    }

    .match-title {
        color: #0f172a !important;
        font-size: 28px !important;
        letter-spacing: -0.055em !important;
    }

    .score-line {
        color: #64748b !important;
        font-size: 14px !important;
    }

    .big-score {
        color: #0f172a !important;
        font-size: 24px !important;
    }

    .grade-badge {
        width: 72px !important;
        height: 72px !important;
        border-radius: 24px !important;
        background: #0f172a !important;
        color: white !important;
        box-shadow: 0 18px 40px rgba(15, 23, 42, 0.16) !important;
        font-size: 38px !important;
    }

    .pill {
        background: #eef2ff !important;
        color: #4338ca !important;
        border: 1px solid #e0e7ff !important;
        font-weight: 700 !important;
    }

    .gap-pill {
        background: #fffbeb !important;
        color: #b45309 !important;
        border: 1px solid #fde68a !important;
        font-weight: 700 !important;
    }

    .mini-score {
        background: #f8fafc !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 18px !important;
    }

    .mini-score .mini-label {
        color: #94a3b8 !important;
    }

    .mini-score .mini-value {
        color: #0f172a !important;
    }

    .muted {
        color: #64748b !important;
    }

    .bar-label {
        color: #475569 !important;
    }

    .bar-bg {
        background: #e2e8f0 !important;
    }

    .bar-fill {
        background: #0f172a !important;
    }

    .bar-score {
        color: #0f172a !important;
    }

    button[data-baseweb="tab"] {
        border-radius: 999px !important;
        padding: 8px 14px !important;
        color: #64748b !important;
        font-weight: 700 !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background: #0f172a !important;
        color: white !important;
    }

    div[data-baseweb="tab-list"] {
        gap: 8px !important;
        border-bottom: none !important;
        margin-bottom: 1rem !important;
    }

    div[data-testid="stDataFrame"] {
        border-radius: 24px !important;
        overflow: hidden !important;
        border: 1px solid #e2e8f0 !important;
        box-shadow: 0 12px 34px rgba(15, 23, 42, 0.04) !important;
    }
</style>
""", unsafe_allow_html=True)

'''

def main():
    if not APP.exists():
        raise FileNotFoundError("app.py not found. Run this from the project root.")

    text = APP.read_text(encoding="utf-8")

    if "Minimal premium UI override" in text:
        print("Minimal UI override already exists in app.py. No change made.")
        return

    marker = "</style>\n\"\"\", unsafe_allow_html=True)"
    idx = text.find(marker)

    if idx == -1:
        insert_at = text.find("st.set_page_config(")
        if insert_at == -1:
            raise RuntimeError("Could not find CSS or st.set_page_config in app.py.")
        insert_at = text.find("\n\n", insert_at)
        if insert_at == -1:
            insert_at = 0
        text = text[:insert_at] + "\n\n" + MINIMAL_UI_CSS + "\n" + text[insert_at:]
    else:
        insert_at = idx + len(marker)
        text = text[:insert_at] + "\n\n" + MINIMAL_UI_CSS + "\n" + text[insert_at:]

    backup = APP.with_suffix(".py.ui_backup")
    backup.write_text(APP.read_text(encoding="utf-8"), encoding="utf-8")
    APP.write_text(text, encoding="utf-8")

    print("Patched app.py with minimal premium UI override.")
    print(f"Backup saved to: {backup}")
    print("Restart Streamlit: streamlit run app.py")

if __name__ == "__main__":
    main()