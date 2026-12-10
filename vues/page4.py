import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from vues.accueil import ErreurTableAbsente, get_connection

NOMS_MOIS = ["janvier", "février", "mars", "avril", "mai", "juin",
             "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


def _filtrer_periode(donnees, periode, colonne="mois"):
    """Garde les mois compris dans la période (premier mois, dernier mois) choisie avec le curseur de la page 4."""
    if periode is None or donnees.empty:
        return donnees
    mois = pd.to_datetime(donnees[colonne]).dt.to_period("M").dt.to_timestamp()
    return donnees.loc[mois.between(periode[0], periode[1])].copy()


def _choisir_periode(con):
    """Curseur mois par mois propre à la page 4, indépendant du curseur de la barre latérale.

    Les bornes viennent des données (premier et dernier mois de la vue mensuelle).
    Renvoie (premier mois, dernier mois), ou None si la vue n'existe pas encore.
    """
    try:
        bornes = con.execute("""
            SELECT MIN(mois) AS debut, MAX(mois) AS fin
            FROM taux_et_transactions_mensuels
        """).df()
    except ErreurTableAbsente:
        return None
    if bornes.empty or bornes.isna().any(axis=None):
        return None
    debut = pd.Timestamp(bornes.iloc[0, 0]).to_period("M").to_timestamp()
    fin = pd.Timestamp(bornes.iloc[0, 1]).to_period("M").to_timestamp()
    mois_disponibles = list(pd.date_range(debut, fin, freq="MS"))
    if len(mois_disponibles) < 2:
        return None
    return st.select_slider(
        "Période des courbes mensuelles",
        options=mois_disponibles,
        value=(mois_disponibles[0], mois_disponibles[-1]),
        format_func=lambda m: m.strftime("%m/%Y"),
        key="periode_page4",
    )


def _texte_periode(donnees, colonne="mois"):
    """Libellé du premier au dernier mois réellement affichés, par exemple « Juillet 2021 à décembre 2025 »."""
    mois = pd.to_datetime(donnees[colonne]).dropna()
    if mois.empty:
        return "Aucun mois"
    debut, fin = mois.min(), mois.max()
    return f"{NOMS_MOIS[debut.month - 1].capitalize()} {debut.year} à {NOMS_MOIS[fin.month - 1]} {fin.year}"


def _simuler_revenu_personnel(donnees, revenu_mensuel, duree_annees):
    resultat = donnees.copy()
    nb_mensualites = 12 * duree_annees
    taux_mensuel = resultat["taux_annuel_pct"] / 1200
    facteur = (1 - (1 + taux_mensuel) ** (-nb_mensualites)) / taux_mensuel.where(taux_mensuel != 0)
    resultat["capital_empruntable_eur"] = (
        revenu_mensuel * 0.33 * facteur.where(taux_mensuel != 0, nb_mensualites)
    ).round(2)
    prix = resultat["prix_moyen_m2"]
    resultat["surface_achetable_m2"] = resultat["capital_empruntable_eur"] / prix.where(prix > 0)
    return resultat


def afficher_revenus(ville_selectionnee=None, type_bien="Tous"):
    with get_connection().cursor() as con:
        _afficher_revenus(con, ville_selectionnee, type_bien)


def _filtrer_biens(donnees, type_bien):
    if type_bien == "Tous":
        return donnees
    return donnees.loc[donnees["type_local"] == type_bien].copy()


def _transactions_par_type(con, type_bien, par_ville=False):
    zone = "ville" if par_ville else "NULL AS ville"
    groupe = "mois, ville" if par_ville else "mois"
    filtre = "WHERE ville IS NOT NULL" if par_ville else ""
    return con.execute(f"""
        WITH ventes_type AS (
            SELECT DATE_TRUNC('month', v.date_mutation)::DATE AS mois, v.id_mutation,
                   CASE
                       WHEN v.code_commune BETWEEN 75101 AND 75120 THEN 'Paris'
                       WHEN v.code_commune BETWEEN 69381 AND 69389 THEN 'Lyon'
                       WHEN v.code_commune BETWEEN 13201 AND 13216 THEN 'Marseille'
                       WHEN v.code_commune IN (33063, 59350, 34172, 44109, 6088, 35238, 31555)
                           THEN v.nom_commune
                   END AS ville
            FROM ventes AS v
            WHERE v.nature_mutation = 'Vente' AND v.type_local = ? AND v.date_mutation IS NOT NULL
        )
        SELECT {zone}, mois, COUNT(DISTINCT id_mutation) AS nb_transactions
        FROM ventes_type
        {filtre}
        GROUP BY {groupe}
        ORDER BY {groupe}
    """, [type_bien]).df()


def _afficher_position_ville(con, ville, type_bien):
    """Écart de la ville choisie et son rang parmi toutes les communes, classées comme le tableau des 20 écarts."""
    position = con.execute("""
        WITH rangs AS (
            SELECT code_commune, type_local, ecart_pct,
                   ROW_NUMBER() OVER (
                       PARTITION BY type_local ORDER BY ABS(ecart_pct) DESC, code_commune
                   ) AS rang,
                   COUNT(*) OVER (PARTITION BY type_local) AS nb_communes
            FROM ecarts_prix_revenus_par_commune
        )
        SELECT z.type_local, r.ecart_pct, r.rang, r.nb_communes
        FROM ecarts_prix_revenus_zoom_villes AS z
        JOIN rangs AS r
          ON r.code_commune = z.code_commune AND r.type_local = z.type_local
        WHERE z.ville = ? AND (? = 'Tous' OR z.type_local = ?)
        ORDER BY z.type_local
    """, [ville, type_bien, type_bien]).df()

    if position.empty:
        st.markdown(
            f"**{ville}.** Pas assez de ventes (au moins 20) entre juillet 2021 et juin 2022 "
            "pour calculer un écart."
        )
        return
    for ligne in position.itertuples():
        direction = "au-dessus" if ligne.ecart_pct >= 0 else "en dessous"
        rang = "1er" if ligne.rang == 1 else f"{ligne.rang}e"
        st.markdown(
            f"**{ville} ({ligne.type_local.lower()}).** Le prix observé est "
            f"**{abs(ligne.ecart_pct):.1f} % {direction} du prix estimé** · "
            f"{rang} plus grand écart sur {ligne.nb_communes} communes."
        )


def _afficher_revenus(con, ville_selectionnee, type_bien):

    st.markdown(
        "Cette page commence par l’évolution du marché, puis compare les prix aux revenus locaux. "
        "Elle suit ensuite le poids du prix au m² à revenu fixe et se termine par un simulateur "
        "pour estimer la surface qu’un budget d’emprunt permettrait d’acheter."
    )
    periode = _choisir_periode(con)
    filtre_ville = ville_selectionnee or "Toutes les villes"
    texte_filtre_periode = (
        f" · Période : {periode[0]:%m/%Y} à {periode[1]:%m/%Y}" if periode is not None else ""
    )
    st.caption(f"Filtres actifs · Ville : {filtre_ville} · Type de bien : {type_bien}{texte_filtre_periode}.")
    if periode is not None:
        st.caption(
            "Ce curseur filtre les courbes mensuelles de cette page, simulateur compris. Le curseur de la barre "
            "latérale ne s’applique pas ici. Les analyses prix–revenus et les trajectoires gardent leur période "
            "fixe, indiquée sous chaque graphique."
        )
    st.header("Le crédit et le marché immobilier")
    st.markdown(
        "Comparez mois par mois le **nombre de ventes**, le **prix moyen au m²** et le **taux de crédit**. "
        "Le rapprochement des courbes permet de repérer des périodes qui évoluent ensemble. "
        "Plusieurs facteurs peuvent expliquer ces mouvements."
    )
    with st.expander("Comment sont calculés les indicateurs du marché ?"):
        st.markdown(
            "- **Nombre de ventes** — chaque transaction DVF est comptée une seule fois, même si elle occupe plusieurs lignes.\n"
            "- **Prix moyen au m²** — on divise le prix de chaque vente retenue par sa surface bâtie, "
            "puis on fait la moyenne de ces prix au m². On utilise les transactions qui occupent une seule ligne "
            "dans la table des ventes, avec un prix et une surface positifs. Ce filtre évite d’attribuer "
            "le prix d’une transaction portant sur plusieurs logements à un seul d’entre eux.\n"
            "- **Taux de crédit** — le taux annuel de référence observé pour le mois, en pourcentage. "
            "Il est commun à toutes les villes dans ces graphiques."
        )

    st.subheader("Taux de crédit et transactions immobilières")

    try:
        df_taux_transactions = con.execute("""
            SELECT mois, nb_transactions, taux_credit_pct
            FROM taux_et_transactions_mensuels
            ORDER BY mois
        """).df()
    except ErreurTableAbsente:
        st.info("Pour créer la vue de la page 4, exécutez le script Analyse/script_analyses.py.")
    else:
        if type_bien != "Tous":
            df_taux_transactions = df_taux_transactions[["mois", "taux_credit_pct"]].merge(
                _transactions_par_type(con, type_bien)[["mois", "nb_transactions"]], on="mois", how="left"
            )
            df_taux_transactions["nb_transactions"] = df_taux_transactions["nb_transactions"].fillna(0)
        df_taux_transactions = _filtrer_periode(df_taux_transactions, periode)
        st.caption(
            f"{_texte_periode(df_taux_transactions)} · Ensemble des 11 départements couverts. "
            "Ventes du type choisi, comptées par mutation. Ce graphique sert de référence aux courbes par ville."
        )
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
        if df_taux_transactions.empty:
            st.info("Aucune donnée sur la période choisie.")
        else:
            st.plotly_chart(fig, width="stretch")

    st.subheader("Transactions mensuelles par ville")

    df_villes = con.execute("""
        SELECT ville, mois, nb_transactions, taux_credit_pct
        FROM taux_et_transactions_mensuels_par_ville
        ORDER BY ville, mois
    """).df()
    df_villes = _filtrer_periode(df_villes, periode)
    st.caption(
        f"{_texte_periode(df_villes)} · Dix villes sélectionnées. "
        "Les arrondissements de Paris, Lyon et Marseille sont regroupés par ville."
    )

    df_villes_filtrees = df_villes
    if type_bien != "Tous":
        df_villes_filtrees = df_villes[["ville", "mois"]].merge(
            _transactions_par_type(con, type_bien, par_ville=True), on=["ville", "mois"], how="left"
        )
        df_villes_filtrees["nb_transactions"] = df_villes_filtrees["nb_transactions"].fillna(0)
    if ville_selectionnee is not None:
        df_villes_filtrees = df_villes_filtrees.loc[df_villes_filtrees["ville"] == ville_selectionnee]

    fig_villes = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3],
        vertical_spacing=0.08,
    )

    if df_villes_filtrees.empty:
        st.info("Aucune transaction pour la sélection active.")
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
    df_prix_m2 = _filtrer_periode(df_prix_m2, periode)
    st.caption(
        f"{_texte_periode(df_prix_m2)} · Référence pour les 11 départements couverts, selon le type de bien choisi."
    )

    courbes_prix = px.line(
        _filtrer_biens(df_prix_m2, type_bien),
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
    if df_prix_m2.empty:
        st.info("Aucune donnée sur la période choisie.")
    else:
        st.plotly_chart(fig_prix, width="stretch")

    st.subheader("Prix moyen au m² par ville et taux de crédit")

    df_prix_villes = con.execute("""
        SELECT ville, mois, type_local, prix_moyen_m2,
               nb_ventes_utilisables, taux_credit_pct
        FROM taux_et_prix_m2_mensuels_par_ville
        ORDER BY ville, mois, type_local
    """).df()
    df_prix_villes = _filtrer_periode(df_prix_villes, periode)
    st.caption(
        f"{_texte_periode(df_prix_villes)} · Dix villes sélectionnées. "
        "Les arrondissements de Paris, Lyon et Marseille sont regroupés par ville."
    )

    df_prix_villes_filtrees = _filtrer_biens(df_prix_villes, type_bien)
    if ville_selectionnee is not None:
        df_prix_villes_filtrees = df_prix_villes_filtrees.loc[df_prix_villes_filtrees["ville"] == ville_selectionnee]

    fig_prix_villes = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3],
        vertical_spacing=0.08,
    )

    if df_prix_villes_filtrees.empty:
        st.info("Aucun prix au m² disponible pour la sélection active.")
    else:
        courbes_prix_villes = px.line(
            df_prix_villes_filtrees,
            x="mois",
            y="prix_moyen_m2",
            color="ville",
            line_dash="type_local",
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

    st.divider()
    try:
        con.execute("SELECT 1 FROM revenus_geographie_page4 LIMIT 0")
    except ErreurTableAbsente:
        st.info("Les graphiques de revenus et le simulateur seront disponibles après actualisation des vues de la page 4 dans DuckDB.")
        return

    st.header("Prix et revenus selon le territoire")
    st.markdown(
        "Chaque point associe le **revenu local de référence** au **prix moyen au m²**. "
        "Le graphique permet de comparer des territoires aux revenus proches et de repérer ceux où le prix est sensiblement différent."
    )

    st.subheader("Revenu médian et prix moyen au m² par commune")
    st.caption("Revenus Filosofi 2021 et ventes DVF du 1er juillet 2021 au 30 juin 2022 · 11 départements.")
    with st.expander("Pourquoi cette période et au moins 20 ventes ?"):
        st.markdown(
            "Le revenu est celui de 2021. Nous le comparons aux douze premiers mois disponibles dans les données de ventes, "
            "de juillet 2021 à juin 2022. Un minimum de 20 ventes par territoire et type de logement évite de calculer "
            "un prix moyen à partir de quelques ventes. Le notebook compare les seuils de 10, 20, 30, 40 et 50 ventes."
        )
    try:
        prix_revenus = con.execute("""
            SELECT ville.commune, ville.code_commune, ville.code_departement,
                   ville.type_local, ville.revenu_median, ville.prix_moyen_m2,
                   ville.nb_ventes_utilisables
            FROM prix_m2_et_revenus_par_commune AS ville
            ORDER BY ville.type_local, ville.code_commune
        """).df()
    except ErreurTableAbsente:
        st.info("Exécutez Analyse/script_analyses.py pour créer la vue des prix et des revenus.")
    else:
        st.caption(
            "Un point par commune et type de logement, avec au moins 20 ventes. "
            "Cliquez sur un département dans la légende pour le masquer ou l’afficher."
        )
        noms_departements = {
            "06": "06 Alpes-Maritimes",
            "13": "13 Bouches-du-Rhône",
            "31": "31 Haute-Garonne",
            "33": "33 Gironde",
            "34": "34 Hérault",
            "35": "35 Ille-et-Vilaine",
            "44": "44 Loire-Atlantique",
            "59": "59 Nord",
            "62": "62 Pas-de-Calais",
            "69": "69 Rhône",
            "75": "75 Paris",
        }
        prix_revenus["departement"] = (
            prix_revenus["code_departement"].astype(str).str.zfill(2).replace(noms_departements)
        )
        fig_revenus = px.scatter(
            _filtrer_biens(prix_revenus, type_bien),
            x="revenu_median",
            y="prix_moyen_m2",
            facet_col="type_local",
            color="departement",
            color_discrete_sequence=[
                "#0072B2", "#D55E00", "#009E73", "#CC3377", "#B58200",
                "#6539A6", "#C62828", "#008C9E", "#795548", "#65717E",
                "#1A1A1A",
            ],
            category_orders={
                "type_local": ["Appartement", "Maison"],
                "departement": sorted(prix_revenus["departement"].unique()),
            },
            hover_name="commune",
            hover_data={
                "code_commune": True,
                "code_departement": False,
                "nb_ventes_utilisables": True,
                "revenu_median": ":,.0f",
                "prix_moyen_m2": ":,.2f",
            },
            labels={
                "revenu_median": "Revenu médian (€)",
                "prix_moyen_m2": "Prix moyen au m² (€/m²)",
                "type_local": "Type de logement",
                "code_commune": "Code commune",
                "departement": "Département",
                "nb_ventes_utilisables": "Ventes retenues",
            },
            opacity=0.68,
        )
        fig_revenus.for_each_annotation(
            lambda annotation: annotation.update(text=annotation.text.split("=")[-1])
        )
        fig_revenus.update_layout(
            height=580,
            legend=dict(orientation="h", yanchor="top", y=-0.16, groupclick="togglegroup"),
        )
        st.plotly_chart(fig_revenus, width="stretch")

        st.subheader("Les 20 plus grands écarts entre prix et revenus")
        # Le classement porte toujours sur les 11 départements : filtré sur une ville,
        # il ne contiendrait qu'une ligne par type de bien (la ville elle-même).
        st.caption("Revenus 2021 et ventes de juillet 2021 à juin 2022 · 11 départements.")
        try:
            ecarts = con.execute("""
                SELECT commune, code_commune, code_departement, type_local,
                       revenu_median, prix_moyen_m2, prix_estime_m2,
                       ecart_pct, nb_ventes_utilisables
                FROM ecarts_prix_revenus_par_commune AS e
                WHERE (? = 'Tous' OR e.type_local = ?)
                QUALIFY ROW_NUMBER() OVER (
                    PARTITION BY type_local ORDER BY ABS(ecart_pct) DESC, code_commune
                ) <= 20
                ORDER BY type_local, ABS(ecart_pct) DESC, code_commune
            """, [type_bien, type_bien]).df()
        except ErreurTableAbsente:
            st.info("Exécutez Analyse/script_analyses.py pour créer le classement des écarts.")
        else:
            classement = ecarts if type_bien == "Tous" else ecarts.drop(columns="type_local")
            st.dataframe(
                classement,
                hide_index=True,
                width="stretch",
                column_config={
                    "commune": "Commune",
                    "type_local": "Type de bien",
                    "code_commune": "Code commune",
                    "code_departement": "Département",
                    "revenu_median": st.column_config.NumberColumn("Revenu médian", format="%.0f €"),
                    "prix_moyen_m2": st.column_config.NumberColumn("Prix observé au m²", format="%.0f €/m²"),
                    "prix_estime_m2": st.column_config.NumberColumn("Prix estimé au m²", format="%.0f €/m²"),
                    "ecart_pct": st.column_config.NumberColumn("Écart au prix estimé", format="%+.1f %%"),
                    "nb_ventes_utilisables": "Ventes retenues",
                },
            )
            for bien, groupe in ecarts.groupby("type_local"):
                premier = groupe.iloc[0]
                direction = "au-dessus" if premier["ecart_pct"] >= 0 else "en dessous"
                st.markdown(
                    f"**À retenir.** {premier['commune']} présente le plus grand écart "
                    f"pour la catégorie {bien.lower()} : le prix observé est "
                    f"**{abs(premier['ecart_pct']):.1f} % {direction} du prix estimé**."
                )
            if ville_selectionnee is not None:
                _afficher_position_ville(con, ville_selectionnee, type_bien)
            st.markdown("""
#### Comment lire le tableau

- **Revenu médian 2021 (€)** — la moitié des personnes du territoire vivent avec moins que ce montant annuel par unité de consommation, et l’autre moitié avec plus. L’unité de consommation tient compte de la taille et de la composition du foyer (Insee, Filosofi).
- **Prix observé au m² (€/m²)** — la moyenne des prix au m² des ventes DVF retenues du 1er juillet 2021 au 30 juin 2022. Pour chaque vente, on divise le prix de vente par la surface bâtie. Le tableau exige au moins 20 ventes par code commune et type de logement.
- **Prix estimé au m² (€/m²)** — le prix prédit à partir du revenu médian par la tendance statistique des codes retenus. La tendance est calculée séparément pour les maisons et les appartements.
- **Écart au prix estimé (%)** — `100 × (prix observé / prix estimé − 1)`. Si le prix observé est de 4 500 €/m² et le prix estimé de 3 000 €/m², l’écart est de +50 %. Un écart négatif indique un prix observé inférieur au prix estimé.

**Sources** — [Revenus à la commune en France](https://www.data.gouv.fr/datasets/revenus-a-la-commune-en-france) (fichier Géoptis du projet) et [Demandes de valeurs foncières (DVF)](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres).
""")

    st.subheader("Zoom prix et revenus sur les dix villes sélectionnées")
    try:
        zoom_revenus = con.execute("""
            SELECT ville, type_local, revenu_median,
                   prix_moyen_m2, prix_estime_m2, nb_ventes_utilisables
            FROM ecarts_prix_revenus_zoom_villes
            ORDER BY ville, type_local
        """).df()
    except ErreurTableAbsente:
        st.info("Exécutez Analyse/script_analyses.py pour créer la vue du zoom prix et revenus.")
    else:
        types_logement = ["Appartement", "Maison"] if type_bien == "Tous" else [type_bien]
        points_zoom = _filtrer_biens(zoom_revenus, type_bien)
        if ville_selectionnee is not None:
            points_zoom = points_zoom.loc[points_zoom["ville"] == ville_selectionnee]
        fig_zoom = px.scatter(
            points_zoom,
            x="revenu_median",
            y="prix_moyen_m2",
            color="ville",
            facet_col="type_local",
            category_orders={"type_local": types_logement, "ville": sorted(points_zoom["ville"].unique())},
            color_discrete_sequence=px.colors.qualitative.Safe,
            hover_name="ville",
            hover_data={"prix_estime_m2": ":,.0f", "nb_ventes_utilisables": True},
            labels={
                "ville": "Ville",
                "type_local": "Type de logement",
                "revenu_median": "Revenu médian (€)",
                "prix_moyen_m2": "Prix moyen au m² (€/m²)",
                "prix_estime_m2": "Prix estimé au m² (€/m²)",
                "nb_ventes_utilisables": "Ventes retenues",
            },
        )
        fig_zoom.update_traces(marker=dict(size=10, opacity=0.8), selector=dict(mode="markers"))
        types_visibles = [bien for bien in types_logement if bien in points_zoom["type_local"].values]
        for colonne, type_logement in enumerate(types_visibles, start=1):
            tendance = (
                zoom_revenus.loc[zoom_revenus["type_local"] == type_logement]
                .sort_values("revenu_median")
                .drop_duplicates(subset="revenu_median")
            )
            fig_zoom.add_trace(
                go.Scatter(
                    x=tendance["revenu_median"],
                    y=tendance["prix_estime_m2"],
                    mode="lines",
                    name="Tendance des 11 départements",
                    legendgroup="tendance",
                    showlegend=colonne == 1,
                    line=dict(color="#303030", dash="dash"),
                    hovertemplate="Revenu médian : %{x:,.0f} €<br>Prix estimé : %{y:,.0f} €/m²<extra></extra>",
                ),
                row=1, col=colonne,
            )
        fig_zoom.for_each_annotation(
            lambda annotation: annotation.update(text=annotation.text.split("=")[-1])
        )
        fig_zoom.update_layout(
            height=580,
            legend=dict(orientation="h", yanchor="top", y=-0.16, groupclick="togglegroup"),
        )
        st.caption(
            "Un point par ville et type de bien. À Paris, Lyon et Marseille, le prix moyen est calculé "
            "sur les ventes regroupées et le revenu de référence est la moyenne des revenus médians des arrondissements. "
            "Revenus 2021 et ventes du 1er juillet 2021 au 30 juin 2022, avec au moins 20 ventes par point. "
            "La ligne pointillée reprend la tendance des 11 départements sur ce même périmètre temporel."
        )
        if points_zoom.empty:
            st.info("Aucune donnée prix–revenus pour cette ville et ce type de bien.")
        else:
            st.plotly_chart(fig_zoom, width="stretch")

    st.divider()
    st.header("Évolution à revenu constant")
    st.markdown(
        "On garde le revenu médian 2021 de chaque territoire comme repère et on suit la part de ce revenu annuel "
        "que représente le prix moyen d’un m². Si cette part passe de 20 % à 22 %, la courbe monte de **2 points**. "
        "Le graphique montre ainsi comment les prix ont évolué par rapport à un revenu fixe."
    )

    try:
        trajectoires = con.execute("""
            SELECT ville, code_commune, territoire, type_local, annee_debut,
                   prix_moyen_m2, nb_ventes,
                   part_revenu_pour_1_m2_pct, ecart_depuis_depart_points
            FROM trajectoires_prix_revenu_fixe
            ORDER BY ville, code_commune, annee_debut
        """).df()
    except ErreurTableAbsente:
        st.info("Exécutez Analyse/script_analyses.py pour créer la vue des trajectoires.")
    else:
        donnees_type = _filtrer_biens(trajectoires, type_bien)
        if ville_selectionnee is not None:
            donnees_type = donnees_type.loc[donnees_type["ville"] == ville_selectionnee]
        territoires = donnees_type[["ville", "code_commune", "territoire"]].drop_duplicates()
        noms = territoires.set_index("code_commune")["territoire"].to_dict()
        defauts = (
            territoires.assign(prioritaire=territoires["ville"].isin(["Paris", "Lyon", "Marseille"]))
            .sort_values("prioritaire", ascending=False, kind="stable")
            .drop_duplicates("ville")
            .head(3)["code_commune"]
            .tolist()
        )
        codes_choisis = territoires["code_commune"].tolist()
        if ville_selectionnee is None and codes_choisis:
            codes_choisis = st.multiselect(
                "Villes à suivre",
                options=codes_choisis,
                default=defauts,
                format_func=noms.get,
                key=f"trajectoires_revenu_fixe_{filtre_ville}_{type_bien}",
            )
        st.caption(
            f"Juillet 2021 à juin 2026 · {len(territoires)} villes admissibles "
            "pour la sélection active. "
            "Le revenu médian 2021 est fixe. Seuls les territoires avec au moins 20 ventes "
            "dans chacune des cinq périodes de juillet à juin sont affichés."
        )
        if territoires.empty:
            st.info("Aucun territoire ne satisfait le seuil de ventes sur les cinq périodes pour cette sélection.")
        elif not codes_choisis:
            st.info("Sélectionnez un territoire pour afficher sa trajectoire.")
        else:
            suivi = donnees_type.loc[donnees_type["code_commune"].isin(codes_choisis)].copy()
            suivi["periode"] = suivi["annee_debut"].astype(str) + "–" + (suivi["annee_debut"] + 1).astype(str)
            fig_suivi = px.line(
                suivi,
                x="periode",
                y="ecart_depuis_depart_points",
                color="territoire",
                line_dash="type_local",
                markers=True,
                category_orders={"periode": sorted(suivi["periode"].unique())},
                custom_data=["part_revenu_pour_1_m2_pct", "prix_moyen_m2", "nb_ventes"],
                labels={
                    "periode": "Période de juillet à juin",
                    "ecart_depuis_depart_points": "Écart depuis 2021–2022 (points)",
                    "territoire": "Territoire",
                },
            )
            fig_suivi.update_traces(
                hovertemplate="%{x}<br>Écart : %{y:+.2f} points"
                              "<br>Part du revenu pour 1 m² : %{customdata[0]:.2f} %"
                              "<br>Prix moyen : %{customdata[1]:,.0f} €/m²"
                              "<br>Ventes retenues : %{customdata[2]:,.0f}"
            )
            fig_suivi.add_hline(y=0, line_dash="dash", line_color="#666666")
            st.plotly_chart(fig_suivi, width="stretch")

            st.markdown("#### Bilan par territoire")
            periodes = ["2021–2022", "2022–2023", "2023–2024", "2024–2025", "2025–2026"]
            bilan = (
                suivi.pivot(
                    index=["code_commune", "ville", "territoire", "type_local"],
                    columns="periode",
                    values="part_revenu_pour_1_m2_pct",
                )
                .reindex(columns=periodes)
                .reset_index()
            )
            bilan["ecart_points"] = bilan[periodes[-1]] - bilan[periodes[0]]
            bilan = (
                bilan
                .sort_values(["ecart_points", "territoire"], ascending=[False, True])
                .drop(columns="code_commune")
            )
            st.caption("Un écart positif indique qu’un m² représente une part plus élevée du revenu de référence qu’au départ.")
            st.dataframe(
                bilan,
                hide_index=True,
                width="stretch",
                column_config={
                    "ville": "Ville",
                    "territoire": "Ville",
                    "type_local": "Type de bien",
                    **{periode: st.column_config.NumberColumn(periode, format="%.2f %%") for periode in periodes},
                    "ecart_points": st.column_config.NumberColumn("Écart total (points)", format="%+.2f"),
                },
            )
            fin_periode = donnees_type.loc[donnees_type["annee_debut"] == 2025]
            for bien, groupe in fin_periode.groupby("type_local"):
                nb_baisses = int(groupe["ecart_depuis_depart_points"].lt(0).sum())
                st.markdown(
                    f"**À retenir.** Pour la catégorie {bien.lower()}, le poids du prix au m² a baissé "
                    f"dans **{nb_baisses} des {len(groupe)} territoires comparables** entre 2021–2022 et 2025–2026. "
                    "Ce bilan inclut tous les territoires de la sélection latérale qui atteignent le seuil sur les cinq périodes."
                )

    st.divider()
    st.header("Simulateur de capacité d’emprunt et de surface achetable")
    st.markdown(
        "Choisissez la ville et le type de logement dans le menu de gauche, puis le revenu, la durée de prêt et le mois. "
        "Le tableau montre combien vous pourriez emprunter dans ce scénario et quelle surface ce capital "
        "permettrait d’acheter au prix moyen du mois."
    )
    mode_revenu = st.radio(
        "Revenu utilisé",
        ["Revenu médian du territoire", "Mon revenu"],
        horizontal=True,
        help="Le revenu médian local est un repère par unité de consommation. Le mode Mon revenu utilise le revenu net de l’ensemble de votre foyer.",
    )
    revenu_personnel = None
    if mode_revenu == "Mon revenu":
        revenu_personnel = st.number_input(
            "Revenu mensuel net du foyer (€)",
            min_value=0,
            value=2500,
            step=50,
        )
    duree, annee, mois = st.columns(3)
    duree_emprunt = duree.selectbox(
        "Durée du prêt",
        options=[10, 12, 15, 20, 25],
        index=3,
        format_func=lambda duree: f"{duree} ans",
    )
    st.caption(
        ("Revenu médian 2021 par unité de consommation, ramené au mois. " if revenu_personnel is None else "")
        + f"Le scénario fixe la mensualité à 33 % du revenu mensuel, avec un prêt à mensualités constantes "
        f"sur {duree_emprunt} ans au taux du mois, sans assurance ni frais de dossier."
    )
    try:
        capacites = con.execute("""
            SELECT DISTINCT ville, mois, taux_annuel_pct
            FROM capacite_emprunt_mensuelle_par_territoire
            WHERE duree_annees = ?
            ORDER BY ville, mois
        """, [duree_emprunt]).df()
    except ErreurTableAbsente:
        st.info("Exécutez Analyse/script_analyses.py pour actualiser la vue de capacité d’emprunt.")
    else:
        annees_emprunt = sorted(capacites["mois"].dt.year.unique().tolist())
        annee_surface = annee.selectbox(
            "Année",
            options=annees_emprunt,
            index=len(annees_emprunt) - 1,
            key="annee_surface_achetable",
        )
        mois_disponibles = sorted(capacites.loc[capacites["mois"].dt.year == annee_surface, "mois"].dt.month.unique().tolist())
        noms_mois = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
                     "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
        mois_surface = mois.selectbox(
            "Mois",
            options=mois_disponibles,
            index=len(mois_disponibles) - 1,
            format_func=lambda numero: noms_mois[numero - 1],
            key=f"mois_surface_{annee_surface}",
        )
        try:
            surfaces = con.execute("""
                SELECT ville, type_local, taux_annuel_pct, capital_empruntable_eur,
                       prix_moyen_m2, surface_achetable_m2
                FROM surface_achetable_mensuelle_par_territoire
                WHERE mois = CAST(? AS DATE) AND duree_annees = ?
                  AND (? = 'Tous' OR type_local = ?)
                  AND (? IS NULL OR ville = ?)
                ORDER BY ville, territoire, type_local
            """, [f"{annee_surface}-{mois_surface:02d}-01", duree_emprunt,
                  type_bien, type_bien, ville_selectionnee, ville_selectionnee]).df()
        except ErreurTableAbsente:
            st.info("Exécutez Analyse/script_analyses.py pour créer la vue des surfaces achetables.")
            return
        else:
            if revenu_personnel is not None:
                surfaces = _simuler_revenu_personnel(surfaces, revenu_personnel, duree_emprunt)
                if not surfaces.empty:
                    mensualite, taux, capital = st.columns(3)
                    montant_mensuel = f"{revenu_personnel * 0.33:,.2f}".replace(",", " ").replace(".", ",")
                    taux_du_mois = f"{surfaces['taux_annuel_pct'].iat[0]:.2f}".replace(".", ",")
                    mensualite.metric("Mensualité de référence", f"{montant_mensuel} €")
                    taux.metric("Taux du mois", f"{taux_du_mois} %")
                    capital.metric("Capital empruntable", f"{surfaces['capital_empruntable_eur'].iat[0]:,.0f} €".replace(",", " "))
            st.caption(
                f"{noms_mois[mois_surface - 1]} {annee_surface} · Prêt sur {duree_emprunt} ans. "
                "Surface théorique = capital empruntable ÷ prix moyen au m², sans apport ni frais d’achat. "
                "Le prix et la surface sont indisponibles lorsqu’il y a moins de 20 ventes ce mois-là pour le type choisi."
            )
            nb_surfaces = surfaces["surface_achetable_m2"].count()
            if nb_surfaces < len(surfaces):
                st.caption(f"Surface calculable pour {nb_surfaces} des {len(surfaces)} lignes affichées.")
            st.dataframe(
                surfaces,
                hide_index=True,
                width="stretch",
                column_config={
                    "ville": "Ville",
                    "type_local": "Type de bien",
                    "taux_annuel_pct": st.column_config.NumberColumn("Taux annuel du mois", format="%.2f %%"),
                    "capital_empruntable_eur": st.column_config.NumberColumn("Capacité d’emprunt", format="%.0f €"),
                    "prix_moyen_m2": st.column_config.NumberColumn("Prix moyen au m²", format="%.0f €/m²"),
                    "surface_achetable_m2": st.column_config.NumberColumn("Surface achetable", format="%.1f m²"),
                },
            )

        st.subheader("Évolution mensuelle de la surface achetable et du prix au m²")
        taux_emprunt = _filtrer_periode(capacites.drop_duplicates("mois").sort_values("mois"), periode)
        taux_trace = go.Scatter(
            x=taux_emprunt["mois"],
            y=taux_emprunt["taux_annuel_pct"],
            mode="lines",
            name="Taux du mois",
            hovertemplate="%{x|%m/%Y}<br>Taux annuel : %{y:.2f} %<extra></extra>",
        )
        if ville_selectionnee is None:
            st.info("Choisissez une ville dans le menu de gauche pour voir son prix au m² et sa surface achetable.")
            fig_emprunt = go.Figure(taux_trace)
            fig_emprunt.update_yaxes(title_text="Taux annuel (%)")
        else:
            historique_surface = con.execute("""
                SELECT type_local, mois, taux_annuel_pct,
                       surface_achetable_m2, prix_moyen_m2
                FROM surface_achetable_mensuelle_par_territoire
                WHERE ville = ? AND duree_annees = ? AND (? = 'Tous' OR type_local = ?)
                ORDER BY territoire, type_local, mois
            """, [ville_selectionnee, duree_emprunt, type_bien, type_bien]).df()
            historique_surface = _filtrer_periode(historique_surface, periode)
            if historique_surface.empty:
                st.info("Aucune donnée de simulation pour cette ville sur la période choisie.")
                return
            if revenu_personnel is not None:
                historique_surface = _simuler_revenu_personnel(historique_surface, revenu_personnel, duree_emprunt)
            st.caption(
                f"{ville_selectionnee} · {type_bien} · Prêt sur {duree_emprunt} ans · "
                f"{_texte_periode(historique_surface)}. Les mois avec moins de 20 ventes laissent un blanc."
            )
            fig_emprunt = make_subplots(
                rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.07,
            )
            for bien, groupe in historique_surface.groupby("type_local"):
                couleur = {"Appartement": "#0072B2", "Maison": "#D55E00"}[bien]
                fig_emprunt.add_trace(
                    go.Scatter(
                        x=groupe["mois"], y=groupe["surface_achetable_m2"],
                        mode="lines+markers", name=bien, legendgroup=bien,
                        line=dict(color=couleur), connectgaps=False,
                        hovertemplate="%{x|%m/%Y}<br>Surface : %{y:.1f} m²<extra>%{fullData.name}</extra>",
                    ),
                    row=1, col=1,
                )
                fig_emprunt.add_trace(
                    go.Scatter(
                        x=groupe["mois"], y=groupe["prix_moyen_m2"],
                        mode="lines+markers", name=bien, legendgroup=bien, showlegend=False,
                        line=dict(color=couleur), connectgaps=False,
                        hovertemplate="%{x|%m/%Y}<br>Prix moyen : %{y:,.0f} €/m²<extra>%{fullData.name}</extra>",
                    ),
                    row=2, col=1,
                )
            fig_emprunt.add_trace(taux_trace, row=3, col=1)
            fig_emprunt.update_yaxes(title_text="Surface achetable (m²)", row=1, col=1)
            fig_emprunt.update_yaxes(title_text="Prix moyen (€/m²)", row=2, col=1)
            fig_emprunt.update_yaxes(title_text="Taux annuel (%)", row=3, col=1)
            fig_emprunt.update_layout(height=710, showlegend=type_bien == "Tous")
        fig_emprunt.update_xaxes(tickformat="%m/%Y")
        st.plotly_chart(fig_emprunt, width="stretch")
