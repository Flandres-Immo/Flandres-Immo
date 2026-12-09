from duckdb import df
import numpy as np
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from vues.accueil import get_connection
import json 
from pathlib import Path
from style.style_page3 import COULEURS_RENDEMENT ,styliser_top100
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def afficher_locatif(prop_type: str):
    con = get_connection().cursor()

    # =========================================================
    # 1. PRIX ET LOYERS MOYENS
    # =========================================================
   
# Récupération des données
    df = con.execute("SELECT * FROM prix_moyenne").df()

# Nettoyage du code INSEE
    df["code_commune"] = (
    df["code_commune"].astype(str).str.strip().str.zfill(5))

    df["code_departement"] = df["code_commune"].str[:2]

# Départements à analyser
    departements = [
    "06", "13", "31", "33", "34", "35",
    "44", "59", "62", "75", "69"]

    df = df[df["code_departement"].isin(departements)]

# Regroupement par département
    df_tableau = (
    df.groupby("code_departement", as_index=False)
    .agg({
        "prix_moyen_maisons": "mean",
        "prix_moyen_appartements": "mean",
        "loyer_moyen_maisons": "mean",
        "loyer_moyen_appartements": "mean"
    })
)

# Ordonner les départements
    df_tableau["code_departement"] = pd.Categorical(
    df_tableau["code_departement"],
    categories=departements,
    ordered=True
)

    df_tableau = df_tableau.sort_values("code_departement")

