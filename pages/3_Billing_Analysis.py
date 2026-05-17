import streamlit as st
import pandas as pd
import plotly.express as px
from utils import render_sidebar, cols_metric, section, plotly_cfg

st.set_page_config(
    page_title="Analyse financière", page_icon="💰",
    layout="wide", initial_sidebar_state="expanded",
)
df = render_sidebar()

try:
    st.title("💰 Analyse de la facturation & finances")
    st.caption("Décomposition des revenus, couverture d'assurance et distributions de facturation.")

    # ── KPIs ──────────────────────────────────────────────────────────────────
    section("Vue financière")
    cols_metric([
        ("Revenus totaux",       f"${df['Billing Amount'].sum()/1e6:.1f}M"),
        ("Facturation moyenne",  f"${df['Billing Amount'].mean():,.0f}"),
        ("Facturation médiane",  f"${df['Billing Amount'].median():,.0f}"),
        ("Écart-type",           f"${df['Billing Amount'].std():,.0f}"),
    ])

    # ── Décomposition ─────────────────────────────────────────────────────────
    section("Décomposition de la facturation")
    t1, t2, t3, t4 = st.tabs([
        "Par pathologie", "Par assureur", "Par type d'admission", "Par démographie"
    ])

    with t1:
        c1, c2 = st.columns(2)
        with c1:
            bc = df.groupby("Medical Condition")["Billing Amount"].sum().reset_index()
            bc.columns = ["Pathologie", "Total"]
            bc = bc.sort_values("Total")
            fig = px.bar(
                bc, y="Pathologie", x="Total", orientation="h",
                color="Total", color_continuous_scale="Blues",
                title="<b>Revenus totaux par pathologie</b>", text="Total",
            )
            fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", showlegend=False)
            fig.update_layout(**{**plotly_cfg(), "showlegend": False})
            st.plotly_chart(fig, use_container_width=True, key="bill_cond_bar")
        with c2:
            fig = px.box(
                df, x="Medical Condition", y="Billing Amount",
                color="Medical Condition",
                color_discrete_sequence=px.colors.sequential.Blues_r,
                title="<b>Distribution de la facturation par pathologie</b>",
            )
            fig.update_layout(**{**plotly_cfg(), "showlegend": False})
            st.plotly_chart(fig, use_container_width=True, key="bill_cond_box")

    with t2:
        c1, c2 = st.columns(2)
        with c1:
            bi = df.groupby("Insurance Provider")["Billing Amount"].agg(["sum", "mean"]).reset_index()
            bi.columns = ["Assureur", "Total", "Moyenne"]
            fig = px.bar(
                bi, x="Assureur", y="Total", color="Assureur",
                color_discrete_sequence=px.colors.sequential.Blues_r,
                title="<b>Revenus par assureur</b>", text="Total",
            )
            fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", showlegend=False)
            fig.update_layout(**plotly_cfg())
            st.plotly_chart(fig, use_container_width=True, key="bill_ins_bar")
        with c2:
            fig = px.box(
                df, x="Insurance Provider", y="Billing Amount",
                color="Insurance Provider",
                color_discrete_sequence=px.colors.sequential.Blues_r,
                title="<b>Dispersion de la facturation par assureur</b>",
            )
            fig.update_layout(**{**plotly_cfg(), "showlegend": False})
            st.plotly_chart(fig, use_container_width=True, key="bill_ins_box")

    with t3:
        c1, c2 = st.columns(2)
        with c1:
            ba = df.groupby("Admission Type")["Billing Amount"].agg(["sum", "mean"]).reset_index()
            ba.columns = ["Type", "Total", "Moyenne"]
            fig = px.bar(
                ba, x="Type", y="Total", color="Type",
                color_discrete_sequence=["#1e3a5f", "#2563eb", "#60a5fa"],
                title="<b>Revenus par type d'admission</b>", text="Total",
            )
            fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", showlegend=False)
            fig.update_layout(**plotly_cfg())
            st.plotly_chart(fig, use_container_width=True, key="bill_adm_bar")
        with c2:
            fig = px.box(
                df, x="Admission Type", y="Billing Amount",
                color="Admission Type",
                color_discrete_sequence=["#1e3a5f", "#2563eb", "#60a5fa"],
                title="<b>Dispersion de la facturation par admission</b>",
            )
            fig.update_layout(**{**plotly_cfg(), "showlegend": False})
            st.plotly_chart(fig, use_container_width=True, key="bill_adm_box")

    with t4:
        c1, c2 = st.columns(2)
        with c1:
            bg = df.groupby("Gender")["Billing Amount"].sum().reset_index()
            bg.columns = ["Genre", "Total"]
            fig = px.bar(
                bg, x="Genre", y="Total", color="Genre",
                color_discrete_sequence=["#64748b", "#2563eb"],
                title="<b>Revenus par genre</b>", text="Total",
            )
            fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", showlegend=False)
            fig.update_layout(**plotly_cfg())
            st.plotly_chart(fig, use_container_width=True, key="bill_gen")
        with c2:
            bag = df.groupby("Age Group")["Billing Amount"].sum().reset_index()
            bag.columns = ["Tranche d'âge", "Total"]
            fig = px.bar(
                bag, x="Tranche d'âge", y="Total", color="Tranche d'âge",
                color_discrete_sequence=px.colors.sequential.Blues_r,
                title="<b>Revenus par tranche d'âge</b>", text="Total",
            )
            fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", showlegend=False)
            fig.update_layout(**plotly_cfg())
            st.plotly_chart(fig, use_container_width=True, key="bill_age")

    # ── Catégories ────────────────────────────────────────────────────────────
    section("Catégories de facturation")
    c1, c2 = st.columns(2)
    with c1:
        cat = df["Billing Category"].value_counts().reset_index()
        cat.columns = ["Catégorie", "Nombre"]
        fig = px.bar(
            cat, x="Catégorie", y="Nombre", color="Catégorie",
            color_discrete_sequence=["#ef4444","#93c5fd","#60a5fa","#2563eb","#1e3a5f"],
            title="<b>Patients par catégorie de facturation</b>", text="Nombre",
        )
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="bill_cat")
    with c2:
        fig = px.sunburst(
            df, path=["Billing Category", "Medical Condition"],
            values="Billing Amount", color="Billing Category",
            color_discrete_sequence=["#ef4444","#93c5fd","#60a5fa","#2563eb","#1e3a5f"],
            title="<b>Catégories × Pathologie</b>",
        )
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="bill_sun")

    # ── Export ────────────────────────────────────────────────────────────────
    section("Export du résumé")
    summary = df.groupby(["Medical Condition", "Insurance Provider"]).agg(
        Total=("Billing Amount", "sum"),
        Moyenne=("Billing Amount", "mean"),
        Médiane=("Billing Amount", "median"),
        Patients=("Billing Amount", "count"),
        Séjour_moy=("Length of Stay", "mean"),
    ).round(2).reset_index()
    st.dataframe(summary, use_container_width=True, height=300)
    st.download_button(
        "⬇ Télécharger le résumé CSV", summary.to_csv(index=False),
        "billing_summary.csv", "text/csv",
    )

except Exception as e:
    st.error(f"Erreur : {e}")
