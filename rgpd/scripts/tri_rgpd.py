"""Procédures de tri RGPD de la base du projet (S51).

Groupe : Flandres-Immo
Membres : Amaury Ducoulombier, Franck Le Fur, Taïma Ouissi, Hassan Tahiri

Lancement (le secret est lu dans l'environnement, jamais écrit ici) :
    Windows PowerShell :  $env:SEL_PSEUDO="votre-secret" ; python scripts/tri_rgpd.py --base donnees/projet.db --date 2026-12-14
    macOS / Linux :       SEL_PSEUDO="votre-secret" python scripts/tri_rgpd.py --base donnees/projet.db --date 2026-12-14

Ce qui est déjà écrit : les paramètres, la vérification du secret, les fonctions utilitaires
(lire, ecrire_table, colonne_existe, tracer) et l'ordre d'exécution.
Ce que vous écrivez : le corps des fonctions p1_ à p6_, dans l'ordre.

Règle d'or : le script doit être rejouable. Au second passage, P1 à P5 affichent 0 ligne modifiée.
"""
import argparse
import hashlib
import hmac
import os
import re
import sqlite3
import unicodedata
from datetime import date, datetime

import pandas as pd

# =====================================================================
# Règles de la PME (page 2 du brief) : à modifier ici seulement
# =====================================================================
DUREE_CLIENTS_ANS = 3   # à compter du dernier contact émanant de la personne
DUREE_JOURNAL_ANS = 1   # journaux de connexion
AGE_CONSENTEMENT = 15   # en dessous, le consentement seul n'est pas valable

# Vos motifs et listes de mots (mercredi) : testez-les sur regex101 avant
# E-mail : quelque chose, @, un domaine avec au moins un point (majuscules comprises)
RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Téléphone : 0 ou +33, puis 9 chiffres ; formats vus : 06 39 98 78 53, 06.39.98.83.60,
# 0199002092, +33 1 99 00 94 80
RE_TEL = re.compile(r"(?:\+33[\s.-]?|\b0)[1-9](?:[\s.-]?\d{2}){4}\b")
# IBAN français : FR, 2 chiffres, puis 23 caractères en groupes de 4 (espaces facultatifs)
RE_IBAN = re.compile(r"\bFR\d{2}(?:\s?[0-9A-Z]{4}){5}\s?[0-9A-Z]{3}\b", re.IGNORECASE)
# Comparées sans casse ni accents (fonction sans_accents)
MOTS_SENSIBLES = ["enceinte", "délégué syndical", "arrêt maladie", "ramadan", "shabbat",
                  "militant écologiste", "malvoyante", "chimiothérapie", "diabétique"]
MOTS_EXCESSIFS = ["désagréable", "pénible", "radin", "mauvais payeur", "se méfier"]
# P5 : identifiants sans @ qui sont de vrais noms de compte (essais d'intrusion à garder)
COMPTES_GENERIQUES = ["admin", "root", "test"]


# =====================================================================
# Fonctions utilitaires : déjà écrites, ne pas modifier
# =====================================================================
def lire(con, requete, parametres=()):
    """Exécute une requête SELECT et renvoie un DataFrame (marche avec sqlite3 et duckdb)."""
    cur = con.execute(requete, parametres)
    colonnes = [d[0] for d in cur.description]
    return pd.DataFrame(cur.fetchall(), columns=colonnes)


def ecrire_table(con, df, nom_table):
    """Remplace complètement la table nom_table par le contenu de df."""
    if isinstance(con, sqlite3.Connection):
        df.to_sql(nom_table, con, if_exists="replace", index=False)
    else:  # duckdb
        con.register("df_temp", df)
        con.execute(f"CREATE OR REPLACE TABLE {nom_table} AS SELECT * FROM df_temp")
        con.unregister("df_temp")


def colonne_existe(con, table, colonne):
    """Vrai si la colonne existe encore (utile pour rendre P2 rejouable)."""
    return colonne in lire(con, f"SELECT * FROM {table} LIMIT 0").columns


def tracer(con, procedure, nb_lignes):
    """Affiche le résultat et l'enregistre dans la table journal_tri (preuve pour le DPO)."""
    con.execute("CREATE TABLE IF NOT EXISTS journal_tri (horodatage TEXT, procedure TEXT, lignes_modifiees INTEGER)")
    con.execute("INSERT INTO journal_tri VALUES (?, ?, ?)",
                (datetime.now().isoformat(timespec="seconds"), procedure, int(nb_lignes)))
    print(f"  {procedure:<50} {nb_lignes:>5} ligne(s)")


