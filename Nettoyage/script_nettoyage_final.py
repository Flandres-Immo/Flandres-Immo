

import os
import sys
import shutil
import pandas as pd
from pathlib import Path



PATH_FOLDER_SOURCE = "Data/Bronze/"
PATH_FOLDER_TARGET = "Data/Silver/"

# Encoding
ENCODING_UTF8   = 'utf-8'
ENCODING_CP1252 = 'cp1252'


COLONNES_DVF = [
    "id_mutation", "date_mutation", "nature_mutation", "valeur_fonciere",
    "code_postal", "code_commune", "nom_commune", "code_departement",
    "type_local", "surface_reelle_bati", "nombre_pieces_principales",
    "surface_terrain",
]

COLONNES_LOYERS = [
    "id_zone", "INSEE_C", "LIBGEO", "EPCI", "DEP", "REG",
    "loypredm2", "lwr.IPm2", "upr.IPm2", "TYPPRED",
    "nbobs_com", "nbobs_mail", "R2_adj",
]

COLONNES_REVENUS = {
    "Code géographique": "Code_INSEE",
    "[DISP] Nbre de ménages fiscaux": "Nb_de_menages_fiscaux",
    "Nom géographique GMS": "Nom_Commune",
    "[DISP] Nbre de personnes dans les ménages fiscaux": "Nb_de_personnes_dans_les_menages",
    "[DISP] Médiane (€)": "Mediane",
}

COLONNES_COMMUNES = {
    "code_insee", "nom_commune", "code_postal"
}

COLONNES_TAUX_CREDIT = {
    'date' : 'date_taux', 'taux_pct' : 'valeur_taux'
}


def nettoyer_dvf(fichier_source, fichier_sortie):
    # 1. Lire les 12 colonnes en texte pour préserver les codes géographiques.
    df = pd.read_csv(
        fichier_source, usecols=COLONNES_DVF, dtype=str, keep_default_na=False
    )
    df = df[COLONNES_DVF]
    print("Lignes lues :", len(df))

    # 2. Enlever les espaces en bordure et les en-têtes répétés.
    for colonne in COLONNES_DVF:
        df[colonne] = df[colonne].str.strip().replace("", pd.NA)

    entetes_repetes = df.fillna("").eq(df.columns).all(axis=1)
    df = df.loc[~entetes_repetes].copy()
    print("En-têtes répétés retirés :", entetes_repetes.sum())

    # 3. Garder les maisons et les appartements.
    df = df.loc[df["type_local"].isin(["Maison", "Appartement"])].copy()
    print("Maisons et appartements :", len(df))

    # 4. Supprimer les doublons exacts avant de convertir les valeurs.
    avant = len(df)
    df = df.drop_duplicates().copy()
    print("Doublons retirés :", avant - len(df))

    # 5. Convertir les dates et les mesures, sans arrondi.
    df["date_mutation"] = pd.to_datetime(
        df["date_mutation"], format="%Y-%m-%d", errors="coerce"
    )

    # 6. Convertir les valeurs numériques en entier.
    df['surface_reelle_bati'] = pd.to_numeric(df['surface_reelle_bati'], errors='coerce').fillna(0).round().astype('Int64')
    df['nombre_pieces_principales'] = pd.to_numeric(df['nombre_pieces_principales'], errors='coerce').fillna(0).round().astype('Int64')
    df['surface_terrain'] = pd.to_numeric(df['surface_terrain'], errors='coerce').fillna(0).round().astype('Int64')
    df['valeur_fonciere'] = pd.to_numeric(df['valeur_fonciere'], errors='coerce').fillna(0).round().astype('Int64')

    # 7. Exporter le résultat sans l’index pandas.
    fichier_sortie = Path(fichier_sortie)
    fichier_sortie.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(fichier_sortie, index=False, encoding="utf-8")
    print("Lignes exportées :", len(df))


def nettoyer_indicateurs_loyers(fichier_source, fichier_sortie):
    df = pd.read_csv(
        fichier_source, sep=";", encoding="cp1252",
        usecols=COLONNES_LOYERS, dtype=str,
    )[COLONNES_LOYERS]
    print("Lignes lues :", len(df))

    # ON change le nom de certaines colonnes
    df = df.rename(columns = {'lwr.IPm2' : 'lwr_IPm2',	'upr.IPm2' : 'upr_IPm2'})

    # On complète les valeurs vides par 0
    df['id_zone'] = df['id_zone'].fillna(0)

    # Conserver les identifiants en texte, notamment les codes INSEE.
    for colonne in ['id_zone', 'INSEE_C', 'EPCI', 'DEP', 'REG',	"nbobs_com", "nbobs_mail"]:
        df[colonne] = pd.to_numeric(df[colonne], errors="coerce").astype("Int64")

    for colonne in ["loypredm2", "lwr_IPm2", "upr_IPm2", "R2_adj"]:
        valeurs = df[colonne].str.replace(",", ".", regex=False)
        df[colonne] = pd.to_numeric(valeurs, errors="coerce").round(2)

    avant = len(df)
    df = df[df['INSEE_C'].notna()]
    print(f"Lignes après suppression des lignes sans code INSEE : {avant - len(df)}")
    avant = len(df)
    df = df.drop_duplicates()
    print("Doublons retirés :", avant - len(df))

    fichier_sortie = Path(fichier_sortie)
    fichier_sortie.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(fichier_sortie, index=False, encoding="utf-8")
    print("Lignes exportées :", len(df))


