import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils import render_sidebar, cols_metric, section, plotly_cfg

st.set_page_config(
    page_title="Tendances temporelles", page_icon="📈",
    layout="wide", initial_sidebar_state="expanded",
)
df = render_sidebar()

MONTH_ORDER = [
    "January","February","March","April","May","June",
    "July","August","September","October","November","December",
]

MONTH_FR = {
    "January": "Janvier", "February": "Février", "March": "Mars",
    "April": "Avril", "May": "Mai", "June": "Juin",
    "July": "Juillet", "August": "Août", "September": "Septembre",
    "October": "Octobre", "November": "Novembre", "December": "Décembre",
}

try:
    st.title("📈 Tendances & Évolutions temporelles")
    st.caption("Volumes d'admissions, revenus et tendances cliniques dans le temps.")

    # ── KPIs ──────────────────────────────────────────────────────────────────
    section("Vue temporelle")
    peak_year  = df["Admission Year"].value_counts().index[0]
    peak_cnt   = df["Admission Year"].value_counts().iloc[0]
    peak_month = df["Month Name"].value_counts().index[0]
    span_days  = (df["Date of Admission"].max() - df["Date of Admission"].min()).days
    cols_metric([
        ("Plage de dates",    f"{df['Date of Admission'].dt.year.min()}–{df['Date of Admission'].dt.year.max()}"),
        ("Année record",      str(peak_year), f"{peak_cnt:,} admissions"),
        ("Mois record",       MONTH_FR.get(peak_month, peak_month)[:4]),
        ("Durée totale",      f"{span_days:,} jours"),
    ])

    # ── Filtre années ─────────────────────────────────────────────────────────
    sel_years = st.multiselect(
        "Filtrer les années", sorted(df["Admission Year"].unique()),
        default=sorted(df["Admission Year"].unique()),
        key="tt_years",
    )
    fdf = df[df["Admission Year"].isin(sel_years)] if sel_years else df.copy()

    # ── Tendances annuelles ───────────────────────────────────────────────────
    section("Tendances annuelles")
    yearly = fdf.groupby("Admission Year").agg(
        Admissions=("Name", "count"),
        Revenue=("Billing Amount", "sum"),
        Avg_LOS=("Length of Stay", "mean"),
    ).reset_index()

    c1, c2 = st.columns(2)
    with c1:
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(
            go.Bar(x=yearly["Admission Year"], y=yearly["Admissions"],
                   name="Admissions", marker_color="#93c5fd"),
            secondary_y=False,
        )
        fig.add_trace(
            go.Scatter(x=yearly["Admission Year"], y=yearly["Revenue"],
                       name="Revenus ($)", mode="lines+markers",
                       line=dict(color="#2563eb", width=3), marker=dict(size=8)),
            secondary_y=True,
        )
        fig.update_layout(
            title_text="<b>Admissions & Revenus par année</b>",
            **{k: v for k, v in plotly_cfg().items() if k != "template"},
            template="streamlit",
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig, use_container_width=True, key="tt_yr")

    with c2:
        fig = px.line(
            yearly, x="Admission Year", y="Avg_LOS", markers=True,
            title="<b>Durée de séjour moy. par année</b>",
            labels={"Avg_LOS": "Jours"},
        )
        fig.update_traces(line=dict(color="#2563eb", width=3), marker=dict(size=10))
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="tt_los_yr")

    # ── Tendances mensuelles ──────────────────────────────────────────────────
    section("Tendances mensuelles & saisonnières")
    c1, c2 = st.columns(2)
    with c1:
        monthly = fdf.groupby(["Admission Year", "Month Name"]).size().reset_index(name="Admissions")
        monthly["Month Name"] = pd.Categorical(monthly["Month Name"], categories=MONTH_ORDER, ordered=True)
        monthly = monthly.sort_values(["Admission Year", "Month Name"])
        monthly["Mois"] = monthly["Month Name"].map(MONTH_FR)
        fig = px.line(
            monthly, x="Mois", y="Admissions", color="Admission Year",
            markers=True, title="<b>Admissions mensuelles par année</b>",
        )
        fig.update_layout(**{**plotly_cfg(), "xaxis_title": ""})
        st.plotly_chart(fig, use_container_width=True, key="tt_monthly")

    with c2:
        mon_rev = fdf.groupby("Month Name")["Billing Amount"].sum().reset_index()
        mon_rev["Month Name"] = pd.Categorical(mon_rev["Month Name"], categories=MONTH_ORDER, ordered=True)
        mon_rev = mon_rev.sort_values("Month Name")
        mon_rev["Mois"] = mon_rev["Month Name"].map(MONTH_FR)
        fig = px.bar(
            mon_rev, x="Mois", y="Billing Amount",
            color_discrete_sequence=["#2563eb"],
            title="<b>Revenus totaux par mois</b>", text="Billing Amount",
        )
        fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", showlegend=False)
        fig.update_layout(**{**plotly_cfg(), "xaxis_title": ""})
        st.plotly_chart(fig, use_container_width=True, key="tt_monthly_rev")

    # ── Tendances par pathologie ───────────────────────────────────────────────
    section("Évolution des pathologies dans le temps")
    c1, c2 = st.columns(2)
    with c1:
        ct = fdf.groupby(["Admission Year", "Medical Condition"]).size().reset_index(name="Nombre")
        fig = px.line(
            ct, x="Admission Year", y="Nombre", color="Medical Condition",
            markers=True, title="<b>Tendances des pathologies par année</b>",
        )
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="tt_cond_yr")

    with c2:
        qdf = fdf.groupby(["Admission Year", "Quarter"]).size().reset_index(name="Nombre")
        fig = px.bar(
            qdf, x="Quarter", y="Nombre", color="Admission Year",
            color_discrete_sequence=px.colors.sequential.Blues_r,
            barmode="group", title="<b>Admissions trimestrielles par année</b>",
        )
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="tt_quarterly")

    # ── Tendances de facturation ──────────────────────────────────────────────
    section("Évolution de la facturation")
    yr_b = (
        fdf.groupby("Admission Year")["Billing Amount"]
        .agg(Moyenne="mean", Médiane="median")
        .round(0)
        .reset_index()
    )
    fig = px.line(
        yr_b, x="Admission Year", y=["Moyenne", "Médiane"],
        markers=True, title="<b>Facturation moyenne & médiane par année</b>",
        color_discrete_sequence=["#2563eb", "#64748b"],
    )
    fig.update_layout(**{**plotly_cfg(), "legend_title_text": ""})
    st.plotly_chart(fig, use_container_width=True, key="tt_bill_yr")

except Exception as e:
    st.error(f"Erreur : {e}")