def date_limite(ref, annees):
    """Date de référence moins n années, au format AAAA-MM-JJ (le 29/02 devient le 28/02)."""
    try:
        return date(ref.year - annees, ref.month, ref.day).isoformat()
    except ValueError:
        return date(ref.year - annees, ref.month, 28).isoformat()


# =====================================================================
# Procédures P1 à P6
# =====================================================================
def sans_accents(texte):
    """Texte en minuscules, sans accents ni espaces en bordure (comparaison des noms en P1)."""
    decompose = unicodedata.normalize("NFD", str(texte))
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn").casefold().strip()


def p1_doublons(con):
    """Supprimer uniquement les paires confirmées avant la minimisation P2."""
    # Après P2, l'identité ne peut plus être vérifiée par la date de naissance.
    # P3 pourrait aussi avoir effacé les différences entre deux commentaires.
    if not colonne_existe(con, "clients", "date_naissance"):
        tracer(con, "P1 doublons supprimés", 0)
        return

    fiches = lire(con, """
        SELECT id_client, email, nom, prenom, date_naissance, date_creation,
               date_dernier_contact, consentement_newsletter, nb_achats,
               montant_total_eur, date_dernier_achat, commentaire_conseiller
        FROM clients
    """)
    fiches["cle"] = fiches["email"].map(lambda x: (x or "").strip().lower())
    groupes = fiches[(fiches["cle"] != "") & fiches["cle"].duplicated(keep=False)].copy()
    for champ in ("nom", "prenom"):
        groupes[champ] = groupes[champ].map(sans_accents)

    controles = ("nom", "prenom", "date_naissance", "consentement_newsletter",
                 "nb_achats", "montant_total_eur", "date_dernier_achat",
                 "commentaire_conseiller")
    a_supprimer = []
    a_verifier = []
    for _, groupe in groupes.groupby("cle"):
        # Une valeur absente face à une valeur renseignée est aussi un conflit.
        motifs = [champ for champ in controles if groupe[champ].nunique(dropna=False) > 1]
        if len(groupe) != 2:
            motifs.append("plus de deux fiches")
        if any(groupe[champ].isna().any() or groupe[champ].eq("").any()
               for champ in ("nom", "prenom", "date_naissance")):
            motifs.append("identité incomplète")
        if motifs:
            a_verifier.append((groupe["id_client"].tolist(), motifs))
            continue

        # Contact le plus récent, puis création la plus ancienne, puis plus petit ID.
        ordre = groupe.sort_values(
            ["date_dernier_contact", "date_creation", "id_client"],
            ascending=[False, True, True])
        a_supprimer.append((ordre.iloc[1]["id_client"],))

    con.executemany("DELETE FROM clients WHERE id_client = ?", a_supprimer)
    # La liste des paires à arbitrer est conservée dans la base : après P2, P1 ne peut plus
    # la reproduire. Seuls les identifiants et les noms des champs en conflit y figurent.
    con.execute("""
        CREATE TABLE IF NOT EXISTS p1_a_verifier (
            ids_clients TEXT PRIMARY KEY,
            champs_en_conflit TEXT NOT NULL
        )
    """)
    con.execute("DELETE FROM p1_a_verifier")
    con.executemany("INSERT INTO p1_a_verifier VALUES (?, ?)",
                    [(", ".join(ids), ", ".join(motifs)) for ids, motifs in a_verifier])
    tracer(con, "P1 doublons supprimés", len(a_supprimer))
    if a_verifier:
        print(f"  P1 à vérifier manuellement : {len(a_verifier)} groupe(s), "
              "liste dans la table p1_a_verifier")


