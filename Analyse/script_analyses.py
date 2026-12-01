
import os
import sys
import duckdb
import numpy as np
import pandas as pd
from pathlib import Path

# Folders with data
PATH_SOURCE = "Data/Silver/"

# Database folders
PATH_FOLDER_DB = "../Database/"
DUCK_DB_FILE = "dashboard.duckdb"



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




connector = duckdb.connect(PATH_FOLDER_DB + DUCK_DB_FILE)

print(connector.execute("""SELECT COUNT(*) FROM ventes;""").df().values.item(0))
print(connector.execute("""SELECT COUNT(*) FROM Indicateurs_loyers_appartement;""").df().values.item(0))
print(connector.execute("""SELECT COUNT(*) FROM Indicateurs_loyers_appartement_1_ou_2_pieces;""").df().values.item(0))
print(connector.execute("""SELECT COUNT(*) FROM Indicateurs_loyers_appartement_3_pieces_ou_plus;""").df().values.item(0))
print(connector.execute("""SELECT COUNT(*) FROM Indicateurs_loyers_maison;""").df().values.item(0))


PATH_SQL_FILE = Path(PATH_FOLDER_DB + "1_nombre_ventes.sql")
sql_1_nombre_ventes = PATH_SQL_FILE.read_text(encoding="utf-8")

# Exécution des analyses (création des vues)

# SQL 1 : nombre de ventes
connector.execute(sql_1_nombre_ventes)



show_all_tables_and_view(connector)

connector.close()

