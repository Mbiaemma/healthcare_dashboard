"""
utils.py — HealthPulse shared utilities (clean edition)
  • render_sidebar()  : unified nav + filters → returns filtered DataFrame
  • plotly_cfg()      : common Plotly layout kwargs
  • card / section / insight : HTML helpers
  • load_data()       : cached data loader
"""

import streamlit as st
import pandas as pd

# ─── CSS ──────────────────────────────────────────────────────────────────────

_SHARED = """
#MainMenu          { visibility: hidden; }
footer             { visibility: hidden; }
[data-testid="stDecoration"]   { display: none; }
[data-testid="stStatusWidget"] { visibility: hidden; }

[data-testid="stSidebarNavItems"] a[aria-current="page"] {
    font-weight: 700;
    border-left: 3px solid #2563eb;
    padding-left: 11px;
}

.hp-section {
    font-size: 1.05rem; font-weight: 700;
    margin: 24px 0 12px;
    padding-bottom: 8px;
    border-bottom: 2px solid rgba(148,163,184,0.3);
}

.hp-card {
    background: var(--background-color, #fff);
    border-radius: 14px; padding: 18px 16px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
    border: 1px solid rgba(148,163,184,0.25);
    text-align: center; height: 100%;
}
.hp-val  { font-size: 1.9rem; font-weight: 800; line-height: 1.2; }
.hp-lbl  { font-size: 0.75rem; font-weight: 600;
           text-transform: uppercase; letter-spacing: .07em; margin-top: 5px;
           opacity: 0.65; }
.hp-sub  { font-size: 0.78rem; color: #2563eb; margin-top: 3px; }
.hp-insight {
    border-radius: 10px; padding: 14px 16px;
    border-left: 3px solid #2563eb; margin: 6px 0;
    font-size: 0.88rem;
    background: rgba(37,99,235,0.06);
}

.stTabs [data-baseweb="tab-list"] { gap: 5px; }
.stTabs [data-baseweb="tab"] {
    padding: 7px 16px; border-radius: 8px 8px 0 0;
    font-weight: 600; font-size: 0.82rem;
}
.stTabs [aria-selected="true"] {
    background-color: #2563eb !important; color: #fff !important;
}
"""


def inject_theme():
    st.markdown(f"<style>{_SHARED}</style>", unsafe_allow_html=True)


# ─── HELPERS ──────────────────────────────────────────────────────────────────

def plotly_cfg(sub: str | None = None) -> dict:
    d = dict(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(size=11),
        title_font_size=14,
        title_x=0.5,
        template="streamlit",
        margin=dict(l=8, r=8, t=44, b=8),
        showlegend=True,
    )
    if sub:
        d["title_text"] = f"<b>{sub}</b>"
    return d


def card(label: str, value: str, sub: str = "", color: str = "") -> str:
    col_style = f"color:{color};" if color else ""
    sub_html = f"<div class='hp-sub'>{sub}</div>" if sub else ""
    return (
        f"<div class='hp-card'>"
        f"<div class='hp-val' style='{col_style}'>{value}</div>"
        f"<div class='hp-lbl'>{label}</div>{sub_html}"
        f"</div>"
    )


def section(text: str):
    st.markdown(f"<div class='hp-section'>{text}</div>", unsafe_allow_html=True)


def insight(text: str):
    st.markdown(f"<div class='hp-insight'>{text}</div>", unsafe_allow_html=True)


def cols_metric(specs: list[tuple]):
    """Render a row of metric cards. specs = [(label, value, sub?, color?), ...]"""
    cols = st.columns(len(specs))
    for col, spec in zip(cols, specs):
        label, value = spec[0], spec[1]
        sub   = spec[2] if len(spec) > 2 else ""
        color = spec[3] if len(spec) > 3 else ""
        col.markdown(card(label, value, sub, color), unsafe_allow_html=True)


# ─── DATA ─────────────────────────────────────────────────────────────────────

MONTH_ORDER = [
    "January","February","March","April","May","June",
    "July","August","September","October","November","December",
]

@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv("clean_health_care_dataset.csv")

    # Parse dates
    df["Date of Admission"] = pd.to_datetime(df["Date of Admission"])
    df["Discharge Date"]    = pd.to_datetime(df["Discharge Date"])

    # Normalise name casing
    df["Name"] = df["Name"].str.title()

    # Re-use pre-computed columns when present, derive otherwise
    if "Length of Stay (days)" in df.columns:
        df["Length of Stay"] = df["Length of Stay (days)"]
    else:
        df["Length of Stay"] = (df["Discharge Date"] - df["Date of Admission"]).dt.days

    if "Admission Year" not in df.columns:
        df["Admission Year"] = df["Date of Admission"].dt.year

    if "Age Group" not in df.columns:
        df["Age Group"] = pd.cut(
            df["Age"],
            bins=[0, 18, 30, 45, 60, 75, 100],
            labels=["0-18", "19-30", "31-45", "46-60", "61-75", "76+"],
        )

    # Derived temporal helpers
    df["Month Name"] = df["Date of Admission"].dt.month_name()
    df["Quarter"]    = df["Date of Admission"].dt.quarter
    df["Day of Week"] = df["Date of Admission"].dt.day_name()
    df["YearMonth"]  = df["Date of Admission"].dt.to_period("M").astype(str)

    # Billing categories
    df["Billing Category"] = pd.cut(
        df["Billing Amount"],
        bins=[-float("inf"), 0, 15_000, 30_000, 45_000, float("inf")],
        labels=["Negative", "< $15K", "$15–30K", "$30–45K", "> $45K"],
    )

    return df


# ─── SIDEBAR ──────────────────────────────────────────────────────────────────

def render_sidebar() -> pd.DataFrame:
    """Render unified sidebar (global filters). Returns filtered df."""
    inject_theme()
    df = load_data()

    with st.sidebar:
        st.markdown("## 🏥 HealthPulse")
        st.caption("Tableau de bord analytique de santé")
        st.divider()

        st.markdown("**Filtres globaux**")
        f_gender = st.multiselect("Genre",            sorted(df["Gender"].unique()),             key="sb_gender")
        f_cond   = st.multiselect("Pathologie",       sorted(df["Medical Condition"].unique()),  key="sb_cond")
        f_adm    = st.multiselect("Type d'admission", sorted(df["Admission Type"].unique()),     key="sb_adm")
        f_ins    = st.multiselect("Assurance",        sorted(df["Insurance Provider"].unique()), key="sb_ins")
        age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
        age_rng  = st.slider("Tranche d'âge", age_min, age_max, (age_min, age_max), key="sb_age")

    # Apply filters
    mask = pd.Series(True, index=df.index)
    if f_gender: mask &= df["Gender"].isin(f_gender)
    if f_cond:   mask &= df["Medical Condition"].isin(f_cond)
    if f_adm:    mask &= df["Admission Type"].isin(f_adm)
    if f_ins:    mask &= df["Insurance Provider"].isin(f_ins)
    mask &= df["Age"].between(age_rng[0], age_rng[1])
    fdf = df[mask].copy()

    with st.sidebar:
        st.divider()
        st.caption(f"**{len(fdf):,}** / {len(df):,} enregistrements ({len(fdf)/len(df)*100:.0f}%)")

    return fdf
