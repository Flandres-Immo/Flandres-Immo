"""Préparer le tri quotidien Windows. Sans option, aucun tri ni installation."""
import argparse
import os
from datetime import datetime
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

SCRIPT = Path(__file__).resolve()
DEPOT = SCRIPT.parents[2]
BASE = DEPOT / "rgpd" / "donnees" / "projet.db"
TRI = SCRIPT.with_name("tri_rgpd.py")
NOM = "Flandres-Immo-RGPD-Tri"


def charger_cle():
    cle = os.environ.get("SEL_PSEUDO")
    fichier = DEPOT / ".env"
    if not cle and fichier.is_file():
        for ligne in fichier.read_text(encoding="utf-8-sig").splitlines():
            nom, sep, valeur = ligne.partition("=")
            if sep and nom.strip() == "SEL_PSEUDO":
                cle = valeur.strip()
                if len(cle) >= 2 and cle[0] == cle[-1] and cle[0] in ("'", '"'):
                    cle = cle[1:-1]
                break
    if not cle or not cle.strip():
        raise SystemExit("SEL_PSEUDO absent. Aucun tri lancé.")
    return cle


def lancer(base, cle, jour):
    if not base.is_file():
        raise SystemExit("Base absente. Aucun tri lancé.")
    subprocess.run(
        [sys.executable, "-B", str(TRI), "--base", str(base), "--date", jour],
        cwd=DEPOT, env={**os.environ, "SEL_PSEUDO": cle}, check=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choix = parser.add_mutually_exclusive_group()
    choix.add_argument("--installer", action="store_true", help="Enregistrer la tâche Windows")
    choix.add_argument("--executer", action="store_true", help="Trier la base locale maintenant")
    choix.add_argument("--tester", action="store_true", help="Tester sur une base temporaire neuve")
    args = parser.parse_args()
    jour = datetime.now(ZoneInfo("Europe/Paris")).date().isoformat()
    if args.tester:
        from Amaury_charger import charger
        with TemporaryDirectory() as dossier:
            essai = Path(dossier) / "essai.db"
            charger(essai)
            lancer(essai, secrets.token_hex(32), jour)
        return

    cle = charger_cle()
    if args.executer:
        lancer(BASE, cle, jour)
        return
    outil = shutil.which("schtasks.exe")
    if not outil or not BASE.is_file() or not TRI.is_file():
        raise SystemExit("Vérifier le Planificateur Windows, la base et le script de tri.")
    action = subprocess.list2cmdline([sys.executable, "-B", str(SCRIPT), "--executer"])
    if args.installer:
        subprocess.run([outil, "/Create", "/TN", NOM, "/SC", "DAILY", "/ST", "02:00",
                        "/IT", "/TR", action], check=True, stdin=subprocess.DEVNULL)
    else:
        print(f"{NOM} à 02:00, heure locale. Date du tri à Paris : {jour}.")
        print("Action prévue :", action)
        print("Aucune tâche enregistrée. Aucun tri lancé.")


if __name__ == "__main__":
    main()
