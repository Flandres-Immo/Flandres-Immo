import logging

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from vues.page1 import afficher_synthese
from vues.page2 import afficher_achat
from vues.page3 import afficher_locatif
from vues.page4 import afficher_revenus
from vues.accueil import decrire_erreur
from streamlit_extras.stylable_container import stylable_container
from rgpd.journal import est_autorise, journaliser
from vues.clients import afficher_clients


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

# ---------------------------------------------------------
# HABILITATION : seuls les comptes de la table utilisateurs entrent
# ---------------------------------------------------------
if not est_autorise(st.user.email):
    # Tracer le refus une seule fois par session (Streamlit relance le script à chaque clic)
    if not st.session_state.get("refus_journalise", False):
        journaliser(st.user.email, False)
        st.session_state["refus_journalise"] = True
    _, center_col, _ = st.columns((1, 1.2, 1))
    with center_col:
        st.error(f"Vous n'êtes pas habilité à accéder à cette application ({st.user.email}).")
        st.caption("Contactez l'administrateur pour demander un accès.")
        st.button("Se déconnecter", on_click=st.logout, width="stretch")
    st.stop()

# Journaliser la connexion une seule fois par session (RGPD, rgpd/journal.py)
if not st.session_state.get("connexion_journalisee", False):
    journaliser(st.user.email, True)
    st.session_state["connexion_journalisee"] = True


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
# ==========================================
# EN-TÊTE AVEC PHOTO DE COUVERTURE
# ==========================================

col_titre, col_image = st.columns([1.95, 2.5], gap="small")



with col_titre:
    st.markdown("""
    <div style="
        background:#EDE3D2;
        color:#344C3D;
        display:inline-block;
        padding:10px 20px;
        border-radius:30px;
        font-weight:700;
        margin-bottom:15px;">
        🏠 MARCHÉ RÉSIDENTIEL / FRANCE
    </div>

    <h1 style="
        color:#344C3D;
        font-size:36px;
        border-left:6px solid #68856F;
        padding-left:15px;">
        Analyse du Marché Immobilier Résidentiel
    </h1>

    <p style="color:#344C3D; font-size:17px;">
        Prix, loyers et pouvoir d'achat : une lecture croisée
        des 10 grandes villes françaises.
    </p>
    """, unsafe_allow_html=True)

with col_image:
    st.image(
        ".streamlit/assets/maison_nord.png",
        use_container_width=True
    )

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

    st.markdown("""
    <div class="logo-flandres">
        <svg viewBox="0 0 100 65" width="100" height="65">
            <path d="M8 35 L50 5 L92 35"
                  fill="none" stroke="#F5F1E8"
                  stroke-width="5" stroke-linecap="round"/>
            <rect x="39" y="34" width="22" height="25"
                  fill="#F5F1E8"/>
            <rect x="43" y="38" width="6" height="7"
                  fill="#344C3D"/>
            <rect x="52" y="38" width="6" height="7"
                  fill="#344C3D"/>
        </svg>
        <h1>Flandres-Immo</h1>
        <p>— Observatoire Immobilier —</p>
    </div>
    """, unsafe_allow_html=True)

    

    # Le reste de ta sidebar...



with st.sidebar:
    st.markdown(f"👤 **{st.user.name}**")
    st.caption(f"✉️{st.user.email}")
    st.button("Se déconnecter", on_click=st.logout, width="stretch")
    city_options = ["11 départements", "Les 10 plus grandes villes"] + df_cities["ville"].tolist()
    selected_city = st.selectbox("Choisir les villes", city_options, key="city")
    prop_type = st.radio("Type de bien", ["Tous", "Appartement", "Maison"], key="type_local")
    st.divider()
    st.info("💡 **Un regard sur les métropoles**\n\nComparez prix, loyers et revenus sur les 10 plus grandes villes de France.")
    st.caption("**SOURCES DE DONNÉES**\nDVF • Carte des loyers • INSEE Filosofi")

# Filter data based on selection
# df_filtered = df_cities if selected_city == "Toutes les villes (Top 10)" else df_cities[df_cities["ville"] == selected_city]

# ---------------------------------------------------------
# 4. HEADER & TOP 4 KPI CARDS
# ---------------------------------------------------------
# ==========================================
# KPI - VOLUME DES DONNÉES IMMOBILIÈRES
# ==========================================
k1, k2, k3, k4 = st.columns(4)

