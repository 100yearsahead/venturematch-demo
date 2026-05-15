
"""
VentureMatch Intelligence — Card Game UI Version

Main change:
    This version looks more like a product.
    It has a rounded sidebar, big typography, and card-game style VC match cards.

Data loading:
    If data/vc_profiles_generated.csv exists, the app uses it.
    Otherwise it uses data/vc_profiles_demo.csv.

So you can run the app immediately, then run the scraper separately.
"""

import json
import time
from pathlib import Path

import pandas as pd
import streamlit as st

from src.llm_extract import extract_with_optional_ollama
from src.matcher import rank_vcs
from src.theme_taxonomy import THEME_KEYS, DISPLAY_NAMES


st.set_page_config(
    page_title="VentureMatch Intelligence",
    page_icon="◇",
    layout="wide",
)


# -------------------------------------------------------------------
# Visual design
# -------------------------------------------------------------------
st.markdown("""
<style>
    :root {
        --bg: #070A13;
        --panel: rgba(12, 18, 34, 0.92);
        --panel-2: rgba(20, 29, 54, 0.92);
        --line: rgba(148, 163, 184, 0.20);
        --text: #F8FAFC;
        --muted: #94A3B8;
        --blue: #60A5FA;
        --violet: #A78BFA;
        --cyan: #22D3EE;
        --green: #34D399;
        --yellow: #FBBF24;
        --red: #FB7185;
    }

    .stApp {
        background:
            radial-gradient(circle at top left, rgba(96, 165, 250, 0.16), transparent 28%),
            radial-gradient(circle at top right, rgba(167, 139, 250, 0.16), transparent 28%),
            linear-gradient(180deg, #060914 0%, #0B1020 50%, #070A13 100%);
        color: var(--text);
    }

    section[data-testid="stSidebar"] {
        background: rgba(7, 10, 19, 0.82);
        border-right: 1px solid rgba(148, 163, 184, 0.16);
    }

    section[data-testid="stSidebar"] > div {
        padding-top: 24px;
    }

    .sidebar-card {
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 26px;
        padding: 18px;
        background: linear-gradient(180deg, rgba(15,23,42,0.92), rgba(15,23,42,0.66));
        box-shadow: 0 24px 80px rgba(0,0,0,0.18);
        margin-bottom: 18px;
    }

    .side-logo {
        font-size: 28px;
        font-weight: 950;
        letter-spacing: -0.05em;
        color: #F8FAFC;
        line-height: 1;
    }

    .side-sub {
        color: var(--muted);
        font-size: 12px;
        margin-top: 7px;
    }

    .side-nav-item {
        padding: 11px 13px;
        border-radius: 16px;
        color: #CBD5E1;
        margin: 7px 0;
        border: 1px solid transparent;
        background: rgba(15,23,42,0.35);
        font-weight: 650;
    }

    .side-nav-item.active {
        background: linear-gradient(135deg, rgba(96,165,250,0.22), rgba(167,139,250,0.18));
        border: 1px solid rgba(96,165,250,0.28);
        color: #F8FAFC;
    }

    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 5rem;
        max-width: 1400px;
    }

    div[data-testid="stButton"] button {
        border-radius: 999px !important;
        border: 1px solid rgba(96,165,250,0.35) !important;
        background: linear-gradient(135deg, #2563EB, #7C3AED) !important;
        color: white !important;
        font-weight: 800 !important;
        padding: 0.72rem 1.1rem !important;
        box-shadow: 0 14px 32px rgba(37,99,235,0.25);
    }

    div[data-testid="stTextArea"] textarea,
    div[data-testid="stTextInput"] input,
    div[data-testid="stSelectbox"] div {
        border-radius: 18px !important;
    }

    .hero {
        position: relative;
        padding: 34px 36px;
        border-radius: 34px;
        background:
            linear-gradient(135deg, rgba(15,23,42,0.94), rgba(30,41,59,0.72)),
            radial-gradient(circle at 85% 20%, rgba(34,211,238,0.20), transparent 25%);
        border: 1px solid rgba(148,163,184,0.22);
        box-shadow: 0 30px 100px rgba(0,0,0,0.26);
        overflow: hidden;
        margin-bottom: 22px;
    }

    .eyebrow {
        display: inline-block;
        padding: 7px 12px;
        border-radius: 999px;
        background: rgba(96,165,250,0.13);
        border: 1px solid rgba(96,165,250,0.28);
        color: #BFDBFE;
        font-weight: 800;
        font-size: 12px;
        margin-bottom: 14px;
    }

    .hero h1 {
        color: #F8FAFC;
        font-size: 58px;
        letter-spacing: -0.065em;
        margin: 0;
        line-height: 0.96;
        max-width: 900px;
    }

    .hero p {
        color: #CBD5E1;
        font-size: 18px;
        max-width: 850px;
        margin-top: 16px;
        line-height: 1.55;
    }

    .stat-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 14px;
        margin: 18px 0 26px;
    }

    .metric-card {
        padding: 18px;
        border-radius: 24px;
        background: rgba(15,23,42,0.76);
        border: 1px solid rgba(148,163,184,0.18);
        color: #E5E7EB;
        min-height: 105px;
        box-shadow: 0 18px 60px rgba(0,0,0,0.16);
    }

    .metric-card .label {
        color: #94A3B8;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        font-weight: 800;
    }

    .metric-card .value {
        color: #F8FAFC;
        font-size: 30px;
        font-weight: 950;
        letter-spacing: -0.04em;
        margin-top: 7px;
    }

    .metric-card .note {
        color: #94A3B8;
        font-size: 12px;
        margin-top: 3px;
    }

    .match-card {
        position: relative;
        padding: 22px;
        border-radius: 34px;
        background:
            linear-gradient(160deg, rgba(15,23,42,0.96), rgba(17,24,39,0.96)),
            radial-gradient(circle at 100% 0%, rgba(96,165,250,0.15), transparent 30%);
        border: 1px solid rgba(148,163,184,0.20);
        color: #E5E7EB;
        box-shadow: 0 24px 70px rgba(0,0,0,0.24);
        margin-bottom: 18px;
        overflow: hidden;
    }

    .grade-badge {
        position: absolute;
        top: 18px;
        right: 18px;
        width: 82px;
        height: 82px;
        border-radius: 26px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 44px;
        font-weight: 1000;
        color: #020617;
        background: linear-gradient(135deg, #FBBF24, #FDE68A);
        box-shadow: 0 18px 45px rgba(251,191,36,0.20);
    }

    .match-title {
        font-size: 31px;
        color: #F8FAFC;
        font-weight: 950;
        letter-spacing: -0.045em;
        padding-right: 105px;
        line-height: 1;
    }

    .score-line {
        font-size: 17px;
        color: #CBD5E1;
        margin-top: 10px;
        font-weight: 700;
    }

    .big-score {
        color: #22D3EE;
        font-size: 26px;
        font-weight: 950;
    }

    .pill {
        display: inline-block;
        padding: 7px 11px;
        border-radius: 999px;
        background: rgba(96,165,250,0.13);
        color: #BFDBFE;
        border: 1px solid rgba(96,165,250,0.30);
        margin-right: 6px;
        margin-bottom: 7px;
        font-size: 12px;
        font-weight: 750;
    }

    .gap-pill {
        display: inline-block;
        padding: 7px 11px;
        border-radius: 999px;
        background: rgba(251,191,36,0.11);
        color: #FDE68A;
        border: 1px solid rgba(251,191,36,0.26);
        margin-right: 6px;
        margin-bottom: 7px;
        font-size: 12px;
        font-weight: 750;
    }

    .score-grid {
        display: grid;
        grid-template-columns: repeat(6, minmax(0, 1fr));
        gap: 10px;
        margin: 17px 0;
    }

    .mini-score {
        border-radius: 18px;
        padding: 12px;
        background: rgba(2,6,23,0.34);
        border: 1px solid rgba(148,163,184,0.14);
    }

    .mini-score .mini-label {
        color: #94A3B8;
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 850;
    }

    .mini-score .mini-value {
        color: #F8FAFC;
        font-size: 20px;
        font-weight: 950;
        margin-top: 4px;
    }

    .bar-row {
        display: flex;
        align-items: center;
        gap: 9px;
        margin: 7px 0;
    }

    .bar-label {
        width: 140px;
        color: #CBD5E1;
        font-size: 13px;
        font-weight: 700;
    }

    .bar-bg {
        flex: 1;
        height: 10px;
        background: rgba(148,163,184,0.20);
        border-radius: 999px;
        overflow: hidden;
    }

    .bar-fill {
        height: 10px;
        background: linear-gradient(90deg, #22D3EE, #A78BFA);
        border-radius: 999px;
    }

    .bar-score {
        color: #F8FAFC;
        font-size: 12px;
        width: 42px;
        font-weight: 800;
    }

    .muted {
        color: #94A3B8;
        font-size: 13px;
    }

    @media (max-width: 1000px) {
        .stat-grid, .score-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
        .hero h1 {
            font-size: 42px;
        }
    }
</style>
""", unsafe_allow_html=True)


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




