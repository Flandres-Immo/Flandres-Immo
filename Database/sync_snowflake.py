"""
Copie la base locale DuckDB (tables + vues) vers Snowflake.

Chaque table ou vue de dashboard.duckdb devient une table du même nom
dans FLANDRES_IMMO.DASHBOARD. Les calculs restent faits par DuckDB ;
Snowflake sert les résultats à l'app en ligne.

Prérequis :
  1. Avoir exécuté Database/snowflake_setup.sql dans Snowsight.
  2. Avoir construit la base locale (construction_DB.py + scripts d'analyse).
  3. Avoir une section [connections.snowflake_equipe] dans .streamlit/secrets.toml.

Usage (depuis la racine du projet) :
    python Database/sync_snowflake.py              # toutes les tables
    python Database/sync_snowflake.py ventes revenus   # seulement celles-ci
"""

import sys
import tomllib
from pathlib import Path

import duckdb
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

RACINE = Path(__file__).resolve().parent.parent
FICHIER_DUCKDB = RACINE / "Database" / "dashboard.duckdb"
FICHIER_SECRETS = RACINE / ".streamlit" / "secrets.toml"
SECTION_SECRETS = "snowflake_equipe"


def connexion_snowflake():
    secrets = tomllib.loads(FICHIER_SECRETS.read_text(encoding="utf-8"))
    try:
        parametres = secrets["connections"][SECTION_SECRETS]
    except KeyError:
        sys.exit(f"Section [connections.{SECTION_SECRETS}] absente de {FICHIER_SECRETS}")
    return snowflake.connector.connect(**parametres)


def requete_export(con, nom):
    """SELECT de la table/vue, avec conversion des types que Snowflake ne connaît pas."""
    colonnes = con.execute(
        "SELECT column_name, data_type FROM information_schema.columns "
        "WHERE table_name = ? ORDER BY ordinal_position",
        [nom],
    ).fetchall()
    morceaux = []
    for colonne, type_ in colonnes:
        if type_ in ("HUGEINT", "UHUGEINT"):
            morceaux.append(f'CAST("{colonne}" AS BIGINT) AS "{colonne}"')
        else:
            morceaux.append(f'"{colonne}"')
    return f'SELECT {", ".join(morceaux)} FROM "{nom}"'


def main(filtre):
    if not FICHIER_DUCKDB.exists():
        sys.exit(f"Base locale introuvable : {FICHIER_DUCKDB}")

    duck = duckdb.connect(str(FICHIER_DUCKDB), read_only=True)
    noms = [n for (n,) in duck.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = 'main' ORDER BY table_name"
    ).fetchall()]
    if filtre:
        inconnus = set(filtre) - set(noms)
        if inconnus:
            sys.exit(f"Tables inconnues dans DuckDB : {', '.join(sorted(inconnus))}")
        noms = [n for n in noms if n in filtre]

    snow = connexion_snowflake()
    try:
        for nom in noms:
            df = duck.execute(requete_export(duck, nom)).df()
            ok, _, nb_lignes, _ = write_pandas(
                snow,
                df,
                table_name=nom.upper(),
                auto_create_table=True,
                overwrite=True,
                quote_identifiers=False,
                use_logical_type=True,
            )
            statut = "OK" if ok else "ÉCHEC"
            print(f"{statut:5} {nom:50} {nb_lignes:>10,} lignes".replace(",", " "))
    finally:
        snow.close()
        duck.close()


if __name__ == "__main__":
    main(sys.argv[1:])
