import datetime
import os

import duckdb
import pandas as pd
import streamlit as st

# import snowflake.connector
# from snowflake.connector.errors import ProgrammingError

from Database.construction_DB import DUCK_DB_FILE, PATH_FOLDER_DB

villes = ["Paris", "Nice", "Lyon", "Bordeaux", "Nantes", "Rennes", "Lille", "Montpellier", "Toulouse", "Marseille"]

# Les requêtes des pages utilisent des paramètres "?" (style DuckDB)
# snowflake.connector.paramstyle = "qmark"

# Erreurs levées quand une table ou une colonne n'existe pas, quelle que soit la base
# ErreurTableAbsente = (duckdb.CatalogException, duckdb.BinderException, ProgrammingError)

DUREE_CACHE_SECONDES = 3600


def _snowflake_configure():
    # FLANDRES_SOURCE=duckdb force la base locale, même si Snowflake est configuré
    if os.environ.get("FLANDRES_SOURCE", "").lower() == "duckdb":
        return False
    try:
        return "snowflake" in st.secrets.get("connections", {})
    except FileNotFoundError:
        return False


# @st.cache_resource
# def _connexion_snowflake():
#     parametres = dict(st.secrets["connections"]["snowflake"])
#     return snowflake.connector.connect(client_session_keep_alive=True, **parametres)


# @st.cache_data(ttl=DUREE_CACHE_SECONDES, show_spinner=False)
# def _requete_snowflake(sql, parametres):
#     with _connexion_snowflake().cursor() as curseur:
#         curseur.execute(sql, list(parametres) if parametres else None)
#         df = curseur.fetch_pandas_all()
#     df.columns = [colonne.lower() for colonne in df.columns]
#     return _types_comme_duckdb(df)


def _types_comme_duckdb(df):
    """Snowflake renvoie les colonnes DATE en objets datetime.date ; DuckDB en dates pandas."""
    for colonne in df.columns:
        if df[colonne].dtype == object:
            valeurs = df[colonne].dropna()
            if len(valeurs) and isinstance(valeurs.iloc[0], datetime.date):
                df[colonne] = pd.to_datetime(df[colonne])
    return df


class _Resultat:
    """Imite le résultat de DuckDB : .df(), .fetchone(), .fetchall()."""

    def __init__(self, df):
        self._df = df

    def df(self):
        return self._df.copy()

    def fetchall(self):
        return list(self._df.itertuples(index=False, name=None))

    def fetchone(self):
        lignes = self.fetchall()
        return lignes[0] if lignes else None


# class _ConnexionSnowflake:
#     """Imite la connexion DuckDB utilisée par les pages : execute(sql, params), cursor(), with."""

#     def execute(self, sql, parametres=None):
#         return _Resultat(_requete_snowflake(sql, tuple(parametres) if parametres else None))

#     def cursor(self):
#         return self

#     def __enter__(self):
#         return self

#     def __exit__(self, *exc):
#         return False


@st.cache_resource(scope="session")
def _connexion_duckdb():
    return duckdb.connect(PATH_FOLDER_DB + DUCK_DB_FILE, read_only=True)


def get_connection():
    """Snowflake si configuré dans .streamlit/secrets.toml, sinon la base DuckDB locale."""
    if _snowflake_configure():
        return _ConnexionSnowflake()
    return _connexion_duckdb()
