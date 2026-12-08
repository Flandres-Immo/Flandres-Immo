import duckdb
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from vues.accueil import get_connection


def afficher_revenus():
    with get_connection().cursor() as con:
        _afficher_revenus(con)


def _afficher_revenus(con):

    st.header("Le crédit et le marché immobilier")
    st.caption("Comment les prix et les transactions évoluent-ils au fil des variations du taux de crédit ?")

    st.subheader("Taux de crédit et transactions immobilières")

    try:
        df_taux_transactions = con.execute("""
            SELECT mois, nb_transactions, taux_credit_pct
            FROM taux_et_transactions_mensuels
            ORDER BY mois
        """).df()
    except duckdb.CatalogException:
        st.info("Pour créer la vue de la page 4, exécutez le script Analyse/script_analyses.py.")
    else:
        st.caption(
            "Juillet 2021 à juin 2026 · Ensemble des 11 départements couverts. "
            "Ventes de maisons et d’appartements comptées par mutation."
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
        st.plotly_chart(fig, width="stretch")

    st.subheader("Transactions mensuelles par ville")
    st.caption(
        "Juillet 2021 à juin 2026 · Dix villes sélectionnées. "
        "Les arrondissements de Paris, Lyon et Marseille sont regroupés par ville."
    )

    df_villes = con.execute("""
        SELECT ville, mois, nb_transactions, taux_credit_pct
        FROM taux_et_transactions_mensuels_par_ville
        ORDER BY ville, mois
    """).df()

    villes_selectionnees = st.multiselect(
        "Villes à comparer",
        options=sorted(df_villes["ville"].unique()),
        default=["Paris", "Lyon", "Rennes"],
    )

    df_villes_filtrees = df_villes[
        df_villes["ville"].isin(villes_selectionnees)
    ]

    fig_villes = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3],
        vertical_spacing=0.08,
    )

    if df_villes_filtrees.empty:
        st.info("Sélectionnez une ville pour afficher ses transactions.")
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
    st.caption("Juillet 2021 à juin 2026 · Ensemble des 11 départements couverts.")

    df_prix_m2 = con.execute("""
        SELECT mois, type_local, prix_moyen_m2,
               nb_ventes_utilisables, taux_credit_pct
        FROM taux_et_prix_m2_mensuels
        ORDER BY mois, type_local
    """).df()

    courbes_prix = px.line(
        df_prix_m2,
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
    st.plotly_chart(fig_prix, width="stretch")

    st.subheader("Prix moyen au m² par ville et taux de crédit")
    st.caption(
        "Juillet 2021 à juin 2026 · Dix villes sélectionnées. "
        "Les arrondissements de Paris, Lyon et Marseille sont regroupés par ville."
    )

    df_prix_villes = con.execute("""
        SELECT ville, mois, type_local, prix_moyen_m2,
               nb_ventes_utilisables, taux_credit_pct
        FROM taux_et_prix_m2_mensuels_par_ville
        ORDER BY ville, mois, type_local
    """).df()

    type_prix = st.radio(
        "Type de logement",
        options=["Appartement", "Maison"],
        format_func=lambda choix: {"Appartement": "Appartements", "Maison": "Maisons"}[choix],
        horizontal=True,
    )

    villes_prix = st.multiselect(
        "Villes à comparer pour les prix",
        options=sorted(df_prix_villes["ville"].unique()),
        default=["Paris", "Lyon", "Rennes"],
    )

    df_prix_villes_filtrees = df_prix_villes[
        (df_prix_villes["type_local"] == type_prix)
        & df_prix_villes["ville"].isin(villes_prix)
    ]

    fig_prix_villes = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3],
        vertical_spacing=0.08,
    )

    if df_prix_villes_filtrees.empty:
        st.info("Sélectionnez une ville pour afficher ses prix au m².")
    else:
        courbes_prix_villes = px.line(
            df_prix_villes_filtrees,
            x="mois",
            y="prix_moyen_m2",
            color="ville",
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
    st.header("Prix et revenus selon le territoire")
    st.caption("Où les prix au m² sont-ils particulièrement élevés au regard des revenus locaux ?")

    st.subheader("Revenu médian et prix moyen au m² par commune")
    st.caption("Revenus Filosofi 2021 et ventes DVF du 1er juillet 2021 au 30 juin 2022 · 11 départements.")
    try:
        prix_revenus = con.execute("""
            SELECT ville.commune, ville.code_commune, ville.code_departement,
                   ville.type_local, ville.revenu_median, ville.prix_moyen_m2,
                   ville.nb_ventes_utilisables
            FROM prix_m2_et_revenus_par_commune AS ville
            ORDER BY ville.type_local, ville.code_commune
        """).df()
    except duckdb.CatalogException:
        st.info("Exécutez Analyse/script_analyses.py pour créer la vue des prix et des revenus.")
    else:
        st.caption("Un point par code commune et type de logement, avec au moins 20 ventes retenues. Clique sur un département dans la légende pour le masquer ou l’afficher.")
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
            prix_revenus,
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
        st.caption("Revenus 2021 et ventes de juillet 2021 à juin 2022 · 11 départements.")
        try:
            ecarts = con.execute("""
                SELECT commune, code_commune, code_departement, type_local,
                       revenu_median, prix_moyen_m2, prix_estime_m2,
                       ecart_pct, nb_ventes_utilisables
                FROM ecarts_prix_revenus_par_commune
                QUALIFY ROW_NUMBER() OVER (
                    PARTITION BY type_local ORDER BY ABS(ecart_pct) DESC, code_commune
                ) <= 20
                ORDER BY type_local, ABS(ecart_pct) DESC, code_commune
            """).df()
        except duckdb.CatalogException:
            st.info("Exécutez Analyse/script_analyses.py pour créer le classement des écarts.")
        else:
            type_ecart = st.radio(
                "Type de logement pour le classement",
                ["Appartement", "Maison"],
                format_func={"Appartement": "Appartements", "Maison": "Maisons"}.get,
                horizontal=True,
            )
            classement = ecarts.loc[ecarts["type_local"] == type_ecart].drop(columns="type_local")
            st.dataframe(
                classement,
                hide_index=True,
                width="stretch",
                column_config={
                    "commune": "Commune ou arrondissement",
                    "code_commune": "Code commune",
                    "code_departement": "Département",
                    "revenu_median": st.column_config.NumberColumn("Revenu médian", format="%.0f €"),
                    "prix_moyen_m2": st.column_config.NumberColumn("Prix observé au m²", format="%.0f €/m²"),
                    "prix_estime_m2": st.column_config.NumberColumn("Prix estimé au m²", format="%.0f €/m²"),
                    "ecart_pct": st.column_config.NumberColumn("Écart au prix estimé", format="%+.1f %%"),
                    "nb_ventes_utilisables": "Ventes retenues",
                },
            )
            if not classement.empty:
                premier = classement.iloc[0]
                direction = "au-dessus" if premier["ecart_pct"] >= 0 else "en dessous"
                st.markdown(
                    f"**À retenir.** {premier['commune']} présente le plus grand écart "
                    f"pour ce type de logement : le prix observé est "
                    f"**{abs(premier['ecart_pct']):.1f} % {direction} du prix estimé**."
                )
            st.markdown("""
#### Comment lire le tableau

- **Revenu médian 2021 (€)** — le revenu disponible annuel médian par unité de consommation, associé à chaque code commune (Insee, Filosofi).
- **Prix observé au m² (€/m²)** — la moyenne des prix au m² des ventes DVF retenues du 1er juillet 2021 au 30 juin 2022. Pour chaque vente, on divise le prix de vente par la surface bâtie. Le tableau exige au moins 20 ventes par code commune et type de logement.
- **Prix estimé au m² (€/m²)** — le prix prédit à partir du revenu médian par la tendance statistique des codes retenus. La tendance est calculée séparément pour les maisons et les appartements.
- **Écart au prix estimé (%)** — `100 × (prix observé / prix estimé − 1)`. Si le prix observé est de 4 500 €/m² et le prix estimé de 3 000 €/m², l’écart est de +50 %. Un écart négatif indique un prix observé inférieur au prix estimé.

**Sources** — [Revenus à la commune en France](https://www.data.gouv.fr/datasets/revenus-a-la-commune-en-france) (fichier Géoptis du projet) et [Demandes de valeurs foncières (DVF)](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres).
""")

    st.subheader("Zoom prix et revenus sur les dix villes sélectionnées")
    try:
        zoom_revenus = con.execute("""
            SELECT ville, commune, niveau, type_local, revenu_median,
                   prix_moyen_m2, prix_estime_m2, nb_ventes_utilisables
            FROM ecarts_prix_revenus_zoom_villes
            ORDER BY ville, commune, type_local
        """).df()
    except duckdb.CatalogException:
        st.info("Exécutez Analyse/script_analyses.py pour créer la vue du zoom prix et revenus.")
    else:
        types_logement = ["Appartement", "Maison"]
        fig_zoom = px.scatter(
            zoom_revenus,
            x="revenu_median",
            y="prix_moyen_m2",
            color="ville",
            symbol="niveau",
            symbol_map={"Commune": "circle", "Arrondissement": "diamond"},
            facet_col="type_local",
            category_orders={"type_local": types_logement, "ville": sorted(zoom_revenus["ville"].unique())},
            color_discrete_sequence=px.colors.qualitative.Safe,
            hover_name="commune",
            hover_data={"prix_estime_m2": ":,.0f", "nb_ventes_utilisables": True},
            labels={
                "ville": "Ville",
                "niveau": "Niveau géographique",
                "type_local": "Type de logement",
                "revenu_median": "Revenu médian (€)",
                "prix_moyen_m2": "Prix moyen au m² (€/m²)",
                "prix_estime_m2": "Prix estimé au m² (€/m²)",
                "nb_ventes_utilisables": "Ventes retenues",
            },
        )
        fig_zoom.update_traces(marker=dict(size=10, opacity=0.8), selector=dict(mode="markers"))
        for colonne, type_logement in enumerate(types_logement, start=1):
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
            "Sept communes entières (cercles) et les arrondissements de Paris, Lyon et Marseille (losanges). "
            "Revenus 2021 et ventes du 1er juillet 2021 au 30 juin 2022, avec au moins 20 ventes par point. "
            "La ligne pointillée reprend la tendance des 11 départements sur ce même périmètre temporel."
        )
        st.plotly_chart(fig_zoom, width="stretch")

    st.divider()
    st.header("Évolution à revenu constant")
    st.caption("Dans quels territoires le prix au m² pèse-t-il davantage qu’au départ ?")

    st.subheader("Évolution du poids du prix au m² à revenu 2021 constant")
    try:
        trajectoires = con.execute("""
            SELECT ville, code_commune, territoire, type_local, annee_debut,
                   prix_moyen_m2, nb_ventes,
                   part_revenu_pour_1_m2_pct, ecart_depuis_depart_points
            FROM trajectoires_prix_revenu_fixe
            ORDER BY ville, code_commune, annee_debut
        """).df()
    except duckdb.CatalogException:
        st.info("Exécutez Analyse/script_analyses.py pour créer la vue des trajectoires.")
    else:
        type_trajectoire = st.radio(
            "Type de logement pour suivre l’évolution",
            ["Appartement", "Maison"],
            format_func={"Appartement": "Appartements", "Maison": "Maisons"}.get,
            horizontal=True,
        )
        donnees_type = trajectoires.loc[trajectoires["type_local"] == type_trajectoire]
        territoires = donnees_type[["ville", "code_commune", "territoire"]].drop_duplicates()
        noms = territoires.set_index("code_commune")["territoire"].to_dict()
        defauts = (
            territoires.assign(prioritaire=territoires["ville"].isin(["Paris", "Lyon", "Marseille"]))
            .sort_values("prioritaire", ascending=False, kind="stable")
            .drop_duplicates("ville")
            .head(3)["code_commune"]
            .tolist()
        )
        codes_choisis = st.multiselect(
            "Communes ou arrondissements à suivre",
            options=territoires["code_commune"].tolist(),
            default=defauts,
            format_func=noms.get,
            key=f"trajectoires_revenu_fixe_{type_trajectoire}",
        )
        st.caption(
            f"Juillet 2021 à juin 2026 · {len(territoires)} communes ou arrondissements admissibles "
            "pour le type de logement affiché, dans les dix villes sélectionnées. "
            "Le revenu médian 2021 est fixe. Seuls les territoires avec au moins 20 ventes "
            "dans chacune des cinq périodes de juillet à juin sont affichés."
        )
        if not codes_choisis:
            st.info("Sélectionnez un territoire pour afficher sa trajectoire.")
        else:
            suivi = donnees_type.loc[donnees_type["code_commune"].isin(codes_choisis)].copy()
            suivi["periode"] = suivi["annee_debut"].astype(str) + "–" + (suivi["annee_debut"] + 1).astype(str)
            fig_suivi = px.line(
                suivi,
                x="periode",
                y="ecart_depuis_depart_points",
                color="territoire",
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
                    index=["code_commune", "ville", "territoire"],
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
                    "territoire": "Commune ou arrondissement",
                    **{periode: st.column_config.NumberColumn(periode, format="%.2f %%") for periode in periodes},
                    "ecart_points": st.column_config.NumberColumn("Écart total (points)", format="%+.2f"),
                },
            )
            fin_periode = donnees_type.loc[donnees_type["annee_debut"] == 2025, "ecart_depuis_depart_points"]
            nb_baisses = int(fin_periode.lt(0).sum())
            st.markdown(
                f"**À retenir.** À revenu 2021 constant, le poids du prix au m² a baissé "
                f"dans **{nb_baisses} des {len(fin_periode)} territoires comparables** "
                "entre 2021–2022 et 2025–2026 pour le type de logement affiché. "
                "Ce bilan inclut tous les territoires qui atteignent le seuil sur les cinq périodes."
            )

    st.divider()
    st.header("Simulateur de capacité d’emprunt et de surface achetable")
    annee, mois, ville, logement, duree = st.columns(5)
    duree_emprunt = duree.selectbox(
        "Durée du prêt",
        options=[10, 12, 15, 20, 25],
        index=3,
        format_func=lambda duree: f"{duree} ans",
    )
    st.caption(
        "Revenu médian 2021 par unité de consommation, ramené au mois. "
        f"Prêt amortissable sur {duree_emprunt} ans, mensualité de 33 % de ce revenu, "
        "sans assurance ni frais de dossier."
    )
    try:
        capacites = con.execute("""
            SELECT DISTINCT ville, mois, taux_annuel_pct
            FROM capacite_emprunt_mensuelle_par_territoire
            WHERE duree_annees = ?
            ORDER BY ville, mois
        """, [duree_emprunt]).df()
    except (duckdb.CatalogException, duckdb.BinderException):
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
        ville_surface = ville.selectbox(
            "Ville",
            options=["Toutes les villes", *sorted(capacites["ville"].unique())],
            key="ville_surface_achetable",
        )
        type_surface = logement.selectbox(
            "Type de logement pour la surface",
            ["Appartement", "Maison"],
            format_func={"Appartement": "Appartements", "Maison": "Maisons"}.get,
        )
        try:
            surfaces = con.execute("""
                SELECT ville, territoire, taux_annuel_pct, capital_empruntable_eur,
                       prix_moyen_m2, surface_achetable_m2
                FROM surface_achetable_mensuelle_par_territoire
                WHERE mois = CAST(? AS DATE) AND type_local = ? AND duree_annees = ?
                ORDER BY ville, territoire
            """, [f"{annee_surface}-{mois_surface:02d}-01", type_surface, duree_emprunt]).df()
        except (duckdb.CatalogException, duckdb.BinderException):
            st.info("Exécutez Analyse/script_analyses.py pour créer la vue des surfaces achetables.")
            return
        else:
            if ville_surface != "Toutes les villes":
                surfaces = surfaces.loc[surfaces["ville"] == ville_surface]
            st.caption(
                f"{noms_mois[mois_surface - 1]} {annee_surface} · Prêt sur {duree_emprunt} ans. "
                "Surface théorique = capital empruntable ÷ prix moyen au m², sans apport ni frais d’achat. "
                "Le prix et la surface sont indisponibles lorsqu’il y a moins de 20 ventes ce mois-là pour le type choisi."
            )
            st.dataframe(
                surfaces,
                hide_index=True,
                width="stretch",
                column_config={
                    "ville": "Ville",
                    "territoire": "Commune ou arrondissement",
                    "taux_annuel_pct": st.column_config.NumberColumn("Taux annuel du mois", format="%.2f %%"),
                    "capital_empruntable_eur": st.column_config.NumberColumn("Capacité d’emprunt", format="%.0f €"),
                    "prix_moyen_m2": st.column_config.NumberColumn("Prix moyen au m²", format="%.0f €/m²"),
                    "surface_achetable_m2": st.column_config.NumberColumn("Surface achetable", format="%.1f m²"),
                },
            )

        st.subheader("Évolution mensuelle de la surface achetable et du prix au m²")
        taux_emprunt = capacites.drop_duplicates("mois").sort_values("mois")
        taux_trace = go.Scatter(
            x=taux_emprunt["mois"],
            y=taux_emprunt["taux_annuel_pct"],
            mode="lines",
            name="Taux du mois",
            hovertemplate="%{x|%m/%Y}<br>Taux annuel : %{y:.2f} %<extra></extra>",
        )
        if ville_surface == "Toutes les villes":
            st.info("Choisissez une ville dans le tableau pour voir son prix au m² et sa surface achetable.")
            fig_emprunt = go.Figure(taux_trace)
            fig_emprunt.update_yaxes(title_text="Taux annuel (%)")
        else:
            historique_surface = con.execute("""
                SELECT code_commune, territoire, mois, surface_achetable_m2, prix_moyen_m2
                FROM surface_achetable_mensuelle_par_territoire
                WHERE ville = ? AND type_local = ? AND duree_annees = ?
                ORDER BY territoire, mois
            """, [ville_surface, type_surface, duree_emprunt]).df()
            territoires_surface = (
                historique_surface.drop_duplicates("code_commune")
                .set_index("code_commune")["territoire"].to_dict()
            )
            if len(territoires_surface) > 1:
                code_surface = st.selectbox(
                    "Arrondissement à visualiser",
                    options=list(territoires_surface),
                    format_func=territoires_surface.get,
                    key=f"arrondissement_surface_{ville_surface}",
                )
                historique_surface = historique_surface.loc[historique_surface["code_commune"] == code_surface]
            st.caption(
                f"{historique_surface['territoire'].iloc[0]} · {type_surface} · Prêt sur {duree_emprunt} ans · "
                "Juillet 2021 à juin 2026. Les mois avec moins de 20 ventes laissent un blanc."
            )
            fig_emprunt = make_subplots(
                rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.07,
            )
            fig_emprunt.add_trace(
                go.Scatter(
                    x=historique_surface["mois"], y=historique_surface["surface_achetable_m2"],
                    mode="lines+markers", name="Surface achetable", connectgaps=False,
                    hovertemplate="%{x|%m/%Y}<br>Surface : %{y:.1f} m²<extra></extra>",
                ),
                row=1, col=1,
            )
            fig_emprunt.add_trace(
                go.Scatter(
                    x=historique_surface["mois"], y=historique_surface["prix_moyen_m2"],
                    mode="lines+markers", name="Prix moyen au m²", connectgaps=False,
                    hovertemplate="%{x|%m/%Y}<br>Prix moyen : %{y:,.0f} €/m²<extra></extra>",
                ),
                row=2, col=1,
            )
            fig_emprunt.add_trace(taux_trace, row=3, col=1)
            fig_emprunt.update_yaxes(title_text="Surface achetable (m²)", row=1, col=1)
            fig_emprunt.update_yaxes(title_text="Prix moyen (€/m²)", row=2, col=1)
            fig_emprunt.update_yaxes(title_text="Taux annuel (%)", row=3, col=1)
            fig_emprunt.update_layout(height=710, showlegend=False)
        fig_emprunt.update_xaxes(tickformat="%m/%Y")
        st.plotly_chart(fig_emprunt, width="stretch")