# Titre
    st.subheader("Évolution des prix de vente et des loyers par département")
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    x = df_tableau["code_departement"].astype(str)

    # Prix des maisons
    fig.add_trace(
        go.Scatter(
            x=x,
            y=df_tableau["prix_moyen_maisons"],
            mode="lines+markers",
            name="Prix maisons",
            line=dict(color="#2563EB", width=3)
        ),
        secondary_y=False
    )

    # Prix des appartements
    fig.add_trace(
        go.Scatter(
            x=x,
            y=df_tableau["prix_moyen_appartements"],
            mode="lines+markers",
            name="Prix appartements",
            line=dict(color="#F59E0B", width=3)
        ),
        secondary_y=False
    )

    # Loyers des maisons
    fig.add_trace(
        go.Scatter(
            x=x,
            y=df_tableau["loyer_moyen_maisons"],
            mode="lines+markers",
            name="Loyer maisons",
            line=dict(color="#059669", width=3)
        ),
        secondary_y=True
    )

    # Loyers des appartements
    fig.add_trace(
        go.Scatter(
            x=x,
            y=df_tableau["loyer_moyen_appartements"],
            mode="lines+markers",
            name="Loyer appartements",
            line=dict(color="#8B5CF6", width=3)
        ),
        secondary_y=True
    )

    # Mise en forme
    fig.update_layout(
        height=600,
        template="plotly_white",
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.20,
            xanchor="center",
            x=0.5
        ),
        margin=dict(l=60, r=60, t=40, b=100)
    )

    fig.update_xaxes(
        title_text="Département",
        type="category"
    )

    fig.update_yaxes(
        title_text="Prix de vente (€ / m²)",
        secondary_y=False
    )

    fig.update_yaxes(
        title_text="Loyer (€ / m² / mois)",
        secondary_y=True
    )

    st.plotly_chart(fig, use_container_width=True,key="evolution_prix_loyers")
    st.expander("📊 Analyse" 
                ).write("Cette analyse compare les prix moyens de vente et les loyers des maisons " 
                "et des appartements dans les 11 départements.Elle permet " 
                "d'identifier les différences entre les marchés immobiliers et locatifs selon les territoires.")
    # ===============================================================================================================================
    # 2. CARTE DES PRIX MOYENS PAR DEPARTEMENT
    # ==============================================================================================================================

    
    st.header("Carte des loyers moyens par département")
    # Lire le fichier GeoJSON local
    chemin = Path(__file__).resolve().parents[1] / "Data" / "departements.geojson"

    with open(chemin, "r", encoding="utf-8") as fichier:
        geojson_departements = json.load(fichier)

    # Récupérer les données SQL
    df_carte = con.execute("""
        SELECT *
        FROM prix_moyenne
    """).df()

    # Préparer les codes INSEE
    df_carte["code_commune"] = (
        df_carte["code_commune"].astype(str).str.strip().str.zfill(5)
    )

    # Extraire le code département
    def extraire_departement(code):
        if code.startswith(("2A", "2B")):
            return code[:2]
        elif code.startswith(("97", "98")):
            return code[:3]
        else:
            return code[:2]

    df_carte["code_departement"] = (
        df_carte["code_commune"].apply(extraire_departement)
    )

    # Choisir la colonne du loyer
    if prop_type == "Appartement":
     colonne = "loyer_moyen_appartements"
     titre = "Loyer moyen des appartements (€/m²)"

    elif prop_type == "Maison":
     colonne = "loyer_moyen_maisons"
     titre = "Loyer moyen des maisons (€/m²)"

    else:
      colonne = "loyer_moyen_maisons"
      titre = "Loyer moyen des maisons (€/m²)"

    # Calculer le loyer moyen par département
    df_departement = (
        df_carte.groupby("code_departement", as_index=False)
        .agg(loyer_moyen=(colonne, "mean"))
    )

    # Préparer la liste des 96 départements
    df_geo_dep = pd.DataFrame([
        {
            "code_departement": str(f["properties"]["code"]).strip(),
            "nom_departement": f["properties"]["nom"]
        }
        for f in geojson_departements["features"]
    ])

    # Nettoyer les codes
    df_departement["code_departement"] = (
        df_departement["code_departement"].astype(str).str.strip()
    )

    # Conserver tous les départements
    df_departement = df_geo_dep.merge(
        df_departement,
        on="code_departement",
        how="left"
    )

    # # Vérifier les départements avec des loyers
    # st.write(
    #     "Départements avec des loyers :",
    #     df_departement["loyer_moyen"].notna().sum()
    # )

    # Classes de loyers (€/m²)
    df_departement["classe_loyer"] = pd.cut(
        df_departement["loyer_moyen"],
        bins=[-np.inf, 8, 12, 16, np.inf],
        labels=[
            "Moins de 8 €",
            "8 à 12 €",
            "12 à 16 €",
            "Plus de 16 €"
        ]
    )

    df_departement["classe_loyer"] = (
        df_departement["classe_loyer"]
        .astype("object")
        .fillna("Sans données")
    )

    couleurs = {
        "Moins de 8 €": "#4CAF50",
        "8 à 12 €": "#FF9800",
        "12 à 16 €": "#E53935",
        "Plus de 16 €": "#8E24AA",
        "Sans données": "#D6EAF8"
    }

    # Carte
    fig = px.choropleth(
        df_departement,
        geojson=geojson_departements,
        locations="code_departement",
        featureidkey="properties.code",
        color="classe_loyer",
        color_discrete_map=couleurs,
        hover_name="nom_departement",
        hover_data={
            "loyer_moyen": ":.2f",
            "classe_loyer": True,
            "code_departement": False
        },
        projection="mercator",
        title=titre
    )

    fig.update_geos(
        fitbounds="locations",
        visible=False
    )

    fig.update_layout(height=650)

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 3.RENDEMENT LOCATIF : MAISONS ET APPARTEMENTS
# ==========================================
 
    # ==========================================
    # GRAPHIQUES : RENDEMENT LOCATIF
    # ==========================================

    # Récupération des données
    df_rendement = con.execute("""
        SELECT
            code_commune,
            nom_commune,
            rendement_maisons,
            rendement_appartements
        FROM rendement_locatif
    """).df()

    # Préparation des codes INSEE
    df_rendement["code_commune"] = (
        df_rendement["code_commune"]
        .astype(str)
        .str.strip()
        .str.zfill(5)
    )

    # Extraction du département
    df_rendement["code_departement"] = (
        df_rendement["code_commune"].str[:2]
    )

    # Sélection des 10 départements
    departements_selectionnes = [
        "13", "31", "33", "34", "35",
        "44", "59", "62", "69", "75"
    ]

    df_rendement = df_rendement[
        df_rendement["code_departement"].isin(departements_selectionnes)
    ].copy()

    # Noms des départements
    noms_departements = {
        "13": "Bouches-du-Rhône",
        "31": "Haute-Garonne",
        "33": "Gironde",
        "34": "Hérault",
        "35": "Ille-et-Vilaine",
        "44": "Loire-Atlantique",
        "59": "Nord",
        "62": "Pas-de-Calais",
        "69": "Rhône",
        "75": "Paris"
    }

    df_rendement["nom_departement"] = (
        df_rendement["code_departement"].map(noms_departements)
    )

    # Deux colonnes côte à côte
    col1, col2 = st.columns(2)

    # ==========================================
    # GRAPHIQUE 1 : MAISONS
    # ==========================================

    with col1:

        st.subheader("Rendement locatif des maisons")

        df_maisons = df_rendement.dropna(
            subset=["rendement_maisons"]
        ).copy()

        fig_maisons = px.strip(
            df_maisons,
            x="nom_departement",
            y="rendement_maisons",
            color="nom_departement",
            hover_name="nom_commune",
            hover_data={
                "code_commune": True,
                "rendement_maisons": ":.2f"
            },
            labels={
                "nom_departement": "Département",
                "rendement_maisons": "Rendement locatif (%)"
            }
        )

        fig_maisons.update_traces(
            marker=dict(size=5, opacity=0.65)
        )

        fig_maisons.update_layout(
            height=550,
            showlegend=False,
            xaxis_title="Département",
            yaxis_title="Rendement locatif (%)",
            xaxis_tickangle=-45,
            yaxis=dict(
                range=[5, 25],
                dtick=5,
                ticksuffix="%"
            )
        )

        st.plotly_chart(
            fig_maisons,
            use_container_width=True
        )

    # ==========================================
    # GRAPHIQUE 2 : APPARTEMENTS
    # ==========================================

    with col2:

        st.subheader("Rendement locatif des appartements")

        df_appartements = df_rendement.dropna(
            subset=["rendement_appartements"]
        ).copy()

        fig_appartements = px.strip(
            df_appartements,
            x="nom_departement",
            y="rendement_appartements",
            color="nom_departement",
            hover_name="nom_commune",
            hover_data={
                "code_commune": True,
                "rendement_appartements": ":.2f"
            },
            labels={
                "nom_departement": "Département",
                "rendement_appartements": "Rendement locatif (%)"
            }
        )

        fig_appartements.update_traces(
            marker=dict(size=5, opacity=0.65)
        )

        fig_appartements.update_layout(
            height=550,
            showlegend=False,
            xaxis_title="Département",
            yaxis_title="Rendement locatif (%)",
            xaxis_tickangle=-45,
            yaxis=dict(
                range=[5, 35],
                tickmode="array",
                tickvals=[5, 15, 25, 35],
                ticksuffix="%"
            )
        )

        st.plotly_chart(
            fig_appartements,
            use_container_width=True
        )
    with st.expander("📊 Voir l'analyse du graphique"):
     st.write(""" 
    Ce graphique permet de comparer les prix immobiliers et les rendements locatifs des communes du Nord et du Pas-de-Calais. Les communes situées en haut à gauche sont particulièrement intéressantes : leurs prix sont plus faibles et leur rendement locatif est plus élevé. Elles peuvent représenter des possibilités d'investissement intéressantes, sous réserve de vérifier le nombre de ventes.
    """)    
    # # =========================================================
    # # 3. CARTE INTERACTIVE DES COMMUNES (59 ET 62)
    # # =========================================================

    st.header("Analyse du marché immobilier du Nord et du Pas-de-Calais")
    st.subheader("Prix, loyers et rendement locatif par commune")

    # Charger le GeoJSON des communes
    chemin_communes = (
        Path(__file__).resolve().parents[1]
        / "Data"
        / "communes_59_62.geojson"
    )

    with open(chemin_communes, "r", encoding="utf-8") as fichier:
        geojson_communes = json.load(fichier)

    # Récupérer les données des prix et loyers
    df_prix = con.execute("""
        SELECT *
        FROM prix_moyenne
    """).df()

    # Récupérer les rendements
    df_rendement_communes = con.execute("""
        SELECT *
        FROM rendement_locatif
    """).df()

    # Nettoyer les codes INSEE
    df_prix["code_commune"] = (
        df_prix["code_commune"].astype(str).str.strip().str.zfill(5)
    )

    df_rendement_communes["code_commune"] = (
        df_rendement_communes["code_commune"]
        .astype(str).str.strip().str.zfill(5)
    )

    # Fusionner les données
    df_communes = df_prix.merge(
        df_rendement_communes[
            [
                "code_commune",
                "rendement_maisons",
                "rendement_appartements"
            ]
        ],
        on="code_commune",
        how="left"
    )

    # Garder uniquement le Nord et le Pas-de-Calais
    df_communes = df_communes[
        df_communes["code_commune"].str.startswith(("59", "62"))
    ].copy()

    # Choisir le rendement selon le type de logement
    if prop_type == "Appartement":
        colonne_rendement = "rendement_appartements"
        titre_carte = "Rendement locatif des appartements (%)"
    else:
        colonne_rendement = "rendement_maisons"
        titre_carte = "Rendement locatif des maisons (%)"
    codes_geojson = [
    str(f["properties"]["code"]).zfill(5)
    for f in geojson_communes["features"]]
    # Créer la carte
    fig_communes = px.choropleth(
        df_communes,
        geojson=geojson_communes,
        locations="code_commune",
        featureidkey="properties.code",
        color=colonne_rendement,
        color_continuous_scale="RdYlGn",
        range_color=(3, 12),
        hover_name="nom_commune",
        hover_data={
            "code_commune": True,
            "prix_moyen_maisons": ":.2f",
            "prix_moyen_appartements": ":.2f",
            "loyer_moyen_maisons": ":.2f",
            "loyer_moyen_appartements": ":.2f",
            "rendement_maisons": ":.2f",
            "rendement_appartements": ":.2f"
        },
        labels={
            "code_commune": "Code INSEE",
            "prix_moyen_maisons": "Prix maisons (€/m²)",
            "prix_moyen_appartements": "Prix appartements (€/m²)",
            "loyer_moyen_maisons": "Loyer maisons (€/m²)",
            "loyer_moyen_appartements": "Loyer appartements (€/m²)",
            "rendement_maisons": "Rendement maisons (%)",
            "rendement_appartements": "Rendement appartements (%)"
        },
        
    )

    fig_communes.update_geos(
        fitbounds="locations",
        visible=False
    )

    fig_communes.update_layout(height=700)

    # Afficher la carte et récupérer la commune cliquée
    st.plotly_chart(
    fig_communes,
    use_container_width=True)
