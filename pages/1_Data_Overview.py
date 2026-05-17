import streamlit as st
import pandas as pd
import plotly.express as px
from utils import render_sidebar, cols_metric, section, plotly_cfg

st.set_page_config(
    page_title="Vue d'ensemble", page_icon="📋",
    layout="wide", initial_sidebar_state="expanded",
)
df = render_sidebar()

try:
    st.title("📋 Vue d'ensemble & Profilage")
    st.caption("Profilage statistique, distributions et analyse des corrélations.")

    # ── KPIs ──────────────────────────────────────────────────────────────────
    section("Résumé du jeu de données")
    cols_metric([
        ("Enregistrements", f"{df.shape[0]:,}"),
        ("Colonnes",        str(df.shape[1])),
    ])

    tab_stats, tab_dist, tab_corr, tab_sample = st.tabs(
        ["📊 Statistiques", "📈 Distributions", "🔗 Corrélations", "📋 Données brutes"]
    )

    with tab_stats:
        section("Résumé numérique")
        num_cols = ["Age", "Billing Amount", "Length of Stay"]
        st.dataframe(df[num_cols].describe().T.round(2), use_container_width=True)

        section("Résumé catégoriel")
        cat_cols = df.select_dtypes(include="object").columns.tolist()
        rows = []
        for c in cat_cols:
            vc = df[c].value_counts()
            rows.append({
                "Colonne":           c,
                "Valeurs uniques":   df[c].nunique(),
                "Valeur dominante":  vc.index[0] if len(vc) else "—",
                "Nb occurrences":    int(vc.iloc[0]) if len(vc) else 0,
                "% dominant":        f"{vc.iloc[0]/len(df)*100:.1f}%" if len(vc) else "—",
            })
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

    with tab_dist:
        section("Distributions numériques")
        c1, c2, c3 = st.columns(3)
        for col, container in zip(num_cols, [c1, c2, c3]):
            fig = px.histogram(
                df, x=col, nbins=40, marginal="box",
                color_discrete_sequence=["#2563eb"],
                title=f"<b>{col}</b>",
            )
            fig.update_layout(**plotly_cfg())
            container.plotly_chart(fig, use_container_width=True, key=f"dist_{col}")

        section("Distributions catégorielles")
        cat_viz = [
            "Gender", "Blood Type", "Medical Condition",
            "Admission Type", "Insurance Provider", "Medication", "Test Results",
        ]
        pairs = [cat_viz[i:i+2] for i in range(0, len(cat_viz), 2)]
        for pair in pairs:
            cols_st = st.columns(len(pair))
            for col_name, container in zip(pair, cols_st):
                cnt = df[col_name].value_counts().reset_index()
                cnt.columns = ["Valeur", "Nombre"]
                fig = px.bar(
                    cnt, x="Valeur", y="Nombre", color="Valeur",
                    color_discrete_sequence=px.colors.sequential.Blues_r,
                    title=f"<b>{col_name}</b>", text="Nombre",
                )
                fig.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
                fig.update_layout(**plotly_cfg())
                container.plotly_chart(fig, use_container_width=True, key=f"cat_{col_name}")

    with tab_corr:
        section("Matrice de corrélation")
        corr = df[num_cols].corr().round(3)
        fig = px.imshow(
            corr, text_auto=True, aspect="auto",
            color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
            title="<b>Corrélations — Âge · Facturation · Durée de séjour</b>",
        )
        fig.update_layout(**plotly_cfg())
        st.plotly_chart(fig, use_container_width=True, key="corr")

        st.markdown("**Résultats clés :**")
        labels = {"Age": "Âge", "Billing Amount": "Facturation", "Length of Stay": "Durée de séjour"}
        strengths = {True: "Forte", False: {True: "Modérée", False: "Faible"}}
        for i in range(len(num_cols)):
            for j in range(i + 1, len(num_cols)):
                v = corr.iloc[i, j]
                strength = "Forte" if abs(v) > 0.5 else "Modérée" if abs(v) > 0.3 else "Faible"
                st.markdown(
                    f"- **{labels.get(num_cols[i], num_cols[i])}** vs "
                    f"**{labels.get(num_cols[j], num_cols[j])}** : `{v:.4f}` — {strength}"
                )

    with tab_sample:
        section("Données brutes")
        c1, c2, _ = st.columns([1, 1, 2])
        n    = c1.selectbox("Nombre de lignes", [10, 50, 100, 500], index=0)
        mode = c2.selectbox("Échantillon", ["Premières lignes", "Échantillon aléatoire", "Dernières lignes"])
        sdf  = (
            df.head(n) if mode == "Premières lignes"
            else df.tail(n) if mode == "Dernières lignes"
            else df.sample(min(n, len(df)))
        )
        st.dataframe(sdf, use_container_width=True, height=400)
        st.download_button(
            "⬇ Télécharger le CSV", sdf.to_csv(index=False),
            "healthcare_sample.csv", "text/csv",
        )

except Exception as e:
    st.error(f"Erreur : {e}")
