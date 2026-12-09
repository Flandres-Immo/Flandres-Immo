import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from vues.page1 import afficher_synthese
from vues.page2 import afficher_achat
from vues.page3 import afficher_locatif
from vues.page4 import afficher_revenus
from streamlit_extras.stylable_container import stylable_container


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
# style_hide_streamlit = \
#     """
#     <style>
#     MainMenu { visibility: hidden; }
#     footer { visibility: hidden; }
#     header { visibility: hidden; }
#     body { background-color: linen; }
#     { color: red; text-align: center; margin-left: 40px; mergin-top : -100px  }
#     </style>
#     """
# st.markdown(style_hide_streamlit, unsafe_allow_html=True)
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
    # st.divider()
    st.markdown(f"👤 **{st.user.name}**")
    st.caption(f"✉️{st.user.email}")
    st.button("Se déconnecter", on_click=st.logout, width="stretch")

    # st.markdown("### 🏢 Observatoire Immobilier Top 10")
    # st.caption("ESPACE D'ANALYSE")
    # st.divider()

    # st.markdown("**FILTRES GLOBAUX**")
    city_options = ["Toutes les villes (Top 10)"] + df_cities["ville"].tolist()
    selected_city = st.selectbox("Villes", city_options, key="city")

    prop_type = st.radio("Type de bien", ["Tous", "Appartement", "Maison"], key="type_local")

    

    year_range = st.slider("Période d'analyse", 2019, 2025, (2019, 2025), key="year_range")

    st.divider()
    st.info("💡 **Un regard sur les métropoles**\n\nComparez prix, loyers et revenus sur les 10 plus grandes villes de France.")
    st.caption("**SOURCES DE DONNÉES**\nDVF • Carte des loyers • INSEE Filosofi")

# Filter data based on selection
# df_filtered = df_cities if selected_city == "Toutes les villes (Top 10)" else df_cities[df_cities["ville"] == selected_city]

# ---------------------------------------------------------
# 4. HEADER & TOP 4 KPI CARDS
# ---------------------------------------------------------
# st.caption("MARCHÉ RÉSIDENTIEL / FRANCE")
# st.title("Analyse du Marché Immobilier Résidentiel")
# st.write("")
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

with page2:
    afficher_achat(selected_city, prop_type, year_range)

with page3:
    afficher_locatif(prop_type)

with page4:
    afficher_revenus(
        ville_selectionnee=None if selected_city == city_options[0] else selected_city,
        type_bien=prop_type,
    )

# # ==================== TAB 1: VUE D'ENSEMBLE ====================

# with tab1:
#     col_left, col_right = st.columns([0.6, 0.4])

#     with col_left:
#         with st.container(border=True):
#             st.subheader("Classement des prix médians au m²")
#             fig_bar = px.bar(
#                 df_cities.sort_values("prix_m2"),
#                 x="prix_m2", y="ville", orientation="h",
#                 text="prix_m2", color_discrete_sequence=[NAVY]
#             )
#             fig_bar.update_traces(texttemplate="%{text} €", textposition="outside")
#             fig_bar.update_layout(height=360, margin=dict(l=0, r=30, t=10, b=0), xaxis_title="", yaxis_title="")
#             st.plotly_chart(fig_bar, width="stretch")

#     with col_right:
#         with st.container(border=True):
#             st.subheader("Le marché en un coup d'œil")
#             fig_map = px.scatter_map(
#                 df_cities, lat="lat", lon="lon", size="ventes", color="prix_m2",
#                 hover_name="ville", color_continuous_scale=[TEAL, NAVY],
#                 zoom=4.4, center={"lat": 46.6, "lon": 2.3}, map_style="carto-positron"
#             )
#             fig_map.update_layout(height=360, margin=dict(l=0, r=0, t=10, b=0), coloraxis_showscale=False)
#             st.plotly_chart(fig_map, width="stretch")

#     with st.container(border=True):
#         st.subheader("Tableau comparatif des 10 métropoles")
#         st.dataframe(
#             df_cities[["ville", "prix_m2", "loyer_m2", "rendement_brut", "revenu_median", "ventes"]],
#             column_config={
#                 "ville": "Ville",
#                 "prix_m2": st.column_config.ProgressColumn("Prix médian (€/m²)", format="%d €", min_value=0, max_value=11000),
#                 "loyer_m2": st.column_config.NumberColumn("Loyer (€/m²)", format="%.1f €"),
#                 "rendement_brut": st.column_config.NumberColumn("Rendement brut", format="%.2f %%"),
#                 "revenu_median": st.column_config.NumberColumn("Revenu médian INSEE", format="%d €"),
#                 "ventes": st.column_config.NumberColumn("Ventes DVF", format="%d")
#             },
#             hide_index=True, width="stretch"
#         )