#=========================================================================================================
# selection la commune 
#=========================================================================================================
    # Sélectionner une commune
    commune_selectionnee = st.selectbox(
    "Sélectionner une commune",
    sorted(df_communes["nom_commune"].dropna().unique()))

    commune = df_communes[
    df_communes["nom_commune"] == commune_selectionnee].iloc[0]

   

    col1, col2 = st.columns(2)

    with col1:
     st.metric("Prix moyen maisons (€/m²)", round(commune["prix_moyen_maisons"], 2))
     st.metric("Loyer moyen maisons (€/m²)", round(commune["loyer_moyen_maisons"], 2))
     st.metric("Rendement maisons (%)", round(commune["rendement_maisons"], 2))

    with col2:
     st.metric("Prix moyen appartements (€/m²)", round(commune["prix_moyen_appartements"], 2))
     st.metric("Loyer moyen appartements (€/m²)", round(commune["loyer_moyen_appartements"], 2))
     st.metric("Rendement appartements (%)", round(commune["rendement_appartements"], 2))

    # ==========================================
    # TOP 100 DES COMMUNES LES PLUS RENTABLES
    # ==========================================

    st.header("Top 100 des communes les plus rentables")

    # Récupération des données
    df_top100 = con.execute("""
    SELECT
    p.code_commune,
    p.nom_commune,
    p.prix_moyen_maisons,
    p.prix_moyen_appartements,
    p.loyer_moyen_maisons,
    p.loyer_moyen_appartements,
    r.rendement_maisons,
    r.rendement_appartements
    FROM prix_moyenne p
    INNER JOIN rendement_locatif r
    ON TRIM(CAST(p.code_commune AS VARCHAR))
    = TRIM(CAST(r.code_commune AS VARCHAR))
    """).df()

    # Nettoyage des codes INSEE
    df_top100["code_commune"] = (
    df_top100["code_commune"]
    .astype(str)
    .str.strip()
    .str.zfill(5)
    )

    # Filtrer le Nord (59) et le Pas-de-Calais (62)
    df_top100["departement"] = df_top100["code_commune"].str[:2]

    df_top100 = df_top100[
    df_top100["departement"].isin(["59", "62"])
    ].copy()

    df_top100["Département"] = df_top100["departement"].map({
    "59": "Nord",
    "62": "Pas-de-Calais"
    })


    # ==========================================
    # CLASSEMENT DES MAISONS
    # ==========================================

    df_maisons_top100 = (
    df_top100
    .dropna(subset=[
    "prix_moyen_maisons",
    "loyer_moyen_maisons",
    "rendement_maisons"
    ])
    .query("prix_moyen_maisons >= 500 ""and rendement_maisons > 0")
    .sort_values("rendement_maisons", ascending=False)
    .head(100)
    [[
    "nom_commune",
    "Département",
    "prix_moyen_maisons",
    "loyer_moyen_maisons",
    "rendement_maisons"
    ]]
    .rename(columns={
    "nom_commune": "Commune",
    "prix_moyen_maisons": "Prix moyen (€/m²)",
    "loyer_moyen_maisons": "Loyer moyen (€/m²)",
    "rendement_maisons": "Rendement (%)"
    })
    )

    df_maisons_top100.insert(
    0, "Rang", range(1, len(df_maisons_top100) + 1)
    )


    # ==========================================
    # CLASSEMENT DES APPARTEMENTS
    # ==========================================

    df_appartements_top100 = (
    df_top100
    .dropna(subset=[
    "prix_moyen_appartements",
    "loyer_moyen_appartements",
    "rendement_appartements"
    ])
    .query("prix_moyen_appartements >= 500 ""and rendement_appartements > 0")
    .sort_values("rendement_appartements", ascending=False)
    .head(100)
    [[
    "nom_commune",
    "Département",
    "prix_moyen_appartements",
    "loyer_moyen_appartements",
    "rendement_appartements"
    ]]
    .rename(columns={
    "nom_commune": "Commune",
    "prix_moyen_appartements": "Prix moyen (€/m²)",
    "loyer_moyen_appartements": "Loyer moyen (€/m²)",
    "rendement_appartements": "Rendement (%)"
    })
    )

    df_appartements_top100.insert(
    0, "Rang", range(1, len(df_appartements_top100) + 1)
    )
    

    # =========================================================================================================================
    # AFFICHAGE DES DEUX TABLEAUX CÔTE À CÔTE
    # ==========================================================================================================================

    col1, col2 = st.columns(2)

    with col1:

     st.subheader("Top 100 – Maisons")

     st.dataframe(
     styliser_top100(df_maisons_top100),
     use_container_width=True,
     hide_index=True,
     height=500)

     st.download_button(
     label="⬇ Télécharger les maisons",
     data=df_maisons_top100.to_csv(
     index=False, sep=";", encoding="utf-8-sig"),
     file_name="top100_maisons.csv",
     mime="text/csv",
     type="primary",
     use_container_width=True,
     key="download_maisons")


    with col2:

     st.subheader("Top 100 – Appartements")

     st.dataframe(
     styliser_top100(df_appartements_top100),
     use_container_width=True,
     hide_index=True,
     height=500)

     st.download_button(
     label="⬇ Télécharger les appartements",
     data=df_appartements_top100.to_csv(
     index=False, sep=";", encoding="utf-8-sig"),
     file_name="top100_appartements.csv",
     mime="text/csv",
     type="primary",
     use_container_width=True,
     key="download_appartements")

