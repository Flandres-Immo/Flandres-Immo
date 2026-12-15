"""Reconstruit les trois tables SQLite à partir des CSV de l'exercice."""
import csv
import sqlite3
from contextlib import closing
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
DONNEES = SCRIPTS.parent / "donnees"


def lire(nom, colonnes):
    with (DONNEES / nom).open(encoding="utf-8-sig", newline="") as fichier:
        lignes = csv.reader(fichier, delimiter=";")
        if next(lignes, None) != colonnes:
            raise ValueError(f"En-tête inattendu dans {nom}")
        for ligne in lignes:
            if len(ligne) != len(colonnes):
                raise ValueError(f"{nom}, ligne {lignes.line_num} incomplète ou trop longue")
            yield tuple(valeur or None for valeur in ligne)


def charger(base=DONNEES / "projet.db"):
    schema = (SCRIPTS / "Amaury_creation.sql").read_text(encoding="utf-8")
    with closing(sqlite3.connect(base)) as con, con:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript("BEGIN IMMEDIATE;\n" + schema)
        colonnes = [c[1] for c in con.execute("PRAGMA table_info(clients)")]
        parametres = ", ".join("?" for _ in colonnes)
        con.executemany(f"INSERT INTO clients VALUES ({parametres})",
                        lire("crm_clients.csv", colonnes))

        journal = list(lire("journal_connexions.csv", [
            "id_evenement", "horodatage", "identifiant_saisi",
            "adresse_ip", "resultat", "navigateur",
        ]))
        comptes = sorted({ligne[2] for ligne in journal if ligne[4] == "succes"})
        ids = {email: i for i, email in enumerate(comptes, start=1)}
        con.executemany("INSERT INTO utilisateurs (email, id_utilisateur) VALUES (?, ?)",
                        ids.items())

        # Seuls ces essais inconnus du jeu fourni sont des identifiants vérifiés.
        essais = {"admin", "root", "test", "direction@pme-exemple.fr", "stagiaire@pme-exemple.fr"}
        for evenement, date, saisie, ip, resultat, navigateur in journal:
            utilisateur = ids.get(saisie)
            if utilisateur is None and saisie and saisie not in essais:
                saisie = "[masqué]"
            con.execute("INSERT INTO journal_connexions VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (evenement, date, saisie, ip, resultat, navigateur, utilisateur))

        for table in ("clients", "utilisateurs", "journal_connexions"):
            print(table, con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])


if __name__ == "__main__":
    charger()
