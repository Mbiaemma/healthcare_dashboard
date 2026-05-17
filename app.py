import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils import render_sidebar, cols_metric, section, insight, plotly_cfg

st.set_page_config(
    page_title="HealthPulse",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

df = render_sidebar()

try:
    st.title("🏥 HealthPulse — Vue d'ensemble")
    st.caption("Tableau de bord analytique de santé · utilisez les filtres du panneau latéral pour affiner le jeu de données.")

    # ── KPIs ──────────────────────────────────────────────────────────────────
    section("Indicateurs clés")
    from utils import load_data
    total = len(load_data())

    cols_metric([
        ("Total patients",         f"{len(df):,}",
         f"{len(df)/total*100:.1f}% du jeu de données"),
        ("Facturation moyenne",    f"${df['Billing Amount'].mean()/1_000:.1f}K",
         f"médiane ${df['Billing Amount'].median():,.0f}"),
        ("Durée de séjour moy.",   f"{df['Length of Stay'].mean():.1f} j",
         f"max {df['Length of Stay'].max()} j"),
        ("Âge moyen des patients", f"{df['Age'].mean():.0f} ans",
         f"plage {df['Age'].min()}–{df['Age'].max()}"),
    ])

    # ── Charts ────────────────────────────────────────────────────────────────
    section("Démographie & Admissions")
    c1, c2 = st.columns(2)

    with c1:
        cnt = df["Medical Condition"].value_counts().reset_index()
        cnt.columns = ["Pathologie", "Nombre"]
        fig = px.bar(
            cnt, x="Pathologie", y="Nombre", color="Pathologie",
            color_discrete_sequence=px.colors.sequential.Blues_r,
            text="Nombre", title="<b>Patients par pathologie</b>",
        )
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="ov_cond")

    with c2:
        adm = df["Admission Type"].value_counts().reset_index()
        adm.columns = ["Type", "Nombre"]
        fig = px.pie(
            adm, values="Nombre", names="Type", hole=0.52,
            color_discrete_sequence=["#2563eb", "#64748b", "#93c5fd"],
            title="<b>Répartition des types d'admission</b>",
        )
        fig.update_traces(textinfo="percent+label", textfont_size=12)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="ov_adm")

    section("Facturation & Tendances")
    c1, c2 = st.columns(2)

    with c1:
        fig = px.box(
            df, x="Medical Condition", y="Billing Amount",
            color="Medical Condition",
            color_discrete_sequence=px.colors.sequential.Blues_r,
            title="<b>Distribution de la facturation par pathologie</b>",
        )
        fig.update_layout(**{**plotly_cfg(), "showlegend": False})
        st.plotly_chart(fig, use_container_width=True, key="ov_bill")

    with c2:
        MONTH_ORDER = [
            "January","February","March","April","May","June",
            "July","August","September","October","November","December",
        ]
        monthly = (
            df.groupby(["Admission Year", "Month Name"])
            .size()
            .reset_index(name="Admissions")
        )
        monthly["Month Name"] = pd.Categorical(
            monthly["Month Name"], categories=MONTH_ORDER, ordered=True
        )
        monthly = monthly.sort_values(["Admission Year", "Month Name"])
        fig = px.line(
            monthly, x="Month Name", y="Admissions",
            color="Admission Year", markers=True,
            title="<b>Tendance mensuelle des admissions</b>",
        )
        fig.update_layout(**{**plotly_cfg(), "xaxis_title": ""})
        st.plotly_chart(fig, use_container_width=True, key="ov_trend")

    # ── Gender & Insurance ────────────────────────────────────────────────────
    section("Profil des patients")
    c1, c2, c3 = st.columns(3)

    with c1:
        gc = df["Gender"].value_counts().reset_index()
        gc.columns = ["Genre", "Nombre"]
        fig = px.pie(
            gc, values="Nombre", names="Genre", hole=0.52,
            color_discrete_sequence=["#2563eb", "#64748b"],
            title="<b>Répartition par genre</b>",
        )
        fig.update_traces(textinfo="percent+label")
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="ov_gen")

    with c2:
        ag = (
            df["Age Group"].value_counts()
            .sort_index()
            .reset_index()
        )
        ag.columns = ["Tranche d'âge", "Nombre"]
        fig = px.bar(
            ag, x="Tranche d'âge", y="Nombre", color="Tranche d'âge",
            color_discrete_sequence=px.colors.sequential.Blues_r,
            title="<b>Tranches d'âge</b>", text="Nombre",
        )
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="ov_age")

    with c3:
        ins = df["Insurance Provider"].value_counts().reset_index()
        ins.columns = ["Assureur", "Nombre"]
        fig = px.bar(
            ins, y="Assureur", x="Nombre", orientation="h",
            color="Assureur",
            color_discrete_sequence=px.colors.sequential.Blues_r,
            title="<b>Assureurs</b>", text="Nombre",
        )
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="ov_ins")

    # ── Insights ──────────────────────────────────────────────────────────────
    section("Points clés")
    top_cond = df["Medical Condition"].value_counts()
    insight(
        f"**Pathologie dominante :** {top_cond.index[0]} — {top_cond.values[0]:,} cas "
        f"({top_cond.values[0]/len(df)*100:.1f}% des patients filtrés)."
    )
    insight(
        f"**Facturation :** moyenne **${df['Billing Amount'].mean():,.0f}** · "
        f"écart-type ${df['Billing Amount'].std():,.0f} · "
        f"total **${df['Billing Amount'].sum()/1e6:.2f}M**."
    )
    insight(
        f"**Séjour :** durée moyenne **{df['Length of Stay'].mean():.1f} jours** · "
        f"tranche d'âge majoritaire : {df['Age Group'].value_counts().index[0]} "
        f"({df['Age Group'].value_counts().values[0]:,} patients)."
    )

except Exception as e:
    st.error(f"Erreur : {e}")
    st.info("Vérifiez que le fichier clean_health_care_dataset.csv est présent dans le répertoire de travail.")
