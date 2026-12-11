import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date
from vues.accueil import get_connection


MUTATIONS_CTE = """
types_par_mutation AS (
    SELECT
        id_mutation,
        COUNT(DISTINCT type_local) AS nombre_types,
        MIN(type_local) AS type_local_unique
    FROM ventes
    WHERE id_mutation IS NOT NULL
      AND type_local IN ('Maison', 'Appartement')
    GROUP BY id_mutation
),
ventes_par_mutation AS (
    SELECT
        id_mutation,
        MIN(date_mutation) AS date_mutation,
        MAX(valeur_fonciere) AS valeur_transaction,
        SUM(surface_reelle_bati) AS surface_totale
    FROM ventes
    WHERE id_mutation IS NOT NULL
      AND date_mutation IS NOT NULL
      AND type_local IN ('Maison', 'Appartement')
      AND valeur_fonciere > 0
      AND surface_reelle_bati > 0
    GROUP BY id_mutation
),
mutations AS (
    SELECT
        ventes_par_mutation.*,
        types_par_mutation.nombre_types,
        types_par_mutation.type_local_unique
    FROM ventes_par_mutation
    JOIN types_par_mutation USING (id_mutation)
)
"""

MOIS_FRANCAIS = {
    1: "Janvier",
    2: "Février",
    3: "Mars",
    4: "Avril",
    5: "Mai",
    6: "Juin",
    7: "Juillet",
    8: "Août",
    9: "Septembre",
    10: "Octobre",
    11: "Novembre",
    12: "Décembre",
}


def format_fr(val: float, decimals: int = 0, suffix: str = "") -> str:
    if pd.isna(val):
        return "N/A"
    formatted = f"{val:,.{decimals}f}".replace(",", " ").replace(".", ",")
    return f"{formatted}{suffix}"


def require_monthly_values(
    piv: pd.DataFrame,
    type_local: str,
    year: int,
    months: range,
    metric_label: str = "prix",
) -> pd.Series:
    if year not in piv.columns:
        raise ValueError(
            f"année {year} manquante pour les {type_local.lower()}s ({metric_label})"
        )

    values = piv.reindex(months)[year]
    invalid_months = values.index[values.isna() | (values <= 0)].tolist()
    if invalid_months:
        months_missing = ", ".join(MOIS_FRANCAIS[month] for month in invalid_months)
        raise ValueError(
            f"{metric_label} absents ou invalides pour les {type_local.lower()}s "
            f"en {months_missing} {year}"
        )

    return values


@st.cache_data(ttl=3600)
def load_dashboard_data():
    con = get_connection()

    # Align volume counts with valid mutations so denominators and numerators match
    statistiques = con.execute(f"""
        WITH {MUTATIONS_CTE}
        SELECT
            COUNT(*) AS nombre_ventes,
            SUM(CASE WHEN nombre_types = 1 AND type_local_unique = 'Maison' THEN 1 ELSE 0 END)
                AS nombre_ventes_maison,
            SUM(CASE WHEN nombre_types = 1 AND type_local_unique = 'Appartement' THEN 1 ELSE 0 END)
                AS nombre_ventes_appartement,
            SUM(CASE WHEN nombre_types > 1 THEN 1 ELSE 0 END)
                AS nombre_ventes_mixtes,
            MEDIAN(valeur_transaction / NULLIF(surface_totale, 0))
                AS prix_median_m2,
            MEDIAN(CASE WHEN nombre_types = 1 AND type_local_unique = 'Maison'
                        THEN valeur_transaction / NULLIF(surface_totale, 0) END)
                AS prix_median_m2_maison,
            MEDIAN(CASE WHEN nombre_types = 1 AND type_local_unique = 'Appartement'
                        THEN valeur_transaction / NULLIF(surface_totale, 0) END)
                AS prix_median_m2_appartement
        FROM mutations
    """).fetchone()

    df_prix_annee = con.execute(f"""
        WITH {MUTATIONS_CTE}
        SELECT
            EXTRACT(YEAR FROM date_mutation)::INTEGER AS annee,
            type_local_unique AS type_local,
            MEDIAN(valeur_transaction / NULLIF(surface_totale, 0)) AS prix_median_m2
        FROM mutations
        WHERE nombre_types = 1
          AND date_mutation >= DATE '2022-01-01'
          AND date_mutation < DATE '2026-01-01'
        GROUP BY annee, type_local_unique
        ORDER BY annee, type_local_unique
    """).df()

    df_mensuel = con.execute(f"""
        WITH {MUTATIONS_CTE}
        SELECT
            DATE_TRUNC('month', date_mutation)::DATE AS mois,
            type_local_unique AS type_local,
            COUNT(*) AS nombre_transactions,
            MEDIAN(valeur_transaction / NULLIF(surface_totale, 0)) AS prix_median_m2
        FROM mutations
        WHERE nombre_types = 1
          AND date_mutation >= DATE '2025-01-01'
          AND date_mutation < DATE '2026-07-01'
        GROUP BY mois, type_local_unique
        ORDER BY mois, type_local_unique
    """).df()

    df_saisonnier = con.execute(f"""
        WITH {MUTATIONS_CTE},
        prix_mensuels AS (
            SELECT
                EXTRACT(YEAR FROM date_mutation)::INTEGER AS annee,
                EXTRACT(MONTH FROM date_mutation)::INTEGER AS numero_mois,
                type_local_unique AS type_local,
                MEDIAN(valeur_transaction / NULLIF(surface_totale, 0)) AS prix_median_m2
            FROM mutations
            WHERE nombre_types = 1
              AND date_mutation >= DATE '2022-01-01'
              AND date_mutation < DATE '2026-01-01'
            GROUP BY annee, numero_mois, type_local_unique
        ),
        prix_annuels AS (
            SELECT
                EXTRACT(YEAR FROM date_mutation)::INTEGER AS annee,
                type_local_unique AS type_local,
                MEDIAN(valeur_transaction / NULLIF(surface_totale, 0))
                    AS prix_median_m2_annuel
            FROM mutations
            WHERE nombre_types = 1
              AND date_mutation >= DATE '2022-01-01'
              AND date_mutation < DATE '2026-01-01'
            GROUP BY annee, type_local_unique
        )
        SELECT
            prix_mensuels.numero_mois,
            prix_mensuels.type_local,
            AVG(
                100.0 * prix_mensuels.prix_median_m2
                / NULLIF(prix_annuels.prix_median_m2_annuel, 0)
            ) AS indice_saisonnier,
            COUNT(*) AS nombre_annees
        FROM prix_mensuels
        JOIN prix_annuels USING (annee, type_local)
        GROUP BY prix_mensuels.numero_mois, prix_mensuels.type_local
        ORDER BY prix_mensuels.numero_mois, prix_mensuels.type_local
    """).df()
    df_saisonnier["mois"] = df_saisonnier["numero_mois"].map(MOIS_FRANCAIS)

    # Full monthly history (2021-2026) for dynamic backtesting & 2026 H2 forecasts
    df_historique_complet = con.execute(f"""
        WITH {MUTATIONS_CTE}
        SELECT
            EXTRACT(YEAR FROM date_mutation)::INTEGER AS annee,
            EXTRACT(MONTH FROM date_mutation)::INTEGER AS numero_mois,
            type_local_unique AS type_local,
            COUNT(*) AS nombre_transactions,
            MEDIAN(valeur_transaction / NULLIF(surface_totale, 0)) AS prix_median_m2
        FROM mutations
        WHERE nombre_types = 1
          AND date_mutation < DATE '2026-07-01'
        GROUP BY annee, numero_mois, type_local_unique
        ORDER BY annee, numero_mois, type_local_unique
    """).df()

    return {
        "statistiques": statistiques,
        "df_prix_annee": df_prix_annee,
        "df_mensuel": df_mensuel,
        "df_saisonnier": df_saisonnier,
        "df_historique_complet": df_historique_complet,
    }