#=========================================================================================================================
#graphe 
#==========================================================================================================================


# Comparaison Top 10 maisons / appartements

    maisons = df_maisons_top100.head(10)
    appartements = df_appartements_top100.head(10)

    comparaison = pd.concat([
    maisons.assign(Type="Maisons"),
    appartements.assign(Type="Appartements")])

    comparaison["Commune - Département"] = (
    comparaison["Commune"] + " (" + comparaison["Département"] + ")")

    fig = px.bar(
    comparaison,
    x="Commune - Département",
    y="Rendement (%)",
    color="Type",
    barmode="group",
    text_auto=".1f",
    color_discrete_map={
        "Maisons": "#2563EB",
        "Appartements": "#F59E0B"
    },
    title="Comparaison du rendement locatif : maisons vs appartements")

    fig.update_layout(
    template="plotly_white",
    height=550,
    xaxis_title="Communes",
    yaxis_title="Rendement locatif (%)",
    xaxis_tickangle=-40)

    st.plotly_chart(
    fig,
    use_container_width=True,
    key="comparaison_top10")
    st.expander("📊 Analyse" 
                    ).write("Les 10 communes les plus rentables montrent que le Pas-de-Calais "
    "offre des rendements locatifs plus élevés que le Nord. "
    "Il représente donc une piste intéressante pour investir, "
    "avec des rendements pouvant atteindre 26,7 % pour les appartements.")