def p2_minimisation(con, ref):
    """P2 · Remplacer la date de naissance par une tranche d'âge et corriger les consentements.

    1. Si la colonne date_naissance n'existe plus : tracer 0 et sortir (rejouabilité).
    2. Calculer l'âge exact à la date ref, puis la tranche d'âge.
    3. Ajouter la colonne tranche_age et la remplir.
    4. Passer à 'non' les consentements des moins de AGE_CONSENTEMENT ans, et les consentements vides.
    5. Supprimer la colonne date_naissance.
    6. Tracer les deux résultats séparément.
    """
    if not colonne_existe(con, "clients", "date_naissance"):
        tracer(con, "P2 date de naissance déjà remplacée", 0)
        return
    fiches = lire(con, "SELECT id_client, date_naissance, consentement_newsletter FROM clients")
    naissance = pd.to_datetime(fiches["date_naissance"], format="%Y-%m-%d", errors="coerce")

    # Date invalide ou future : on ne supprime rien, une personne doit vérifier
    invalides = naissance.isna() | (naissance > pd.Timestamp(ref))
    if invalides.any():
        print("  P2 arrêtée : dates de naissance à vérifier à la main pour "
              + ", ".join(fiches.loc[invalides, "id_client"]))
        tracer(con, "P2 dates de naissance remplacées", 0)
        tracer(con, "P2 consentements invalides retirés", 0)
        return

    # Âge révolu à la date de référence : on retire 1 si l'anniversaire n'est pas encore passé
    anniversaire_passe = ((naissance.dt.month < ref.month)
                          | ((naissance.dt.month == ref.month) & (naissance.dt.day <= ref.day)))
    age = ref.year - naissance.dt.year - (~anniversaire_passe).astype(int)
    fiches["tranche_age"] = pd.cut(
        age, bins=[0, 15, 18, 25, 35, 50, 65, 200], right=False,
        labels=["moins de 15 ans", "15-17 ans", "18-24 ans", "25-34 ans",
                "35-49 ans", "50-64 ans", "65 ans et plus"]).astype(str)

    if not colonne_existe(con, "clients", "tranche_age"):
        con.execute("ALTER TABLE clients ADD COLUMN tranche_age TEXT")
    con.executemany("UPDATE clients SET tranche_age = ? WHERE id_client = ?",
                    fiches[["tranche_age", "id_client"]].itertuples(index=False))

    # Consentement vide = non ; moins de AGE_CONSENTEMENT ans = pas de consentement seul.
    # On ne compte que les valeurs réellement modifiées (un « non » reste un « non »).
    choix = fiches["consentement_newsletter"]
    a_corriger = choix.isna() | ((age < AGE_CONSENTEMENT) & (choix != "non"))
    con.executemany("UPDATE clients SET consentement_newsletter = 'non' WHERE id_client = ?",
                    [(id_client,) for id_client in fiches.loc[a_corriger, "id_client"]])

    con.execute("ALTER TABLE clients DROP COLUMN date_naissance")
    tracer(con, "P2 dates de naissance remplacées", len(fiches))
    tracer(con, "P2 consentements invalides retirés", int(a_corriger.sum()))


def p3_commentaires(con):
    """P3 · Nettoyer commentaire_conseiller.

    1. Lire les commentaires non vides.
    2. Commentaire contenant un mot de MOTS_SENSIBLES ou MOTS_EXCESSIFS : le vider.
    3. Sinon : remplacer e-mails, téléphones et IBAN par un repère ([téléphone supprimé]…).
    4. Mettre à jour uniquement les lignes qui ont changé.
    5. Tracer les commentaires vidés et les commentaires masqués séparément.
    """
    notes = lire(con, """
        SELECT id_client, commentaire_conseiller FROM clients
        WHERE commentaire_conseiller IS NOT NULL AND commentaire_conseiller <> ''
    """)
    # Mots entiers : « radin » ne doit pas déclencher la suppression de « gradin ».
    # Le « s » final facultatif couvre les pluriels (« diabétiques », « radins »).
    mots = [re.escape(sans_accents(mot)) for mot in MOTS_SENSIBLES + MOTS_EXCESSIFS]
    motif = re.compile(r"\b(?:" + "|".join(mots) + r")s?\b")
    a_vider, a_masquer = [], []
    for id_client, texte in notes.itertuples(index=False):
        # Donnée sensible ou jugement : on vide tout, retirer un mot laisserait deviner le reste
        if motif.search(" ".join(sans_accents(texte).split())):
            a_vider.append((id_client,))
            continue
        # L'IBAN d'abord : certains de ses chiffres ressemblent à un téléphone
        nouveau = RE_IBAN.sub("[IBAN supprimé]", texte)
        nouveau = RE_EMAIL.sub("[e-mail supprimé]", nouveau)
        nouveau = RE_TEL.sub("[téléphone supprimé]", nouveau)
        if nouveau != texte:   # les repères déjà posés ne sont plus détectés : rejouable
            a_masquer.append((nouveau, id_client))

    con.executemany("UPDATE clients SET commentaire_conseiller = NULL WHERE id_client = ?",
                    a_vider)
    con.executemany("UPDATE clients SET commentaire_conseiller = ? WHERE id_client = ?",
                    a_masquer)
    tracer(con, "P3 commentaires vidés", len(a_vider))
    tracer(con, "P3 commentaires masqués", len(a_masquer))


