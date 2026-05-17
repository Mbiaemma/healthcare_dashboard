import streamlit as st
import pandas as pd
import plotly.express as px
from utils import render_sidebar, cols_metric, section, plotly_cfg

st.set_page_config(
    page_title="Insights cliniques", page_icon="🏥",
    layout="wide", initial_sidebar_state="expanded",
)
df = render_sidebar()

try:
    st.title("🏥 Insights cliniques")
    st.caption("Analyse des pathologies, schémas de traitement et indicateurs cliniques.")

    # ── KPIs ──────────────────────────────────────────────────────────────────
    section("Vue clinique")
    normal_pct = (df["Test Results"] == "Normal").mean()   * 100
    abnorm_pct = (df["Test Results"] == "Abnormal").mean() * 100
    cols_metric([
        ("Pathologies suivies",      str(df["Medical Condition"].nunique())),
        ("Médicaments suivis",       str(df["Medication"].nunique())),
        ("Durée de séjour moy.",     f"{df['Length of Stay'].mean():.1f} j"),
        ("Résultats normaux",        f"{normal_pct:.1f}%", "", "#22c55e"),
        ("Résultats anormaux",       f"{abnorm_pct:.1f}%", "", "#ef4444"),
    ])

    # ── Pathologies ───────────────────────────────────────────────────────────
    section("Pathologies médicales")
    c1, c2 = st.columns(2)
    with c1:
        cnt = df["Medical Condition"].value_counts().reset_index()
        cnt.columns = ["Pathologie", "Nombre"]
        fig = px.bar(
            cnt, x="Pathologie", y="Nombre", color="Pathologie",
            color_discrete_sequence=px.colors.sequential.Blues_r,
            title="<b>Prévalence des pathologies</b>", text="Nombre",
        )
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="cli_cond")

    with c2:
        ca = pd.crosstab(df["Age Group"], df["Medical Condition"])
        fig = px.imshow(
            ca, text_auto=True, aspect="auto",
            color_continuous_scale="Blues",
            title="<b>Pathologies × Tranche d'âge (carte thermique)</b>",
        )
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="cli_heat")

    # ── Résultats d'analyses ──────────────────────────────────────────────────
    section("Résultats d'analyses")
    t1, t2, t3 = st.tabs(["Par pathologie", "Par type d'admission", "Par médicament"])
    color_map = {"Normal": "#22c55e", "Abnormal": "#ef4444", "Inconclusive": "#f59e0b"}

    with t1:
        c1, c2 = st.columns(2)
        with c1:
            rc = pd.crosstab(df["Medical Condition"], df["Test Results"], normalize="index") * 100
            fig = px.bar(
                rc, barmode="group",
                color_discrete_sequence=["#2563eb", "#f59e0b", "#22c55e"],
                title="<b>Résultats d'analyses par pathologie (%)</b>",
            )
            fig.update_layout(**{**plotly_cfg(), "legend_title_text": ""})
            st.plotly_chart(fig, use_container_width=True, key="cli_rc")
        with c2:
            res = df["Test Results"].value_counts().reset_index()
            res.columns = ["Résultat", "Nombre"]
            fig = px.pie(
                res, values="Nombre", names="Résultat", color="Résultat",
                color_discrete_map=color_map,
                title="<b>Résultats d'analyses globaux</b>", hole=0.52,
            )
            fig.update_traces(textinfo="percent+label", textfont_size=12)
            fig.update_layout(**plotly_cfg())
            st.plotly_chart(fig, use_container_width=True, key="cli_pie")

    with t2:
        ra = pd.crosstab(df["Admission Type"], df["Test Results"], normalize="index") * 100
        fig = px.bar(
            ra, barmode="group",
            color_discrete_sequence=["#2563eb", "#f59e0b", "#22c55e"],
            title="<b>Résultats d'analyses par type d'admission (%)</b>",
        )
        fig.update_layout(**{**plotly_cfg(), "legend_title_text": ""})
        st.plotly_chart(fig, use_container_width=True, key="cli_radm")

    with t3:
        rm = pd.crosstab(df["Medication"], df["Test Results"], normalize="index") * 100
        fig = px.bar(
            rm, barmode="group",
            color_discrete_sequence=["#2563eb", "#f59e0b", "#22c55e"],
            title="<b>Résultats d'analyses par médicament (%)</b>",
        )
        fig.update_layout(**{**plotly_cfg(), "legend_title_text": ""})
        st.plotly_chart(fig, use_container_width=True, key="cli_rmed")

    # ── Médicaments & Durée de séjour ─────────────────────────────────────────
    section("Médicaments & Durée de séjour")
    c1, c2 = st.columns(2)
    with c1:
        med = df["Medication"].value_counts().reset_index()
        med.columns = ["Médicament", "Prescriptions"]
        fig = px.bar(
            med, x="Médicament", y="Prescriptions", color="Médicament",
            color_discrete_sequence=px.colors.sequential.Blues_r,
            title="<b>Fréquence des prescriptions</b>", text="Prescriptions",
        )
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="cli_med")
    with c2:
        los = df.groupby("Medical Condition")["Length of Stay"].mean().round(1).reset_index()
        los.columns = ["Pathologie", "Séjour moy."]
        los = los.sort_values("Séjour moy.")
        fig = px.bar(
            los, y="Pathologie", x="Séjour moy.", orientation="h",
            color="Séjour moy.", color_continuous_scale="Blues",
            title="<b>Durée de séjour moy. par pathologie</b>", text="Séjour moy.",
        )
        fig.update_traces(texttemplate="%{text:.1f} j", textposition="outside", showlegend=False)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="cli_los")

except Exception as e:
    st.error(f"Erreur : {e}")
