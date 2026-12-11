import datetime
import os

import duckdb
import pandas as pd
import streamlit as st

import snowflake.connector
from snowflake.connector.errors import ProgrammingError

from Database.construction_DB import DUCK_DB_FILE, PATH_FOLDER_DB

villes = ["Paris", "Nice", "Lyon", "Bordeaux", "Nantes", "Rennes", "Lille", "Montpellier", "Toulouse", "Marseille"]

# Les requêtes des pages utilisent des paramètres "?" (style DuckDB)
snowflake.connector.paramstyle = "qmark"

# Code Snowflake 2003 : « l'objet n'existe pas ou n'est pas autorisé ». Snowflake confond
# volontairement les deux cas, pour ne pas révéler l'existence d'une table inaccessible.
CODE_SNOWFLAKE_OBJET_ABSENT = 2003


class TableAbsenteSnowflake(Exception):
    """Table absente de Snowflake, ou que le rôle de l'app n'a pas le droit de lire."""


# Erreurs levées quand une table n'existe pas, quelle que soit la base.
# Une requête invalide (syntaxe, colonne ou fonction inconnue…) n'en fait pas partie :
# elle remonte jusqu'à afficher_page() dans app.py, qui affiche sa cause dans l'onglet.
ErreurTableAbsente = (duckdb.CatalogException, TableAbsenteSnowflake)

DUREE_CACHE_SECONDES = 3600


def _snowflake_configure():
    # FLANDRES_SOURCE=duckdb force la base locale, même si Snowflake est configuré
    if os.environ.get("FLANDRES_SOURCE", "").lower() == "duckdb":
        return False
    try:
        return "snowflake" in st.secrets.get("connections", {})
    except FileNotFoundError:
        return False


def message_table_absente(donnees):
    """Message à afficher quand les données d'une section manquent, adapté à la base utilisée."""
    if _snowflake_configure():
        return (
            f"Données indisponibles ({donnees}) : la table est absente de Snowflake ou le compte de l'app "
            "n'a pas le droit de la lire. Relancez Database/sync_snowflake.py, puis vérifiez les droits "
            "du rôle FLANDRES_APP."
        )
    return (
        f"Données indisponibles ({donnees}) : la vue est absente de la base locale. "
        "Exécutez Analyse/script_analyses.py."
    )


def decrire_erreur(erreur):
    """Résumé lisible d'une erreur, pour l'afficher dans la page (le détail complet va dans les logs)."""
    if isinstance(erreur, ProgrammingError):
        # raw_msg = le texte de Snowflake sans le code en tête ; la cause est sur les lignes suivantes
        texte = getattr(erreur, "raw_msg", None) or erreur.msg or str(erreur)
        return f"requête refusée par Snowflake (code {erreur.errno}) : {' '.join(texte.split())}"
    if isinstance(erreur, duckdb.Error):
        return f"requête refusée par DuckDB : {str(erreur).strip().splitlines()[0]}"
    return f"{type(erreur).__name__} : {erreur}"


@st.cache_resource
def _connexion_snowflake():
    parametres = dict(st.secrets["connections"]["snowflake"])
    return snowflake.connector.connect(client_session_keep_alive=True, **parametres)


@st.cache_data(ttl=DUREE_CACHE_SECONDES, show_spinner=False)
def _requete_snowflake(sql, parametres):
    with _connexion_snowflake().cursor() as curseur:
        try:
            curseur.execute(sql, list(parametres) if parametres else None)
        except ProgrammingError as erreur:
            if erreur.errno == CODE_SNOWFLAKE_OBJET_ABSENT:
                raise TableAbsenteSnowflake(erreur.msg) from erreur
            raise
        df = curseur.fetch_pandas_all()
    df.columns = [colonne.lower() for colonne in df.columns]
    return _types_comme_duckdb(df)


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


class _ConnexionSnowflake:
    """Imite la connexion DuckDB utilisée par les pages : execute(sql, params), cursor(), with."""

    def execute(self, sql, parametres=None):
        return _Resultat(_requete_snowflake(sql, tuple(parametres) if parametres else None))

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


@st.cache_resource(scope="session")
def _connexion_duckdb():
    return duckdb.connect(PATH_FOLDER_DB + DUCK_DB_FILE, read_only=True)


def get_connection():
    """Snowflake si configuré dans .streamlit/secrets.toml, sinon la base DuckDB locale."""
    if _snowflake_configure():
        return _ConnexionSnowflake()
    return _connexion_duckdb()