def p4_inactifs(con, ref):
    """P4 · Plus aucune donnée identifiante au-delà de DUREE_CLIENTS_ANS.

    1. Calculer la date limite avec date_limite(ref, DUREE_CLIENTS_ANS).
    2. Choisir la bonne colonne de date (relisez la page 2 du brief).
    3. Copier dans une table anonyme les seules informations utiles aux statistiques.
    4. Supprimer ces fiches de la table clients.
    5. tracer(...)
    """
    # Dernier contact émanant de la personne (une relance de la PME ne compte pas).
    # Strictement avant la limite : une fiche contactée le jour même de la limite reste.
    limite = date_limite(ref, DUREE_CLIENTS_ANS)
    # SQLite normalise les jours impossibles avec le modificateur '+0 days'.
    # Comparer la date normalisée à la saisie évite de purger un 31 février.
    valide = """
        date_dernier_contact BETWEEN '0001-01-01' AND ?
        AND date(date_dernier_contact, '+0 days') = date_dernier_contact
    """
    douteuses = con.execute(f"""
        SELECT id_client FROM clients WHERE NOT COALESCE(({valide}), 0)
    """, (ref.isoformat(),)).fetchall()
    if douteuses:
        print("  P4 à vérifier (date absente, invalide ou future) : "
              + ", ".join(ligne[0] for ligne in douteuses))

    condition = f"({valide}) AND date_dernier_contact < ?"
    params = (ref.isoformat(), limite)
    nb = con.execute(f"SELECT COUNT(*) FROM clients WHERE {condition}", params).fetchone()[0]
    if nb:
        con.execute("""
            CREATE TABLE IF NOT EXISTS clients_inactifs_stats (
                effectif INTEGER NOT NULL,
                total_achats INTEGER NOT NULL,
                montant_total_eur REAL NOT NULL
            )
        """)
        # Consolider aussi les éventuels anciens bilans datés en un seul cumul.
        cumul = con.execute(f"""
            SELECT SUM(effectif), SUM(total_achats), ROUND(SUM(montant_total_eur), 2)
            FROM (
                SELECT effectif, total_achats, montant_total_eur FROM clients_inactifs_stats
                UNION ALL
                SELECT COUNT(*), SUM(nb_achats), SUM(montant_total_eur)
                FROM clients WHERE {condition}
            )
        """, params).fetchone()
        con.execute("DELETE FROM clients_inactifs_stats")
        if colonne_existe(con, "clients_inactifs_stats", "date_traitement"):
            con.execute("ALTER TABLE clients_inactifs_stats DROP COLUMN date_traitement")
        con.execute("INSERT INTO clients_inactifs_stats VALUES (?, ?, ?)", cumul)
        con.execute(f"DELETE FROM clients WHERE {condition}", params)
    tracer(con, "P4 clients inactifs anonymisés", nb)