def compute_forecasts_and_backtest(df_hist: pd.DataFrame):
    """Dynamically computes H1 2026 YoY rates, 2023-2025 backtest MAPE, and H2 2026 forecasts."""
    h1_rows = []
    backtest_rows = []
    forecast_rows = []
    summary_stats = {}

    BETA_VOLUME = 0.25  # 10% YoY volume shift -> 2.5% H2 price adjustment
    

    for type_local in ["Maison", "Appartement"]:
        sub = df_hist[df_hist["type_local"] == type_local]
        piv_prix = sub.pivot(index="numero_mois", columns="annee", values="prix_median_m2")
        piv_vol = sub.pivot(index="numero_mois", columns="annee", values="nombre_transactions")

        # Step 2: H1 2026 vs H1 2025 YoY rates (prices & volumes)
        h1_2025 = require_monthly_values(piv_prix, type_local, 2025, range(1, 7), "prix")
        h1_2026 = require_monthly_values(piv_prix, type_local, 2026, range(1, 7), "prix")
        yoy_h1 = (h1_2026 / h1_2025 - 1.0) * 100.0
        mean_h1 = yoy_h1.mean()
        median_h1 = yoy_h1.median()

        vol_h1_2025 = require_monthly_values(piv_vol, type_local, 2025, range(1, 7), "volumes")
        vol_h1_2026 = require_monthly_values(piv_vol, type_local, 2026, range(1, 7), "volumes")
        yoy_vol_h1 = (vol_h1_2026 / vol_h1_2025 - 1.0) * 100.0
        median_vol_h1 = yoy_vol_h1.median()

        summary_stats[type_local] = {
            "yoy_h1": yoy_h1,
            "mean_h1": mean_h1,
            "median_h1": median_h1,
            "yoy_vol_h1": yoy_vol_h1,
            "median_vol_h1": median_vol_h1,
        }

        # Step 3: Retrospective backtest on 2023, 2024, 2025
        ref_errors_all = []
        adj_errors_all = []
        vol_errors_all = []
        for yr in [2023, 2024, 2025]:
            h1_previous = require_monthly_values(piv_prix, type_local, yr - 1, range(1, 7), "prix")
            h1_test = require_monthly_values(piv_prix, type_local, yr, range(1, 7), "prix")
            ref_h2 = require_monthly_values(piv_prix, type_local, yr - 1, range(7, 13), "prix")
            actual_h2 = require_monthly_values(piv_prix, type_local, yr, range(7, 13), "prix")

            vol_prev = require_monthly_values(piv_vol, type_local, yr - 1, range(1, 7), "volumes")
            vol_test = require_monthly_values(piv_vol, type_local, yr, range(1, 7), "volumes")

            trend_price_yr = (h1_test / h1_previous - 1.0).median()
            trend_vol_yr = (vol_test / vol_prev - 1.0).median()

            adj_price_h2 = ref_h2 * (1.0 + trend_price_yr)
            adj_vol_h2 = ref_h2 * (1.0 + BETA_VOLUME * trend_vol_yr)

            err_ref = ((ref_h2 - actual_h2).abs() / actual_h2) * 100.0
            err_adj = ((adj_price_h2 - actual_h2).abs() / actual_h2) * 100.0
            err_vol = ((adj_vol_h2 - actual_h2).abs() / actual_h2) * 100.0

            ref_errors_all.extend(err_ref.tolist())
            adj_errors_all.extend(err_adj.tolist())
            vol_errors_all.extend(err_vol.tolist())

            backtest_rows.append({
                "Type de bien": type_local,
                "Année testée": str(yr),
                "Tendance prix S1": f"{trend_price_yr * 100:+.2f} %".replace(".", ","),
                "Tendance volume S1": f"{trend_vol_yr * 100:+.2f} %".replace(".", ","),
                "MAPE référence": f"{err_ref.mean():.2f} %".replace(".", ","),
                "MAPE ajusté (prix)": f"{err_adj.mean():.2f} %".replace(".", ","),
                "MAPE ajusté (volume)": f"{err_vol.mean():.2f} %".replace(".", ","),
            })

        summary_stats[type_local]["mape_ref_all"] = (
            sum(ref_errors_all) / len(ref_errors_all) if ref_errors_all else float("nan")
        )
        summary_stats[type_local]["mape_adj_all"] = (
            sum(adj_errors_all) / len(adj_errors_all) if adj_errors_all else float("nan")
        )
        summary_stats[type_local]["mape_vol_all"] = (
            sum(vol_errors_all) / len(vol_errors_all) if vol_errors_all else float("nan")
        )

        # Step 4: H2 2026 point forecasts
        ref_2026 = require_monthly_values(piv_prix, type_local, 2025, range(7, 13), "prix")
        adj_2026 = ref_2026 * (1.0 + median_h1 / 100.0)
        vol_2026 = ref_2026 * (1.0 + BETA_VOLUME * (median_vol_h1 / 100.0))

        summary_stats[type_local]["ref_2026"] = ref_2026
        summary_stats[type_local]["adj_2026"] = adj_2026
        summary_stats[type_local]["vol_2026"] = vol_2026

        for m in range(7, 13):
            forecast_rows.append({
                "Type de bien": type_local,
                "Mois": MOIS_FRANCAIS[m],
                "Référence (médiane 2025)": format_fr(ref_2026.loc[m], 2, " €/m²"),
                "Ajustement tendance prix": format_fr(adj_2026.loc[m], 2, " €/m²"),
                "Ajustement tendance volume": format_fr(vol_2026.loc[m], 2, " €/m²"),
            })

    for m in range(1, 7):
        m_val = summary_stats["Maison"]["yoy_h1"].get(m, float("nan"))
        a_val = summary_stats["Appartement"]["yoy_h1"].get(m, float("nan"))
        h1_rows.append({
            "Mois": MOIS_FRANCAIS[m],
            "Maisons : variation": f"{m_val:+.2f} %".replace(".", ",") if pd.notna(m_val) else "N/A",
            "Appartements : variation": f"{a_val:+.2f} %".replace(".", ",") if pd.notna(a_val) else "N/A",
        })

    h1_rows.append({
        "Mois": "Médiane prix S1 (ajustement)",
        "Maisons : variation": f"{summary_stats['Maison']['median_h1']:+.2f} %".replace(".", ","),
        "Appartements : variation": f"{summary_stats['Appartement']['median_h1']:+.2f} %".replace(".", ","),
    })
    h1_rows.append({
        "Mois": "Médiane volume S1 (ajustement)",
        "Maisons : variation": f"{summary_stats['Maison']['median_vol_h1']:+.2f} %".replace(".", ","),
        "Appartements : variation": f"{summary_stats['Appartement']['median_vol_h1']:+.2f} %".replace(".", ","),
    })

    for type_local in ["Maison", "Appartement"]:
        backtest_rows.append({
            "Type de bien": f"{type_local} — ensemble des 18 mois",
            "Année testée": "2023–2025",
            "Tendance prix S1": "—",
            "Tendance volume S1": "—",
            "MAPE référence": f"{summary_stats[type_local]['mape_ref_all']:.2f} %".replace(".", ","),
            "MAPE ajusté (prix)": f"{summary_stats[type_local]['mape_adj_all']:.2f} %".replace(".", ","),
            "MAPE ajusté (volume)": f"{summary_stats[type_local]['mape_vol_all']:.2f} %".replace(".", ","),
        })

    return (
        pd.DataFrame(h1_rows),
        pd.DataFrame(backtest_rows),
        pd.DataFrame(forecast_rows),
        summary_stats,
    )


