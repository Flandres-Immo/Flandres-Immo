
import os
import sys
import duckdb
import numpy as np
import pandas as pd
from pathlib import Path

# Folders with data
PATH_SOURCE = "Data/Silver/"

# Database folder
PATH_FOLDER_DB = "Database/"
DUCK_DB_FILE = "dashboard.duckdb"

# Analyse folder
PATH_FOLDER_ANALYSE = "Analyse/"



def show_all_tables_and_view(connector):
    df = connector.execute("""
    SELECT
        table_name,
        table_type
    FROM information_schema.tables
    WHERE table_schema = 'main'
    ORDER BY table_type, table_name;
    """).df()
    print(df)




if __name__ == '__main__':

    # Connecteur vers la base DuckDB
    connector = duckdb.connect(PATH_FOLDER_DB + DUCK_DB_FILE)

    print(connector.execute("""SELECT COUNT(*) FROM ventes;""").df().values.item(0))
    print(connector.execute("""SELECT COUNT(*) FROM Indicateurs_loyers_appartement;""").df().values.item(0))
    print(connector.execute("""SELECT COUNT(*) FROM Indicateurs_loyers_appartement_1_ou_2_pieces;""").df().values.item(0))
    print(connector.execute("""SELECT COUNT(*) FROM Indicateurs_loyers_appartement_3_pieces_ou_plus;""").df().values.item(0))
    print(connector.execute("""SELECT COUNT(*) FROM Indicateurs_loyers_maison;""").df().values.item(0))

    # On  parcourt tous les fichiers
    for filename in os.listdir(PATH_FOLDER_ANALYSE):
        if filename[-3:] == 'sql':
            print(filename)
            PATH_SQL_FILE = Path(PATH_FOLDER_ANALYSE + filename)
            sql = PATH_SQL_FILE.read_text(encoding="utf-8")

            # Exécution des analyses (création des vues)
            connector.execute(sql)

    show_all_tables_and_view(connector)

    # Fermeture du connecteur de la base de données
    connector.close()