# ==================== TAB 2: MARCHÉ ACHAT (DVF) ====================
# with tab2:
#     r1_c1, r1_c2 = st.columns(2)
#     with r1_c1:
#         with st.container(border=True):
#             st.subheader("Évolution des prix au m² (2019–2025)")
#             years = list(range(2019, 2026))
#             df_trend = pd.DataFrame({
#                 "Année": years,
#                 "Paris": [10100, 10550, 10680, 10450, 9950, 9550, 9600],
#                 "Lyon": [4500, 4900, 5250, 5300, 5020, 4850, 4890],
#                 "Moyenne Top 10": [4400, 4650, 4900, 5050, 4900, 4800, 4850]
#             })
#             fig_line = px.line(df_trend, x="Année", y=["Paris", "Lyon", "Moyenne Top 10"],
#                                color_discrete_map={"Paris": NAVY, "Lyon": TEAL, "Moyenne Top 10": SLATE})
#             fig_line.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0), legend_title="")
#             st.plotly_chart(fig_line, width="stretch")

#     with r1_c2:
#         with st.container(border=True):
#             st.subheader("Dynamique des ventes trimestrielles")
#             quarters = [f"{y}-T{q}" for y in range(2022, 2026) for q in range(1, 5)]
#             volumes = [41000, 44500, 46000, 42000, 38000, 40500, 39000, 35000, 32000, 34500, 35000, 33000, 34000, 36500, 36000, 35800]
#             fig_q = px.bar(x=quarters, y=volumes, color_discrete_sequence=[NAVY])
#             fig_q.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0), xaxis_title="", yaxis_title="Transactions")
#             st.plotly_chart(fig_q, width="stretch")

#     r2_c1, r2_c2 = st.columns(2)
#     with r2_c1:
#         with st.container(border=True):
#             st.subheader("Répartition par typologie")
#             fig_donut = px.pie(
#                 names=["T1", "T2", "T3", "T4+"], values=[18, 32, 31, 19],
#                 hole=0.55, color_discrete_sequence=[NAVY, "#2563EB", TEAL, "#5EEAD4"]
#             )
#             fig_donut.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0))
#             st.plotly_chart(fig_donut, width="stretch")

#     with r2_c2:
#         with st.container(border=True):
#             st.subheader("Dispersion des prix par ville")
#             np.random.seed(42)
#             box_rows = []
#             for _, row in df_cities.iterrows():
#                 samples = np.random.normal(row["prix_m2"], row["prix_m2"] * 0.18, 60)
#                 for s in samples:
#                     box_rows.append({"Ville": row["ville"], "Prix/m²": s})
#             fig_box = px.box(pd.DataFrame(box_rows), x="Prix/m²", y="Ville", color_discrete_sequence=[TEAL])
#             fig_box.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0), yaxis_title="")
#             st.plotly_chart(fig_box, width="stretch")

# ==================== TAB 3: LOCATIF & RENTABILITÉ ====================
# with tab3:
#     with st.container(border=True):
#         st.subheader("Matrice Prix d'achat vs. Loyer au m²")
#         fig_scatter = px.scatter(
#             df_cities, x="prix_m2", y="loyer_m2", text="ville",
#             size="ventes", color_discrete_sequence=[NAVY]
#         )
#         fig_scatter.update_traces(textposition="top center")
#         x_vals = np.linspace(3000, 10500, 100)
#         for rate, dash in [(0.03, "dot"), (0.05, "dash"), (0.07, "dashdot")]:
#             fig_scatter.add_trace(go.Scatter(
#                 x=x_vals, y=(x_vals * rate) / 12, mode="lines",
#                 name=f"Rendement brut {int(rate*100)}%",
#                 line=dict(color=TEAL, dash=dash, width=1.5)
#             ))
#         fig_scatter.update_layout(
#             height=360, margin=dict(l=0, r=0, t=10, b=0),
#             xaxis_title="Prix d'achat (€/m²)", yaxis_title="Loyer mensuel (€/m²)"
#         )
#         st.plotly_chart(fig_scatter, width="stretch")

