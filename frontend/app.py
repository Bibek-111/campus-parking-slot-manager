from html import escape
from typing import Any

import requests
import streamlit as st


API_BASE_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT_SECONDS = 8
FLASH_KEY = "parking_manager_success"

st.set_page_config(
    page_title="Campus Parking | Slot Manager",
    page_icon="🅿️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --ink: #202a48;
        --muted: #818ba6;
        --lavender: #7568ee;
        --blue: #57a3f7;
        --teal: #20bda7;
        --coral: #ff8b82;
        --line: rgba(99, 112, 160, 0.11);
    }

    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(ellipse at 82% 7%, rgba(137, 183, 255, 0.19), transparent 34rem),
            radial-gradient(ellipse at 12% 18%, rgba(190, 171, 255, 0.2), transparent 32rem),
            linear-gradient(135deg, #f8f6ff 0%, #f1f6ff 48%, #f7f8ff 100%);
        color: var(--ink);
    }

    [data-testid="stSidebar"] { background: transparent; border: 0; }
    [data-testid="stSidebar"] > div:first-child { padding: 1rem 0.75rem; }
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:first-child {
        backdrop-filter: blur(20px);
        background: rgba(255, 255, 255, 0.91);
        border: 1px solid rgba(255, 255, 255, 0.9);
        border-radius: 1.6rem;
        box-shadow: 0 1.2rem 3.5rem rgba(61, 72, 131, 0.12);
        min-height: calc(100vh - 2rem);
        padding: 1.15rem 0.95rem;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1500px;
        padding-bottom: 3rem;
        padding-top: 1.8rem;
    }

    [data-testid="stHeader"], [data-testid="stToolbar"] { background: transparent; }

    .brand { align-items: center; display: flex; gap: 0.75rem; padding: 0.35rem 0.35rem 1.35rem; }
    .brand-mark {
        align-items: center;
        background: linear-gradient(145deg, #7a70f3, #58a5f8);
        border-radius: 1rem;
        box-shadow: 0 0.6rem 1.2rem rgba(103, 113, 236, 0.27);
        color: white;
        display: inline-flex;
        height: 2.8rem;
        justify-content: center;
        width: 2.8rem;
    }
    .brand-mark svg { height: 1.55rem; width: 1.55rem; }
    .brand-name { color: var(--ink); font-size: 0.95rem; font-weight: 760; letter-spacing: -0.025em; }
    .brand-subtitle { color: var(--muted); font-size: 0.72rem; margin-top: 0.08rem; }
    .sidebar-label {
        color: #a0a9be;
        font-size: 0.66rem;
        font-weight: 750;
        letter-spacing: 0.12em;
        margin: 0.25rem 0.6rem 0.5rem;
        text-transform: uppercase;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"],
    [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
        border-radius: 0.9rem;
        font-size: 0.9rem;
        font-weight: 650;
        justify-content: flex-start;
        min-height: 2.85rem;
        transition: background 180ms ease, box-shadow 180ms ease, transform 180ms ease;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {
        background: transparent;
        border-color: transparent;
        color: #64708b;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover {
        background: #f3f4ff;
        border-color: transparent;
        color: var(--ink);
        transform: translateX(2px);
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
        background: linear-gradient(110deg, #7367ed, #6794f5);
        border: 0;
        box-shadow: 0 0.6rem 1.2rem rgba(109, 112, 231, 0.23);
        color: white;
    }
    [data-testid="stSidebar"] [data-testid="stBaseButton-primary"]:hover {
        box-shadow: 0 0.8rem 1.5rem rgba(109, 112, 231, 0.3);
        transform: translateY(-1px);
    }

    .sidebar-footer {
        background: linear-gradient(145deg, #f6f5ff, #f1f8ff);
        border: 1px solid rgba(119, 124, 208, 0.09);
        border-radius: 1rem;
        color: var(--muted);
        font-size: 0.72rem;
        line-height: 1.55;
        margin-top: auto;
        overflow-wrap: anywhere;
        padding: 0.85rem;
    }
    .sidebar-footer strong {
        color: #666f8a;
        display: block;
        font-size: 0.7rem;
        letter-spacing: 0.06em;
        margin-bottom: 0.15rem;
        text-transform: uppercase;
    }

    .page-heading { align-items: center; display: flex; gap: 1rem; margin: 0.2rem 0 1.5rem; }
    .page-heading-icon {
        align-items: center;
        background: linear-gradient(145deg, #e8e7ff, #e4f4ff);
        border-radius: 1.15rem;
        color: #6b70df;
        display: inline-flex;
        flex: 0 0 auto;
        height: 3.4rem;
        justify-content: center;
        width: 3.4rem;
    }
    .page-heading-icon svg { height: 1.65rem; width: 1.65rem; }
    .page-heading h1 {
        color: var(--ink);
        font-size: clamp(1.65rem, 3vw, 2.2rem);
        font-weight: 780;
        letter-spacing: -0.05em;
        line-height: 1.12;
        margin: 0;
    }
    .page-heading p { color: var(--muted); font-size: 0.94rem; margin: 0.35rem 0 0; }

    .dashboard-hero {
        background:
            radial-gradient(circle at 79% 38%, rgba(255, 255, 255, 0.76), transparent 0.5rem),
            radial-gradient(circle at 87% 14%, rgba(255, 255, 255, 0.5), transparent 8rem),
            linear-gradient(115deg, #e7e8ff 0%, #e8f4ff 54%, #f4edff 100%);
        border: 1px solid rgba(255, 255, 255, 0.8);
        border-radius: 2rem;
        box-shadow: 0 1.3rem 3.4rem rgba(96, 107, 177, 0.14);
        display: grid;
        grid-template-columns: minmax(0, 1.4fr) minmax(220px, 0.8fr);
        isolation: isolate;
        margin-bottom: 1.5rem;
        overflow: hidden;
        position: relative;
    }
    .dashboard-hero::before, .dashboard-hero::after {
        border: 1px solid rgba(255, 255, 255, 0.62);
        border-radius: 50%;
        content: "";
        pointer-events: none;
        position: absolute;
        z-index: -1;
    }
    .dashboard-hero::before { height: 27rem; right: -9rem; top: -17rem; width: 27rem; }
    .dashboard-hero::after { height: 20rem; right: -5rem; top: -13rem; width: 20rem; }
    .hero-content { align-self: center; padding: clamp(1.5rem, 4vw, 3.1rem); position: relative; z-index: 1; }
    .hero-eyebrow {
        align-items: center;
        color: #6e6fbc;
        display: flex;
        font-size: 0.72rem;
        font-weight: 780;
        gap: 0.5rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
    }
    .live-dot { background: #26be9d; border-radius: 50%; box-shadow: 0 0 0 0.25rem rgba(38, 190, 157, 0.12); height: 0.48rem; width: 0.48rem; }
    .hero-title {
        color: #242d50;
        font-size: clamp(2.1rem, 4.5vw, 3.65rem);
        font-weight: 800;
        letter-spacing: -0.065em;
        line-height: 1.04;
        margin: 1rem 0 0.7rem;
        max-width: 670px;
    }
    .hero-title span {
        background: linear-gradient(100deg, #7369ec, #4e9be8);
        background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-copy { color: #747f9b; font-size: 1rem; line-height: 1.6; margin: 0; max-width: 34rem; }
    .hero-visual { align-items: center; display: flex; justify-content: center; min-height: 16rem; overflow: hidden; position: relative; }
    .hero-planet {
        align-items: center;
        animation: float-gently 5s ease-in-out infinite;
        background: linear-gradient(145deg, rgba(255, 255, 255, 0.96), rgba(235, 239, 255, 0.87));
        border: 1px solid rgba(255, 255, 255, 0.95);
        border-radius: 50%;
        box-shadow: 0 1.3rem 3rem rgba(92, 102, 171, 0.18), inset 0 0.3rem 1.2rem rgba(255, 255, 255, 0.85);
        display: flex;
        height: clamp(10rem, 18vw, 14rem);
        justify-content: center;
        position: relative;
        width: clamp(10rem, 18vw, 14rem);
    }
    .hero-planet::before, .hero-planet::after {
        border: 1px solid rgba(255, 255, 255, 0.72);
        border-radius: 50%;
        content: "";
        inset: -1.1rem;
        position: absolute;
    }
    .hero-planet::after { inset: -2.25rem; opacity: 0.62; }
    .hero-planet-mark {
        align-items: center;
        background: linear-gradient(145deg, #766cf0, #52a4ed);
        border-radius: 2rem;
        box-shadow: 0 1rem 2rem rgba(107, 111, 226, 0.35);
        color: white;
        display: flex;
        height: 5.2rem;
        justify-content: center;
        transform: rotate(-8deg);
        width: 5.2rem;
    }
    .hero-planet-mark svg { height: 2.7rem; width: 2.7rem; }
    .hero-float-card {
        animation: float-gently 4s ease-in-out 0.5s infinite;
        backdrop-filter: blur(15px);
        background: rgba(255, 255, 255, 0.88);
        border: 1px solid rgba(255, 255, 255, 0.95);
        border-radius: 1rem;
        box-shadow: 0 0.8rem 2rem rgba(74, 88, 147, 0.14);
        color: #68728d;
        font-size: 0.7rem;
        line-height: 1.35;
        padding: 0.7rem 0.9rem;
        position: absolute;
        right: 7%;
        top: 21%;
        z-index: 2;
    }
    .hero-float-card strong { color: #303b63; display: block; font-size: 1.12rem; margin-top: 0.15rem; }
    @keyframes float-gently { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-7px); } }

    .section-heading { align-items: end; display: flex; justify-content: space-between; margin: 1.8rem 0 0.9rem; }
    .section-heading h2 { color: var(--ink); font-size: 1.15rem; font-weight: 760; letter-spacing: -0.035em; margin: 0; }
    .section-heading p { color: var(--muted); font-size: 0.8rem; margin: 0.25rem 0 0; }

    .stat-grid { display: grid; gap: 1rem; grid-template-columns: repeat(4, minmax(0, 1fr)); }
    .stat-card {
        background: rgba(255, 255, 255, 0.88);
        border: 1px solid rgba(255, 255, 255, 0.94);
        border-radius: 1.35rem;
        box-shadow: 0 0.75rem 2rem rgba(66, 77, 132, 0.075);
        min-width: 0;
        padding: 1.2rem 1.25rem 1.15rem;
        transition: box-shadow 200ms ease, transform 200ms ease;
    }
    .stat-card:hover { box-shadow: 0 1.15rem 2.5rem rgba(66, 77, 132, 0.14); transform: translateY(-4px); }
    .stat-top { align-items: center; display: flex; gap: 0.7rem; }
    .stat-icon { align-items: center; border-radius: 0.95rem; display: inline-flex; flex: 0 0 auto; height: 2.7rem; justify-content: center; width: 2.7rem; }
    .stat-icon svg, .zone-icon svg { height: 1.35rem; width: 1.35rem; }
    .stat-icon.violet { background: linear-gradient(145deg, #eeeaff, #e9eaff); color: #7669e8; }
    .stat-icon.blue { background: linear-gradient(145deg, #e4f4ff, #e6edff); color: #4a93e7; }
    .stat-icon.mint { background: linear-gradient(145deg, #def8f1, #e6fbf5); color: #16a98f; }
    .stat-icon.peach { background: linear-gradient(145deg, #fff0e8, #fff1f2); color: #ee8b72; }
    .stat-label { color: #7d87a1; font-size: 0.77rem; font-weight: 650; line-height: 1.35; }
    .stat-value { color: #252f50; font-size: clamp(1.8rem, 3vw, 2.45rem); font-weight: 790; letter-spacing: -0.065em; line-height: 1.1; margin-top: 1rem; overflow-wrap: anywhere; }
    .stat-value.is-text { font-size: clamp(1.05rem, 1.8vw, 1.4rem); letter-spacing: -0.04em; line-height: 1.3; margin-top: 1.22rem; min-height: 2.7rem; }
    .stat-detail { color: #9aa3b8; font-size: 0.74rem; margin: 0.35rem 0 0; }
    .stat-grid-three { grid-template-columns: repeat(3, minmax(0, 1fr)); }

    .zone-grid { display: grid; gap: 0.95rem; grid-template-columns: repeat(auto-fit, minmax(235px, 1fr)); }
    .zone-card, .surface-card {
        background: rgba(255, 255, 255, 0.88);
        border: 1px solid rgba(255, 255, 255, 0.92);
        border-radius: 1.35rem;
        box-shadow: 0 0.75rem 2rem rgba(66, 77, 132, 0.07);
    }
    .zone-card { padding: 1.05rem 1.1rem; transition: box-shadow 180ms ease, transform 180ms ease; }
    .zone-card:hover { box-shadow: 0 1rem 2.2rem rgba(66, 77, 132, 0.12); transform: translateY(-3px); }
    .zone-card-head { align-items: center; display: flex; gap: 0.7rem; }
    .zone-icon { align-items: center; background: linear-gradient(145deg, #f0ecff, #eaf5ff); border-radius: 0.85rem; color: #726ce1; display: inline-flex; flex: 0 0 auto; height: 2.5rem; justify-content: center; width: 2.5rem; }
    .zone-name { color: #39425f; font-size: 0.88rem; font-weight: 740; overflow-wrap: anywhere; }
    .zone-capacity { color: #9aa3b8; font-size: 0.7rem; margin-top: 0.12rem; }
    .zone-percent { color: #6867d6; font-size: 0.88rem; font-weight: 760; margin-left: auto; }
    .progress-track, .stacked-track { background: #edf0f8; border-radius: 99px; height: 0.48rem; overflow: hidden; }
    .progress-track { margin: 1rem 0 0.8rem; }
    .progress-fill { background: linear-gradient(90deg, #8274f2, #48b9d1); border-radius: inherit; height: 100%; transition: width 350ms ease; }
    .zone-counts { color: #8c96ad; display: flex; font-size: 0.69rem; justify-content: space-between; }
    .zone-counts strong { color: #55617c; font-weight: 700; margin-left: 0.2rem; }

    .analytics-panel { align-items: center; display: grid; gap: 1.6rem; grid-template-columns: minmax(180px, 0.7fr) minmax(0, 1.7fr); padding: 1.5rem; }
    .donut-column { align-items: center; display: flex; flex-direction: column; justify-content: center; min-height: 15rem; }
    .donut { align-items: center; aspect-ratio: 1; background: conic-gradient(from -90deg, #776bf0 0 var(--occupied), #57b9e8 var(--occupied) 100%); border-radius: 50%; display: flex; justify-content: center; position: relative; width: 10.5rem; }
    .donut::before { background: #fff; border-radius: 50%; content: ""; inset: 0.78rem; position: absolute; }
    .donut-center { align-items: center; display: flex; flex-direction: column; position: relative; z-index: 1; }
    .donut-center strong { color: #2f3859; font-size: 1.85rem; font-weight: 790; letter-spacing: -0.06em; line-height: 1; }
    .donut-center span { color: #929cb2; font-size: 0.68rem; margin-top: 0.3rem; }
    .chart-legend { color: #7f89a1; display: flex; flex-wrap: wrap; font-size: 0.72rem; gap: 0.9rem; justify-content: center; margin-top: 1.1rem; }
    .legend-item { align-items: center; display: inline-flex; gap: 0.38rem; }
    .legend-dot { border-radius: 50%; height: 0.52rem; width: 0.52rem; }
    .legend-dot.occupied { background: #776bf0; }
    .legend-dot.free { background: #57b9e8; }
    .bar-chart { min-width: 0; }
    .bar-chart-title { color: #59647f; font-size: 0.83rem; font-weight: 730; margin-bottom: 1rem; }
    .bar-row { border-bottom: 1px solid #f0f1f7; padding: 0.65rem 0; }
    .bar-row:last-child { border-bottom: 0; }
    .bar-row-head { align-items: baseline; color: #68738e; display: flex; font-size: 0.74rem; justify-content: space-between; margin-bottom: 0.4rem; }
    .bar-row-head strong { color: #8791a8; font-size: 0.67rem; font-weight: 600; }
    .stacked-track { display: flex; height: 0.58rem; }
    .stacked-occupied { background: linear-gradient(90deg, #8477f4, #716ae8); height: 100%; }
    .stacked-free { background: linear-gradient(90deg, #6ac9eb, #53b3e4); height: 100%; }
    .bar-row-counts { color: #9aa3b8; display: flex; font-size: 0.66rem; gap: 0.9rem; margin-top: 0.35rem; }

    .form-surface { background: rgba(255, 255, 255, 0.86); border: 1px solid rgba(255, 255, 255, 0.95); border-radius: 1.5rem; box-shadow: 0 1rem 2.5rem rgba(66, 77, 132, 0.09); padding: clamp(1.1rem, 2.5vw, 2rem); }
    [data-testid="stVerticalBlockBorderWrapper"] {
        backdrop-filter: blur(18px);
        background: rgba(255, 255, 255, 0.82);
        border: 1px solid rgba(255, 255, 255, 0.95);
        border-radius: 1.45rem;
        box-shadow: 0 1rem 2.5rem rgba(66, 77, 132, 0.08);
    }
    .form-intro { margin-bottom: 1.15rem; }
    .form-intro h2 { color: var(--ink); font-size: 1.05rem; font-weight: 750; letter-spacing: -0.025em; margin: 0; }
    .form-intro p { color: var(--muted); font-size: 0.8rem; margin: 0.3rem 0 0; }
    div[data-testid="stForm"] { background: rgba(250, 251, 255, 0.8); border: 1px solid #edf0f8; border-radius: 1.1rem; padding: 1.1rem; }
    [data-testid="stTextInput"] input,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background: #fff;
        border: 1px solid #e8ebf4;
        border-radius: 0.8rem;
        min-height: 2.8rem;
    }
    [data-testid="stTextInput"] input:focus,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within { border-color: #9289ef; box-shadow: 0 0 0 0.18rem rgba(117, 104, 238, 0.12); }
    [data-testid="stWidgetLabel"] p { color: #65708b; font-size: 0.79rem; font-weight: 660; }
    div.stButton > button, div.stFormSubmitButton > button { border-radius: 999px; font-weight: 680; min-height: 2.8rem; transition: box-shadow 180ms ease, transform 180ms ease; }
    div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] {
        background: linear-gradient(110deg, #7368ed, #5b9df0);
        border: 0;
        box-shadow: 0 0.55rem 1.2rem rgba(105, 111, 226, 0.22);
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover { box-shadow: 0 0.7rem 1.3rem rgba(91, 103, 160, 0.16); transform: translateY(-1px); }

    .records-wrap { background: rgba(255, 255, 255, 0.9); border: 1px solid rgba(255, 255, 255, 0.95); border-radius: 1.25rem; box-shadow: 0 0.8rem 2rem rgba(66, 77, 132, 0.07); overflow-x: auto; padding: 0.4rem 1rem; }
    .records-table { border-collapse: collapse; min-width: 650px; width: 100%; }
    .records-table th { color: #939bb0; font-size: 0.68rem; font-weight: 760; letter-spacing: 0.1em; padding: 0.9rem 0.65rem; text-align: left; text-transform: uppercase; }
    .records-table td { border-top: 1px solid #f0f1f7; color: #4a5570; font-size: 0.83rem; padding: 0.9rem 0.65rem; }
    .records-table tbody tr:hover { background: #fafaff; }
    .status-badge { border-radius: 999px; display: inline-block; font-size: 0.7rem; font-weight: 720; padding: 0.3rem 0.7rem; white-space: nowrap; }
    .status-occupied { background: #fff0ed; color: #dc786c; }
    .status-free { background: #e7f8f3; color: #229d86; }

    main div[role="radiogroup"] label { background: rgba(255, 255, 255, 0.85); border: 1px solid rgba(116, 124, 173, 0.12); border-radius: 999px; color: #65708b; padding: 0.45rem 0.8rem; transition: background 160ms ease, color 160ms ease, transform 160ms ease; }
    main div[role="radiogroup"] label:hover { background: #f0f1ff; transform: translateY(-1px); }
    main div[role="radiogroup"] label:has(input:checked) { background: linear-gradient(110deg, #766bec, #63a2ef); border-color: transparent; color: white; font-weight: 700; }
    .empty-state { align-items: center; background: rgba(255, 255, 255, 0.84); border: 1px dashed #dfe2f2; border-radius: 1.2rem; color: #828ca5; display: flex; gap: 0.7rem; padding: 1rem 1.1rem; }
    .empty-state svg { color: #8178e8; flex: 0 0 auto; height: 1.25rem; width: 1.25rem; }

    @media (max-width: 1000px) {
        .stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .dashboard-hero { grid-template-columns: minmax(0, 1.2fr) minmax(180px, 0.8fr); }
        .hero-float-card { right: 2%; }
    }
    @media (max-width: 760px) {
        [data-testid="stMainBlockContainer"] { padding-top: 1rem; }
        .dashboard-hero { grid-template-columns: minmax(0, 1fr) 180px; }
        .hero-visual { min-height: 13rem; }
        .analytics-panel { grid-template-columns: 1fr; }
        .donut-column { min-height: 13rem; }
    }
    @media (max-width: 560px) {
        [data-testid="stSidebar"] > div:first-child { padding: 0.55rem; }
        [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:first-child { min-height: auto; }
        .dashboard-hero { border-radius: 1.4rem; grid-template-columns: minmax(0, 1fr); }
        .hero-content { padding: 1.5rem 1.3rem 0.2rem; }
        .hero-title { font-size: 2.2rem; max-width: 17rem; }
        .hero-copy { font-size: 0.88rem; }
        .hero-visual { min-height: 11rem; }
        .hero-planet { height: 8rem; width: 8rem; }
        .hero-planet-mark { height: 3.7rem; width: 3.7rem; }
        .hero-planet-mark svg { height: 2rem; width: 2rem; }
        .hero-float-card { right: 12%; top: 12%; }
        .stat-grid { gap: 0.7rem; }
        .stat-card { border-radius: 1.1rem; padding: 0.9rem; }
        .stat-icon { height: 2.3rem; width: 2.3rem; }
        .stat-label { font-size: 0.68rem; }
        .stat-value { font-size: 1.75rem; margin-top: 0.8rem; }
        .stat-value.is-text { font-size: 0.95rem; margin-top: 0.95rem; min-height: 2.45rem; }
        .analytics-panel { padding: 1rem; }
        .zone-grid { grid-template-columns: 1fr; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


class APIError(Exception):
    """An API request failed or returned data the frontend cannot use."""


def _format_api_detail(response: requests.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        body = None

    if isinstance(body, dict):
        detail = body.get("detail")
        if isinstance(detail, list):
            messages = [
                f"{'.'.join(str(part) for part in item.get('loc', []))}: "
                f"{item.get('msg', 'Invalid value')}"
                for item in detail
                if isinstance(item, dict)
            ]
            if messages:
                return "; ".join(messages)
        if detail is not None:
            return str(detail)

    return response.text.strip() or response.reason or "The API request failed."


def _api_request(
    method: str,
    path: str,
    *,
    json: dict[str, Any] | None = None,
) -> Any:
    url = f"{API_BASE_URL}{path}"
    try:
        response = requests.request(
            method,
            url,
            json=json,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.Timeout as exc:
        raise APIError(
            f"The parking API at {API_BASE_URL} did not respond in time."
        ) from exc
    except requests.RequestException as exc:
        raise APIError(
            f"Could not connect to the parking API at {API_BASE_URL}. "
            "Make sure the FastAPI server is running."
        ) from exc

    if not response.ok:
        raise APIError(
            f"API error ({response.status_code}): {_format_api_detail(response)}"
        )
    if response.status_code == 204:
        return None

    try:
        return response.json()
    except ValueError as exc:
        raise APIError("The parking API returned an invalid response.") from exc


def _as_record(data: Any, description: str) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise APIError(f"The API returned an invalid {description}.")
    return data


def _fetch_slots() -> list[dict[str, Any]]:
    data = _api_request("GET", "/slots/")
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise APIError("The API returned an invalid parking-slot list.")
    return data


def _fetch_zone_summary() -> list[dict[str, Any]]:
    data = _api_request("GET", "/stats/zone-summary")
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise APIError("The API returned an invalid zone summary.")
    return data


def _flash_success(message: str) -> None:
    st.session_state[FLASH_KEY] = message
    st.rerun()


def _show_flash_message() -> None:
    message = st.session_state.pop(FLASH_KEY, None)
    if message:
        st.success(message)


_ICON_PATHS = {
    "parking": (
        '<path d="M7 3h7a5 5 0 0 1 0 10H7V3Z"/>'
        '<path d="M7 21V13"/><path d="M11 7h3a1.5 1.5 0 0 1 0 3h-3V7Z"/>'
    ),
    "car": (
        '<path d="m5 11 1.5-4.2a2 2 0 0 1 1.9-1.3h7.2a2 2 0 0 1 1.9 1.3L19 11"/>'
        '<path d="M4 11h16l1 2v5H3v-5l1-2Z"/>'
        '<path d="M6 18v2m12-2v2"/><circle cx="6.5" cy="14.5" r=".7"/>'
        '<circle cx="17.5" cy="14.5" r=".7"/>'
    ),
    "occupied": (
        '<rect x="4" y="4" width="16" height="16" rx="4"/>'
        '<path d="M8 16v-5l1.2-3h5.6l1.2 3v5M8 13h8M10 16v1m4-1v1"/>'
    ),
    "available": (
        '<circle cx="12" cy="12" r="9"/>'
        '<path d="m8 12 2.5 2.5L16 9"/>'
    ),
    "zone": (
        '<path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z"/>'
        '<circle cx="12" cy="10" r="2.5"/>'
    ),
    "analytics": (
        '<path d="M4 19V5m0 14h16"/>'
        '<path d="m7 15 3-4 3 2 5-6"/><path d="M17 7h1v1"/>'
    ),
    "spark": (
        '<path d="m12 3 1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3Z"/>'
        '<path d="m19 15 .8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8L19 15Z"/>'
    ),
}


def _icon_svg(name: str) -> str:
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
        'aria-hidden="true">'
        f"{_ICON_PATHS[name]}</svg>"
    )


def _page_heading(title: str, subtitle: str, icon: str = "parking") -> None:
    st.markdown(
        f"""
        <div class="page-heading">
          <span class="page-heading-icon">{_icon_svg(icon)}</span>
          <div><h1>{escape(title)}</h1><p>{escape(subtitle)}</p></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _section_heading(title: str, subtitle: str = "") -> str:
    return (
        '<div class="section-heading"><div>'
        f"<h2>{escape(title)}</h2>"
        f"<p>{escape(subtitle)}</p>"
        "</div></div>"
    )


def _form_intro(title: str, subtitle: str) -> str:
    return (
        '<div class="form-intro">'
        f"<h2>{escape(title)}</h2><p>{escape(subtitle)}</p>"
        "</div>"
    )


def _stat_card(
    label: str,
    value: str | int,
    detail: str,
    icon: str,
    tone: str,
    *,
    text_value: bool = False,
) -> str:
    value_class = "stat-value is-text" if text_value else "stat-value"
    return (
        '<article class="stat-card"><div class="stat-top">'
        f'<span class="stat-icon {tone}">{_icon_svg(icon)}</span>'
        f'<span class="stat-label">{escape(label)}</span>'
        "</div>"
        f'<div class="{value_class}">{escape(str(value))}</div>'
        f'<p class="stat-detail">{escape(detail)}</p></article>'
    )


def _zone_card(zone: dict[str, Any]) -> str:
    occupied = int(zone["occupied_slots"])
    free = int(zone["free_slots"])
    capacity = occupied + free
    percent = occupied / capacity * 100 if capacity else 0
    zone_name = escape(str(zone["slot_zone"]))
    return (
        '<article class="zone-card"><div class="zone-card-head">'
        f'<span class="zone-icon">{_icon_svg("zone")}</span>'
        f'<div><div class="zone-name">{zone_name}</div>'
        f'<div class="zone-capacity">{capacity} total spaces</div></div>'
        f'<span class="zone-percent">{percent:.0f}%</span></div>'
        '<div class="progress-track"><div class="progress-fill" '
        f'style="width:{percent:.2f}%"></div></div>'
        '<div class="zone-counts"><span>Occupied'
        f"<strong>{occupied}</strong></span><span>Free"
        f"<strong>{free}</strong></span></div></article>"
    )


def _zone_cards(zones: list[dict[str, Any]]) -> None:
    if not zones:
        st.markdown(
            '<div class="empty-state">'
            f'{_icon_svg("spark")}<span>No parking zones yet. Add a slot to get started.</span>'
            "</div>",
            unsafe_allow_html=True,
        )
        return
    cards = "".join(_zone_card(zone) for zone in zones)
    st.markdown(f'<div class="zone-grid">{cards}</div>', unsafe_allow_html=True)


def _occupancy_panel(zones: list[dict[str, Any]]) -> None:
    occupied = sum(int(zone["occupied_slots"]) for zone in zones)
    free = sum(int(zone["free_slots"]) for zone in zones)
    capacity = occupied + free
    percent = occupied / capacity * 100 if capacity else 0
    rows = []
    for zone in zones:
        zone_occupied = int(zone["occupied_slots"])
        zone_free = int(zone["free_slots"])
        zone_capacity = zone_occupied + zone_free
        occupied_percent = zone_occupied / zone_capacity * 100 if zone_capacity else 0
        free_percent = zone_free / zone_capacity * 100 if zone_capacity else 0
        rows.append(
            '<div class="bar-row"><div class="bar-row-head">'
            f'<span>{escape(str(zone["slot_zone"]))}</span>'
            f"<strong>{zone_capacity} spaces</strong></div>"
            '<div class="stacked-track"><span class="stacked-occupied" '
            f'style="width:{occupied_percent:.2f}%"></span>'
            '<span class="stacked-free" '
            f'style="width:{free_percent:.2f}%"></span></div>'
            '<div class="bar-row-counts">'
            f"<span>Occupied {zone_occupied}</span><span>Free {zone_free}</span>"
            "</div></div>"
        )
    chart_label = (
        f"{occupied} occupied and {free} free spaces across {len(zones)} zones."
    )
    st.markdown(
        '<section class="surface-card analytics-panel" role="img" '
        f'aria-label="{escape(chart_label)}">'
        '<div class="donut-column"><div class="donut" '
        f'style="--occupied:{percent:.2f}%">'
        f'<div class="donut-center"><strong>{percent:.0f}%</strong>'
        "<span>occupied</span></div></div>"
        '<div class="chart-legend">'
        '<span class="legend-item"><i class="legend-dot occupied"></i>'
        f"Occupied · {occupied}</span>"
        '<span class="legend-item"><i class="legend-dot free"></i>'
        f"Free · {free}</span></div></div>"
        '<div class="bar-chart"><div class="bar-chart-title">Zone capacity</div>'
        f"{''.join(rows)}</div></section>",
        unsafe_allow_html=True,
    )


def _dashboard_hero(utilization: float) -> None:
    st.markdown(
        f"""
        <section class="dashboard-hero">
          <div class="hero-content">
            <div class="hero-eyebrow"><span class="live-dot"></span> Campus parking · Live overview</div>
            <h1 class="hero-title">A smoother way to <span>park.</span></h1>
            <p class="hero-copy">Your campus parking, beautifully in sync. Track availability and keep every zone moving.</p>
          </div>
          <div class="hero-visual" aria-hidden="true">
            <div class="hero-planet"><div class="hero-planet-mark">{_icon_svg("parking")}</div></div>
            <div class="hero-float-card">Campus occupancy<strong>{utilization:.0%}</strong></div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def _show_api_error(error: APIError) -> None:
    st.error(str(error))


def _dashboard() -> None:
    try:
        total_data = _as_record(
            _api_request("GET", "/stats/total-vehicles"),
            "vehicle statistics",
        )
        busiest_data = _as_record(
            _api_request("GET", "/stats/busiest-zone"),
            "busiest-zone statistics",
        )
        zones = _fetch_zone_summary()
    except APIError as exc:
        _show_api_error(exc)
        return

    occupied = sum(int(zone["occupied_slots"]) for zone in zones)
    free = sum(int(zone["free_slots"]) for zone in zones)
    capacity = occupied + free
    utilization = occupied / capacity if capacity else 0
    busiest_zones = busiest_data["busiest_zones"]
    busiest_label = (
        ", ".join(str(zone) for zone in busiest_zones)
        if busiest_zones and busiest_data["occupied_count"]
        else "No occupied slots"
    )

    _dashboard_hero(utilization)
    stats = "".join(
        [
            _stat_card(
                "Registered vehicles",
                int(total_data["total_vehicles"]),
                "Vehicles in occupied spaces",
                "car",
                "violet",
            ),
            _stat_card(
                "Occupied spaces",
                occupied,
                f"{utilization:.0%} of campus capacity",
                "occupied",
                "blue",
            ),
            _stat_card(
                "Spaces available",
                free,
                "Ready for the next arrival",
                "available",
                "mint",
            ),
            _stat_card(
                "Busiest zone",
                busiest_label,
                f"{int(busiest_data['occupied_count'])} occupied",
                "analytics",
                "peach",
                text_value=True,
            ),
        ]
    )
    st.markdown(f'<div class="stat-grid">{stats}</div>', unsafe_allow_html=True)

    st.markdown(
        _section_heading("Parking zones", "A quick pulse of every campus area."),
        unsafe_allow_html=True,
    )
    _zone_cards(zones)
    st.markdown(
        _section_heading("Capacity overview", "Occupied versus spaces still open."),
        unsafe_allow_html=True,
    )
    _occupancy_panel(zones)


def _add_slot_page() -> None:
    _page_heading(
        "Add a parking slot",
        "Create a new space and assign it to the right campus zone.",
        icon="car",
    )

    with st.container(border=True):
        st.markdown(
            _form_intro(
                "Slot details",
                "Choose the current state, then add vehicle details when occupied.",
            ),
            unsafe_allow_html=True,
        )
        selected_status = st.selectbox(
            "Slot status",
            options=["Occupied", "Free"],
            key="add_slot_status",
        )
        if selected_status == "Free":
            st.caption("Free spaces are saved without a vehicle number or owner.")

        with st.form("add_parking_slot_form", clear_on_submit=True):
            vehicle_col, owner_col = st.columns(2)
            vehicle_number = vehicle_col.text_input(
                "Vehicle number",
                placeholder="e.g. KA-01-AB-1234",
                disabled=selected_status == "Free",
            )
            owner_name = owner_col.text_input(
                "Owner name",
                placeholder="Registered owner's name",
                disabled=selected_status == "Free",
            )
            slot_zone = st.text_input(
                "Parking zone",
                placeholder="e.g. North, A Block, Faculty",
            )
            submitted = st.form_submit_button(
                "Create parking slot",
                type="primary",
                width="stretch",
            )

    if submitted:
        payload = {
            "vehicle_number": vehicle_number if selected_status == "Occupied" else None,
            "owner_name": owner_name if selected_status == "Occupied" else None,
            "slot_zone": slot_zone,
            "status": selected_status,
        }
        try:
            created = _as_record(
                _api_request("POST", "/slots/", json=payload),
                "created slot",
            )
        except APIError as exc:
            _show_api_error(exc)
        else:
            _flash_success(f"Parking slot #{created['slot_id']} was added.")


def _view_slots_page() -> None:
    _page_heading(
        "Parking records",
        "Search, update, and manage the spaces assigned across campus.",
        icon="occupied",
    )
    try:
        slots = _fetch_slots()
    except APIError as exc:
        _show_api_error(exc)
        return

    if not slots:
        st.info("No parking slots have been added yet.")
        return

    action = st.radio(
        "Parking record actions",
        ["Records", "Edit slot", "Delete slot"],
        horizontal=True,
        label_visibility="collapsed",
        key="view_slots_action",
    )
    if action == "Records":
        zone_options = ["All zones"] + sorted(
            {str(slot["slot_zone"]) for slot in slots}
        )
        filter_col, search_col = st.columns([1, 2])
        selected_zone = filter_col.selectbox("Filter by zone", zone_options)
        search = search_col.text_input(
            "Search vehicle or owner",
            placeholder="Type a vehicle number or owner name",
        ).strip().casefold()

        visible_slots = [
            slot
            for slot in slots
            if (selected_zone == "All zones" or slot["slot_zone"] == selected_zone)
            and (
                not search
                or search in str(slot.get("vehicle_number") or "").casefold()
                or search in str(slot.get("owner_name") or "").casefold()
            )
        ]

        st.caption(f"Showing {len(visible_slots)} of {len(slots)} slots")
        rows = []
        for slot in visible_slots:
            status = str(slot["status"])
            status_class = (
                "status-occupied" if status == "Occupied" else "status-free"
            )
            rows.append(
                "<tr>"
                f"<td>#{escape(str(slot['slot_id']))}</td>"
                f"<td>{escape(str(slot.get('vehicle_number') or '—'))}</td>"
                f"<td>{escape(str(slot.get('owner_name') or '—'))}</td>"
                f"<td>{escape(str(slot['slot_zone']))}</td>"
                f'<td><span class="status-badge {status_class}">'
                f"{escape(status)}</span></td>"
                "</tr>"
            )
        st.markdown(
            '<div class="records-wrap"><table class="records-table">'
            "<thead><tr><th>Slot</th><th>Vehicle</th><th>Owner</th>"
            "<th>Zone</th><th>Status</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table></div>",
            unsafe_allow_html=True,
        )
    elif action == "Edit slot":
        _update_slot_page(slots)
    else:
        _delete_slot_page(slots)


def _update_slot_page(slots: list[dict[str, Any]]) -> None:
    with st.container(border=True):
        st.markdown(
            _form_intro(
                "Edit a parking space",
                "Select a record and update its status or assignment.",
            ),
            unsafe_allow_html=True,
        )
        slot_by_id = {int(slot["slot_id"]): slot for slot in slots}
        selected_id = st.selectbox(
            "Select a slot",
            options=list(slot_by_id),
            format_func=lambda slot_id: (
                f"#{slot_id} · {slot_by_id[slot_id]['slot_zone']} · "
                f"{slot_by_id[slot_id]['status']}"
            ),
        )
        try:
            slot = _as_record(
                _api_request("GET", f"/slots/{selected_id}"),
                "parking slot",
            )
        except APIError as exc:
            _show_api_error(exc)
            return

        status_options = ["Occupied", "Free"]
        selected_status = st.selectbox(
            "Slot status",
            options=status_options,
            index=status_options.index(slot["status"]),
            key=f"update_status_{selected_id}",
        )
        if selected_status == "Free":
            st.caption("Saving as Free will clear the vehicle number and owner.")

        with st.form(f"update_slot_form_{selected_id}"):
            vehicle_col, owner_col = st.columns(2)
            vehicle_number = vehicle_col.text_input(
                "Vehicle number",
                value=slot["vehicle_number"] or "",
                disabled=selected_status == "Free",
                key=f"update_vehicle_{selected_id}",
            )
            owner_name = owner_col.text_input(
                "Owner name",
                value=slot["owner_name"] or "",
                disabled=selected_status == "Free",
                key=f"update_owner_{selected_id}",
            )
            slot_zone = st.text_input(
                "Parking zone",
                value=slot["slot_zone"],
                key=f"update_zone_{selected_id}",
            )
            submitted = st.form_submit_button(
                "Save changes",
                type="primary",
                width="stretch",
            )

    if submitted:
        payload = {
            "vehicle_number": (
                vehicle_number if selected_status == "Occupied" else None
            ),
            "owner_name": owner_name if selected_status == "Occupied" else None,
            "slot_zone": slot_zone,
            "status": selected_status,
        }
        try:
            _api_request("PUT", f"/slots/{selected_id}", json=payload)
        except APIError as exc:
            _show_api_error(exc)
        else:
            _flash_success(f"Parking slot #{selected_id} was updated.")


def _delete_slot_page(slots: list[dict[str, Any]]) -> None:
    with st.container(border=True):
        st.markdown(
            _form_intro(
                "Remove a parking space",
                "Review the selected record carefully. This action cannot be undone.",
            ),
            unsafe_allow_html=True,
        )
        slot_by_id = {int(slot["slot_id"]): slot for slot in slots}
        selected_id = st.selectbox(
            "Select a slot to delete",
            options=list(slot_by_id),
            format_func=lambda slot_id: (
                f"#{slot_id} · {slot_by_id[slot_id]['slot_zone']} · "
                f"{slot_by_id[slot_id]['status']}"
            ),
        )
        slot = slot_by_id[selected_id]
        st.warning(
            f"Selected slot #{selected_id}: {slot['status']} in zone "
            f"{slot['slot_zone']}."
        )
        with st.form(f"delete_slot_form_{selected_id}"):
            confirmed = st.checkbox(
                "I understand this action cannot be undone.",
                key=f"confirm_delete_{selected_id}",
            )
            submitted = st.form_submit_button(
                "Delete slot",
                type="primary",
                width="stretch",
            )

    if submitted:
        if not confirmed:
            st.error("Confirm the deletion before continuing.")
            return
        try:
            _api_request("DELETE", f"/slots/{selected_id}")
        except APIError as exc:
            _show_api_error(exc)
        else:
            _flash_success(f"Parking slot #{selected_id} was deleted.")


def _occupancy_summary_page() -> None:
    _page_heading(
        "Occupancy analytics",
        "A closer look at demand and availability across your campus.",
        icon="analytics",
    )
    try:
        zones = _fetch_zone_summary()
    except APIError as exc:
        _show_api_error(exc)
        return
    if not zones:
        st.info("No zone occupancy data is available yet.")
        return

    occupied = sum(int(zone["occupied_slots"]) for zone in zones)
    free = sum(int(zone["free_slots"]) for zone in zones)
    capacity = occupied + free
    utilization = occupied / capacity if capacity else 0
    stats = "".join(
        [
            _stat_card(
                "Occupied spaces",
                occupied,
                f"{utilization:.0%} of total capacity",
                "occupied",
                "violet",
            ),
            _stat_card(
                "Spaces available",
                free,
                "Open for incoming vehicles",
                "available",
                "mint",
            ),
            _stat_card(
                "Total capacity",
                capacity,
                f"Across {len(zones)} parking zones",
                "parking",
                "blue",
            ),
        ]
    )
    st.markdown(
        f'<div class="stat-grid stat-grid-three">{stats}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        _section_heading(
            "Campus capacity",
            "A live breakdown of occupied and free spaces.",
        ),
        unsafe_allow_html=True,
    )
    _occupancy_panel(zones)
    st.markdown(
        _section_heading(
            "Zone details",
            "Utilization and remaining capacity by area.",
        ),
        unsafe_allow_html=True,
    )
    _zone_cards(zones)


PAGES = {
    "Dashboard": _dashboard,
    "Add Slot": _add_slot_page,
    "View Slots": _view_slots_page,
    "Analytics": _occupancy_summary_page,
}

NAV_ICONS = {
    "Dashboard": ":material/space_dashboard:",
    "Add Slot": ":material/add_circle:",
    "View Slots": ":material/local_parking:",
    "Analytics": ":material/monitoring:",
}


def main() -> None:
    selected_page = st.session_state.get("active_page", "Dashboard")
    if selected_page not in PAGES:
        selected_page = "Dashboard"

    with st.sidebar:
        st.markdown(
            '<div class="brand"><div class="brand-mark">'
            f'{_icon_svg("parking")}</div><div>'
            '<div class="brand-name">Parkside</div>'
            '<div class="brand-subtitle">Campus mobility</div>'
            "</div></div>",
            unsafe_allow_html=True,
        )
        st.markdown('<div class="sidebar-label">Workspace</div>', unsafe_allow_html=True)
        for page_name, icon in NAV_ICONS.items():
            if st.button(
                page_name,
                key=f"navigation_{page_name.lower().replace(' ', '_')}",
                icon=icon,
                type="primary" if page_name == selected_page else "secondary",
                width="stretch",
            ):
                st.session_state["active_page"] = page_name
                st.rerun()
        st.divider()
        st.markdown(
            '<div class="sidebar-footer"><strong>Connected service</strong>'
            f"{escape(API_BASE_URL)}</div>",
            unsafe_allow_html=True,
        )

    _show_flash_message()
    PAGES[selected_page]()


main()