def nettoyer_revenus(fichier_source, fichier_sortie):
    df = pd.read_excel(
        fichier_source, usecols=list(COLONNES_REVENUS),
        dtype={"Code géographique": "string"},
    )[list(COLONNES_REVENUS)].rename(columns=COLONNES_REVENUS)
    print("Lignes lues :", len(df))

    codes = df["Code_INSEE"].str.strip().str.upper().replace("", pd.NA).str.zfill(5)
    valides = codes.str.fullmatch(r"(?:[0-9]{5}|2[AB][0-9]{3})", na=False)
    df["Code_INSEE"] = codes.where(valides)

    # On retire les code insee qui contiennent des lettres (la corse 2A 2B)
    df = df[df["Code_INSEE"].astype(str).str.fullmatch(r"\d+")]
    df['Code_INSEE'] = pd.to_numeric(df['Code_INSEE'], errors='coerce').astype('Int64')

    df['Nb_de_menages_fiscaux'] = pd.to_numeric(df['Nb_de_menages_fiscaux'], errors='coerce').astype('Int64')
    df['Nb_de_personnes_dans_les_menages'] = pd.to_numeric(df['Nb_de_personnes_dans_les_menages'], errors='coerce').astype('Int64')
    df['Mediane'] = pd.to_numeric(df['Mediane'], errors='coerce').astype('Int64')

    avant = len(df)
    df = df.dropna()
    print("Lignes incomplètes ou avec un code invalide retirées :", avant - len(df))
    avant = len(df)
    df = df.drop_duplicates()
    print("Doublons retirés :", avant - len(df))

    df[['Code_INSEE', 'Nom_Commune']].to_csv(PATH_FOLDER_TARGET + "table_communes.csv", index=False, encoding="utf-8-sig")
    df.to_csv(fichier_sortie[:-4] + "csv", index=False, encoding="utf-8-sig")
    print("Lignes exportées :", len(df))


def nettoyer_communes(fichier_source, fichier_sortie):
    assert False
    df = pd.read_csv(fichier_source, usecols=list(COLONNES_COMMUNES), dtype=str, keep_default_na=False)
    print("Lignes lues :", len(df))

    # Conversion de type
    df['code_postal'] = pd.to_numeric(df['code_postal'], errors='coerce').astype('Int64')
    df['code_insee'] = pd.to_numeric(df['code_insee'], errors='coerce').astype('Int64')

    # Suppression des doublons
    avant = len(df)
    df = df.drop_duplicates(subset='code_insee')
    print("Doublons retirés :", avant - len(df))

    fichier_sortie = Path(fichier_sortie)

    fichier_sortie.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(fichier_sortie, index=False, encoding="utf-8")
    print("Lignes exportées :", len(df))


def nettoyer_taux_emprunt_moyen(fichier_source, fichier_sortie):
    
    df = pd.read_csv(fichier_source, sep=";",
                    usecols=COLONNES_TAUX_CREDIT
        )[list(COLONNES_TAUX_CREDIT)].rename(columns=COLONNES_TAUX_CREDIT)
    
    print("Lignes lues :", len(df))

    df['valeur_taux'] = (
        pd.to_numeric(
            df['valeur_taux'].astype(str).str.replace(',', '.', regex=False),
            errors='coerce'
        ).astype('Float64')
    )

    fichier_sortie = Path(fichier_sortie)
    fichier_sortie.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(fichier_sortie, index=False, encoding="utf-8")
    print("Lignes exportées :", len(df))


if __name__ == "__main__":
    racine = Path(__file__).resolve().parents[1]

    # Creation du dossier Silver
    if not os.path.exists(PATH_FOLDER_TARGET):
        print('Création du dossier : "Data/Silver/"')
        os.makedirs(PATH_FOLDER_TARGET)

    for nom_source in os.listdir(PATH_FOLDER_SOURCE):

        if nom_source[:3].lower() == 'dvf':
            print(f"\nTraitement du fichier de ventes : {nom_source}")
            nettoyer_dvf(racine / PATH_FOLDER_SOURCE / nom_source, 
                         racine / PATH_FOLDER_TARGET / nom_source)

        if nom_source[:11].lower() == 'indicateurs':
            print(f"\nTraitement du fichier de loyers : {nom_source}")
            nettoyer_indicateurs_loyers(racine / PATH_FOLDER_SOURCE / nom_source, 
                                        racine / PATH_FOLDER_TARGET / nom_source)

        elif nom_source[:7].lower() == 'revenus':
            print(f"\nTraitement du fichier de revenus : {nom_source}")
            nettoyer_revenus(racine / PATH_FOLDER_SOURCE / nom_source, 
                             PATH_FOLDER_TARGET + nom_source)

        if nom_source.lower() == 'communes_nettoyees.csv':
            print("Fichier communes_nettoyees.csv")
            # print(f"\nTraitement du fichier de communes : {nom_source}")
            # nettoyer_communes(racine / PATH_FOLDER_SOURCE / nom_source, 
            #                  racine / PATH_FOLDER_TARGET / nom_source)

        if nom_source.lower() == 'taux_emprunt_moyen_hors_negociation_clean.csv':
            print(f"\nTraitement du fichier de revenus : {nom_source}")
            nettoyer_taux_emprunt_moyen(racine / PATH_FOLDER_SOURCE / nom_source, 
                                        racine / PATH_FOLDER_TARGET / nom_source)
            
        elif ('taux' in nom_source.lower()) or \
             ('credit' in nom_source.lower()):
            # On copie le fichier de BRONZE vers SILVER (sans y toucher)
            shutil.copy(racine / PATH_FOLDER_SOURCE / nom_source, racine / PATH_FOLDER_TARGET)

        else:
            print(f"Fichier ignoré : {nom_source}")