def p5_journal(con, ref):
    """P5 · Journal des connexions.

    1. Supprimer les événements plus anciens que DUREE_JOURNAL_ANS.
    2. Repérer les saisies qui n'auraient jamais dû être enregistrées, et les masquer.
    3. Tracer les deux résultats séparément.
    """
    limite = date.fromisoformat(date_limite(ref, DUREE_JOURNAL_ANS))
    a_supprimer, a_masquer, a_verifier = [], [], []
    for evenement, horodatage, saisie in con.execute(
        "SELECT id_evenement, horodatage, identifiant_saisi FROM journal_connexions"
    ):
        try:
            jour = datetime.strptime(horodatage, "%Y-%m-%d %H:%M:%S").date()
        except (TypeError, ValueError):
            # Date incertaine : conserver la trace, mais contrôler la saisie.
            a_verifier.append(evenement)
        else:
            if jour < limite:
                a_supprimer.append((evenement,))
                continue
            if jour > ref:
                a_verifier.append(evenement)

        # Le format sert de filtre, sans prouver la nature de la saisie.
        if (saisie != "[masqué]" and saisie not in COMPTES_GENERIQUES
                and not RE_EMAIL.fullmatch(saisie or "")):
            a_masquer.append((evenement,))

    if a_verifier:
        print("  P5 horodatages invalides ou postérieurs à la référence : "
              + ", ".join(a_verifier))
    con.executemany("DELETE FROM journal_connexions WHERE id_evenement = ?", a_supprimer)
    con.executemany("UPDATE journal_connexions SET identifiant_saisi = '[masqué]' "
                    "WHERE id_evenement = ?", a_masquer)

    tracer(con, "P5 événements trop anciens supprimés", len(a_supprimer))
    tracer(con, "P5 saisies masquées", len(a_masquer))


def p6_pseudonymisation(con, sel):
    """P6 · Recréer la table clients_analyse lue par l'application.

    1. Choisir les colonnes utiles à l'analyse ; aucune colonne directement identifiante.
    2. Remplacer l'e-mail par un pseudonyme HMAC-SHA256 calculé avec sel (voir page 6 du brief).
    3. ecrire_table(con, df, "clients_analyse")
    4. tracer(...)
    """
    # Fiches encore actives (après P1 à P5) ; aucune colonne directement identifiante
    fiches = lire(con, """
        SELECT email, tranche_age, canal_acquisition, nb_achats, montant_total_eur
        FROM clients
    """)
    # Même normalisation de l'e-mail qu'en P1, puis HMAC-SHA256 avec le secret (16 caractères)
    if not sel or not sel.strip():
        raise ValueError("Clé de pseudonymisation absente.")
    emails = fiches["email"].map(lambda valeur: (valeur or "").strip().lower())
    if emails.eq("").any():
        raise ValueError("P6 : vérifier les fiches sans adresse e-mail avant l’analyse.")
    cle = sel.encode("utf-8")
    fiches["pseudo_client"] = emails.map(
        lambda email: hmac.new(cle, email.encode("utf-8"), hashlib.sha256).hexdigest()[:16])
    if fiches["pseudo_client"].nunique() != emails.nunique():
        raise ValueError("P6 : collision de pseudonymes entre des adresses distinctes.")

    partages = fiches["pseudo_client"].duplicated(keep=False)
    if partages.any():
        # Deux fiches, un même pseudonyme : à vérifier avant de compter des personnes
        print(f"  P6 attention : {partages.sum()} fiche(s) partagent un pseudonyme")

    analyse = fiches[["pseudo_client", "tranche_age", "canal_acquisition",
                      "nb_achats", "montant_total_eur"]]
    # Table reconstruite à chaque passage (pas d'ajout) : les fiches supprimées disparaissent
    ecrire_table(con, analyse, "clients_analyse")
    tracer(con, "P6 table clients_analyse recréée", len(analyse))


# =====================================================================
# Exécution : déjà écrit
# =====================================================================
def main():
    parser = argparse.ArgumentParser(description="Procédures de tri RGPD")
    parser.add_argument("--base", required=True, help="chemin de la base SQLite")
    parser.add_argument("--date", required=True, help="date de référence AAAA-MM-JJ")
    args = parser.parse_args()

    sel = os.environ.get("SEL_PSEUDO")
    if not sel or not sel.strip():
        raise SystemExit("Secret SEL_PSEUDO absent de l'environnement : arrêt sans rien modifier.")
    ref = date.fromisoformat(args.date)

    con = sqlite3.connect(args.base)
    # DuckDB : remplacez la ligne ci-dessus par
    #   import duckdb ; con = duckdb.connect(args.base) ; con.begin()
    try:
        print(f"Tri RGPD au {ref} sur {args.base}")
        p1_doublons(con)
        p2_minimisation(con, ref)
        p3_commentaires(con)
        p4_inactifs(con, ref)
        p5_journal(con, ref)
        p6_pseudonymisation(con, sel)
        con.commit()
    except Exception:
        con.rollback()
        print("Erreur : aucune modification enregistrée.")
        raise
    finally:
        con.close()


if __name__ == "__main__":
    main()
