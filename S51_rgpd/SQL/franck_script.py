
import os
import numpy as np
import pandas as pd
import sqlite3

# from streamlit import cursor


SQL_FILE = os.path.join(os.path.dirname(__file__), "SQL/franck_DB.sql")

# Créer ou ouvrir une base de données
connexion = sqlite3.connect("DB-RGPD.db")

# Créer un curseur
curseur = connexion.cursor()


def create_tables(conn):
    """Crée les tables à partir du fichier SQL."""

    print("Création des tables...")

    with open(SQL_FILE, "r", encoding="utf-8") as file:
        sql_script = file.read()

    conn.executescript(sql_script)

    cursor = conn.cursor()
    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """)
    print("Tables créées.")



if __name__ == "__main__":

    # Créer les tables çà partir du fichier SQL
    create_tables(connexion)


    # Enregistrer les modifications
    connexion.commit()
    connexion.close()