# -------------------------------------------------------------------
# Demo-ready premium UI layer
# -------------------------------------------------------------------
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {background: transparent;}

    .stApp {
        background:
            radial-gradient(circle at 8% 0%, rgba(79,70,229,0.10), transparent 28%),
            radial-gradient(circle at 92% 12%, rgba(14,165,233,0.10), transparent 30%),
            linear-gradient(180deg, #f8fafc 0%, #eef2f7 100%) !important;
        color: #0f172a !important;
    }

    .block-container {
        max-width: 1420px !important;
        padding-top: 1.4rem !important;
        padding-bottom: 4rem !important;
    }

    h1, h2, h3 {
        color: #0f172a !important;
        letter-spacing: -0.055em !important;
    }

    section[data-testid="stSidebar"] {
        width: 285px !important;
        background: rgba(255,255,255,0.72) !important;
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(226,232,240,0.95) !important;
    }

    section[data-testid="stSidebar"] > div {
        padding: 1.1rem 1rem !important;
    }

    .vm-side-shell {
        border: 1px solid rgba(226,232,240,0.95);
        border-radius: 28px;
        padding: 16px;
        background: rgba(255,255,255,0.86);
        box-shadow: 0 18px 55px rgba(15,23,42,0.06);
        margin-bottom: 14px;
    }

    .vm-logo-row { display: flex; align-items: center; gap: 12px; }

    .vm-logo-mark {
        width: 42px; height: 42px; border-radius: 16px; background: #0f172a;
        display: grid; place-items: center; box-shadow: 0 16px 34px rgba(15,23,42,0.16);
    }

    .vm-logo-title {
        font-size: 19px; line-height: 1; font-weight: 950;
        letter-spacing: -0.06em; color: #0f172a;
    }

    .vm-logo-sub { margin-top: 3px; font-size: 11px; color: #64748b; font-weight: 650; }

    .vm-nav { display: grid; gap: 6px; }

    .vm-nav-item {
        display: flex; align-items: center; gap: 10px; padding: 10px 12px;
        border-radius: 16px; font-size: 13px; font-weight: 780;
        color: #64748b; background: transparent;
    }

    .vm-nav-item.active {
        color: white; background: #0f172a; box-shadow: 0 14px 32px rgba(15,23,42,0.14);
    }

    .vm-mini-stat { display: grid; gap: 8px; margin-top: 4px; }

    .vm-mini-stat-row {
        display: flex; justify-content: space-between; align-items: center;
        padding: 9px 10px; border-radius: 16px; background: #f8fafc; border: 1px solid #e2e8f0;
    }

    .vm-mini-label { font-size: 11px; font-weight: 760; color: #64748b; }
    .vm-mini-value { font-size: 13px; font-weight: 900; color: #0f172a; }

    div[data-testid="stButton"] button {
        border-radius: 999px !important; border: 1px solid #0f172a !important;
        background: #0f172a !important; color: white !important; font-weight: 850 !important;
        padding: 0.7rem 1.15rem !important; box-shadow: 0 15px 32px rgba(15,23,42,0.13) !important;
        transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease !important;
    }

    div[data-testid="stButton"] button:hover {
        transform: translateY(-1px); background: #1e293b !important;
        box-shadow: 0 20px 42px rgba(15,23,42,0.16) !important;
    }

    div[data-testid="stTextArea"] textarea,
    div[data-testid="stTextInput"] input {
        border-radius: 26px !important; border: 1px solid rgba(226,232,240,0.95) !important;
        background: rgba(255,255,255,0.92) !important; color: #0f172a !important;
        box-shadow: 0 10px 32px rgba(15,23,42,0.045) !important;
    }

    div[data-testid="stTextArea"] textarea:focus,
    div[data-testid="stTextInput"] input:focus {
        border-color: #c7d2fe !important; box-shadow: 0 0 0 5px rgba(99,102,241,0.12) !important;
    }

    .hero {
        position: relative; padding: 34px 36px !important; border-radius: 36px !important;
        background: linear-gradient(135deg, rgba(255,255,255,0.98), rgba(248,250,252,0.94)) !important;
        border: 1px solid rgba(226,232,240,0.95) !important;
        box-shadow: 0 28px 90px rgba(15,23,42,0.075) !important;
        overflow: hidden; margin-bottom: 20px !important;
    }

    .hero::after {
        content: ""; position: absolute; width: 280px; height: 280px; border-radius: 999px;
        right: -90px; top: -90px; background: radial-gradient(circle, rgba(79,70,229,0.12), transparent 65%);
        pointer-events: none;
    }

    .eyebrow {
        display: inline-flex !important; align-items: center; gap: 7px;
        background: #eef2ff !important; color: #4f46e5 !important; border: 1px solid #e0e7ff !important;
        border-radius: 999px !important; font-size: 11px !important; font-weight: 850 !important;
        letter-spacing: 0.13em !important; text-transform: uppercase;
    }

    .eyebrow::before {
        content: ""; width: 7px; height: 7px; border-radius: 999px;
        background: #4f46e5; box-shadow: 0 0 0 4px rgba(79,70,229,0.12);
    }

    .hero h1 {
        color: #0f172a !important; font-size: clamp(2.6rem, 5vw, 4.7rem) !important;
        letter-spacing: -0.082em !important; line-height: 0.93 !important; max-width: 940px !important;
    }

    .hero p { color: #64748b !important; font-size: 16px !important; max-width: 760px !important; line-height: 1.7 !important; }

    .metric-card {
        border-radius: 28px !important; background: rgba(255,255,255,0.88) !important;
        border: 1px solid rgba(226,232,240,0.95) !important; color: #0f172a !important;
        box-shadow: 0 16px 45px rgba(15,23,42,0.052) !important; min-height: 96px !important;
    }

    .metric-card .label { color: #94a3b8 !important; font-size: 11px !important; letter-spacing: 0.12em !important; }
    .metric-card .value { color: #0f172a !important; font-size: 28px !important; letter-spacing: -0.06em !important; }
    .metric-card .note { color: #64748b !important; }

    .match-card {
        border-radius: 34px !important;
        background: linear-gradient(180deg, rgba(255,255,255,0.98), rgba(248,250,252,0.96)) !important;
        border: 1px solid rgba(226,232,240,0.95) !important; color: #0f172a !important;
        box-shadow: 0 20px 60px rgba(15,23,42,0.075) !important; margin-bottom: 16px !important;
        transition: transform 170ms ease, box-shadow 170ms ease, border-color 170ms ease !important;
    }

    .match-card:hover {
        transform: translateY(-2px); border-color: rgba(148,163,184,0.9) !important;
        box-shadow: 0 28px 85px rgba(15,23,42,0.11) !important;
    }

    .match-title { color: #0f172a !important; font-size: 28px !important; letter-spacing: -0.06em !important; }
    .score-line { color: #64748b !important; font-size: 14px !important; }
    .big-score { color: #0f172a !important; font-size: 25px !important; }

    .grade-badge {
        width: 72px !important; height: 72px !important; border-radius: 24px !important;
        background: #0f172a !important; color: white !important;
        box-shadow: 0 18px 40px rgba(15,23,42,0.16) !important; font-size: 38px !important;
    }

    .pill { background: #eef2ff !important; color: #4338ca !important; border: 1px solid #e0e7ff !important; font-weight: 750 !important; }
    .gap-pill { background: #fffbeb !important; color: #b45309 !important; border: 1px solid #fde68a !important; font-weight: 750 !important; }

    .mini-score { background: #f8fafc !important; border: 1px solid #e2e8f0 !important; border-radius: 18px !important; }
    .mini-score .mini-label { color: #94a3b8 !important; }
    .mini-score .mini-value { color: #0f172a !important; }

    .muted { color: #64748b !important; }
    .bar-bg { background: #e2e8f0 !important; }
    .bar-fill { background: #0f172a !important; }
    .bar-score, .bar-label { color: #0f172a !important; }

    button[data-baseweb="tab"] {
        border-radius: 999px !important; padding: 8px 14px !important;
        color: #64748b !important; font-weight: 760 !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] { background: #0f172a !important; color: white !important; }

    div[data-baseweb="tab-list"] { gap: 8px !important; border-bottom: none !important; margin-bottom: 1rem !important; }

    div[data-testid="stDataFrame"] {
        border-radius: 24px !important; overflow: hidden !important; border: 1px solid #e2e8f0 !important;
        box-shadow: 0 12px 34px rgba(15,23,42,0.04) !important;
    }

    .vm-signal-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-top: 16px; }

    .vm-signal-card {
        border-radius: 30px; border: 1px solid #e2e8f0; background: rgba(255,255,255,0.9);
        box-shadow: 0 16px 45px rgba(15,23,42,0.05); padding: 18px;
    }

    .vm-signal-icon {
        width: 42px; height: 42px; border-radius: 16px; background: #0f172a;
        display: grid; place-items: center; margin-bottom: 14px;
    }

    .vm-signal-title { font-size: 15px; font-weight: 900; color: #0f172a; letter-spacing: -0.03em; }
    .vm-signal-copy { margin-top: 6px; font-size: 13px; color: #64748b; line-height: 1.55; }

    @media (max-width: 900px) { .vm-signal-grid { grid-template-columns: 1fr; } }
</style>
""", unsafe_allow_html=True)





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





# -------------------------------------------------------------------
# Sidebar
# -------------------------------------------------------------------

with st.sidebar:
    st.markdown("""
    <div class="vm-side-shell">
      <div class="vm-logo-row">
        <div class="vm-logo-mark">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
            <path d="M12 3L20 8V16L12 21L4 16V8L12 3Z" stroke="white" stroke-width="1.8"/>
            <path d="M8.5 10.5L12 8.5L15.5 10.5V14L12 16L8.5 14V10.5Z" fill="white"/>
          </svg>
        </div>
        <div>
          <div class="vm-logo-title">VentureMatch</div>
          <div class="vm-logo-sub">Investor intelligence</div>
        </div>
      </div>
    </div>

    <div class="vm-side-shell">
      <div class="vm-nav">
        <div class="vm-nav-item active">Search</div>
        <div class="vm-nav-item">Database</div>
        <div class="vm-nav-item">Signals</div>
      </div>
    </div>

    <div class="vm-side-shell">
      <div class="vm-mini-stat">
        <div class="vm-mini-stat-row">
          <span class="vm-mini-label">Dataset</span>
          <span class="vm-mini-value">Auto</span>
        </div>
        <div class="vm-mini-stat-row">
          <span class="vm-mini-label">Matching</span>
          <span class="vm-mini-value">Hybrid</span>
        </div>
        <div class="vm-mini-stat-row">
          <span class="vm-mini-label">Mode</span>
          <span class="vm-mini-value">Demo</span>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    data_mode = "Auto"


# -------------------------------------------------------------------
# Data loading
# -------------------------------------------------------------------
generated_path = Path("data/vc_profiles_generated.csv")
demo_path = Path("data/vc_profiles_demo.csv")

if data_mode == "Generated only":
    data_path = generated_path
elif data_mode == "Demo only":
    data_path = demo_path
else:
    data_path = generated_path if generated_path.exists() else demo_path

if not data_path.exists():
    st.error(f"Could not find database: {data_path}")
    st.stop()

vc_df = pd.read_csv(data_path)

# Ensure numeric fields are safe.
numeric_cols = [
    "check_size_min_usd_k", "check_size_max_usd_k", "confidence_score",
    "stage_pre_seed", "stage_seed", "stage_series_a", "stage_series_b_plus",
] + THEME_KEYS

for col in numeric_cols:
    if col in vc_df.columns:
        vc_df[col] = pd.to_numeric(vc_df[col], errors="coerce").fillna(0)


default_pitch = """We are building an AI agent platform for hospital operations. Our product helps clinical teams automate admin workflows, triage patient requests, and reduce waiting times while keeping humans in the loop for safety critical decisions. We are currently pre-seed, based in London, and have £8k MRR from two pilot hospitals. We are raising £750k to expand engineering and run more NHS pilots."""


# -------------------------------------------------------------------
# Hero
# -------------------------------------------------------------------
st.markdown(f"""
<div class="hero">
  <span class="eyebrow">AI venture intelligence • local-first MVP</span>
  <h1>Score startups against real investor thesis signals.</h1>
  <p>Extract founder variables, build a VC database from public pages, tag investment sentiment by theme, and show matches as high-signal investor cards.</p>
</div>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="stat-grid">
  <div class="metric-card">
    <div class="label">Database</div>
    <div class="value">{len(vc_df):,}</div>
    <div class="note">VC profiles loaded</div>
  </div>
  <div class="metric-card">
    <div class="label">Source</div>
    <div class="value">{data_path.name}</div>
    <div class="note">Auto-fallback enabled</div>
  </div>
  <div class="metric-card">
    <div class="label">Themes</div>
    <div class="value">{len(THEME_KEYS)}</div>
    <div class="note">Scored like a thesis deck</div>
  </div>
  <div class="metric-card">
    <div class="label">UX</div>
    <div class="value">Card</div>
    <div class="note">Big grades, hard scoring</div>
  </div>
</div>
""", unsafe_allow_html=True)


tab1, tab2, tab3, tab4 = st.tabs([
    "Search",
    "Matches",
    "Database",
    "Signals",
])


with tab1:
    st.subheader("Search")
    st.caption("Paste a pitchbook summary. The system extracts variables and ranks investors.")

    pitch_text = st.text_area("Startup pitch", value=default_pitch, height=220)
    pitch_word_count = len(pitch_text.split())
    pitch_char_count = len(pitch_text)
    st.markdown(
        f'<div class="vm-text-count">{pitch_word_count} words · {pitch_char_count} characters</div>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1, 1])
    with col1:
        run = st.button("Score investor fit", type="primary")
    with col2:
        st.caption("Tip: include stage, geography, ARR/MRR, raise amount, and sector.")

    if run:
        with st.spinner("Scoring investor fit..."):
            time.sleep(1.2)
            founder = extract_with_optional_ollama(pitch_text)
            ranked = rank_vcs(founder, vc_df)

        st.session_state["founder_profile"] = founder.model_dump()
        st.session_state["ranked_matches"] = ranked.to_dict(orient="records")

    founder_data = st.session_state.get("founder_profile")
    matches = st.session_state.get("ranked_matches")

    if founder_data:
        st.markdown(f"""
        <div class="vm-field-grid">
          <div class="vm-field-chip"><div class="vm-field-label">Stage</div><div class="vm-field-value">{founder_data.get("stage")}</div></div>
          <div class="vm-field-chip"><div class="vm-field-label">Geography</div><div class="vm-field-value">{founder_data.get("geography")}</div></div>
          <div class="vm-field-chip"><div class="vm-field-label">Raise</div><div class="vm-field-value">${founder_data.get("raise_amount_usd_k") or 0:,.0f}k</div></div>
          <div class="vm-field-chip"><div class="vm-field-label">ARR</div><div class="vm-field-value">${founder_data.get("arr_usd_k") or 0:,.0f}k</div></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### Extracted theme vector")
        theme_rows = []
        for k, v in founder_data.get("sector_vector", {}).items():
            if v > 0:
                theme_rows.append({"Theme": DISPLAY_NAMES.get(k, k), "Score": v})
        if theme_rows:
            theme_df = pd.DataFrame(theme_rows).sort_values("Score", ascending=False)
            theme_html = "".join(
                f'<span class="vm-theme-pill">{row["Theme"]} · {int(row["Score"])}</span>'
                for _, row in theme_df.iterrows()
            )
            st.markdown(f'<div class="vm-theme-pills">{theme_html}</div>', unsafe_allow_html=True)
        else:
            st.info("No clear themes detected.")

    if matches:
        st.markdown("#### Top 10 ranked investors")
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

        rows_html = "\n".join(line.strip() for line in rows_html.splitlines() if line.strip())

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


with tab2:
    st.subheader("Matches")
    st.caption("Card-game style scoring: S = elite fit, A = strong fit, B = workable, C/D = weak.")

    matches = st.session_state.get("ranked_matches")

    if not matches:
        st.info("Run a founder search first.")
    else:
        for match in matches[:8]:
            reasons_html = "".join(f'<span class="pill">{r}</span>' for r in match["match_reasons"])
            gaps_html = "".join(f'<span class="gap-pill">{g}</span>' for g in match["fit_gaps"]) or '<span class="pill">No major gaps detected</span>'
            top_themes = ", ".join(match["top_themes"]) or "No strong overlap"

            st.markdown(f"""
            <div class="match-card">
                <div class="grade-badge">{match.get("grade", "B")}</div>
                <div class="match-title">{match["firm_name"]}</div>
                <div class="score-line"><span class="big-score">{match["match_score"]}%</span> match • {match["region"]} • {match["stage_focus"]} • {match["check_size"]}</div>

                <div class="score-grid">
                    <div class="mini-score"><div class="mini-label">Theme</div><div class="mini-value">{match["theme_fit"]}</div></div>
                    <div class="mini-score"><div class="mini-label">Stage</div><div class="mini-value">{match["stage_fit"]}</div></div>
                    <div class="mini-score"><div class="mini-label">Geo</div><div class="mini-value">{match["geo_fit"]}</div></div>
                    <div class="mini-score"><div class="mini-label">Cheque</div><div class="mini-value">{match["check_fit"]}</div></div>
                    <div class="mini-score"><div class="mini-label">Thesis</div><div class="mini-value">{match["semantic_fit"]}</div></div>
                    <div class="mini-score"><div class="mini-label">Data</div><div class="mini-value">{match["confidence_score"]}/10</div></div>
                </div>

                <p><strong>Top theme overlap:</strong> {top_themes}</p>
                <p><strong>Reasons</strong><br>{reasons_html}</p>
                <p><strong>Gaps</strong><br>{gaps_html}</p>
                <p class="muted"><strong>Thesis snippet:</strong> {str(match["thesis_text"])[:360]}...</p>
            </div>
            """, unsafe_allow_html=True)


with tab3:
    st.subheader("Database")
    st.caption("Generated scraper output loads here automatically when data/vc_profiles_generated.csv exists.")

    search = st.text_input("Search firms, thesis, themes, region", value="")

    filtered = vc_df.copy()
    if search:
        blob = filtered.astype(str).agg(" ".join, axis=1).str.lower()
        filtered = filtered[blob.str.contains(search.lower(), na=False)]

    st.dataframe(
        filtered[[
            "firm_name", "region", "stage_focus", "geo_focus", "thesis_themes",
            "check_size_min_usd_k", "check_size_max_usd_k", "confidence_score", "website"
        ]].head(200),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("#### VC Tatcard")
    if len(filtered):
        selected = st.selectbox("Choose investor", filtered["firm_name"].tolist())
        row = filtered[filtered["firm_name"] == selected].iloc[0]

        bars_html = ""
        for k in THEME_KEYS:
            val = int(row.get(k, 0) or 0)
            if val > 0:
                bars_html += f"""
                <div class="bar-row">
                  <div class="bar-label">{DISPLAY_NAMES[k]}</div>
                  <div class="bar-bg"><div class="bar-fill" style="width:{val * 10}%"></div></div>
                  <div class="bar-score">{val}/10</div>
                </div>
                """

        st.markdown(f"""
        <div class="match-card">
            <div class="grade-badge">{int(row.get("confidence_score", 0) or 0)}</div>
            <div class="match-title">{row["firm_name"]}</div>
            <div class="score-line">{row.get("region","")} • {row.get("stage_focus","")} • ${row.get("check_size_min_usd_k","")}k–${row.get("check_size_max_usd_k","")}k</div>
            <p><strong>Theme scores</strong></p>
            {bars_html}
            <p class="muted"><strong>Thesis snippet:</strong> {str(row.get("thesis_text",""))[:700]}...</p>
        </div>
        """, unsafe_allow_html=True)



with tab4:
    st.subheader("Signal architecture")
    st.caption("How VentureMatch turns messy founder and investor data into explainable matches.")

    st.markdown("""
    <div class="vm-signal-grid">
      <div class="vm-signal-card">
        <div class="vm-signal-icon">
          <svg width="21" height="21" viewBox="0 0 24 24" fill="none">
            <path d="M4 7h16M4 12h10M4 17h7" stroke="white" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <div class="vm-signal-title">Founder extraction</div>
        <div class="vm-signal-copy">The pitch becomes stage, geography, raise size, traction, and thesis themes.</div>
      </div>

      <div class="vm-signal-card">
        <div class="vm-signal-icon">
          <svg width="21" height="21" viewBox="0 0 24 24" fill="none">
            <path d="M12 3l8 5v8l-8 5-8-5V8l8-5Z" stroke="white" stroke-width="2"/>
            <path d="M8 12h8" stroke="white" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <div class="vm-signal-title">Investor scoring</div>
        <div class="vm-signal-copy">Each investor is scored by theme intent, stage, region, cheque fit, and confidence.</div>
      </div>

      <div class="vm-signal-card">
        <div class="vm-signal-icon">
          <svg width="21" height="21" viewBox="0 0 24 24" fill="none">
            <path d="M6 16l4-4 3 3 5-7" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M5 20h14" stroke="white" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <div class="vm-signal-title">Explainable ranking</div>
        <div class="vm-signal-copy">Every match shows reasons, gaps, score components, and confidence.</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Scoring model")
    st.write(
        "The ranking combines theme fit, stage fit, geography fit, cheque-size fit, revenue maturity, "
        "and thesis similarity. Regional caps and vertical-theme weighting prevent broad generic investors "
        "from dominating specialist matches."
    )

