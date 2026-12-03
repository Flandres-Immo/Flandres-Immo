
import os
import sys
import signal
import duckdb
import numpy as np
import pandas as pd

import plotly.express as px
from pathlib import Path
import streamlit as st
import base64


# Database folder
PATH_FOLDER_DB = "Database/"
DUCK_DB_FILE = "dashboard.duckdb"

# Analyse folder
PATH_FOLDER_ANALYSE = "Analyse/"



# =====================================
# CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Ventes immobilières",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Chemin vers la base de données
BASE_DIR = Path(__file__).resolve().parent
# DB_PATH = BASE_DIR / "Database" / "dashboard.duckdb"



# =====================================
# CONNEXION À DUCKDB
# =====================================

@st.cache_resource
def get_connection():
    return duckdb.connect(PATH_FOLDER_DB + DUCK_DB_FILE)
    # return duckdb.connect(str(DB_PATH), read_only=True)

con = get_connection()


# =====================================
# RÉCUPÉRATION DES ANALYSES (à travers les vues)
# =====================================

nombre_ventes = con.execute("""
    SELECT * FROM volume_ventes;
""").df().values.item(0)

 #nombre_ventes = con.execute("""
#     #SELECT * FROM volume_ventes;
# #""").df().values.item(0)

# nombre_ventes_maisons = con.execute("""
#     SELECT * FROM volume_ventes_maisons;
# """).df().values.item(0)

# nombre_ventes_appartements = con.execute("""
#     SELECT * FROM volume_ventes_appartements;
# """).df().values.item(0)

# df_evolution = con.execute("""
#     SELECT * FROM evolution_ventes;
# """).df()

prix_median_m2_maison = con.execute("""
    SELECT * FROM prix_median_m2_maison;
""").df().values.item(0)
# =====================================
# AFFICHAGE
# =====================================

st.sidebar.header("Filtres")

st.title("Ventes imobilières")
st.subheader("Données des ventes immobilières")


synthese, page2, page3, page4 = st.tabs(["📊 Synthèse", "🔍 page2", "🎯 page3", "⏱️ page4"], on_change="rerun")

with synthese:
    col1, col2, col3 = st.columns(3)
    col1.metric("Total", nb, delta_color="yellow")
    # # Indicateur principal
    # st.metric(
    #     label="Nombre total de ventes",
    #     value=f"{nombre_ventes:,}".replace(",", " ")
    # )

    col1.metric("Total", nombre_ventes, delta_color="yellow")
    col2.metric("Ventes maisons", nombre_ventes_maisons, f"{nombre_ventes_maisons / nombre_ventes:.1%} du total", delta_color="green")
    col3.metric("Ventes appartements", nombre_ventes_appartements, f"{nombre_ventes_appartements / nombre_ventes:.1%} du total", delta_color="blue")


    # # Evolution
    # df_evolution = df_evolution.sort_values("mois")

    # fig = px.bar(
    #     df_evolution,
    #     x="mois",
    #     y="nb_ventes",
    #     title="Nombre de ventes immobilières par mois",
    #     labels={
    #         "mois": "Mois",
    #         "nb_ventes": "Nombre de ventes"
    #     }
    # )

    # fig.update_layout(
    #     xaxis=dict(
    #         tickformat="%m/%Y",
    #         title="Mois"
    #     ),
    #     yaxis_title="Nombre de ventes",
    #     hovermode="x unified"
    # )

    # st.plotly_chart(fig, use_container_width=True)
