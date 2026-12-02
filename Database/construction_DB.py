
import os
import sys
import numpy as np
import pandas as pd
import duckdb
from pathlib import Path

# Folders with data
PATH_SOURCE = "Data/Silver/"

# Database folders
PATH_FOLDER_DB = "Database/"
DUCK_DB_FILE = "dashboard.duckdb"

# Lecture du fichier SQL
PATH_SQL_FILE = Path(PATH_FOLDER_DB + "database.sql")
sql_script = PATH_SQL_FILE.read_text(encoding="utf-8")


def creation_DB(connector) -> None:
    '''
        Create the database from .SQL file
    '''

    # Exécution du script pour construire les tables
    connector.execute(sql_script)
    # assert connector.execute("SHOW TABLES").df().shape[0] == 5
    print(connector.execute("SHOW TABLES").df())
    print("Tables créées avec succès !")


def insert_into_table_loyers(connector, nom_table, chemin_csv) -> None:
    '''
        Add data from file "chemin_csv" into table 'nom_table'
        
        Args:
            - connector: SQL connector
            - path_csv_file: path of the csv file with data to be added
    '''

    connector.execute(f"""
        INSERT INTO {nom_table}
        SELECT
            CAST(id_zone AS INTEGER),
            CAST(INSEE_C AS INTEGER),
            CAST(LIBGEO AS VARCHAR),
            EPCI,
            CAST(DEP AS INTEGER),
            CAST(REG AS INTEGER),
            CAST(loypredm2 AS DECIMAL(12,2)),
            CAST(lwr_IPm2 AS DECIMAL(12,2)),
            CAST(upr_IPm2 AS DECIMAL(12,2)),
            CAST(TYPPRED AS VARCHAR),
            nbobs_com,
            CAST(nbobs_mail AS INTEGER),
            CAST(R2_adj AS DECIMAL(12,2))
        FROM read_csv_auto('{chemin_csv}');
        """)


def insert_into_table_revenus(connector, chemin_csv) -> None:
    '''
        Add date from csv_file into table 'revenus'

        Args:
         - connector: SQL connector
         - path_csv_file: path of the csv file with data to be added
    '''
    connector.execute(f"""
        INSERT INTO revenus (
            Code_INSEE,
            Nb_de_menages_fiscaux,
            Nom_Commune,
            Nb_de_personnes_dans_les_menages,
            Mediane
        )
        SELECT
            CAST(Code_INSEE AS INTEGER),
            CAST(Nb_de_menages_fiscaux AS INTEGER),
            CAST(Nom_Commune AS VARCHAR),
            CAST(Nb_de_personnes_dans_les_menages AS INTEGER),
            CAST(Mediane AS INTEGER)
        FROM read_csv_auto('{chemin_csv}')
    """)


def insert_into_table_communes(connector, chemin_csv) -> None:
    '''
        Add date from csv_file into table 'communes'

        Args:
         - connector: SQL connector
         - path_csv_file: path of the csv file with data to be added
    '''
    connector.execute(f"""
        INSERT INTO communes (
            Code_INSEE,
            Nom_Commune
        )
        SELECT
            CAST(Code_INSEE AS INTEGER),
            CAST(Nom_Commune AS VARCHAR)
        FROM read_csv_auto('{chemin_csv}')
    """)


def insert_into_table_taux(connector, chemin_csv) -> None:
    '''
        Add date from csv_file into table 'taux'

        Args:
         - connector: SQL connector
         - path_csv_file: path of the csv file with data to be added
    '''
    connector.execute(f"""
        INSERT INTO taux_credit (
            date_taux,
            valeur_taux
        )
        SELECT
            CAST(date_taux AS DATE),
            CAST(valeur_taux AS DECIMAL(12,2)),
        FROM read_csv_auto('{chemin_csv}')
    """)


def insert_into_table_ventes(connector, path_csv_file):
    '''
        Add date from csv_file into table 'ventes'

        Args:
         - connector: SQL connector
         - path_csv_file: path of the csv file with data to be added
    '''
    connector.execute(f"""
        INSERT INTO ventes (
            id_mutation,
            date_mutation,
            nature_mutation,
            valeur_fonciere,
            code_postal,
            code_commune,
            nom_commune,
            code_departement,
            type_local,
            surface_reelle_bati,
            nombre_pieces_principales,
            surface_terrain
        )
        SELECT
            CAST(id_mutation AS VARCHAR),
            CAST(date_mutation AS DATE),
            CAST(nature_mutation AS VARCHAR),
            CAST(valeur_fonciere AS INTEGER),
            CAST(code_postal AS INTEGER),
            CAST(code_commune AS INTEGER),
            CAST(nom_commune AS VARCHAR),
            CAST(code_departement AS INTEGER),
            CAST(type_local AS VARCHAR),
            CAST(surface_reelle_bati AS INTEGER),
            CAST(nombre_pieces_principales AS INTEGER),
            CAST(surface_terrain AS INTEGER),
        FROM read_csv_auto('{path_csv_file}')
    """)




if __name__ == '__main__':

    # Supprime l'ancienne base de données (si elle existait)
    if os.path.exists(PATH_FOLDER_DB + DUCK_DB_FILE):
        os.remove(PATH_FOLDER_DB + DUCK_DB_FILE)

    # Création d'une nouvelle base et création du connecteur
    connector = duckdb.connect(PATH_FOLDER_DB + DUCK_DB_FILE)

    # Création des tables de la base de données à partir du fichier .SQL
    creation_DB(connector)

    # On remplit les tables de la base à partir des fichiers CSV
    # On itère sur tous les fichiers du dossier source
    counter = 0
    for filename in os.listdir(PATH_SOURCE):

        if filename[:3].lower() == 'dvf':
            insert_into_table_ventes(connector, PATH_SOURCE + filename)
            total = connector.execute("""SELECT COUNT(*) FROM ventes;""").df().values.item(0)
            print(f"Added {total - counter} lines to table 'ventes' from file: {filename}")
            counter = total

        elif filename[:11].lower() == 'indicateurs':
            tablename = '_'.join(filename[:-4].strip().split())
            insert_into_table_loyers(connector, tablename, PATH_SOURCE + filename)

        elif filename[:7].lower() == 'revenus':
            insert_into_table_revenus(connector, PATH_SOURCE + filename)

        elif filename.lower() == 'table_communes.csv':
            insert_into_table_communes(connector, PATH_SOURCE + filename)

        elif filename.lower() == 'taux_emprunt_moyen_hors_negociation_clean.csv':
            insert_into_table_taux(connector, PATH_SOURCE + filename)

    tables = connector.execute("SHOW TABLES").df()['name'].tolist()
    for table in tables:
        count = connector.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        print(f'Nombre de lignes dans la table "{table}" : {count}')

    # Fermeture du connecteur
    connector.close()