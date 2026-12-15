"""Contrôle reproductible de l'étape 13 sur les CSV fournis, hors base de travail."""
import hmac
import os
import secrets
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from Amaury_charger import charger

SCRIPT = Path(__file__).resolve().with_name("tri_rgpd.py")
TABLES = ("clients", "utilisateurs", "journal_connexions",
          "clients_inactifs_stats", "clients_analyse", "p1_a_verifier")


def verifier(condition, message):
    if not condition:
        raise RuntimeError(message)


def etat(con):
    verifier(con.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "Intégrité SQLite")
    verifier(not con.execute("PRAGMA foreign_key_check").fetchall(), "Clé étrangère invalide")
    return {nom: sorted(con.execute(f"SELECT * FROM {nom}").fetchall())
            for nom in TABLES}


def verifier_analyse(con, cle, analyse):
    colonnes = [r[1] for r in con.execute("PRAGMA table_info(clients_analyse)")]
    verifier(colonnes == ["pseudo_client", "tranche_age", "canal_acquisition",
                          "nb_achats", "montant_total_eur"], "Colonnes P6 inattendues")
    attendu = []
    for email, *valeurs in con.execute(
        "SELECT email, tranche_age, canal_acquisition, nb_achats, montant_total_eur FROM clients"
    ):
        code = hmac.digest(cle.encode(), email.strip().lower().encode(), "sha256").hex()[:16]
        attendu.append((code, *valeurs))
    verifier(sorted(attendu) == analyse, "P6 ne correspond pas aux fiches actives")


def main():
    cle = secrets.token_hex(32)
    with TemporaryDirectory(prefix="controle_rgpd_") as dossier:
        base = Path(dossier) / "controle.db"
        charger(base)
        for passage, compteurs in enumerate(([8, 1237, 140, 54, 176, 366, 1950, 3, 871],
                                             [0, 0, 0, 0, 0, 0, 0, 871]), 1):
            print(f"Passage {passage}", flush=True)
            subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--base", base.name, "--date", "2026-12-14"],
                cwd=dossier, env={**os.environ, "SEL_PSEUDO": cle}, check=True,
            )
            with closing(sqlite3.connect(base.as_uri() + "?mode=ro", uri=True)) as con:
                courant = etat(con)
                verifier_analyse(con, cle, courant["clients_analyse"])
                journal = con.execute("SELECT * FROM journal_tri ORDER BY rowid").fetchall()
                debut = 0 if passage == 1 else len(premier_journal)
                verifier([r[2] for r in journal[debut:]] == compteurs, "Compteurs inattendus")
                if passage == 1:
                    premier, premier_journal = courant, journal
                else:
                    verifier(courant == premier, "Données modifiées au second passage")
                    verifier(journal[:debut] == premier_journal, "Historique modifié")
        print("journal_tri")
        for ligne in journal:
            print(*ligne, sep=" | ")
        print("OK : six tables identiques, HMAC, intégrité et clés étrangères vérifiés.")


if __name__ == "__main__":
    main()
