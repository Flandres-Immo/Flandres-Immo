import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from vues.page1 import afficher_synthese
from vues.page2 import afficher_achat
from vues.page3 import afficher_locatif
from vues.page4 import afficher_revenus



# ---------------------------------------------------------
# 1. PAGE CONFIG & CUSTOM CSS (Matching Figma Card Styling)
# ---------------------------------------------------------
st.set_page_config(
    page_title="Observatoire Immobilier Top 10",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# AUTHENTICATION GATE (Sign in with Google)
# ---------------------------------------------------------
if not st.user.is_logged_in:
    _, center_col, _ = st.columns((1, 1.2, 1))
    with center_col:
        st.write("")
        st.write("")
        with st.container(border=True):
            st.markdown("### 🏢 Observatoire Immobilier Top 10")
            st.caption("ACCÈS RÉSERVÉ")
            st.write("Connectez-vous avec votre compte Google pour accéder aux indicateurs du marché immobilier résidentiel.")
            st.button("Se connecter avec Google", on_click=st.login, type="primary", width="stretch")
    st.stop()


# Charger le fichier CSS externe
def charger_css():
    with open(".streamlit/assets/style.css", encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

charger_css()

NAVY = "#1E3A8A"
TEAL = "#0D9488"
SLATE = "#64748B"

# ---------------------------------------------------------
# 2. SAMPLE DATA (Replace with your DVF / Loyers / INSEE)
# ---------------------------------------------------------
@st.cache_data
def load_sample_data():
    cities = [
        {"ville": "Paris", "lat": 48.8566, "lon": 2.3522, "prix_m2": 9600, "loyer_m2": 31.2, "ventes": 28500, "revenu_median": 31200},
        {"ville": "Nice", "lat": 43.7102, "lon": 7.2620, "prix_m2": 5150, "loyer_m2": 18.5, "ventes": 9800, "revenu_median": 22400},
        {"ville": "Lyon", "lat": 45.7640, "lon": 4.8357, "prix_m2": 4890, "loyer_m2": 16.2, "ventes": 14200, "revenu_median": 25800},
        {"ville": "Bordeaux", "lat": 44.8378, "lon": -0.5792, "prix_m2": 4650, "loyer_m2": 15.8, "ventes": 10500, "revenu_median": 24900},
        {"ville": "Nantes", "lat": 47.2184, "lon": -1.5536, "prix_m2": 3980, "loyer_m2": 14.1, "ventes": 11200, "revenu_median": 24600},
        {"ville": "Rennes", "lat": 48.5734, "lon": 7.7521, "prix_m2": 3820, "loyer_m2": 13.9, "ventes": 8400, "revenu_median": 23100},
        {"ville": "Lille", "lat": 50.6292, "lon": 3.0573, "prix_m2": 3690, "loyer_m2": 14.8, "ventes": 9100, "revenu_median": 22800},
        {"ville": "Montpellier", "lat": 43.6108, "lon": 3.8767, "prix_m2": 3640, "loyer_m2": 14.6, "ventes": 9600, "revenu_median": 21900},
        {"ville": "Toulouse", "lat": 43.6047, "lon": 1.4442, "prix_m2": 3580, "loyer_m2": 13.7, "ventes": 16400, "revenu_median": 24100},
        {"ville": "Marseille", "lat": 43.2965, "lon": 5.3698, "prix_m2": 3490, "loyer_m2": 14.2, "ventes": 24600, "revenu_median": 20800},
    ]
    df = pd.DataFrame(cities)
    df["rendement_brut"] = ((df["loyer_m2"] * 12) / df["prix_m2"] * 100).round(2)
    df["annees_revenus_60m2"] = ((df["prix_m2"] * 60) / df["revenu_median"]).round(1)
    # Capacité d'achat approx (33% du revenu sur 20 ans ~ coeff 180 mensualités équivalentes)
    df["surface_achetable_m2"] = (((df["revenu_median"] / 12) * 0.33 * 185) / df["prix_m2"]).round(0)
    df["taux_effort_t2"] = (((df["loyer_m2"] * 45) / (df["revenu_median"] / 12)) * 100).round(1)
    return df

df_cities = load_sample_data()

# ---------------------------------------------------------
# 3. SIDEBAR FILTERS (Matching Left Panel)
# ---------------------------------------------------------
with st.sidebar:
    # st.divider()
    st.markdown(f"👤 **{st.user.name}**")
    st.caption(st.user.email)
    st.button("Se déconnecter", on_click=st.logout, width="stretch")

    # st.markdown("### 🏢 Observatoire Immobilier Top 10")
    # st.caption("ESPACE D'ANALYSE")
    # st.divider()

    # st.markdown("**FILTRES GLOBAUX**")
    city_options = ["Toutes les villes (Top 10)"] + df_cities["ville"].tolist()
    selected_city = st.selectbox("Villes", city_options, key="city")

    prop_type = st.radio("Type de bien", ["Tous", "Appartement", "Maison"], key="type_local")

    # rooms = st.multiselect(
    #     "Nombre de pièces",
    #     ["T1", "T2", "T3", "T4+"],
    #     default=["T1", "T2", "T3", "T4+"],
    #     key="rooms"
    # )

    year_range = st.slider("Période d'analyse", 2019, 2025, (2019, 2025), key="year_range")

    st.divider()
    st.info("💡 **Un regard sur les métropoles**\n\nComparez prix, loyers et revenus sur les 10 plus grandes villes de France.")
    st.caption("**SOURCES DE DONNÉES**\nDVF • Carte des loyers • INSEE Filosofi")

# Filter data based on selection
df_filtered = df_cities if selected_city == "Toutes les villes (Top 10)" else df_cities[df_cities["ville"] == selected_city]

# ---------------------------------------------------------
# 4. HEADER & TOP 4 KPI CARDS
# ---------------------------------------------------------
# st.caption("MARCHÉ RÉSIDENTIEL / FRANCE")
st.title("Analyse du Marché Immobilier Résidentiel")
# st.markdown("Prix, loyers et pouvoir d'achat : une lecture croisée des 10 grandes villes françaises.")

# k1, k2, k3, k4 = st.columns(4)
# k1.metric("Prix médian au m²", f"{int(df_filtered['prix_m2'].median()):,} €/m²".replace(",", " "), "+2.1% vs 2024")
# k2.metric("Volume de ventes", f"{int(df_filtered['ventes'].sum()):,}".replace(",", " "), "-4.5% vs 2024")
# k3.metric("Loyer moyen au m²", f"{df_filtered['loyer_m2'].mean():.1f} €/m²", "+3.2% vs 2024")
# k4.metric("Années de revenus / 60m²", f"{df_filtered['annees_revenus_60m2'].mean():.1f} ans", "0.0 ans vs 2024", delta_color="off")

st.write("")

# ---------------------------------------------------------
# 5. MAIN NAVIGATION TABS (Page1, Page2, Page3, Page4)
# ---------------------------------------------------------
page1, page2, page3, page4 = st.tabs([
    "📊 page1",
    "🔍 page2",
    "🎯 page3",
    "⏱️ page4"
])
# ===============================================
# vue
# =====================================================
with page1:
    afficher_synthese()

#with page2:
   # afficher_achat()
pass    

with page3:
   afficher_locatif(prop_type)

with page4:
    afficher_revenus(
        ville_selectionnee=None if selected_city == city_options[0] else selected_city,
        type_bien=prop_type,
    )