kpis = [
    (k1, "🏘️", "Total DVF", "1 579 851", "Maisons et appartements", "#E5EBD9"),
    (k2, "🪙", "Total des loyers", "34 540", "Données locatives", "#F3E6D5"),
    (k3, "🏡", " maisons", "693 011", "Mutations immobilières", "#E5EBD9"),
    (k4, "🏢", "appartements ", "886 840", "Mutations immobilières", "#F3E6D5")
]

for col, icon, label, value, detail, bg in kpis:
    with col:
        st.markdown(f"""
        <div style="
            background:{bg};
            padding:20px;
            border-radius:22px;
            min-height:145px;">
            <div style="font-size:16px; color:#344C3D; font-weight:600;">
                {icon} &nbsp; {label}
            </div>
            <div style="font-size:29px; font-weight:800; color:#111; margin-top:18px;">
                {value}
            </div>
            <div style="font-size:14px; color:#526F5B; margin-top:8px;">
                {detail}
            </div>
        </div>
        """, unsafe_allow_html=True)

st.write("")

# ---------------------------------------------------------
# 5. MAIN NAVIGATION TABS (Page1, Page2, Page3, Page4)
# ---------------------------------------------------------
st.markdown("""
<style>

/* Conteneur */
div[data-testid="stTabs"] [role="tablist"] {
    gap: 12px !important;
    border-bottom: none !important;
}

/* Tous les onglets */
div[data-testid="stTabs"] [role="tab"] {
    background: #F3F1E9 !important;
    color: #304C3D !important;
    border-radius: 30px !important;
    padding: 10px 20px !important;
    height: 48px !important;
    border: none !important;
    position: relative !important;
}

/* Texte des onglets */
div[data-testid="stTabs"] [role="tab"] p {
    color: #304C3D !important;
    font-weight: 600 !important;
}

/* Onglet sélectionné */
div[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    background: #304C3D !important;
}

/* Texte blanc sur l'onglet sélectionné */
div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {
    color: #FFFFFF !important;
}

/* Trait rouge */
div[data-testid="stTabs"] [role="tab-highlight"] {
    background-color: #D62839 !important;
    height: 3px !important;
    border-radius: 5px !important;
}

/* Supprimer la bordure générale */
div[data-testid="stTabs"] [role="tab-border"] {
    display: none !important;
}

</style>
""", unsafe_allow_html=True)

page1, page2, page3, page4, page_clients = st.tabs([
    "📊 Synthèse",
    "🔍 Focus sur les villes",
    "💰 Locatif & Rentabilité",
    "📈 Corrélations & Taux d'emprunt",
    "👥 Clients"
])
# page1, page2, page3, page4 = st.tabs([
#     "📊 Synthèse",
#     "🔍 Focus sur les villes",
#     "💰Locatif & Rentabilité",
#     "📈 Corrélations & Taux d'emprunt"
# ])

# ===============================================
# vue
# =====================================================

def afficher_page(nom_page, fonction, *args, **kwargs):
    """Affiche une page ; si elle plante, l'erreur reste dans son onglet et les onglets suivants s'affichent.

    st.stop() et les rechargements de Streamlit ne sont pas des Exception : ils ne sont pas interceptés.
    """
    try:
        fonction(*args, **kwargs)
    except Exception as erreur:
        logging.getLogger(__name__).exception("Erreur dans la page « %s »", nom_page)
        st.error(f"La page « {nom_page} » n'a pas pu s'afficher entièrement : {decrire_erreur(erreur)}")


with page1:
    afficher_page("Synthèse", afficher_synthese)

with page2:
    afficher_page("Focus sur les villes", afficher_achat, selected_city, prop_type)

with page3:
    afficher_page("Locatif & Rentabilité", afficher_locatif, prop_type)

with page4:
    afficher_page(
        "Corrélations & Taux d'emprunt",
        afficher_revenus,
        # Les deux premiers choix ("11 départements", "Les 10 plus grandes villes") ne filtrent pas de ville
        ville_selectionnee=None if selected_city in city_options[:2] else selected_city,
        type_bien=prop_type,
    )

with page_clients:
    afficher_page("Clients", afficher_clients)

