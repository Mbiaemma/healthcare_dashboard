import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from utils import render_sidebar, cols_metric, section, insight, plotly_cfg, load_data

st.set_page_config(
    page_title="Rapport personnalisé", page_icon="📊",
    layout="wide", initial_sidebar_state="expanded",
)
render_sidebar()
df = load_data()

try:
    st.title("📊 Générateur de rapport personnalisé")
    st.caption("Configurez les filtres et sélectionnez les sections pour construire un rapport ciblé.")

    # ── Configuration ─────────────────────────────────────────────────────────
    section("Configuration du rapport")
    c1, c2, c3 = st.columns(3)
    title_txt = c1.text_input("Titre du rapport", "Rapport d'analyse des données de santé")
    r_start   = c2.date_input("Du", df["Date of Admission"].min().date())
    r_end     = c3.date_input("Au", df["Date of Admission"].max().date())

    c1, c2, c3, c4 = st.columns(4)
    r_cond = c1.multiselect("Pathologie",  sorted(df["Medical Condition"].unique()))
    r_ins  = c2.multiselect("Assurance",   sorted(df["Insurance Provider"].unique()))
    r_adm  = c3.multiselect("Admission",   sorted(df["Admission Type"].unique()))
    r_gen  = c4.multiselect("Genre",       sorted(df["Gender"].unique()))

    age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
    r_age = st.slider("Tranche d'âge", age_min, age_max, (age_min, age_max), key="rep_age")

    st.markdown("**Sections à inclure :**")
    cc = st.columns(5)
    show_summ  = cc[0].checkbox("Résumé exécutif", True)
    show_demo  = cc[1].checkbox("Démographie",     True)
    show_bill  = cc[2].checkbox("Facturation",     True)
    show_clin  = cc[3].checkbox("Clinique",        True)
    show_trend = cc[4].checkbox("Tendances",       True)

    # Appliquer les filtres du rapport
    rdf = df[
        (df["Date of Admission"].dt.date >= r_start) &
        (df["Date of Admission"].dt.date <= r_end) &
        df["Age"].between(r_age[0], r_age[1])
    ].copy()
    if r_cond: rdf = rdf[rdf["Medical Condition"].isin(r_cond)]
    if r_ins:  rdf = rdf[rdf["Insurance Provider"].isin(r_ins)]
    if r_adm:  rdf = rdf[rdf["Admission Type"].isin(r_adm)]
    if r_gen:  rdf = rdf[rdf["Gender"].isin(r_gen)]

    if st.button("🚀 Générer le rapport", type="primary", use_container_width=True):
        if len(rdf) == 0:
            st.warning("Aucun enregistrement ne correspond aux filtres sélectionnés.")
            st.stop()

        st.divider()
        st.markdown(
            f"<div style='text-align:center;padding:20px 0'>"
            f"<h2 style='font-size:1.8rem;font-weight:800;margin:0'>{title_txt}</h2>"
            f"<p style='opacity:0.6;margin-top:6px'>"
            f"Généré le {datetime.now():%d %B %Y à %H:%M}"
            f" · {r_start} – {r_end} · {len(rdf):,} enregistrements</p>"
            f"</div>",
            unsafe_allow_html=True,
        )

        if show_summ:
            section("Résumé exécutif")
            normal_rate = (rdf["Test Results"] == "Normal").mean() * 100
            cols_metric([
                ("Total patients",       f"{len(rdf):,}"),
                ("Revenus totaux",        f"${rdf['Billing Amount'].sum()/1e6:.2f}M"),
                ("Durée de séjour moy.", f"{rdf['Length of Stay'].mean():.1f} j"),
                ("Taux résultats normaux", f"{normal_rate:.1f}%", "",
                 "#22c55e" if normal_rate > 33 else "#ef4444"),
            ])
            top = rdf["Medical Condition"].value_counts()
            insight(
                f"**{top.index[0]}** est la pathologie la plus fréquente : {top.values[0]:,} cas "
                f"({top.values[0]/len(rdf)*100:.1f}%)."
            )
            insight(
                f"Facturation moyenne **${rdf['Billing Amount'].mean():,.0f}** · "
                f"revenus totaux **${rdf['Billing Amount'].sum():,.2f}**."
            )

        if show_demo:
            section("Démographie")
            c1, c2 = st.columns(2)
            with c1:
                gc = rdf["Gender"].value_counts().reset_index()
                gc.columns = ["Genre", "Nombre"]
                fig = px.pie(
                    gc, values="Nombre", names="Genre", hole=0.52,
                    color_discrete_sequence=["#2563eb", "#64748b"],
                    title="<b>Répartition par genre</b>",
                )
                fig.update_traces(textinfo="percent+label")
                fig.update_layout(**plotly_cfg())
                st.plotly_chart(fig, use_container_width=True, key="rep_gen")
            with c2:
                ac = rdf["Age Group"].value_counts().sort_index().reset_index()
                ac.columns = ["Tranche d'âge", "Nombre"]
                fig = px.bar(
                    ac, x="Tranche d'âge", y="Nombre", color="Tranche d'âge",
                    color_discrete_sequence=px.colors.sequential.Blues_r,
                    title="<b>Répartition par tranche d'âge</b>", text="Nombre",
                )
                fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
                fig.update_layout(**plotly_cfg())
                st.plotly_chart(fig, use_container_width=True, key="rep_age_bar")

        if show_bill:
            section("Analyse de la facturation")
            c1, c2 = st.columns(2)
            with c1:
                bc = rdf.groupby("Medical Condition")["Billing Amount"].sum().reset_index()
                bc.columns = ["Pathologie", "Total"]
                fig = px.bar(
                    bc, x="Pathologie", y="Total",
                    color_discrete_sequence=["#2563eb"],
                    title="<b>Revenus par pathologie</b>", text="Total",
                )
                fig.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", showlegend=False)
                fig.update_layout(**plotly_cfg())
                st.plotly_chart(fig, use_container_width=True, key="rep_bill")
            with c2:
                fig = px.box(
                    rdf, x="Medical Condition", y="Billing Amount",
                    color_discrete_sequence=["#2563eb"],
                    title="<b>Distribution de la facturation par pathologie</b>",
                )
                fig.update_layout(**{**plotly_cfg(), "showlegend": False})
                st.plotly_chart(fig, use_container_width=True, key="rep_bill_box")

        if show_clin:
            section("Insights cliniques")
            c1, c2 = st.columns(2)
            with c1:
                res = rdf["Test Results"].value_counts().reset_index()
                res.columns = ["Résultat", "Nombre"]
                fig = px.pie(
                    res, values="Nombre", names="Résultat", color="Résultat",
                    color_discrete_map={
                        "Normal": "#22c55e", "Abnormal": "#ef4444", "Inconclusive": "#f59e0b",
                    },
                    title="<b>Résultats d'analyses</b>", hole=0.52,
                )
                fig.update_traces(textinfo="percent+label")
                fig.update_layout(**plotly_cfg())
                st.plotly_chart(fig, use_container_width=True, key="rep_res")
            with c2:
                los = rdf.groupby("Medical Condition")["Length of Stay"].mean().round(1).reset_index()
                los.columns = ["Pathologie", "Séjour moy."]
                fig = px.bar(
                    los, x="Pathologie", y="Séjour moy.", color="Pathologie",
                    color_discrete_sequence=px.colors.sequential.Blues_r,
                    title="<b>Durée de séjour moyenne</b>", text="Séjour moy.",
                )
                fig.update_traces(texttemplate="%{text:.1f} j", textposition="outside", showlegend=False)
                fig.update_layout(**plotly_cfg())
                st.plotly_chart(fig, use_container_width=True, key="rep_los")

        if show_trend:
            section("Tendances temporelles")
            c1, c2 = st.columns(2)
            with c1:
                yr = rdf.groupby("Admission Year").size().reset_index(name="Admissions")
                fig = px.bar(
                    yr, x="Admission Year", y="Admissions",
                    color_discrete_sequence=["#2563eb"],
                    title="<b>Admissions par année</b>", text="Admissions",
                )
                fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
                fig.update_layout(**plotly_cfg())
                st.plotly_chart(fig, use_container_width=True, key="rep_yr")
            with c2:
                yr_rev = rdf.groupby("Admission Year")["Billing Amount"].sum().reset_index()
                fig = px.line(
                    yr_rev, x="Admission Year", y="Billing Amount",
                    markers=True, title="<b>Revenus par année</b>",
                )
                fig.update_traces(line=dict(color="#2563eb", width=3), marker=dict(size=10))
                fig.update_layout(**plotly_cfg())
                st.plotly_chart(fig, use_container_width=True, key="rep_rev")

        # ── Export ────────────────────────────────────────────────────────────
        section("Export")
        c1, c2 = st.columns(2)
        c1.download_button(
            "⬇ Jeu de données filtré complet (CSV)",
            rdf.to_csv(index=False),
            f"rapport_{datetime.now():%Y%m%d}.csv", "text/csv",
            use_container_width=True,
        )
        summary = rdf.groupby("Medical Condition").agg(
            Total=("Billing Amount", "sum"),
            Moyenne=("Billing Amount", "mean"),
            Patients=("Billing Amount", "count"),
            Séjour_moy=("Length of Stay", "mean"),
        ).round(2)
        c2.download_button(
            "⬇ Tableau de synthèse (CSV)",
            summary.to_csv(),
            f"synthese_{datetime.now():%Y%m%d}.csv", "text/csv",
            use_container_width=True,
        )

except Exception as e:
    st.error(f"Erreur : {e}")
