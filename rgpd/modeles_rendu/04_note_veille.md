# 04 · Note de veille réglementaire

**Groupe :*Taima, Amaury, Hassan, Franck*
**Membres :*Taima*
**À remplir : jeudi 17 après-midi (étape 15)**
**Thématique : les règles de la PME sont-elles conformes, et où sont hébergées nos données ?**

> Cette note est lue par la direction. Phrases courtes, titres clairs, liens explicites.

---

## 1. Sources

> Au moins 4 sources, dont la CNIL. Copiez le bloc pour chaque source.

**Source 1**  
- Titre et lien : Guide pratique Les durées de conservation lien : https://www.cnil.fr/sites/cnil/files/atoms/files/guide_durees_de_conservation.pdf
- Auteur ou organisme : CNIL (Commission nationale de l'informatique et des libertés).
- Date de publication ou de mise à jour : 2021
- Pourquoi elle est fiable : la CNIL est l'autorité française chargée de veiller à la protection des données personnelles. Ce document présente les règles applicables à la gestion des données clients et prospects.
- Confirmée par quelle autre source : CNIL Les durées de conservation des données 
  


**Source 2**
- Titre et lien : https://www.cnil.fr/fr/la-cnil-publie-un-nouveau-modele-de-registre-simplifie
- Auteur ou organisme : CNIL 
- Date de publication ou de mise à jour : 2023
- Pourquoi elle est fiable : c'est un document officiel de la CNIL destiné à aider les petites entreprises à recenser leurs traitements de données personnelles.
- Confirmée par quelle autre source : CNIL les dures des conservation des données 
- 

**Source 3**
- Titre et lien : https://www.cnil.fr/fr/la-cnil-publie-une-recommandation-relative-aux-mesures-de-journalisation
- Auteur ou organisme : CNIL (Commission nationale de l'informatique et des libertés).
- Date de publication ou de mise à jour : 2021
- Pourquoi elle est fiable : cette recommandation est publiée par la CNIL et explique les bonnes pratiques concernant la conservation et la sécurité des journaux de connexion.
- Confirmée par quelle autre source : CNIL Guide de la sécurité des données parsonnelles 

**Source 4**
- Titre et lien : https://www.cnil.fr/sites/cnil/files/atoms/files/referentiel_traitements-donnees-caractere-personnel_gestion-activites-commerciales.pdf
- Auteur ou organisme : CNI 
- Date de publication ou de mise à jour : 2021
- Pourquoi elle est fiable : ce référentiel officiel présente les règles applicables aux traitements de données des clients et prospects, notamment les durées de conservation.
- Confirmée par quelle autre source : CNIL Les durées de conservation des données 

---

## 2. Ce que disent les sources

### Durée de conservation des clients et prospects
- Ce que recommande la source : a CNIL recommande de conserver les données des clients pendant la relation commerciale, puis 3 ans après la fin de cette relation pour la prospection commerciale. Pour les prospects, la durée est de 3 ans à compter de la collecte ou du dernier contact
- Point de départ de la durée : …
- La règle de la PME est-elle conforme : partiellement. La durée de 3 ans est adaptée.

### Durée de conservation des journaux de connexion
- Ce que recommande la source : la CNIL recommande de conserver les journaux de connexion pendant une durée glissante comprise entre 6 mois et 1 an, en règle générale.
- La règle de la PME est-elle conforme : oui. La PME prévoit une conservation d'un an, ce qui correspond à la durée maximale de la recommandation générale de la CNIL. 

![donnes_client](../../Images/conservation_journal.png)


### Consentement des mineurs
- Âge retenu en France et texte qui le fixe : 15 ans. Le règlement européen RGPD (article 8) permet aux États membres de fixer un âge inférieur à 16 ans, sans descendre en dessous de 13 ans. La France a fixé cet âge à 15 ans dans sa loi nationale (Informatique et Libertés)  
- Conséquence pour la newsletter : En France, un enfant de moins de 15 ans ne peut pas donner seul son accord pour recevoir une newsletter dans ce contexte. L’accord de ses parents ou de son représentant légal est également nécessaire. La PME doit donc vérifier que cette autorisation est bien obtenue avant d’envoyer des newsletters à un mineur de moins de 15 ans.

### Hébergement de notre application et de notre base

- Hébergeur de l'application : Selon la documentation de Streamlit Community Cloud, les applications de ce service sont hébergées aux États-Unis. Cette information concerne la plateforme. Les deux CSV ne permettent pas de localiser leur stockage, leurs sauvegardes ni de prouver un transfert effectif. Les adresses IP du journal ne permettent pas de localiser le serveur 
- Pays ou région d'hébergement (comment l'avez-vous vérifié) : Si l’application en ligne reçoit les fiches ou écrit les identifiants de connexion sur son serveur américain, les données concernées sont transférées hors UE. Vérifier séparément le parcours du CRM et celui du journal, y compris les données transmises lors de l’authentification Google. Ne pas attendre la mise en ligne du CRM pour contrôler les connexions existantes.
- Transfert hors UE : oui / non : Avant tout nouveau transfert, identifier le destinataire et vérifier que sa certification est active dans la liste officielle UE–États-Unis et couvre le service utilisé. À défaut, documenter une autre garantie applicable, par exemple des clauses contractuelles types accompagnées d’une évaluation du transfert. Consigner les conclusions dans le registre et informer les personnes (S2, articles 44 à 46, et S5)
  
### Licence de notre jeu de données ouvert
- Licence : Licence Ouverte / Open Licence 2.0 pour les données DVF
- Notre usage est-il autorisé, et à quelles conditions : oui. Nous pouvons réutiliser les données DVF dans notre application d'analyse immobilière. Nous devons mentionner la source, respecter les conditions de la licence et ne pas chercher à réidentifier les personnes à partir des données

---

## 3. Recommandations pour le produit

1. Adapter les règles de conservation des clients et des prospects en distinguant les durées et leurs points de départ.
2. Automatiser régulièrement le nettoyage des données personnelles et des journaux de connexion afin de respecter les durées de conservation.
3. Vérifier où sont enregistrées les données de l'application, protéger l'accès à l'application et ne pas partager les mots de passe et les clés secrètes sur GitHub.

---

## 4. Continuer la veille

- Outil d'agrégation choisi (flux RSS, alerte, newsletter) : Feedly pour regrouper les actualités de plusieurs sites dans un seul espace, et Google Alertes pour recevoir des e-mails lorsqu'une nouvelle information sur le RGPD est publiée.
- Pourquoi cet outil est adapté aux sources visées : Feedly permet de suivre facilement les publications de la CNIL et d'autres sites officiels. Google Alertes permet de recevoir automatiquement les nouvelles informations grâce aux mots-clés « CNIL RGPD ».
- Rythme de veille proposé, et qui s'en charge : Les alertes Google seront reçues par e-mail dès qu'une nouvelle information correspondant aux mots-clés sera détectée. Un membre de l'équipe consultera les alertes et fera un point chaque lundi.
- Format de partage des synthèses à l'équipe : Un document partagé contenant les informations importantes, les liens des sources, les dates de publication et les conséquences pour la PME. 
  
![Fedly](../../Images/Fedly.png)





**POUR ALLER PLUS LOIN...**

Les règles de la PME sont-elles conformes aux règles de la CNIL et RGPD ? 

Le rapport suivant fait le point sur cette question (V1), et précise les mesures à prendre dans une nouvelle version (V2)


**FLANDRES-IMMO • PROJET S51 CONFORMITÉ RGPD & CNIL**

## Rapport d'évaluation technique et de conformité RGPD : de la V1 (assainissement curatif) à la V2 (prévention à la source)

**Périmètre :** PostgreSQL (`clients`, `utilisateurs`, `journal_connexions`) & Streamlit

**Date de référence :** Décembre 2026

La version 1 (V1) livrée dans le cadre du projet RGPD repose sur un socle solide : une base PostgreSQL rejouable à trois tables (`clients`, `utilisateurs`, `journal_connexions`), un registre CNIL couvrant cinq traitements et un script transactionnel idempotent (`scripts/tri_rgpd.py`) exécutant six procédures de tri (`P1` à `P6`). Toutefois, l'analyse critique menée à l'issue du projet et la revue technique externe démontrent que cette V1 reste structurellement insuffisante pour une mise en exploitation durable : elle corrige efficacement la dette historique *a posteriori*, mais ne prévient pas la réapparition de violations critiques à la source. Ce rapport établit le bilan objectif de la V1, expose ses vulnérabilités majeures, puis détaille l'architecture de durcissement **V2** — conçue non pour remplacer la V1, mais pour la rendre véritablement robuste par la **prévention à la source** (*Privacy by Design*, art. 25 RGPD).

### 1. Forces de la V1 : les acquis à conserver impérativement

Avant d'envisager toute évolution, il convient de souligner que la V1 répond rigoureusement aux exigences d'audit sur six fondations techniques et réglementaires qu'il faut conserver intégralement en V2 :

- **Exécution transactionnelle et idempotence prouvée :** Les six procédures `P1` à `P6` s'exécutent dans une transaction unique (`commit` global ou `rollback` intégral en cas d'erreur) et la date de référence (`2026-12-14`) est passée en paramètre sans jamais être écrite en dur. Le second passage consécutif sur la base affiche strictement **0 ligne modifiée** pour `P1` à `P5`, fournissant une preuve de convergence vérifiable en audit.
- **Traçabilité minimale conforme à l'accountability (art. 5.2 RGPD) :** La table `journal_tri` enregistre uniquement l'horodatage, le nom de chaque procédure et le **volume** de lignes traitées, sans jamais recopier le contenu des données personnelles supprimées ou masquées.
- **Hygiène des secrets et pseudonymisation cryptographique (P6) :** Le secret `SEL_PSEUDO` est lu exclusivement depuis les variables d'environnement ou `.env` (exclu de Git et absent de l'historique) et l'absence de secret provoque un arrêt immédiat sans modification de la base. Le recours à `HMAC-SHA256` sur l'e-mail normalisé constitue la primitive adaptée à une pseudonymisation déterministe. *(Précision juridique essentielle à maintenir au registre, fiche T3 : tant que le sel et la table `clients` existent, `clients_analyse` demeure une **donnée personnelle** au sens de l'article 4(5) et du considérant 26 du RGPD, et non une donnée anonyme.)*
- **Minimisation et protection des mineurs conformes au droit français (P2) :** Le remplacement définitif de `date_naissance` par `tranche_age` (1 200 lignes traitées) et l'invalidation automatique des consentements newsletter vides (127) ou émanant de mineurs de moins de 15 ans (5 sur 12 mineurs recensés) traduisent fidèlement l'article 5.1.c du RGPD et l'article 45 de la loi Informatique et Libertés.
- **Anonymisation réelle sans effet mosaïque (P4) :** La table `stats_clients_inactifs` agrège les 357 contacts inactifs depuis plus de 3 ans uniquement par **département** (5 lignes : `02`, `59`, `62`, `75`, `80`), garantissant un seuil minimal de **20 individus par cellule** (k ≥ 20) et neutralisant le risque de ré-identification par croisement de quasi-identifiants.
- **Révocation non destructive des comptes salariés :** La table `utilisateurs` dispose déjà d'un indicateur booléen `actif` permettant de révoquer immédiatement l'accès d'un collaborateur sortant (`actif = FALSE`) sans supprimer sa ligne ni rompre la traçabilité des journaux récents.

### 2. Faiblesses et vulnérabilités structurelles de la V1

Malgré cet assainissement complet du stock initial, l'audit des fichiers sources et la revue technique mettent en évidence **cinq lacunes graves** en situation d'exploitation réelle.

| Vulnérabilité identifiée | Procédure | Risque concret constaté sur les données du projet | Référence RGPD / CNIL |
|---|---|---|---|
| **Fuite d'identifiants en clair avant passage du batch *(point le plus critique)*** | `P5` | **12 mots de passe** saisis par erreur dans `identifiant_saisi` (`Azerty123!`, `MotDePasse2026`, `Valenciennes59*`...) depuis le réseau interne `192.0.2.x`. Avant le passage de `P5`, le secret est déjà écrit dans PostgreSQL, répliqué dans les journaux WAL, sauvegardé ou transmis à un outil de supervision : c'est un risque immédiat de **prise de contrôle de compte**, pas un simple défaut documentaire. | Art. 32 RGPD (sécurité des traitements) ; recommandation CNIL n° 2021-122 |
| **Nettoyage curatif *a posteriori* et problème de rappel** | P3 | **230 commentaires non conformes sur 453 (50,8 %)**, dont **35 données sensibles** (santé : chimiothérapie, grossesse, diabète ; religion : shabbat, ramadan ; syndicat/politique), **19 jugements dénigrants** (*« Radin »*, *« Mauvais payeur »*), **12 IBAN** et **164 coordonnées** (dont numéros de conjoints). Entre deux exécutions de `P3`, ces données illicites restent en base et dans les sauvegardes ; de plus, un dictionnaire de mots reste vulnérable aux fautes d'orthographe, synonymes ou périphrases. | Art. 9 RGPD (données sensibles) ; art. 25 (*Privacy by Design*) ; réflexes CNIL n° 4 et n° 6 |
| **Absence de traçabilité de l'auteur des commentaires** | P3 | La colonne `clients.commentaire_conseiller` est un champ texte anonyme sans clé étrangère `id_utilisateur`. Il est impossible de savoir quel conseiller saisit des remarques interdites ou des IBAN, empêchant toute remédiation disciplinaire ou formation ciblée par le DPO. | Art. 5.2 RGPD (responsabilité) ; réflexe CNIL n° 5 (sensibilisation des salariés) |
| **Isolation insuffisante sur la table opérationnelle `clients`** | `P3` / `P6` | `clients_analyse` protège correctement les tableaux de bord analytiques, mais n'empêche aucun autre outil interne (facturation, export commercial, requête ad hoc) autorisé à lire `clients` d'extraire accidentellement des commentaires sensibles. | Art. 32 RGPD (principe du moindre privilège) |
| **Couplage rigide des durées de conservation** | `P3` / `P4` | Une note opérationnelle éphémère (*« Rappeler après le 15 du mois »*) stockée dans `clients` hérite de la durée de vie complète de la fiche client (3 ans après dernier contact, voire 5 à 10 ans en cas d'archivage intermédiaire légal des factures), sans justification métier. | Art. 5.1.e RGPD (limitation de la conservation) |

### 3. Pourquoi la V1 est insuffisante en l'état : nécessité de la V2

La V1 repose sur un **paradigme curatif** : elle tolère que des données interdites (article 9, IBAN, jugements subjectifs) ou des secrets d'authentification entrent librement dans le système, puis s'en remet à un script périodique (`tri_rgpd.py`) pour effacer les traces après coup. En production, ce modèle présente deux failles rédhibitoires :

1. **Fenêtre d'exposition permanente :** Qu'un batch tourne chaque semaine ou chaque nuit, une donnée sensible ou un mot de passe saisi en clair reste exposé en base active, inscrit dans les journaux de transactions (WAL) et capturé par les sauvegardes automatiques — sur lesquelles `P3` et `P5` n'agissent pas.
2. **Illusion de conformité par le seul schéma (le piège signalé par la revue) :** Comme l'a justement souligné le rapport de revue technique, **créer une 4e table `commentaires` ne suffit pas en soi**. Une simple définition `CREATE TABLE` dotée de trois index et d'une limite à 300 caractères ne bloque ni un IBAN, ni une mention de santé, n'isole aucun droit d'accès et ne supprime jamais les lignes expirées.

> La **V2** est donc conçue comme une **couche de durcissement préventif** venant rendre la V1 réellement robuste en exploitation : elle **conserve tout le socle éprouvé de la V1** (`P1`, `P2`, `P4`, `P6`, `journal_tri`, `SEL_PSEUDO`, `utilisateurs.actif`), mais **substitue une prévention à la source et des contrôles activement appliqués** aux deux points de faiblesse critiques (`P3` et `P5`).

### 4. Architecture de la V2 : les quatre piliers de durcissement

| Pilier V2 | Limite V1 corrigée | Mécanisme concret imposé en V2 |
|---|---|---|
| **1. Table associative `commentaires` + validation avant insertion** | `P3` curatif, texte anonyme dans `clients`, absence de blocage en amont | Extraction vers `commentaires(id_commentaire, id_client, id_utilisateur, categorie, contenu, statut_rgpd, date_expiration)` avec **menus déroulants objectifs** obligatoires et **trigger PostgreSQL `BEFORE INSERT OR UPDATE`** qui rejette les IBAN/téléphones/e-mails et place en quarantaine (`statut_rgpd = 'a_valider_dpo'`) toute mention sensible ou excessive avant qu'elle ne soit visible. |
| **2. Isolation effective par RBAC et Row-Level Security (RLS)** | Lecture accidentelle de notes par tout service accédant à `clients` | Révocation globale (`REVOKE ALL ... FROM PUBLIC`), attribution de privilèges granulaires par rôle PostgreSQL (`role_conseiller`, `role_dpo`, `role_analyse` sans aucun accès à `commentaires`) et **politiques RLS** masquant strictement les commentaires en quarantaine ou supprimés aux utilisateurs non-DPO. |
| **3. Procédure `P7` de purge des commentaires expirés** | Durée de conservation couplée à `clients` ; `date_expiration` passive sans suppression | Ajout de `p7_commentaires_expires` dans `scripts/tri_rgpd.py`, bâtie sur le même modèle **transactionnel, idempotent et tracé dans `journal_tri`** que `P1` – `P6`, purgeant automatiquement les notes dont `date_expiration` est dépassée (6 à 12 mois) tout en préservant l'historique d'audit via `utilisateurs.actif = FALSE`. |
| **4. Filtrage préventif à la source sur le flux de connexion** | Mots de passe écrits en clair dans `journal_connexions` et propagés aux sauvegardes avant `P5` | Exécution du détecteur `_est_mot_de_passe_presume()` directement dans **`journal_auth.py` avant l'`INSERT`**, remplaçant immédiatement la chaîne suspecte par `[saisie masquée]` pour qu'aucun secret ne touche jamais la base. |

### 5. Recommandations concrètes et scripts durcis (V2)

#### 5.1. Script PostgreSQL complet : table `commentaires`, trigger pré-insertion, RBAC et RLS

Ce script corrige intégralement les points soulevés par la revue : il crée la table associative, **fait appliquer** la détection P3 dès l'insertion (en vérifiant l'IBAN avant le téléphone pour éviter toute collision de motif), et active une isolation réelle par rôles et politiques RLS.

```sql
BEGIN;

-- ============================================================================
-- 1. TABLE ASSOCIATIVE `commentaires` (4e table métier — Privacy by Design)
-- ============================================================================
CREATE TABLE IF NOT EXISTS commentaires (
    id_commentaire   INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_client        VARCHAR(20) NOT NULL
                     REFERENCES clients(id_client) ON DELETE CASCADE,
    -- ON DELETE RESTRICT préserve la traçabilité ; les départs passent par utilisateurs.actif = FALSE
    id_utilisateur   INTEGER NOT NULL
                     REFERENCES utilisateurs(id_utilisateur) ON DELETE RESTRICT,
    date_creation    TIMESTAMP NOT NULL DEFAULT NOW(),
    date_expiration  DATE      NOT NULL DEFAULT (CURRENT_DATE + INTERVAL '12 months'),

    -- Réflexe CNIL n° 6 : catégorie objective obligatoire avant toute note libre
    categorie        VARCHAR(40) NOT NULL CHECK (categorie IN (
                         'preference_contact',
                         'preference_livraison',
                         'suivi_devis',
                         'geste_commercial',
                         'facturation'
                     )),
    -- Note factuelle courte et facultative
    contenu          VARCHAR(300),
    -- Workflow de gouvernance DPO (piloté activement par le trigger ci-dessous)
    statut_rgpd      VARCHAR(20) NOT NULL DEFAULT 'valide'
                     CHECK (statut_rgpd IN ('valide', 'a_valider_dpo', 'supprime_rgpd')),
    motif_alerte     VARCHAR(60)
);

CREATE INDEX IF NOT EXISTS idx_commentaires_client
    ON commentaires (id_client, date_creation DESC);
CREATE INDEX IF NOT EXISTS idx_commentaires_dpo
    ON commentaires (date_creation) WHERE statut_rgpd = 'a_valider_dpo';
CREATE INDEX IF NOT EXISTS idx_commentaires_purge
    ON commentaires (date_expiration);

-- ============================================================================
-- 2. HOOK DE VALIDATION PRÉ-INSERTION / PRÉ-MISE À JOUR (règles P3 à la source)
-- ============================================================================
CREATE OR REPLACE FUNCTION fn_valider_commentaire_rgpd()
RETURNS TRIGGER AS $$
DECLARE
    texte_norm TEXT;
BEGIN
    IF NEW.contenu IS NULL OR btrim(NEW.contenu) = '' THEN
        NEW.contenu := NULL;
        RETURN NEW;
    END IF;

    -- A. Blocage strict à l'entrée des données bancaires et coordonnées hors champ
    -- Ordre impératif : IBAN vérifié AVANT le téléphone
    IF NEW.contenu ~* '\yFR[0-9]{2}(\s?[A-Za-z0-9]{4}){5}\s?[A-Za-z0-9]{3}\y' THEN
        RAISE EXCEPTION 'RGPD (art. 32) : saisie d''IBAN interdite dans les commentaires conseillers.';
    END IF;

    IF NEW.contenu ~* '[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}' THEN
        RAISE EXCEPTION 'RGPD (art. 5.1.c) : adresse e-mail interdite en commentaire. Utilisez le champ dédié.';
    END IF;

    IF NEW.contenu ~ '(^|[^0-9])(\+33\s?|0)[1-9]([\s.\-]?[0-9]{2}){4}([^0-9]|$)' THEN
        RAISE EXCEPTION 'RGPD (art. 5.1.c) : numéro de téléphone interdit en commentaire. Utilisez le champ dédié.';
    END IF;

    -- B. Détection des données sensibles (art. 9) et jugements subjectifs (CNIL)
    texte_norm := translate(
        lower(NEW.contenu),
        'àâäéèêëîïôöùûüç',
        'aaaeeeeiioouuuc'
    );

    IF NEW.statut_rgpd <> 'supprime_rgpd' AND texte_norm ~ (
        '(diabet|arret maladie|maladie|enceinte|grossesse|malvoyant|handicap|'
        'chimiotherapie|cancer|shabbat|ramadan|pratiquant|religion|militant|'
        'ecologiste|syndical|syndicat|mauvais payeur|se mefier|desagreable|'
        'a eviter|penible|radin)'
    ) THEN
        NEW.statut_rgpd := 'a_valider_dpo';
        NEW.motif_alerte := 'alerte_art9_ou_jugement_cnil';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_valider_commentaire_rgpd ON commentaires;
CREATE TRIGGER trg_valider_commentaire_rgpd
BEFORE INSERT OR UPDATE OF contenu ON commentaires
FOR EACH ROW
EXECUTE FUNCTION fn_valider_commentaire_rgpd();

-- ============================================================================
-- 3. ISOLATION EFFECTIVE : RBAC (GRANT / REVOKE) ET ROW-LEVEL SECURITY (RLS)
-- ============================================================================
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'role_analyse') THEN
        CREATE ROLE role_analyse NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'role_conseiller') THEN
        CREATE ROLE role_conseiller NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'role_dpo') THEN
        CREATE ROLE role_dpo NOLOGIN;
    END IF;
END $$;

REVOKE ALL ON TABLE commentaires FROM PUBLIC;
REVOKE ALL ON TABLE commentaires FROM role_analyse;

GRANT SELECT, INSERT ON TABLE commentaires TO role_conseiller;
GRANT USAGE ON SEQUENCE commentaires_id_commentaire_seq TO role_conseiller;
GRANT SELECT, UPDATE (statut_rgpd, contenu, motif_alerte) ON TABLE commentaires TO role_dpo;

ALTER TABLE commentaires ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS pol_conseiller_lecture_valides ON commentaires;
CREATE POLICY pol_conseiller_lecture_valides ON commentaires
    FOR SELECT TO role_conseiller
    USING (statut_rgpd = 'valide');

DROP POLICY IF EXISTS pol_conseiller_insertion ON commentaires;
CREATE POLICY pol_conseiller_insertion ON commentaires
    FOR INSERT TO role_conseiller
    WITH CHECK (true);

DROP POLICY IF EXISTS pol_dpo_audit_complet ON commentaires;
CREATE POLICY pol_dpo_audit_complet ON commentaires
    FOR ALL TO role_dpo
    USING (true)
    WITH CHECK (true);

COMMIT;
```

#### 5.2. Procédure `P7` (`p7_commentaires_expires`) pour `scripts/tri_rgpd.py`

Pour garantir que `date_expiration` et `idx_commentaires_purge` produisent un effet réel, la procédure `P7` s'intègre dans la même transaction que `P1` – `P6` et conserve la règle d'or d'idempotence (0 ligne modifiée au second passage) :

```python
def p7_commentaires_expires(con, backend: str, ref: date):
    """P7 · Purger les commentaires conseillers ayant dépassé leur date d'expiration."""
    if not table_existe(con, backend, "commentaires"):
        tracer(con, backend, "P7 commentaires expirés supprimés", 0)
        return

    cur = executer(
        con,
        backend,
        "DELETE FROM commentaires WHERE date_expiration < ?",
        (ref.isoformat(),),
    )
    nb_supprimes = cur.rowcount
    cur.close()

    tracer(con, backend, "P7 commentaires expirés supprimés", nb_supprimes)
```

#### 5.3. Prévention à la source sur le flux de connexion (`journal_auth.py` — durcissement de `P5`)

Pour éliminer définitivement le risque qu'un mot de passe saisi par erreur n'atteigne PostgreSQL, ses logs WAL ou ses sauvegardes avant le passage de `P5`, le filtrage est exécuté **avant l'écriture** dans `journal_auth.py` :

```python
MARQUEUR_SAISIE_MASQUEE = "[saisie masquée]"


def _est_mot_de_passe_presume(saisie: str) -> bool:
    """Détecte une chaîne ressemblant à un mot de passe (sans '@', >= 6 car., >= 2 classes)."""
    if not saisie or saisie == MARQUEUR_SAISIE_MASQUEE or "@" in saisie or len(saisie) < 6:
        return False
    classes = (
        int(any(c.isupper() for c in saisie))
        + int(any(c.isdigit() for c in saisie))
        + int(any(not c.isalnum() for c in saisie))
    )
    return classes >= 2


def assainir_identifiant_avant_log(identifiant_brut: str) -> tuple[str, bool]:
    """Assainit la saisie AVANT toute écriture en base ou dans un fichier de log."""
    saisie = (identifiant_brut or "").strip()
    if _est_mot_de_passe_presume(saisie):
        return MARQUEUR_SAISIE_MASQUEE, True
    return saisie.lower(), False
```

Dans `verifier_et_journaliser()`, il suffit d'appeler `identifiant_a_logger, est_secret_masque = assainir_identifiant_avant_log(identifiant)` dès la première ligne : si `est_secret_masque` vaut `True`, la tentative est immédiatement enregistrée avec `identifiant_saisi = '[saisie masquée]'`, `id_utilisateur = NULL` et `resultat = 'echec'`, sans que la chaîne sensible ne soit jamais transmise à PostgreSQL ni aux journaux applicatifs.

#### 5.4. Articulation opérationnelle entre V1 et V2

Dans le périmètre immédiat de l'audit S51, la **V1** reste la référence déployée et vérifiable sur les trois tables attendues (`clients`, `utilisateurs`, `journal_connexions`), avec le garde-fou préventif de `journal_auth.py` activable immédiatement sans modifier aucun schéma ni perturber les tests `P1` – `P6`. En phase **V2 de mise en production**, le déploiement conjoint de la table `commentaires`, du trigger pré-insertion, des politiques RBAC/RLS, d'un bandeau d'information CNIL sur l'interface de saisie et de la procédure `P7` complète le dispositif : la PME passe ainsi d'une mise en conformité ponctuelle du passif à une **conformité native et durable dès la conception**.


