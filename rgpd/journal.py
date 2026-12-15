"""Journalisation des connexions à l'application dans la base RGPD (S51, étape 5)."""
import logging
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BASE_RGPD = Path(__file__).resolve().parent / "donnees" / "projet.db"

# Heure de Paris, comme le journal fourni : sur un serveur cloud, l'heure locale est l'UTC.
FUSEAU = ZoneInfo("Europe/Paris")


def journaliser(identifiant, succes):
    """Écrit une tentative de connexion dans journal_connexions.

    Sans base RGPD (collègues, Streamlit Cloud : *.db n'est pas dans git), on n'écrit rien.
    Une erreur d'écriture est tracée dans les logs sans bloquer l'application.

    Minimisation : ni mot de passe (géré par Google), ni nom, ni adresse IP, ni User-Agent ;
    la colonne navigateur reçoit seulement la mention « application ».
    """
    if not BASE_RGPD.exists():
        return
    try:
        # closing() ferme la connexion ; le second « with » valide (ou annule) la transaction.
        with closing(sqlite3.connect(BASE_RGPD)) as con, con:
            con.execute("PRAGMA foreign_keys = ON")
            utilisateur = con.execute(
                "SELECT id_utilisateur FROM utilisateurs WHERE email = ?",
                (identifiant,),
            ).fetchone()
            maintenant = datetime.now(FUSEAU)
            con.execute(
                """
                INSERT INTO journal_connexions
                (id_evenement, horodatage, identifiant_saisi,
                 resultat, navigateur, id_utilisateur)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    f"APP{maintenant:%Y%m%d%H%M%S%f}",
                    maintenant.strftime("%Y-%m-%d %H:%M:%S"),
                    identifiant,
                    "succes" if succes else "echec",
                    "application",
                    utilisateur[0] if utilisateur else None,
                ),
            )
    except sqlite3.Error:
        logging.getLogger(__name__).exception("Journalisation de la connexion impossible")