def afficher_synthese():
    data = load_dashboard_data()
    (
        nombre_ventes,
        nombre_ventes_maison,
        nombre_ventes_appartement,
        nombre_ventes_mixtes,
        prix_median_m2,
        prix_median_m2_maison,
        prix_median_m2_appartement,
    ) = data["statistiques"]

    df_prix_annee_par_type = data["df_prix_annee"]
    df_mensuel = data["df_mensuel"]
    df_indice_saisonnier = data["df_saisonnier"]
    df_historique_complet = data["df_historique_complet"]

    st.title("Analyse des transactions immobilières")
    st.write("Prix médians et volume des mutations pour les maisons et appartements.")

    st.header("Indicateurs clés")

    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("Volume des mutations valides")
        st.metric("Total des mutations (maisons & appartements)", format_fr(nombre_ventes))
        st.metric("Mutations — Maison uniquement", format_fr(nombre_ventes_maison))
        st.metric("Mutations — Appartement uniquement", format_fr(nombre_ventes_appartement))
        st.caption(f"Dont {format_fr(nombre_ventes_mixtes)} mutations mixtes (maison + appartement).")

    with col_right:
        st.subheader("Prix médian transactionnel au m²")
        st.metric("Tous types", format_fr(prix_median_m2, 0, " €/m²"))
        st.metric("Maison", format_fr(prix_median_m2_maison, 0, " €/m²"))
        st.metric("Appartement", format_fr(prix_median_m2_appartement, 0, " €/m²"))

    st.header("Activité du marché")
    st.caption(
        "Volumes mensuels de janvier 2025 à juin 2026. "
        "Les séries par type excluent les mutations mixtes."
    )

    tab_vol_comp, tab_vol_maison, tab_vol_appt = st.tabs([
        "Comparaison par type",
        "Maisons",
        "Appartements",
    ])

    with tab_vol_comp:
        fig_volume_comparaison = px.line(
            df_mensuel,
            x="mois",
            y="nombre_transactions",
            color="type_local",
            markers=True,
            labels={
                "mois": "Mois",
                "nombre_transactions": "Nombre de transactions",
                "type_local": "Type de bien",
            },
            color_discrete_map={"Maison": "#DC2626", "Appartement": "#2563EB"},
        )
        fig_volume_comparaison.update_xaxes(dtick="M1", tickformat="%b\n%Y")
        fig_volume_comparaison.update_yaxes(tickformat=",.0f")
        st.plotly_chart(fig_volume_comparaison, width="stretch", key="monthly-volume-by-type")

    st.markdown("""
1. **Volumes mensuels (janv. 2025 – juin 2026) :** L’activité reste rythmée par une saisonnalité marquée 
(creux hivernaux et pics printaniers/estivaux), mais révèle au S1 2026 une divergence nette : les transactions 
reculent sur les maisons (**−4,61 %** en médiane des variations mensuelles sur un an) alors qu’elles progressent 
sur les appartements (**+2,10 %**). Avec le coefficient β = 0,25, le scénario ajusté par les volumes prévoit 
également une baisse de **1,15 % du prix médian des maisons** au second semestre 2026 (voir les prévisions).
""")
    with tab_vol_maison:
        df_vol_maison = df_mensuel[df_mensuel["type_local"] == "Maison"]
        fig_volume_maison = px.bar(
            df_vol_maison,
            x="mois",
            y="nombre_transactions",
            labels={"mois": "Mois", "nombre_transactions": "Nombre de transactions"},
            color_discrete_sequence=["#DC2626"],
        )
        fig_volume_maison.update_xaxes(dtick="M1", tickformat="%b\n%Y")
        fig_volume_maison.update_yaxes(tickformat=",.0f")
        st.plotly_chart(fig_volume_maison, width="stretch", key="monthly-house-volume")

    with tab_vol_appt:
        df_vol_appt = df_mensuel[df_mensuel["type_local"] == "Appartement"]
        fig_volume_appartement = px.bar(
            df_vol_appt,
            x="mois",
            y="nombre_transactions",
            labels={"mois": "Mois", "nombre_transactions": "Nombre de transactions"},
            color_discrete_sequence=["#2563EB"],
        )
        fig_volume_appartement.update_xaxes(dtick="M1", tickformat="%b\n%Y")
        fig_volume_appartement.update_yaxes(tickformat=",.0f")
        st.plotly_chart(fig_volume_appartement, width="stretch", key="monthly-apartment-volume")

    st.subheader("Profil saisonnier des prix médians au m² — 2022–2025⁴")
    st.caption(
        "Moyenne des indices mensuels par année et type : 100 correspond "
        "à la médiane transactionnelle annuelle. Les mutations mixtes sont exclues."
    )
    fig_saisonnier = px.line(
        df_indice_saisonnier,
        x="mois",
        y="indice_saisonnier",
        color="type_local",
        markers=True,
        category_orders={
            "mois": list(MOIS_FRANCAIS.values()),
            "type_local": ["Maison", "Appartement"],
        },
        labels={
            "mois": "Mois",
            "indice_saisonnier": "Indice saisonnier (médiane annuelle = 100)",
            "type_local": "Type de bien",
            "nombre_annees": "Années incluses",
        },
        color_discrete_map={"Maison": "#DC2626", "Appartement": "#2563EB"},
        hover_data={"nombre_annees": True, "indice_saisonnier": ":.1f"},
    )
    fig_saisonnier.add_hline(
        y=100,
        line_dash="dash",
        line_color="gray",
        annotation_text="Référence annuelle",
    )
    fig_saisonnier.update_yaxes(tickformat=",.0f")
    st.plotly_chart(fig_saisonnier, width="stretch", key="seasonality-prices")

    st.markdown("""
    2. **Profil saisonnier des prix (2022–2025) :** Normalisés sur une base 100 annuelle, les prix
    médians au m² atteignent leur point haut en été (notamment en juillet pour les maisons) et leur point 
    bas en début d’année, justifiant l’ancrage sur le même mois de l’année précédente pour les prévisions.
    """)

    st.header("Évolution des prix")

    st.subheader("Prix médian transactionnel au m² — années complètes 2022–2025")
    fig_annuel = px.line(
        df_prix_annee_par_type,
        x="annee",
        y="prix_median_m2",
        color="type_local",
        markers=True,
        labels={
            "annee": "Année",
            "prix_median_m2": "Prix médian (€/m²)",
            "type_local": "Type de bien",
        },
        color_discrete_map={"Maison": "#DC2626", "Appartement": "#2563EB"},
    )
    fig_annuel.update_layout(yaxis_tickformat=",.0f")
    fig_annuel.update_xaxes(dtick=1)
    st.plotly_chart(fig_annuel, width="stretch", key="annual-prices-by-type")

    st.markdown("""
    3. **Évolution annuelle des prix médians (2022–2025) :** Après le repli observé entre 2022 et 2024, 
    les prix annuels amorcent une stabilisation. Plus précisément, les courbes mensuelles montrent qu’en 2025, 
    les prix médians des appartements restent relativement stables toute l’année, tandis que ceux des 
    maisons commencent à progresser graduellement. Les appartements demeurent plus chers que les maisons, 
    un écart cohérent avec le lien entre densité de population et prix immobiliers souligné par l’Insee.
    """)

    col_p_maison, col_p_appt = st.columns(2)
    with col_p_maison:
        st.subheader("Maisons — par mois (2025–juin 2026)")
        df_prix_mensuel_maison = df_mensuel[df_mensuel["type_local"] == "Maison"]
        fig_maison = px.line(
            df_prix_mensuel_maison,
            x="mois",
            y="prix_median_m2",
            markers=True,
            labels={"mois": "Mois", "prix_median_m2": "Prix médian (€/m²)"},
            color_discrete_sequence=["#DC2626"],
        )
        fig_maison.update_layout(yaxis_tickformat=",.0f")
        fig_maison.update_xaxes(dtick="M1", tickformat="%b\n%Y")
        st.plotly_chart(fig_maison, width="stretch", key="monthly-house-prices")

    st.markdown("""
    4. **Prix mensuels récents (janv. 2025 – juin 2026) :** Sur les 18 derniers mois observés, les 
    prix médians affichent une légère hausse au S1 2026 (**+1,50 %** pour les maisons, **+1,62 %** 
    pour les appartements), mais la baisse simultanée des volumes de ventes sur les maisons (−4,61 %) 
    signale un phénomène qu'on appelle un effet de composition plutôt qu’un véritable rebond du marché:
    lorsque les ménages dépendants du crédit se retirent des biens d’entrée de gamme ou énergivores, les
    transactions restantes se concentrent sur des maisons plus qualitatives financées par un fort apport,
    ce qui tire mécaniquement le prix médian vers le haut sans que la valeur intrin­sèque des biens n’augmente.
    """)

    with col_p_appt:
        st.subheader("Appartements — par mois (2025–juin 2026)")
        df_prix_mensuel_appartement = df_mensuel[df_mensuel["type_local"] == "Appartement"]
        fig_appartement = px.line(
            df_prix_mensuel_appartement,
            x="mois",
            y="prix_median_m2",
            markers=True,
            labels={"mois": "Mois", "prix_median_m2": "Prix médian (€/m²)"},
            color_discrete_sequence=["#2563EB"],
        )
        fig_appartement.update_layout(yaxis_tickformat=",.0f")
        fig_appartement.update_xaxes(dtick="M1", tickformat="%b\n%Y")
        st.plotly_chart(fig_appartement, width="stretch", key="monthly-apartment-prices")

    with st.expander("Méthode, sources et limites"):
        st.markdown("""
**Méthode transactionnelle.** Chaque acte de vente (`id_mutation`) est agrégé en une seule
observation afin d’éviter tout double comptage lorsque plusieurs biens de type maison ou appartement
(par exemple deux appartements) figurent sur des lignes distinctes d’un même acte avec le même prix
global répété. La valeur retenue pour la transaction (`MAX(valeur_fonciere)`) est ainsi rapportée une
seule fois à la somme des surfaces bâties positives (`SUM(surface_reelle_bati)`) des maisons et
appartements de cette mutation. *(Lorsque plusieurs montants différents figurent sous un même
`id_mutation`, seule la valeur maximale est retenue au numérateur.)*
Par exemple, la mutation suivante à Tassin-la-Demi-Lune comporte deux lignes,
toutes deux de type « Appartement » :

| Mutation | Type | Valeur de vente | Surface construite | Pièces |
|---|---|---:|---:|---:|
| 2026-412253 | Appartement | 171 000 € | 58 m² | 2 |
| 2026-412253 | Appartement | 171 000 € | 66 m² | 3 |

Le volume est dénombré après regroupement par `id_mutation` : cet identifiant
compte donc pour une seule mutation d’appartement, et non pour deux lignes.
Pour le prix médian au m², le script agrège les lignes de la mutation :
171 000 € (`MAX`) divisés par 124 m² (`58 + 66`), soit environ 1 379 €/m².
La mutation est donc incluse dans les indicateurs d’appartements, et non exclue
comme une mutation mixte.

**Sources.** Données de ventes DVF (DGFiP), [mises à disposition sur
data.gouv.fr](https://www.data.gouv.fr/datasets/statistiques-dvf/), issues
des fichiers nettoyés `Data/Silver/dvf*.csv`. Les fichiers couvrent
11 départements et la période du 1er juillet 2021 au 30 juin 2026.

**Limites.** Ces fichiers comprennent 4 122 communes : les indicateurs
de cette page ne portent donc pas uniquement sur les dix grandes villes
citées dans le titre. Pour les mutations comportant plusieurs biens,
le prix au m² est un ratio agrégé de transaction, pas une estimation
du prix de chaque logement. Les variations mensuelles reflètent aussi la
composition des biens vendus ; l'indice saisonnier n'est pas corrigé de ces
effets. Les valeurs ou surfaces manquantes/invalides sont écartées des calculs.
Les résultats sont descriptifs et ne démontrent pas de lien causal.

**⁴ — Comment lire l’indice saisonnier**

Pour chaque type de bien et chaque année, le prix médian transactionnel au m²
de chaque mois est rapporté au prix médian annuel du même type et de la même
année, puis multiplié par 100 :

`Indice mensuel = médiane transactionnelle du mois ÷ médiane annuelle × 100`

Les indices d’un même mois sont ensuite moyennés sur les quatre années complètes
2022–2025. Un indice de 100 correspond au niveau annuel de référence.
        """)
    # Dynamic forecast & backtest tables
    try:
        df_h1_table, df_backtest_table, df_forecast_table, summary_stats = compute_forecasts_and_backtest(
            df_historique_complet
        )
    except ValueError as error:
        st.error(f"Prévisions indisponibles : {error}")
        return

    st.markdown("""
### Méthode expérimentale pour estimer les prévisions de la période juillet–décembre 2026

Les estimations ci-dessous sont calculées dynamiquement pour les maisons et les
appartements, selon la méthode transactionnelle décrite plus haut (hors mutations mixtes).
La base disponible s’arrête au 30 juin 2026 : les valeurs de juillet à décembre 2026
sont des prévisions, et non des prix observés.

**Étape 1 — Prévision de référence.** Pour chaque mois de juillet à décembre,
la médiane transactionnelle du même mois en 2025 est reprise comme estimation
pour 2026. Cette méthode conserve le profil mensuel observé l’année précédente.

**Étape 2 — Mesure de la tendance récente (prix et volumes).** Pour chaque type, on calcule les
variations entre janvier et juin 2026 et les mêmes mois de 2025 :
`(valeur 2026 / valeur 2025 − 1) × 100`. La médiane de ces six taux est retenue
pour limiter l’influence d’un mois atypique (avec une élasticité volume-prix β = 0,25).
    """)
    st.dataframe(df_h1_table, width="stretch", hide_index=True)

    st.markdown("""
**Étape 3 — Validation rétrospective.** Pour les années 2023,
2024 et 2025, on simule une prévision faite à la fin juin : la tendance S1 (prix ou volume)
est appliquée aux médianes de juillet à décembre de l’année précédente. L’erreur absolue
moyenne en pourcentage (MAPE) mesure l’écart moyen aux valeurs réellement observées.
    """)
    st.dataframe(df_backtest_table, width="stretch", hide_index=True)

    st.markdown("""
**Étape 4 — Choix des prévisions et estimations pour 2026.** La prévision de référence
est comparée aux variantes ajustées par la tendance des prix S1 et par la tendance des
volumes S1.
    """)
    st.dataframe(df_forecast_table, width="stretch", hide_index=True)

    st.caption(
        "Trait plein : prix observés. Trait discontinu vert : prévision de référence. "
        "Pointillés orange : ajustement tendance prix. Tirets-points violets : ajustement tendance volume."
    )

    mois_abreges = {1: "Janv.", 4: "Avr.", 7: "Juil.", 10: "Oct."}

    for type_local, cle_graphique in [
        ("Maison", "forecast-house-prices"),
        ("Appartement", "forecast-apartment-prices"),
    ]:
        st.subheader(f"Visualisation des prévisions — {type_local.lower()}s")
        df_type = df_mensuel[df_mensuel["type_local"] == type_local].copy()
        df_type["annee"] = df_type["mois"].dt.year
        df_type["numero_mois"] = df_type["mois"].dt.month

        prix_reference = summary_stats[type_local]["ref_2026"]
        prix_ajuste = summary_stats[type_local]["adj_2026"]
        prix_volume = summary_stats[type_local]["vol_2026"]

        df_observe = df_type[
            (df_type["annee"] < 2026)
            | ((df_type["annee"] == 2026) & (df_type["numero_mois"] <= 6))
        ].sort_values("mois")

        derniere_date_observee = df_observe["mois"].iloc[-1]
        derniere_valeur_observee = df_observe["prix_median_m2"].iloc[-1]
        dates_prevision = [date(2026, numero_mois, 1) for numero_mois in range(7, 13)]
        date_transition = [derniere_date_observee] + dates_prevision

        fig_prevision = go.Figure()
        fig_prevision.add_trace(go.Scatter(
            x=df_observe["mois"],
            y=df_observe["prix_median_m2"],
            mode="lines+markers",
            name="Prix observé",
            line={"color": "#475569", "width": 2},
        ))
        fig_prevision.add_trace(go.Scatter(
            x=date_transition,
            y=[derniere_valeur_observee] + prix_reference.tolist(),
            mode="lines+markers",
            name="Prévision de référence",
            line={"color": "#0D9488", "width": 2, "dash": "dash"},
        ))
        fig_prevision.add_trace(go.Scatter(
            x=date_transition,
            y=[derniere_valeur_observee] + prix_ajuste.tolist(),
            mode="lines+markers",
            name="Comparaison ajustée (prix)",
            line={"color": "#D97706", "width": 2, "dash": "dot"},
        ))
        fig_prevision.add_trace(go.Scatter(
            x=date_transition,
            y=[derniere_valeur_observee] + prix_volume.tolist(),
            mode="lines+markers",
            name="Comparaison ajustée (volume)",
            line={"color": "#7C3AED", "width": 2, "dash": "dashdot"},
        ))

        fig_prevision.add_shape(
            type="line",
            x0=date(2026, 7, 1),
            x1=date(2026, 7, 1),
            y0=0,
            y1=1,
            xref="x",
            yref="paper",
            line={"dash": "dash", "color": "gray"},
        )
        fig_prevision.add_annotation(
            x=date(2026, 7, 1),
            y=1,
            xref="x",
            yref="paper",
            text="Début des prévisions",
            showarrow=False,
            yanchor="bottom",
        )
        dates_repere = [
            date(annee, numero_mois, 1)
            for annee in (2025, 2026)
            for numero_mois in (1, 4, 7, 10)
        ]
        fig_prevision.update_xaxes(
            tickvals=dates_repere,
            ticktext=[
                f"{mois_abreges[numero_mois]} {annee}"
                for annee in (2025, 2026)
                for numero_mois in (1, 4, 7, 10)
            ],
            range=[date(2025, 1, 1), date(2026, 12, 31)],
            title="Mois",
        )
        fig_prevision.update_yaxes(
            tickformat=",.0f",
            title="Prix médian transactionnel (€/m²)",
        )
        fig_prevision.update_layout(
            legend_title="Série",
            hovermode="x unified",
        )
        st.plotly_chart(fig_prevision, width="stretch", key=cle_graphique)

        if type_local == "Maison":
            st.markdown("""
5. **Trajectoires prévisionnelles (juil. – déc. 2026) :** Les courbes projetées encadrent l’atterrissage
du second semestre : l’ajustement par les volumes anticipe un léger repli sur les maisons (**−1,15 %**,
cohérent avec le recul observé au T3 2026 par l’INSEE), tandis que la référence saisonnière reste le scénario
directeur sur les appartements.
""")

    with st.expander("Note sur le calcul des prévisions"):
        st.markdown(r"""

Les quatre exemples ci-dessous détaillent pas à pas les formules mathématiques appliquées dans la fonction `compute_forecasts_and_backtest()` pour produire les tableaux des étapes 2 à 4 (à partir des valeurs exactes non arrondies issues de DuckDB).

Les valeurs chiffrées sont celles du jeu de données actuellement chargé ; elles devront être actualisées si les données sources changent.

---

#### 1. Étape 2 — `Médiane volume S1 (ajustement)` : `-4,61 %` (Maison) / `+2,10 %` (Appartement)

1. Pour chacun des six mois du premier semestre ($m \in \{1, 2, 3, 4, 5, 6\}$, de janvier à juin), le script extrait le nombre de transactions valides hors mutations mixtes (`nombre_transactions`) en 2025 et en 2026.
2. Il calcule ensuite les six taux de variation annuelle (glissement annuel) :
   $$r_{V, m} = \left( \frac{V_{m, 2026}}{V_{m, 2025}} - 1 \right) \times 100$$
3. Les six taux mensuels sont triés par ordre croissant ($r_{(1)} \le r_{(2)} \le r_{(3)} \le r_{(4)} \le r_{(5)} \le r_{(6)}$), puis la médiane est obtenue en faisant la moyenne des deux valeurs centrales ($3^{\text{e}}$ et $4^{\text{e}}$ rangs) :
   $$\text{Médiane volume S1} = \frac{r_{(3)} + r_{(4)}}{2}$$

* **Résultat :** Pour les **maisons**, la médiane des six variations mensuelles de volume au S1 2026 s’établit à **`-4,61 %`** (traduisant un recul de 4,61 % de l’activité par rapport au S1 2025). Pour les **appartements**, cette médiane ressort à **`+2,10 %`**.

---

#### 2. Étape 3 — `Maison | 2025 | +1,64 % | +19,58 % | 1,92 % | 1,01 %`

Cette ligne simule une prévision réalisée fin juin 2025 pour estimer les prix du second semestre 2025 (juillet à décembre), puis compare les prévisions aux médianes réellement observées au S2 2025 :

* **Tendance prix S1 (`+1,64 %`) :** médiane des six variations mensuelles de prix au m² entre le S1 2025 et le S1 2024 ($\frac{P_{m, 2025}}{P_{m, 2024}} - 1$ pour $m = 1 \dots 6$), soit **`+0,0164`** (`+1,64 %`).
* **Tendance volume S1 (`+19,58 %`) :** médiane des six variations mensuelles du nombre de transactions entre le S1 2025 et le S1 2024 ($\frac{V_{m, 2025}}{V_{m, 2024}} - 1$ pour $m = 1 \dots 6$), soit **`+0,1958`** (`+19,58 %`, reflétant le rebond des volumes au premier semestre 2025 par rapport au point bas de 2024).
* **Construction des trois séries prévues pour chaque mois $m \in \{7, 8, 9, 10, 11, 12\}$ de 2025 :**
  1. **Référence :** $\hat{P}^{\text{réf}}_{m, 2025} = P_{m, 2024}$ (reprise à l’identique des médianes de juillet–décembre 2024).
  2. **Ajusté (prix) :** $\hat{P}^{\text{prix}}_{m, 2025} = P_{m, 2024} \times (1 + 0,0164)$.
  3. **Ajusté (volume) :** $\hat{P}^{\text{vol}}_{m, 2025} = P_{m, 2024} \times (1 + 0,25 \times 0,1958) = P_{m, 2024} \times (1 + 0,04895)$, avec le coefficient empirique de pondération volume-prix $\beta = 0,25$, déterminé à partir des références communiquées par des agences immobilières françaises. Ce coefficient est appliqué comme paramètre fixe ; il n’est pas estimé par les séries DVF du script.
* **Calcul du MAPE (erreur absolue moyenne en pourcentage sur les 6 mois du S2 2025) :**
  $$\text{MAPE} = \frac{1}{6} \sum_{m=7}^{12} \frac{\left|\hat{P}_{m, 2025} - P_{m, 2025}\right|}{P_{m, 2025}} \times 100$$
  * **`1,92 %` (`MAPE référence`) :** écart relatif moyen entre les prix de juillet–décembre 2024 ($P_{m, 2024}$) et les prix observés en juillet–décembre 2025 ($P_{m, 2025}$).
  * **`1,01 %` (`MAPE ajusté (prix)`) :** les prix observés au S2 2025 ayant effectivement progressé d’environ 1,6 % sur un an, l’application de la tendance S1 (`+1,64 %`) réduit l’erreur moyenne de près de moitié. *(La dernière colonne `MAPE ajusté (volume)` applique la même formule à la série $\hat{P}^{\text{vol}}_{m, 2025}$.)*

---

#### 3. Étape 3 — `Maison — ensemble des 18 mois | 2023–2025 | — | — | 3,71 % | 6,22 % | 2,80 %`

Plutôt que de faire la moyenne des trois MAPE annuels, le script regroupe l’ensemble des **18 erreurs mensuelles individuelles** (6 mois du S2 $\times$ 3 années testées : juillet–décembre 2023, juillet–décembre 2024 et juillet–décembre 2025) et calcule leur moyenne arithmétique :

$$\text{MAPE}_{18\text{ mois}} = \frac{1}{18} \sum_{t \in \{2023, 2024, 2025\}} \sum_{m=7}^{12} \frac{\left|\hat{P}_{m, t} - P_{m, t}\right|}{P_{m, t}} \times 100$$

* **`3,71 %` (`MAPE référence`) :** erreur moyenne sur les 18 mois en reconduisant simplement les prix de l’année précédente.
* **`6,22 %` (`MAPE ajusté (prix)`) :** erreur moyenne en extrapolant la tendance des prix du S1 ; ce taux plus élevé s’explique par des effets de sur-ajustement en 2023 (tendance S1 de `+5,01 %`) et en 2024 (tendance S1 de `-7,54 %`).
* **`2,80 %` (`MAPE ajusté (volume)`) :** erreur moyenne obtenue pour les maisons avec l’ajustement par les volumes ($\beta \cdot \Delta V_{S1}$, avec $\beta = 0,25$). Sur ces trois années de test, cette méthode obtient le MAPE le plus faible parmi les trois méthodes pour les maisons. Cela décrit le résultat de ce backtest, sans démontrer que le volume est un indicateur avancé des prix ni que la relation est causale.
* **Comparaison pour les appartements :** le MAPE global de l’ajustement volume est de `2,57 %`, supérieur à celui de la référence (`2,12 %`) et inférieur à celui de l’ajustement prix (`3,05 %`). L’ajustement volume n’est donc pas le meilleur choix pour les deux types de biens.

---

#### 4. Étape 4 — `Maison | Juillet | 2 444,44 €/m² | 2 481,09 €/m² | 2 416,25 €/m²`

Chacune des trois estimations pour juillet 2026 part de la **médiane observée en juillet 2025** ($P_{7, 2025} = \mathbf{2\,444,44\text{ €/m}^2}$, issue du ratio exact non arrondi $220\,000\text{ €} \div 90\text{ m}^2 = 2\,444,4444\dots\text{ €/m}^2$) et lui applique les facteurs calculés au S1 2026 :

1. **Référence (médiane 2025) — `2 444,44 €/m²` :**
   $$\hat{P}^{\text{réf}}_{7, 2026} = P_{7, 2025} = \mathbf{2\,444,44\text{ €/m}^2}$$

2. **Ajustement tendance prix — `2 481,09 €/m²` :**
   Application de la variation médiane des prix du S1 2026 non arrondie ($\approx +1,4992\text{ \%}$, affichée à `+1,50 %`) :
   $$\hat{P}^{\text{prix}}_{7, 2026} = 2\,444,4444\dots \times \left(1 + \frac{1,4992}{100}\right) = 2\,444,4444\dots \times 1,014992 = \mathbf{2\,481,09\text{ €/m}^2}$$

3. **Ajustement tendance volume — `2 416,25 €/m²` :**
   Application de la variation médiane des volumes du S1 2026 non arrondie ($\approx -4,6136\text{ \%}$, affichée à `-4,61 %`) pondérée par le coefficient empirique $\beta = 0,25$ décrit à l’étape 3 :
   $$\text{Facteur d’ajustement volume} = 0,25 \times (-4,6136\text{ \%}) = -1,1534\text{ \%}$$
   $$\hat{P}^{\text{vol}}_{7, 2026} = 2\,444,4444\dots \times \left(1 - 0,011534\right) = 2\,444,4444\dots \times 0,988466 = \mathbf{2\,416,25\text{ €/m}^2}$$

   """)

    st.header("Conclusion pour le second semestre 2026")
    st.markdown("""
### 1. Bilan de la validation rétrospective (2023–2025)

Le tableau de validation ci-dessus compare la référence et les ajustements par les prix
et les volumes sur 18 mois, séparément pour chaque type de bien. Un MAPE plus faible
indique une erreur moyenne plus faible sur ce backtest ; cela ne démontre ni un lien
causal ni une capacité prédictive générale.

### 2. Confrontation au troisième trimestre 2026

Pour les maisons, le scénario ajusté par les volumes prévoit une baisse de **1,15 %**
sur un an. Le chiffre INSEE publié pour le troisième trimestre 2026 fait état d’une
baisse de **1,30 %** : l’évolution observée est donc **0,15 point de pourcentage
plus négative** que la prévision, tout en étant proche en ampleur.

Cette comparaison est encourageante, mais indicative : l’indicateur INSEE et le prix
médian transactionnel calculé à partir des DVF ne reposent pas nécessairement sur le
même périmètre ni la même méthode. Elle ne constitue pas, à elle seule, une validation
générale du modèle. Les estimations du quatrième trimestre restent des prévisions.

### 3. Limites méthodologiques

* **Profondeur historique :** l’évaluation repose sur trois années de backtest (18 mois) et un coefficient d’ajustement volume fixé à l’avance ($\\beta = 0,25$).
* **Complémentarité des sources :** les prévisions DVF doivent être lues conjointement avec les indicateurs de crédit et les baromètres de compromis.
    """)