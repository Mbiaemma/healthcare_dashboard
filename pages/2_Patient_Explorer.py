import streamlit as st
import pandas as pd
import plotly.express as px
from utils import render_sidebar, cols_metric, section, plotly_cfg

st.set_page_config(
    page_title="Explorateur patients", page_icon="👥",
    layout="wide", initial_sidebar_state="expanded",
)
df = render_sidebar()

try:
    st.title("👥 Explorateur de patients")
    st.caption("Recherchez et filtrez les dossiers individuels. Les filtres globaux du panneau latéral sont déjà appliqués.")

    # ── Recherche locale ──────────────────────────────────────────────────────
    section("Affiner les résultats")
    c1, c2, c3 = st.columns(3)
    search   = c1.text_input("Rechercher par nom", placeholder="Saisir un nom…")
    f_blood  = c2.multiselect("Groupe sanguin",    sorted(df["Blood Type"].unique()))
    f_result = c3.multiselect("Résultats d'analyse", sorted(df["Test Results"].unique()))

    fdf = df.copy()
    if search:   fdf = fdf[fdf["Name"].str.contains(search, case=False, na=False)]
    if f_blood:  fdf = fdf[fdf["Blood Type"].isin(f_blood)]
    if f_result: fdf = fdf[fdf["Test Results"].isin(f_result)]

    st.caption(f"Affichage de **{len(fdf):,}** patients sur {len(df):,} filtrés.")

    display_cols = [
        "Name", "Age", "Gender", "Blood Type", "Medical Condition",
        "Admission Type", "Date of Admission", "Discharge Date", "Length of Stay",
        "Billing Amount", "Insurance Provider", "Test Results", "Medication",
    ]
    st.dataframe(fdf[display_cols], use_container_width=True, height=350)

    # ── Démographie ───────────────────────────────────────────────────────────
    section("Démographie")
    cols_metric([
        ("Patients affichés",    f"{len(fdf):,}"),
        ("Âge moyen",           f"{fdf['Age'].mean():.0f} ans"),
        ("Facturation moyenne",  f"${fdf['Billing Amount'].mean():,.0f}"),
        ("Durée de séjour moy.", f"{fdf['Length of Stay'].mean():.1f} j"),
    ])

    c1, c2 = st.columns(2)
    with c1:
        age_cnt = fdf["Age Group"].value_counts().sort_index().reset_index()
        age_cnt.columns = ["Tranche d'âge", "Nombre"]
        fig = px.bar(
            age_cnt, x="Tranche d'âge", y="Nombre", color="Tranche d'âge",
            color_discrete_sequence=px.colors.sequential.Blues_r,
            title="<b>Patients par tranche d'âge</b>", text="Nombre",
        )
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="pe_age")

    with c2:
        cg = pd.crosstab(fdf["Medical Condition"], fdf["Gender"]).reset_index()
        gender_cols = [c for c in cg.columns if c != "Medical Condition"]
        fig = px.bar(
            cg, x="Medical Condition", y=gender_cols,
            barmode="group",
            color_discrete_sequence=["#64748b", "#2563eb"],
            title="<b>Pathologies par genre</b>",
        )
        fig.update_layout(**{**plotly_cfg(), "legend_title_text": ""})
        st.plotly_chart(fig, use_container_width=True, key="pe_gender")

    c1, c2 = st.columns(2)
    with c1:
        bt = fdf["Blood Type"].value_counts().reset_index()
        bt.columns = ["Groupe sanguin", "Nombre"]
        fig = px.pie(
            bt, values="Nombre", names="Groupe sanguin", hole=0.52,
            color_discrete_sequence=px.colors.sequential.Blues_r,
            title="<b>Distribution des groupes sanguins</b>",
        )
        fig.update_traces(textinfo="percent+label", textfont_size=11)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="pe_blood")

    with c2:
        ins = fdf["Insurance Provider"].value_counts().reset_index()
        ins.columns = ["Assureur", "Nombre"]
        fig = px.bar(
            ins, y="Assureur", x="Nombre", orientation="h",
            color="Assureur",
            color_discrete_sequence=px.colors.sequential.Blues_r,
            title="<b>Couverture d'assurance</b>", text="Nombre",
        )
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="pe_ins")

except Exception as e:
    st.error(f"Erreur : {e}")
