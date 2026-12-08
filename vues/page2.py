import pandas as pd
import plotly.express as px
import streamlit as st

from vues.accueil import get_connection, villes


# ---------------------------
# Extraction de l'analyses à partir des vues
# On filtre le cumulé pour l'affichage des 3 indicateurs
connector = get_connection()
df_analyse_cumulee = connector.execute("""
    SELECT *
    FROM v_analyse_communes
    WHERE periode_type = 'Cumulée'
    ORDER BY nom_commune, categorie;
""").df()

# ---------------------------
# Extraction de l'analyses à partir des vues
# pour l'affichage de l'évolution mensuelle des indicateurs
df_evolution = connector.execute("""
    SELECT periode, nom_commune, categorie, nombre_ventes, 
           prix_moyen, prix_m2_moyen, surface_moyenne,
           prix_median, prix_m2_median, surface_mediane
    FROM v_analyse_communes
    WHERE periode_type = 'Mois'
      AND periode IS NOT NULL
    ORDER BY periode, nom_commune;
""").df()


def afficher_3_indicateurs(df, city, statistique):
    '''
        Affiche les indicateurs selon la statistique choisie.
    '''

    # La vue SQL est déjà agrégée par commune et catégorie pour la période cumulée.
    # Ne pas refaire de moyenne des prix à partir des lignes mensuelles.
    colonnes_statistiques = {
        "Moyenne": {
            "prix": "prix_moyen",
            "prix_m2": "prix_m2_moyen",
            "surface": "surface_moyenne",
            "adjectif_prix": "moyen",
            "adjectif_surface": "moyenne",
        },
        "Médiane": {
            "prix": "prix_median",
            "prix_m2": "prix_m2_median",
            "surface": "surface_mediane",
            "adjectif_prix": "médian",
            "adjectif_surface": "médiane",
        },
    }
    colonnes = colonnes_statistiques[statistique]
    graphiques = [
        ("Volume de ventes", "nombre_ventes", "#3498DB", "", 0),
        (f"Prix {colonnes['adjectif_prix']} de vente", colonnes["prix"], "#2ECC71", " €", 0),
        (f"Prix {colonnes['adjectif_prix']} au m²", colonnes["prix_m2"], "#E67E22", " €/m²", 0),
        (f"Surface {colonnes['adjectif_surface']}", colonnes["surface"], "#8E44AD", " m²", 1),
    ]

    if city == "Toutes les villes (Top 10)":
        # Affichage des indicateurs pour les 10 plus grandes villes
        # Sous forme de graphiques en barres horizontales
        colonnes = st.columns(4)

        for colonne, (titre_graphique, mesure, couleur, unite, decimales) in zip(colonnes, graphiques):
            with colonne:
                st.subheader(titre_graphique)
                classement = (
                    df.dropna(subset=[mesure])
                    .nlargest(10, mesure)
                    .sort_values(mesure)
                )

                if classement.empty:
                    st.info("Aucune valeur disponible.")
                    continue

                fig = px.bar(
                    classement,
                    x=mesure,
                    y="nom_commune",
                    orientation="h",
                    labels={mesure: titre_graphique, "nom_commune": "Ville"},
                    color_discrete_sequence=[couleur],
                )
                fig.update_traces(
                    texttemplate=f"%{{x:,.{decimales}f}}{unite}",
                    textposition="outside",
                    cliponaxis=False,
                )
                fig.update_layout(
                    height=380,
                    margin=dict(l=5, r=20, t=15, b=5),
                    showlegend=False,
                )
                st.plotly_chart(fig, use_container_width=True)

    else:
        # Affichage des indicateurs pour une seule ville
        # Sous forme de cartes
        valeur = df.iloc[0]
        colonnes = st.columns(4)

        for colonne, (libelle, mesure, couleur, unite, decimales) in zip(colonnes, graphiques):
            nombre = valeur[mesure]
            affichage = (
                "Non disponible"
                if pd.isna(nombre)
                else f"{nombre:,.{decimales}f}{unite}".replace(",", " ")
            )

            with colonne:
                st.markdown(
                    f"""
                    <div style="
                        border-left: 6px solid {couleur};
                        border-radius: 8px;
                        background-color: #F8FAFC;
                        padding: 18px 20px;
                        min-height: 110px;
                    ">
                        <div style="font-size: 15px; color: #475569;">
                            {libelle}
                        </div>
                        <div style="
                            color: {couleur};
                            font-size: 28px;
                            font-weight: 700;
                            margin-top: 10px;
                        ">
                            {affichage}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

def afficher_evolution_nb_ventes(evolution_complete, city, categorie):
    '''
        Affiche l'évolution du nombre de ventes pour une catégorie donnée et une ville donnée.
    '''
    st.subheader("Évolution du nombre de ventes")

    evolution_complete["nombre_ventes"] = (
        evolution_complete["nombre_ventes"].fillna(0).astype(int)
    )

    labels={
        "periode": "Mois",
        "nombre_ventes": "Nombre de ventes",
        "nom_commune": "Ville",
    }

    if city == "Toutes les villes (Top 10)":

        fig_line = px.line(
            evolution_complete,
            x="periode",
            y="nombre_ventes",
            color="nom_commune",
            markers=True,
            color_discrete_sequence=(px.colors.qualitative.Plotly),
            labels=labels,
        )
        fig_line.update_xaxes(dtick="M3", tickformat="%b<br>%Y", tickangle=-35)
        fig_line.update_layout(
            height=450,
            margin=dict(l=10, r=10, t=55, b=10),
            legend_title_text="Ville",
        )
        st.plotly_chart(fig_line, use_container_width=True)

    else:
        fig = px.bar(
            evolution_complete,
            x="periode",
            y="nombre_ventes",
            color=None,
            barmode="group",
            color_discrete_sequence=(["#3498DB"]),
            labels=labels,
        )
        fig.update_xaxes(dtick="M3", tickformat="%b<br>%Y", tickangle=-35)
        fig.update_layout(
            height=450,
            margin=dict(l=10, r=10, t=55, b=10),
            legend_title_text="Ville",
        )
        st.plotly_chart(fig, use_container_width=True)


def afficher_evolution_prix_ventes(
    evolution_complete, city, categorie, statistique
):
    '''
        Affiche l'évolution du prix moyen ou médian des ventes.
    '''

    colonne_prix = "prix_moyen" if statistique == "Moyenne" else "prix_median"
    adjectif_prix = "moyen" if statistique == "Moyenne" else "médian"
    libelle_prix = f"prix {adjectif_prix} de vente"
    st.subheader(f"Évolution du {libelle_prix}")

    if city == "Toutes les villes (Top 10)":
        fig_prix = px.line(
            evolution_complete,
            x="periode",
            y=colonne_prix,
            color="nom_commune",
            markers=True,
            color_discrete_sequence=px.colors.qualitative.Plotly,
            labels={
                "periode": "Mois",
                colonne_prix: f"Prix {adjectif_prix} de vente (€)",
                "nom_commune": "Ville",
            },
        )
        fig_prix.update_xaxes(dtick="M3", tickformat="%b<br>%Y", tickangle=-35)
        fig_prix.update_yaxes(tickformat=",.0f", ticksuffix=" €")
        fig_prix.update_layout(
            height=450,
            margin=dict(l=10, r=10, t=55, b=10),
            legend_title_text="Ville",
        )
        st.plotly_chart(fig_prix, use_container_width=True)
    else:
        evolution_prix = evolution_complete.dropna(subset=[colonne_prix])

        if evolution_prix.empty:
            st.info(f"Aucun prix {adjectif_prix} mensuel disponible pour cette ville.")
            return

        fig_prix = px.bar(
            evolution_prix,
            x="periode",
            y=colonne_prix,
            color_discrete_sequence=["#2ECC71"],
            labels={
                "periode": "Mois",
                colonne_prix: f"Prix {adjectif_prix} de vente (€)",
            },
        )
        fig_prix.update_xaxes(dtick="M3", tickformat="%b<br>%Y", tickangle=-35)
        fig_prix.update_yaxes(tickformat=",.0f", ticksuffix=" €")
        fig_prix.update_layout(
            height=450,
            margin=dict(l=10, r=10, t=55, b=10),
            showlegend=False,
        )
        st.plotly_chart(fig_prix, use_container_width=True)


def afficher_evolution_prix_m2_ventes(
    evolution_complete, city, categorie, statistique
):
    '''
        Affiche l'évolution du prix moyen ou médian au m².
    '''
    colonne_prix_m2 = (
        "prix_m2_moyen" if statistique == "Moyenne" else "prix_m2_median"
    )
    adjectif_prix = "moyen" if statistique == "Moyenne" else "médian"
    st.subheader(f"Évolution du prix {adjectif_prix} au m²")
    evolution_prix_m2 = evolution_complete.dropna(subset=[colonne_prix_m2])

    if evolution_prix_m2.empty:
        st.info(f"Aucun prix {adjectif_prix} au m² mensuel disponible pour cette sélection.")
        return

    labels = {
        "periode": "Mois",
        colonne_prix_m2: f"Prix {adjectif_prix} au m² (€/m²)",
        "nom_commune": "Ville",
    }

    if city == "Toutes les villes (Top 10)":
        fig_prix_m2 = px.line(
            evolution_prix_m2,
            x="periode",
            y=colonne_prix_m2,
            color="nom_commune",
            markers=True,
            color_discrete_sequence=px.colors.qualitative.Plotly,
            labels=labels,
        )
        fig_prix_m2.update_xaxes(dtick="M3", tickformat="%b<br>%Y", tickangle=-35)
        fig_prix_m2.update_yaxes(tickformat=",.0f", ticksuffix=" €/m²")
        fig_prix_m2.update_layout(
            height=450,
            margin=dict(l=10, r=10, t=55, b=10),
            legend_title_text="Ville",
        )
    else:
        fig_prix_m2 = px.bar(
            evolution_prix_m2,
            x="periode",
            y=colonne_prix_m2,
            color_discrete_sequence=["#E67E22"],
            labels=labels,
        )
        fig_prix_m2.update_xaxes(dtick="M3", tickformat="%b<br>%Y", tickangle=-35)
        fig_prix_m2.update_yaxes(tickformat=",.0f", ticksuffix=" €/m²")
        fig_prix_m2.update_layout(
            height=450,
            margin=dict(l=10, r=10, t=55, b=10),
            showlegend=False,
        )

    st.plotly_chart(fig_prix_m2, use_container_width=True)



# ---------------------------
#  Fonction principale
# ---------------------------

def afficher_achat(city, type_local, year_range):
    '''
        Affiche les analyses de la page 2

        Args:
         - city (str): La ville sélectionnée par l'utilisateur.
         - prop_type (str): Le type de bien sélectionné par l'utilisateur.
         - year_range (tuple): La plage d'années sélectionnée par l'utilisateur.
    '''

    # On récupère le type de bien et la ville sélectionnés dans la session Streamlit
    # type_local = st.session_state["type_local"]
    # city = st.session_state["city"]

    # Filtre en fonction des sélections de l'utilisateur
    categorie = {"Tous": "Maison + appartement"}.get(type_local, type_local)

    df_filtre = df_analyse_cumulee[df_analyse_cumulee["categorie"] == categorie].copy()

    if city == "Toutes les villes (Top 10)":
        df_filtre = df_filtre[df_filtre["nom_commune"].isin(villes)]
        titre = f"🏆 10 grandes villes ({categorie})"
    else:
        df_filtre = df_filtre[df_filtre["nom_commune"] == city]
        titre = f"{city} ({categorie})"

    st.title(titre)
    statistique = st.radio(
        "",
        ["Médiane", "Moyenne"],
        horizontal=True,
        key="statistique_prix_page2",
        label_visibility="collapsed"
    )
    st.caption("Période : juillet 2021 à juin 2026")

    if df_filtre.empty:
        st.info("Aucune donnée pour cette ville et ce type de bien.")
        return

    # ---------------------------
    # Affichage des indicateurs de synthèse
    # ---------------------------

    afficher_3_indicateurs(df_filtre, city, statistique)
   
    # ---------------------------
    # On récupère les données mensuelles pour l'évolution des indicateurs  
    
    evolution_categorie = df_evolution[df_evolution["categorie"] == categorie].copy()

    if evolution_categorie.empty:
        st.info("Aucune donnée mensuelle disponible pour ce type de bien.")
        return

    evolution_categorie["periode"] = pd.to_datetime(evolution_categorie["periode"])
    evolution_categorie = evolution_categorie.dropna(subset=["periode"])

    if city == "Toutes les villes (Top 10)":
        villes_selectionnees = villes
        evolution_villes = evolution_categorie[
            evolution_categorie["nom_commune"].isin(villes_selectionnees)
        ]
    else:
        villes_selectionnees = [city]
        evolution_villes = evolution_categorie[
            evolution_categorie["nom_commune"] == city
        ]

    if evolution_villes.empty:
        st.info("Aucune donnée mensuelle disponible pour cette sélection.")
        return

    mois = pd.date_range(
        start=evolution_categorie["periode"].min(),
        end=evolution_categorie["periode"].max(),
        freq="MS",
    )

    calendrier = pd.MultiIndex.from_product(
        [mois, villes_selectionnees],
        names=["periode", "nom_commune"],
    ).to_frame(index=False)

    evolution_complete = calendrier.merge(
        evolution_villes[
            [
                "periode",
                "nom_commune",
                "nombre_ventes",
                "prix_moyen",
                "prix_median",
                "prix_m2_moyen",
                "prix_m2_median",
                "surface_moyenne",
                "surface_mediane",
            ]
        ],
        on=["periode", "nom_commune"],
        how="left",
    )

    # ---------------------------
    # Affichage de l'évolution mensuelle du nombre de ventes
    # ---------------------------

    afficher_evolution_nb_ventes(evolution_complete, city, categorie)

    # ---------------------------
    # Affichage de l'évolution mensuelle des prix des ventes
    # ---------------------------

    afficher_evolution_prix_ventes(
        evolution_complete, city, categorie, statistique
    )

    # ---------------------------
    # Affichage de l'évolution mensuelle des prix au m²
    # ---------------------------

    afficher_evolution_prix_m2_ventes(
        evolution_complete, city, categorie, statistique
    )