from pathlib import Path

import pandas as pd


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
    for colonne in [
        "valeur_fonciere",
        "surface_reelle_bati",
        "nombre_pieces_principales",
        "surface_terrain",
    ]:
        df[colonne] = pd.to_numeric(df[colonne], errors="coerce")

    # 6. Exporter le résultat sans l’index pandas.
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

    # Conserver les identifiants en texte, notamment les codes INSEE.
    for colonne in ["nbobs_com", "nbobs_mail"]:
        df[colonne] = pd.to_numeric(df[colonne], errors="coerce").astype("Int64")

    for colonne in ["loypredm2", "lwr.IPm2", "upr.IPm2", "R2_adj"]:
        valeurs = df[colonne].str.replace(",", ".", regex=False)
        df[colonne] = pd.to_numeric(valeurs, errors="coerce").round(2)

    avant = len(df)
    df = df.drop_duplicates()
    print("Doublons retirés :", avant - len(df))

    fichier_sortie = Path(fichier_sortie)
    fichier_sortie.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(fichier_sortie, index=False, encoding="utf-8")
    print("Lignes exportées :", len(df))


def nettoyer_revenus(fichier_source, fichier_sortie):
    colonnes = {
        "Code géographique": "Code INSEE",
        "[DISP] Nbre de ménages fiscaux": "Nb de ménages fiscaux",
        "Nom géographique GMS": "Nom Commune",
        "[DISP] Nbre de personnes dans les ménages fiscaux": "Nb de personnes dans les ménages",
        "[DISP] Médiane (€)": "Médiane (€)",
    }
    df = pd.read_excel(
        fichier_source, usecols=list(colonnes),
        dtype={"Code géographique": "string"},
    )[list(colonnes)].rename(columns=colonnes)
    print("Lignes lues :", len(df))

    codes = df["Code INSEE"].str.strip().str.upper().replace("", pd.NA).str.zfill(5)
    valides = codes.str.fullmatch(r"(?:[0-9]{5}|2[AB][0-9]{3})", na=False)
    df["Code INSEE"] = codes.where(valides)

    avant = len(df)
    df = df.dropna()
    print("Lignes incomplètes ou avec un code invalide retirées :", avant - len(df))
    avant = len(df)
    df = df.drop_duplicates()
    print("Doublons retirés :", avant - len(df))

    fichier_sortie = Path(fichier_sortie)
    fichier_sortie.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(fichier_sortie, index=False, encoding="utf-8")
    print("Lignes exportées :", len(df))


if __name__ == "__main__":
    racine = Path(__file__).resolve().parents[1]
    fichiers = [
        ("dvf Alpes Maritimes.csv", "dvf_alpes_maritimes_nettoye.csv"),
        ("dvf Nord.csv", "dvf_nord_nettoye.csv")
       
    ]
    for nom_source, nom_sortie in fichiers:
        print(f"\nTraitement de {nom_source}")
        nettoyer_dvf(racine / "Data" / nom_source, racine / "Data cleaned" / nom_sortie)

    dossier_loyers = racine / "Data" / "Indicateurs loyers appartement 1 ou 2 pieces.csv"
    for fichier_source in sorted(dossier_loyers.glob("Indicateurs loyers *.csv")):
        print(f"\nTraitement de {fichier_source.name}")
        fichier_sortie = racine / "Data cleaned" / f"{fichier_source.stem}_clean.csv"
        nettoyer_indicateurs_loyers(fichier_source, fichier_sortie)

    fichier_revenus = racine / "Data" / "revenus-en-france-geoptis.xlsx"
    if fichier_revenus.is_file():
        print(f"\nTraitement de {fichier_revenus.name}")
        nettoyer_revenus(fichier_revenus, racine / "Data cleaned" / "revenus_nettoyes.csv")
    else:
        print(f"\nRevenus ignorés, fichier absent : {fichier_revenus}")
        fichier_source = racine / "Data" / "Indicateurs loyers appartement 1 ou 2 pieces.csv"


#fichier_source = racine / "Data" / "Indicateurs loyers appartement 1 ou 2 pieces.csv"
#if fichier_source.is_file():
   # print(f"\nTraitement de {fichier_source.name}")

    #fichier_sortie = racine / "Data cleaned" / "loyers_clean.csv"

    #nettoyer_indicateurs_loyers(fichier_source, fichier_sortie)
#else:
 #   print(f"Fichier introuvable : {fichier_source}")
