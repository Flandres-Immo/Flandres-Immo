

import json
import pandas as pd
import streamlit as st
import plotly.express as px

from vues.accueil import get_connection, villes

connector = get_connection()

# ---------------------------
# Extraction des analyses à partir des vues
# ---------------------------

# top_10_ventes_ville = connector.execute(
# """
# SELECT *
#     FROM nb_ventes_par_villes
#     ORDER BY nombre_ventes DESC
#     LIMIT 10
# """).df()

# flop_10_ventes_ville = connector.execute(
# """
# SELECT *
#     FROM nb_ventes_par_villes
#     ORDER BY nombre_ventes ASC
#     LIMIT 10
# """).df()


# @st.cache_data
# def charger_geojson():
#     with open("communes.geojson", "r", encoding="utf-8") as f:
#         return json.load(f)



def afficher_achat():


    df_kpi = connector.execute(
    "SELECT * FROM v_indicateurs_globaux"
    ).df()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Nombre de ventes",
        f"{df_kpi['nombre_ventes'][0]:,.0f}".replace(",", " ")
    )

    col2.metric(
        "Prix moyen",
        f"{df_kpi['prix_moyen'][0]:,.0f} €".replace(",", " ")
    )

    col3.metric(
        "Prix moyen au m²",
        f"{df_kpi['prix_m2_moyen'][0]:,.0f} €/m²"
    )

    # Récupération des données de la VIEW
    df_synthese = connector.execute("""
        SELECT *
        FROM table_synthese_volumes
        WHERE annee = 'TOTAL'
    """).df()

    df_mensuelle = connector.execute("""
        SELECT * FROM evolution_mensuelle
    """).df()

    df_evolution_mensuelle = connector.execute("""
        SELECT
            periode,
            SUM(nb_ventes_total) AS total_ventes
        FROM evolution_mensuelle
        GROUP BY periode
        ORDER BY periode
    """).df()

    # Chargement du GeoJSON
    # geojson = charger_geojson()

    # On récupère les valeurs des filtres
    # st.write(f'city: {st.session_state["city"]}')
    # st.write(f'type_local: {st.session_state["type_local"]}')
    # st.write(f'year_range: {st.session_state["year_range"]}')
    # st.write(f'rooms: {st.session_state["rooms"]}')

    type_local = st.session_state["type_local"]
    st_maison_appt = ''

    # Choix des colonnes selon le type de bien
    if type_local == "Tous":
        col_ventes = "nb_ventes_total"
        col_prix = "prix_moyen_total"
        col_prix_m2 = "prix_m2_total"
        st_maison_appt = "Maisons et appartements"

    elif type_local == "Maison":
        col_ventes = "nb_ventes_maisons"
        col_prix = "prix_moyen_maisons"
        col_prix_m2 = "prix_m2_maisons"
        st_maison_appt = "Maisons"

    else:
        assert type_local == "Appartement"
        col_ventes = "nb_ventes_appartements"
        col_prix = "prix_moyen_appartements"
        col_prix_m2 = "prix_m2_appartements"
        st_maison_appt = "Appartements"


    df_filtre = df_synthese[df_synthese[col_ventes] >= 50].copy()

    city = st.session_state["city"]
    
    if city == "Toutes les villes (Top 10)":

        st.title(f"🏆 Les 10 plus grandes villes ({st_maison_appt})")

        # Création des trois colonnes
        col1, col2, col3 = st.columns(3)

        df_ville = df_filtre[df_filtre['nom_commune'].isin(villes)]

        # df_temp1 = df_ville.groupby('periode')[['nb_ventes_total', 'nb_ventes_maisons', 'nb_ventes_appartements']].sum()
        # df_temp2 = df_ville.groupby('periode')[['prix_m2_total', 'prix_m2_maisons', 'prix_m2_appartements']].mean()
        # st.write(df_temp1)
        # st.write(df_temp2)

        layout = dict(
            height=380,
            margin=dict(l=5, r=15, t=25, b=5),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(size=11),
            xaxis=dict(
                showgrid=True,
                gridcolor="rgba(128,128,128,0.15)",
                title=None
            ),
            yaxis=dict(title=None, tickfont=dict(size=10))
        )

        # TOP 10 du nombre de ventes
        with col1:
            st.subheader("Nombre de ventes")

            top_ventes = df_ville.nlargest(10, col_ventes)
            top_ventes = top_ventes.sort_values(col_ventes)

            fig = px.bar(
                top_ventes,
                x=col_ventes,
                y="nom_commune",
                orientation="h",
                text=col_ventes,
                color_discrete_sequence=["#3498DB"]
            )

            fig.update_traces(
                textposition="outside",
                cliponaxis=False
            )
            fig.update_layout(**layout)

            st.plotly_chart(fig, use_container_width=True)


        # TOP 10 du prix moyen
        with col2:
            st.subheader("Prix moyen")

            top_prix = df_ville.dropna(subset=[col_prix])
            top_prix = top_prix.nlargest(10, col_prix)
            top_prix = top_prix.sort_values(col_prix)

            fig = px.bar(
                top_prix,
                x=col_prix,
                y="nom_commune",
                orientation="h",
                text=col_prix,
                color_discrete_sequence=["#2ECC71"]
            )

            fig.update_traces(
                texttemplate="%{x:,.0f} €",
                textposition="outside",
                cliponaxis=False
            )
            fig.update_layout(**layout)

            st.plotly_chart(fig, use_container_width=True)


        # TOP 10 du prix moyen au m²
        with col3:
            st.subheader("Prix moyen au m²")

            top_prix_m2 = df_ville.dropna(subset=[col_prix_m2])
            top_prix_m2 = top_prix_m2.nlargest(10, col_prix_m2)
            top_prix_m2 = top_prix_m2.sort_values(col_prix_m2)

            fig = px.bar(
                top_prix_m2,
                x=col_prix_m2,
                y="nom_commune",
                orientation="h",
                text=col_prix_m2,
                color_discrete_sequence=["#E67E22"]
            )

            fig.update_traces(
                texttemplate="%{x:,.0f} €",
                textposition="outside",
                cliponaxis=False
            )
            fig.update_layout(**layout)

            st.plotly_chart(fig, use_container_width=True)

        # fig = px.bar(
        #     df_evolution_mensuelle,
        #     x="periode",
        #     y="total_ventes",
        #     title="Évolution mensuelle du volume des ventes immobilières",
        #     labels={
        #         "periode": "Mois",
        #         "total_ventes": "Nombre total de ventes"
        #     },
        #     text="total_ventes"
        # )

        # fig.update_traces(
        #     textposition="outside"
        # )

        # fig.update_layout(
        #     template="plotly_white",
        #     xaxis_title="Mois",
        #     yaxis_title="Nombre de ventes",
        #     xaxis=dict(
        #         type="category",
        #         tickangle=-45
        #     ),
        #     showlegend=False
        # )

        # st.plotly_chart(fig, use_container_width=True)
        st.write(df_ville)

    else:
        df_ville = df_filtre[df_filtre["nom_commune"] == city]

        if not df_ville.empty:
            ville = df_ville.iloc[0]

            nb_ventes = ville[col_ventes]
            prix_moyen = ville[col_prix]
            prix_m2 = ville[col_prix_m2]

            st.title(f"Ville : {city} ({st_maison_appt})")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Nombre de ventes",
                f"{nb_ventes:,.0f}".replace(",", " ")
            )

            col2.metric(
                "Prix moyen",
                f"{prix_moyen:,.0f} €".replace(",", " ")
            )

            col3.metric(
                "Prix moyen au m²",
                f"{prix_m2:,.0f} €/m²".replace(",", " ")
            )

        # fig = px.line(
        # df_synthese,
        # x="periode",
        # y="nb_ventes_total",
        # color="nom_commune",
        # markers=True,
        # title="Évolution mensuelle des ventes immobilières",
        # labels={
        #     "periode": "Mois",
        #     "nb_ventes_total": "Nombre de ventes",
        #     "nom_commune": "Commune"
        # }
    # )

    st.write('Table de synthèse des volumes')
    st.write(df_synthese)
    st.write("Table d'évolution mensuelle complète")
    st.write(df_mensuelle)
    st.write("Table d'évolution mensuelle groupée")
    st.write(df_evolution_mensuelle)