#     r3_c1, r3_c2 = st.columns(2)
#     with r3_c1:
#         with st.container(border=True):
#             st.subheader("Rentabilité brute par surface (T1 vs T3)")
#             df_yield = pd.DataFrame({
#                 "Ville": ("Paris", "Lyon", "Bordeaux", "Lille", "Marseille") * 2,
#                 "Typologie": ("Studio / T1",) * 5 + ("T3",) * 5,
#                 "Rendement (%)": (4.3, 4.5, 4.6, 5.4, 5.6, 3.6, 3.8, 3.9, 4.5, 4.7)
#             })
#             fig_y = px.bar(
#                 df_yield, x="Ville", y="Rendement (%)", color="Typologie",
#                 barmode="group", color_discrete_sequence=[NAVY, TEAL]
#             )
#             fig_y.update_layout(height=280, margin=dict(l=0, r=0, t=10, b=0))
#             st.plotly_chart(fig_y, width="stretch")

#     with r3_c2:
#         with st.container(border=True):
#             st.subheader("Évolution comparée : Prix vs. Loyers (Base 100)")
#             df_idx = pd.DataFrame({
#                 "Année": tuple(range(2019, 2026)),
#                 "Indice Prix Achat": (100, 105.8, 111.6, 114.4, 109.5, 106.5, 108.1),
#                 "Indice Loyers": (100, 101.5, 103.0, 106.5, 110.2, 113.8, 117.4)
#             })
#             fig_idx = px.line(
#                 df_idx, x="Année", y=["Indice Prix Achat", "Indice Loyers"],
#                 color_discrete_map={"Indice Prix Achat": NAVY, "Indice Loyers": TEAL}
#             )
#             fig_idx.update_layout(height=280, margin=dict(l=0, r=0, t=10, b=0), legend_title="")
  #          st.plotly_chart(fig_idx, width="stretch")

# ==================== TAB 4: POUVOIR D'ACHAT & REVENUS ====================
# with tab4:
#     r4_c1, r4_c2 = st.columns(2)
#     with r4_c1:
#         with st.container(border=True):
#             st.subheader("Surface achetable avec un revenu médian (m²)")
#             fig_surf = px.bar(
#                 df_cities.sort_values("surface_achetable_m2"),
#                 x="surface_achetable_m2", y="ville", orientation="h",
#                 text="surface_achetable_m2", color_discrete_sequence=[NAVY]
#             )
#             fig_surf.add_vline(x=50, line_dash="dash", line_color=TEAL, annotation_text="Seuil 50 m²")
#             fig_surf.update_traces(texttemplate="%{text} m²", textposition="outside")
#             fig_surf.update_layout(height=340, margin=dict(l=0, r=30, t=10, b=0), xaxis_title="m²", yaxis_title="")
#             st.plotly_chart(fig_surf, width="stretch")

#     with r4_c2:
#         with st.container(border=True):
#             st.subheader("Taux d'effort locatif (Loyer T2 45m² / Revenu médian)")
#             df_effort = df_cities.sort_values("taux_effort_t2").copy()
#             df_effort["Alerte"] = np.where(df_effort["taux_effort_t2"] > 33, "> 33% (Tension)", "<= 33% (Soutenable)")
#             fig_eff = px.bar(
#                 df_effort, x="taux_effort_t2", y="ville", orientation="h",
#                 color="Alerte", text="taux_effort_t2",
#                 color_discrete_map={"> 33% (Tension)": "#E11D48", "<= 33% (Soutenable)": TEAL}
#             )
#             fig_eff.add_vline(x=33, line_dash="dash", line_color="#E11D48")
#             fig_eff.update_traces(texttemplate="%{text}%", textposition="outside")
#             fig_eff.update_layout(height=340, margin=dict(l=0, r=30, t=10, b=0), xaxis_title="% du revenu", yaxis_title="")
#             st.plotly_chart(fig_eff, width="stretch")

#     with st.container(border=True):
#         st.subheader("Synthèse Pouvoir d'Achat & Niveau de Vie (INSEE + DVF)")
#         c_info1, c_info2, c_info3 = st.columns(3)
#         c_info1.info(f"**Revenu médian local**\n\n{int(df_filtered['revenu_median'].mean()):,} € / an".replace(",", " "))
#         c_info2.info(f"**Surface finançable (33% effort)**\n\n{int(df_filtered['surface_achetable_m2'].mean())} m²")
#         c_info3.info(f"**Taux d'effort locatif moyen (T2)**\n\n{df_filtered['taux_effort_t2'].mean():.1f} % du revenu")
