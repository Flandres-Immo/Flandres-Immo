"""Synthèse CRM à partir de la seule table produite par P6."""
import sqlite3
from contextlib import closing

import pandas as pd
import streamlit as st

from rgpd.journal import BASE_RGPD


def lire_synthese(base):
    if not base.is_file():
        return None
    with closing(sqlite3.connect(base.as_uri() + "?mode=ro", uri=True)) as con:
        if not con.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='clients_analyse'"
        ).fetchone():
            return None
        # Deux répartitions séparées pour éviter les croisements trop fins.
        return pd.read_sql_query("""
            SELECT 'Âge' AS axe, tranche_age AS groupe, COUNT(*) AS fiches,
                   COUNT(DISTINCT pseudo_client) AS personnes,
                   SUM(nb_achats) AS achats, ROUND(SUM(montant_total_eur), 2) AS montant
            FROM clients_analyse GROUP BY tranche_age
            UNION ALL
            SELECT 'Canal', canal_acquisition, COUNT(*), COUNT(DISTINCT pseudo_client),
                   SUM(nb_achats),
                   ROUND(SUM(montant_total_eur), 2)
            FROM clients_analyse GROUP BY canal_acquisition
        """, con)


def afficher_clients():
    st.subheader("Clients et prospects actifs")
    st.caption("Les filtres immobiliers ne s’appliquent pas au CRM. « Personnes » compte les "
               "pseudonymes distincts : deux fiches en attente d’arbitrage (P1) peuvent "
               "concerner la même personne, et leurs achats sont alors comptés deux fois.")
    donnees = lire_synthese(BASE_RGPD)
    if donnees is None:
        st.info("Synthèse indisponible. La table locale clients_analyse doit être créée par P6.")
        return
    if donnees.empty:
        st.info("Aucune fiche active à afficher.")
        return
    for axe, titre in (("Âge", "Tranche d’âge"), ("Canal", "Canal d’acquisition")):
        tableau = donnees.loc[donnees["axe"] == axe].drop(columns="axe")
        if axe == "Âge":
            tableau = tableau.sort_values("groupe", key=lambda s: s.where(s != "moins de 15 ans", "0"))
        else:
            tableau = tableau.sort_values("fiches", ascending=False)
        st.dataframe(tableau.rename(columns={
            "groupe": titre, "fiches": "Fiches", "personnes": "Personnes",
            "achats": "Achats", "montant": "Montant (€)"
        }), hide_index=True, width="stretch")
