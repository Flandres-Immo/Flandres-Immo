import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import pydeck as pdk
import streamlit as st

from vues.accueil import get_connection, villes


COORDONNEES_VILLES = {
    "Paris": (48.8566, 2.3522),
    "Nice": (43.7102, 7.2620),
    "Lyon": (45.7640, 4.8357),
    "Bordeaux": (44.8378, -0.5792),
    "Nantes": (47.2184, -1.5536),
    "Rennes": (48.5734, -1.6778),
    "Lille": (50.6292, 3.0573),
    "Montpellier": (43.6108, 3.8767),
    "Toulouse": (43.6047, 1.4442),
    "Marseille": (43.2965, 5.3698),
}


@st.cache_data
def charger_geojson_communes():
    chemin_geojson = Path(__file__).resolve().parents[1] / "communes.geojson"
    with chemin_geojson.open(encoding="utf-8") as fichier:
        return json.load(fichier)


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
    SELECT periode, nom_commune, categorie, nombre_ventes, code_departement,
           prix_moyen, prix_m2_moyen, surface_moyenne,
           prix_median, prix_m2_median, surface_mediane
    FROM v_analyse_communes
    WHERE periode_type = 'Mois'
      AND periode IS NOT NULL
    ORDER BY periode, nom_commune;
""").df()


def afficher_4_indicateurs(df, city, statistique):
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

        for colonne, (
            titre_graphique,
            mesure,
            couleur,
            unite,
            decimales,
        ) in zip(colonnes, graphiques):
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
        couleurs_textes = ["#3498DB", "#2ECC71", "#E74C3C", "#8E44AD"]

        for colonne, (
            libelle,
            mesure,
            _,
            unite,
            decimales,
        ), couleur_texte in zip(
            colonnes, graphiques, couleurs_textes
        ):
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
                        border: 1px solid var(--beige);
                        border-top: 4px solid {couleur_texte};
                        border-radius: 14px;
                        background: linear-gradient(
                            145deg,
                            var(--blanc) 0%,
                            var(--vert-sauge) 100%
                        );
                        padding: 20px 18px;
                        min-height: 126px;
                        box-shadow: 0 6px 16px rgba(52, 76, 61, 0.12);
                    ">
                        <div style="
                            color: var(--vert-foret);
                            font-size: 13px;
                            font-weight: 600;
                            letter-spacing: 0.04em;
                            text-transform: uppercase;
                        ">
                            {libelle}
                        </div>
                        <div style="
                            color: {couleur_texte};
                            font-size: 26px;
                            font-weight: 700;
                            margin-top: 14px;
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


def afficher_carte_ventes(df):
    assert False
    st.subheader("Ventes et prix médians au m² par ville")
    st.caption(
        "Le rayon des cercles représente le volume de ventes; "
        "la couleur représente le prix médian au m² (bleu : plus faible, rouge : plus élevé). "
        "Survolez un cercle pour voir les valeurs."
    )

    coordonnees = pd.DataFrame(
        [
            {"nom_commune": ville, "latitude": latitude, "longitude": longitude}
            for ville, (latitude, longitude) in COORDONNEES_VILLES.items()
        ]
    )
    donnees_carte = (
        df[df["nom_commune"].isin(villes)]
        .merge(coordonnees, on="nom_commune", how="inner")
        .dropna(subset=["nombre_ventes", "prix_m2_median"])
        .copy()
    )

    if donnees_carte.empty:
        st.info("Aucune donnée disponible pour construire la carte.")
        return

    ventes_max = max(donnees_carte["nombre_ventes"].max(), 1)
    donnees_carte["rayon"] = (
        (donnees_carte["nombre_ventes"] / ventes_max) ** 0.5 * 40000
    )

    prix_min = donnees_carte["prix_m2_median"].min()
    prix_max = donnees_carte["prix_m2_median"].max()
    ecart_prix = prix_max - prix_min

    def couleur_prix(prix):
        intensite = 0.5 if ecart_prix == 0 else (prix - prix_min) / ecart_prix
        return [
            int(49 + 206 * intensite),
            int(130 - 80 * intensite),
            int(189 - 169 * intensite),
            190,
        ]

    donnees_carte["couleur"] = donnees_carte["prix_m2_median"].apply(couleur_prix)
    donnees_carte["ventes_affichees"] = donnees_carte["nombre_ventes"].map(
        lambda nombre: f"{nombre:,.0f}".replace(",", " ")
    )
    donnees_carte["prix_m2_affiche"] = donnees_carte["prix_m2_median"].map(
        lambda prix: f"{prix:,.0f}".replace(",", " ")
    )

    couche = pdk.Layer(
        "ScatterplotLayer",
        data=donnees_carte,
        get_position="[longitude, latitude]",
        get_radius="rayon",
        get_fill_color="couleur",
        radius_min_pixels=7,
        radius_max_pixels=42,
        pickable=True,
        auto_highlight=True,
    )
    vue = pdk.ViewState(
        latitude=46.5,
        longitude=2.2,
        zoom=4.5,
        pitch=0,
    )
    carte = pdk.Deck(
        layers=[couche],
        initial_view_state=vue,
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        tooltip={
            "html": (
                "<b>{nom_commune}</b><br/>"
                "Ventes : {ventes_affichees}<br/>"
                "Prix médian au m² : {prix_m2_affiche} €/m²"
            ),
            "style": {"backgroundColor": "#FFFFFF", "color": "#1F2937"},
        },
    )
    st.pydeck_chart(carte, use_container_width=True, height=600)

def _centroide_geojson(geometry):
    if geometry["type"] == "Polygon":
        polygones = [geometry["coordinates"]]
    elif geometry["type"] == "MultiPolygon":
        polygones = geometry["coordinates"]
    else:
        return None

    somme_longitudes = 0
    somme_latitudes = 0
    surface_totale = 0

    for polygone in polygones:
        contour = polygone[0]
        somme_croisee = 0
        centroide_longitude = 0
        centroide_latitude = 0

        for index in range(len(contour) - 1):
            longitude, latitude = contour[index]
            longitude_suivante, latitude_suivante = contour[index + 1]
            croisement = (
                longitude * latitude_suivante
                - longitude_suivante * latitude
            )
            somme_croisee += croisement
            centroide_longitude += (longitude + longitude_suivante) * croisement
            centroide_latitude += (latitude + latitude_suivante) * croisement

        if abs(somme_croisee) < 1e-12:
            continue

        surface = abs(somme_croisee) / 2
        somme_longitudes += (
            centroide_longitude / (3 * somme_croisee) * surface
        )
        somme_latitudes += (
            centroide_latitude / (3 * somme_croisee) * surface
        )
        surface_totale += surface

    if surface_totale == 0:
        return None

    return (
        somme_longitudes / surface_totale,
        somme_latitudes / surface_totale,
    )


def afficher_carte_ventes_geojson(df):
    st.subheader("Nombre de ventes et prix médians au m²")
    st.caption(
        "Le rayon des cercles représente le volume de ventes,"
        "leur couleur les classe du vert au rouge selon le prix médian au m² "
        "(jusqu'à huit classes)."
    )

    geojson = charger_geojson_communes()

    donnees_villes = df.dropna(
        subset=["nombre_ventes", "prix_m2_median", "code_departement"]
    ).copy()
    donnees_villes["code_departement"] = (
        donnees_villes["code_departement"].astype(int).astype(str).str.zfill(2)
    )
    donnees_villes = donnees_villes.set_index(
        ["nom_commune", "code_departement"]
    )
    features_carte = []
    positions = []
    villes_geojson = set()

    for feature in geojson.get("features", []):
        proprietes = feature.get("properties", {})
        nom_ville = proprietes.get("nom")
        code_commune = str(proprietes.get("code", ""))
        code_departement = code_commune[:2]
        cle_ville = (nom_ville, code_departement)
        if cle_ville not in donnees_villes.index:
            continue

        centroide = _centroide_geojson(feature.get("geometry", {}))
        if centroide is None:
            continue

        longitude, latitude = centroide
        ligne = donnees_villes.loc[cle_ville]
        positions.append(
            {
                "nom_commune": nom_ville,
                "longitude": longitude,
                "latitude": latitude,
                "nombre_ventes": ligne["nombre_ventes"],
                "prix_m2_median": ligne["prix_m2_median"],
            }
        )
        villes_geojson.add(nom_ville)
        features_carte.append(feature)

    if not positions:
        st.info("Aucune des villes sélectionnées n’est présente dans le GeoJSON.")
        return

    # villes_absentes = sorted(set(donnees_villes.index) - villes_geojson)
    # if villes_absentes:
    #     st.warning(
    #         "Ces villes ne sont pas présentes dans communes.geojson et ne "
    #         f"figurent donc pas sur cette carte : {', '.join(villes_absentes)}."
    #     )

    donnees_carte = pd.DataFrame(positions)
    ventes_max = max(donnees_carte["nombre_ventes"].max(), 1)
    donnees_carte["rayon"] = (
        (donnees_carte["nombre_ventes"] / ventes_max) ** 0.5 * 40000
    )

    palette_prix = [
        (0, 100, 0),
        (50, 205, 50),
        (173, 255, 47),
        (255, 255, 0),
        (255, 215, 0),
        (255, 165, 0),  
        (255, 69, 0),
        (178, 34, 34),
    ]
    nombre_prix_distincts = donnees_carte["prix_m2_median"].nunique()

    if nombre_prix_distincts == 1:
        classes_prix = pd.Series(0, index=donnees_carte.index)
        bornes_prix = [
            donnees_carte["prix_m2_median"].iloc[0],
            donnees_carte["prix_m2_median"].iloc[0],
        ]
    else:
        classes_prix, bornes_prix = pd.qcut(
            donnees_carte["prix_m2_median"],
            q=min(8, nombre_prix_distincts),
            labels=False,
            retbins=True,
            duplicates="drop",
        )
        classes_prix = classes_prix.astype(int)

    nombre_classes = len(bornes_prix) - 1
    indices_couleurs = (
        [len(palette_prix) // 2]
        if nombre_classes == 1
        else [
            int(index * (len(palette_prix) - 1) / (nombre_classes - 1))
            for index in range(nombre_classes)
        ]
    )
    couleurs_classes = [
        [*palette_prix[index], 190]
        for index in indices_couleurs
    ]
    donnees_carte["couleur"] = classes_prix.map(
        lambda classe: couleurs_classes[int(classe)]
    )
    donnees_carte["classe_prix"] = classes_prix.map(
        lambda classe: (
            f"{bornes_prix[int(classe)]:,.0f} – "
            f"{bornes_prix[int(classe) + 1]:,.0f} €/m²"
        ).replace(",", " ")
    )

    elements_legende = []
    for index, (borne_basse, borne_haute) in enumerate(
        zip(bornes_prix, bornes_prix[1:])
    ):
        couleur = palette_prix[indices_couleurs[index]]
        libelle = (
            f"{borne_basse:,.0f} – {borne_haute:,.0f} €/m²"
        ).replace(",", " ")
        elements_legende.append(
            f'<span style="display:inline-flex;align-items:center;margin-right:16px;">'
            f'<span style="background:rgb{couleur};width:13px;height:13px;'
            f'border-radius:50%;display:inline-block;margin-right:6px;"></span>'
            f"{libelle}</span>"
        )
    st.markdown(
        '<div style="display:flex;flex-wrap:wrap;gap:4px;">'
        + "".join(elements_legende)
        + "</div>",
        unsafe_allow_html=True,
    )

    couche_communes = pdk.Layer(
        "GeoJsonLayer",
        data={"type": "FeatureCollection", "features": features_carte},
        stroked=True,
        filled=True,
        get_fill_color=[100, 116, 139, 35],
        get_line_color=[71, 85, 105, 180],
        get_line_width=80,
        line_width_min_pixels=1,
        pickable=False,
    )
    couche_ventes = pdk.Layer(
        "ScatterplotLayer",
        data=donnees_carte,
        get_position="[longitude, latitude]",
        get_radius="rayon",
        get_fill_color="couleur",
        radius_min_pixels=7,
        radius_max_pixels=42,
        pickable=True,
        auto_highlight=True,
    )
    vue = pdk.ViewState(
        latitude=46.5,
        longitude=2.2,
        zoom=4.5,
        pitch=0,
    )
    carte = pdk.Deck(
        layers=[couche_communes, couche_ventes],
        initial_view_state=vue,
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        tooltip={
            "html": (
                "<b>{nom_commune}</b><br/>"
                "Ventes : {nombre_ventes}<br/>"
                "Classe de prix : {classe_prix}<br/>"
                "Prix médian au m² : {prix_m2_median} €/m²"
            ),
            "style": {"backgroundColor": "#FFFFFF", "color": "#1F2937"},
        },
    )
    st.pydeck_chart(carte, use_container_width=True, height=600)


def afficher_prix_en_fonction_surface(df, statistique):
    colonnes_statistiques = {
        "Moyenne": {
            "prix_m2": "prix_m2_moyen",
            "surface": "surface_moyenne",
            "adjectif_prix": "moyen",
            "adjectif_surface": "moyenne",
        },
        "Médiane": {
            "prix_m2": "prix_m2_median",
            "surface": "surface_mediane",
            "adjectif_prix": "médian",
            "adjectif_surface": "médiane",
        },
    }
    colonnes = colonnes_statistiques[statistique]
    colonne_prix_m2 = colonnes["prix_m2"]
    colonne_surface = colonnes["surface"]
    libelle_prix_m2 = f"Prix {colonnes['adjectif_prix']} au m²"
    libelle_surface = f"Surface {colonnes['adjectif_surface']}"

    st.subheader(f"{libelle_prix_m2} en fonction de la {libelle_surface.lower()}")

    donnees = df.dropna(
        subset=[
            "code_departement",
            colonne_prix_m2,
            colonne_surface,
        ]
    ).copy()
    donnees = donnees[
        (donnees[colonne_prix_m2] > 0) & (donnees[colonne_surface] > 0)
    ]

    if donnees.empty:
        st.info("Aucune donnée disponible pour construire le nuage de points.")
        return

    donnees["code_departement"] = (
        donnees["code_departement"].astype(int).astype(str).str.zfill(2)
    )
    donnees["ville_departement"] = [
        f"{commune} ({code_departement})"
        for commune, code_departement in zip(
            donnees["nom_commune"], donnees["code_departement"]
        )
    ]
    fig = px.scatter(
        donnees,
        x=colonne_surface,
        y=colonne_prix_m2,
        color="code_departement",
        hover_name="ville_departement",
        hover_data={"nombre_ventes": ":,.0f"},
        labels={
            colonne_surface: f"{libelle_surface} (m²)",
            colonne_prix_m2: f"{libelle_prix_m2} (€/m²)",
            "nombre_ventes": "Nombre de ventes",
            "code_departement": "Département",
        },
        color_discrete_sequence=px.colors.qualitative.Dark24,
    )
    fig.update_traces(marker={"size": 10, "opacity": 0.75})
    fig.update_layout(
        height=550,
        margin=dict(l=10, r=20, t=15, b=10),
        showlegend=True,
        legend_title_text="Département",
    )
    st.plotly_chart(fig, use_container_width=True)


def afficher_top10_flop10(df, statistique):
    """Affiche les villes aux valeurs les plus élevées et les plus faibles."""

    if df.empty:
        st.info("Aucune donnée disponible pour établir les classements.")
        return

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
    indicateurs = [
        (
            f"Prix {colonnes['adjectif_prix']} de vente",
            colonnes["prix"],
            " €",
            0,
            "#2ECC71",
        ),
        (
            f"Prix {colonnes['adjectif_prix']} au m²",
            colonnes["prix_m2"],
            " €/m²",
            0,
            "#E67E22",
        ),
        (
            f"Surface {colonnes['adjectif_surface']}",
            colonnes["surface"],
            " m²",
            1,
            "#8E44AD",
        ),
    ]

    for titre, top in (
        ("Top 10 des villes aux valeurs les plus élevées", True),
        ("Flop 10 des villes aux valeurs les plus faibles", False),
    ):
        st.markdown(f"#### {titre}")
        colonnes_graphiques = st.columns(3)

        for colonne, (libelle, mesure, unite, decimales, couleur) in zip(
            colonnes_graphiques, indicateurs
        ):
            classement = df.dropna(subset=[mesure])
            if classement.empty:
                with colonne:
                    st.info(f"Aucune valeur disponible pour {libelle.lower()}.")
                continue

            donnees = (
                classement.nlargest(10, mesure)
                if top
                else classement.nsmallest(10, mesure)
            ).sort_values(mesure)
            donnees = donnees.copy()
            donnees["ville_departement"] = [
                f"{commune} ({int(code_departement):02d})"
                if pd.notna(code_departement)
                else f"{commune} (?)"
                for commune, code_departement in zip(
                    donnees["nom_commune"], donnees["code_departement"]
                )
            ]

            with colonne:
                st.caption(libelle)
                fig = px.bar(
                    donnees,
                    x=mesure,
                    y="ville_departement",
                    orientation="h",
                    labels={mesure: libelle, "ville_departement": "Ville (département)"},
                    color_discrete_sequence=[couleur],
                )
                fig.update_traces(
                    texttemplate=f"%{{x:,.{decimales}f}}{unite}",
                    textposition="outside",
                    cliponaxis=False,
                )
                fig.update_layout(
                    height=380,
                    margin=dict(l=5, r=45, t=10, b=5),
                    showlegend=False,
                )
                st.plotly_chart(fig, use_container_width=True)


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

    # Filtre en fonction des sélections de l'utilisateur
    categorie = {"Tous": "Maison + appartement"}.get(type_local, type_local)

    df_filtre = df_analyse_cumulee[df_analyse_cumulee["categorie"] == categorie].copy()
    df_filtre_grosses_villes = df_filtre[df_filtre.nombre_ventes > 50].copy()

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

    afficher_4_indicateurs(df_filtre, city, statistique)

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

    afficher_evolution_prix_ventes(evolution_complete, city, categorie, statistique)

    # ---------------------------
    # Affichage de l'évolution mensuelle des prix au m²
    # ---------------------------

    afficher_evolution_prix_m2_ventes(evolution_complete, city, categorie, statistique)

    # ---------------------------
    # Affichage de la carte des villes
    # ---------------------------

    if city == "Toutes les villes (Top 10)":
        # afficher_carte_ventes(df_filtre)
        afficher_carte_ventes_geojson(df_filtre_grosses_villes)

    # ---------------------------
    # Affichage des prix médians au m² en fonction de la surface
    # ---------------------------

    if city == "Toutes les villes (Top 10)":
        afficher_prix_en_fonction_surface(df_filtre_grosses_villes, statistique)

    # ---------------------------
    # Top 10 - Flop 10
    # ---------------------------

    if city == "Toutes les villes (Top 10)":
        # afficher_carte_ventes(df_filtre)
        afficher_top10_flop10(df_filtre_grosses_villes, statistique)
