import duckdb
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from vues.accueil import get_connection


def afficher_revenus():
    con = get_connection()

    st.subheader("Taux de crédit et transactions immobilières")

    try:
        df_taux_transactions = con.execute("""
            SELECT mois, nb_transactions, taux_credit_pct
            FROM taux_et_transactions_mensuels
            ORDER BY mois
        """).df()
    except duckdb.CatalogException:
        st.info("Pour créer la vue de la page 4, exécutez le script Analyse/script_analyses.py.")
    else:
        st.caption("Ventes de maisons et d’appartements, comptées par mutation dans les départements chargés.")
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08)
        fig.add_trace(
            go.Scatter(
                x=df_taux_transactions["mois"],
                y=df_taux_transactions["nb_transactions"],
                mode="lines",
                name="Transactions",
                hovertemplate="%{y:,.0f} transactions<extra></extra>",
            ),
            row=1, col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=df_taux_transactions["mois"],
                y=df_taux_transactions["taux_credit_pct"],
                mode="lines",
                name="Taux de crédit",
                hovertemplate="%{y:.2f} %<extra></extra>",
            ),
            row=2, col=1,
        )
        fig.update_yaxes(title_text="Transactions", row=1, col=1)
        fig.update_yaxes(title_text="Taux de crédit (%)", row=2, col=1)
        fig.update_xaxes(tickformat="%m/%Y", hoverformat="%m/%Y")
        fig.update_layout(height=520, hovermode="x unified", showlegend=False)
        st.plotly_chart(fig, width="stretch")

    st.subheader("Transactions mensuelles par ville")

    df_villes = con.execute("""
        SELECT ville, mois, nb_transactions, taux_credit_pct
        FROM taux_et_transactions_mensuels_par_ville
        ORDER BY ville, mois
    """).df()

    villes_selectionnees = st.multiselect(
        "Villes à comparer",
        options=sorted(df_villes["ville"].unique()),
        default=["Paris", "Lyon", "Rennes"],
    )

    df_villes_filtrees = df_villes[
        df_villes["ville"].isin(villes_selectionnees)
    ]

    fig_villes = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3],
        vertical_spacing=0.08,
    )

    if df_villes_filtrees.empty:
        st.info("Sélectionnez une ville pour afficher ses transactions.")
    else:
        courbes_villes = px.line(
            df_villes_filtrees,
            x="mois",
            y="nb_transactions",
            color="ville",
        )
        for courbe in courbes_villes.data:
            fig_villes.add_trace(courbe, row=1, col=1)

    taux_mensuels = (
        df_villes[["mois", "taux_credit_pct"]]
        .drop_duplicates(subset="mois")
        .sort_values("mois")
    )
    fig_villes.add_trace(
        go.Scatter(
            x=taux_mensuels["mois"],
            y=taux_mensuels["taux_credit_pct"],
            mode="lines",
            name="Taux de crédit",
            hovertemplate="%{x|%m/%Y} : %{y:.2f} %<extra></extra>",
        ),
        row=2,
        col=1,
    )

    fig_villes.update_yaxes(title_text="Transactions", row=1, col=1)
    fig_villes.update_yaxes(title_text="Taux de crédit (%)", row=2, col=1)
    fig_villes.update_xaxes(tickformat="%m/%Y")
    fig_villes.update_layout(height=650)
    st.plotly_chart(fig_villes, width="stretch")

    st.subheader("Prix moyen au m² et taux de crédit")

    df_prix_m2 = con.execute("""
        SELECT mois, type_local, prix_moyen_m2,
               nb_ventes_utilisables, taux_credit_pct
        FROM taux_et_prix_m2_mensuels
        ORDER BY mois, type_local
    """).df()

    courbes_prix = px.line(
        df_prix_m2,
        x="mois",
        y="prix_moyen_m2",
        color="type_local",
        custom_data=["nb_ventes_utilisables"],
    )
    courbes_prix.update_traces(
        hovertemplate="%{x|%m/%Y} : %{y:,.2f} €/m²"
                      "<br>%{customdata[0]:,} ventes retenues"
    )

    fig_prix = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3],
        vertical_spacing=0.08,
    )

    for courbe in courbes_prix.data:
        fig_prix.add_trace(courbe, row=1, col=1)

    taux_prix = df_prix_m2.drop_duplicates(subset="mois")
    fig_prix.add_trace(
        go.Scatter(
            x=taux_prix["mois"],
            y=taux_prix["taux_credit_pct"],
            mode="lines",
            name="Taux de crédit",
            hovertemplate="%{x|%m/%Y} : %{y:.2f} %<extra></extra>",
        ),
        row=2,
        col=1,
    )

    fig_prix.update_yaxes(title_text="Prix moyen (€/m²)", row=1, col=1)
    fig_prix.update_yaxes(title_text="Taux de crédit (%)", row=2, col=1)
    fig_prix.update_xaxes(tickformat="%m/%Y")
    fig_prix.update_layout(height=600)
    st.plotly_chart(fig_prix, width="stretch")

    st.subheader("Prix moyen au m² par ville et taux de crédit")

    df_prix_villes = con.execute("""
        SELECT ville, mois, type_local, prix_moyen_m2,
               nb_ventes_utilisables, taux_credit_pct
        FROM taux_et_prix_m2_mensuels_par_ville
        ORDER BY ville, mois, type_local
    """).df()

    type_prix = st.radio(
        "Type de logement",
        options=["Appartement", "Maison"],
        format_func=lambda choix: {"Appartement": "Appartements", "Maison": "Maisons"}[choix],
        horizontal=True,
    )

    villes_prix = st.multiselect(
        "Villes à comparer pour les prix",
        options=sorted(df_prix_villes["ville"].unique()),
        default=["Paris", "Lyon", "Rennes"],
    )

    df_prix_villes_filtrees = df_prix_villes[
        (df_prix_villes["type_local"] == type_prix)
        & df_prix_villes["ville"].isin(villes_prix)
    ]

    fig_prix_villes = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3],
        vertical_spacing=0.08,
    )

    if df_prix_villes_filtrees.empty:
        st.info("Sélectionnez une ville pour afficher ses prix au m².")
    else:
        courbes_prix_villes = px.line(
            df_prix_villes_filtrees,
            x="mois",
            y="prix_moyen_m2",
            color="ville",
            custom_data=["nb_ventes_utilisables"],
        )
        courbes_prix_villes.update_traces(
            hovertemplate="%{x|%m/%Y} : %{y:,.2f} €/m²"
                          "<br>%{customdata[0]:,} ventes retenues"
        )
        for courbe in courbes_prix_villes.data:
            fig_prix_villes.add_trace(courbe, row=1, col=1)

    taux_prix_villes = (
        df_prix_villes.drop_duplicates(subset="mois").sort_values("mois")
    )
    fig_prix_villes.add_trace(
        go.Scatter(
            x=taux_prix_villes["mois"],
            y=taux_prix_villes["taux_credit_pct"],
            mode="lines",
            name="Taux de crédit",
            hovertemplate="%{x|%m/%Y} : %{y:.2f} %<extra></extra>",
        ),
        row=2,
        col=1,
    )

    fig_prix_villes.update_yaxes(title_text="Prix moyen (€/m²)", row=1, col=1)
    fig_prix_villes.update_yaxes(title_text="Taux de crédit (%)", row=2, col=1)
    fig_prix_villes.update_xaxes(tickformat="%m/%Y")
    fig_prix_villes.update_layout(height=650)
    st.plotly_chart(fig_prix_villes, width="stretch")
