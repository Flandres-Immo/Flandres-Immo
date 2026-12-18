# 04 · Note de veille réglementaire

**Groupe :** Flandres-Immo  
**Membres :** Amaury Ducoulombier, Franck Le Fur, Taïma Ouissi, Hassan Tahiri  
**Destinataire :** direction générale · **Date :** 17 décembre 2026  
**Thématique :** les règles de la PME sont-elles conformes, et où sont hébergées nos données ?  
**Objet — Conservation du fichier clients, envoi de la newsletter et sécurité des connexions**

## Décisions proposées à la direction

**Contrôler la liste des destinataires avant le prochain envoi.** Sur les 691 fiches où le consentement vaut « oui », 216 dépassent le délai interne de trois ans, soit 31,3 %. Une sélection fondée sur le seul consentement les inclurait dans la campagne.

**Vérifier les dossiers avant d’automatiser la suppression.** Parmi les 369 fiches anciennes, 266 indiquent au moins un achat. Le fichier ne permet pas de savoir si un contrat ou un mandat est toujours en cours.

**Sécuriser le journal dès la collecte.** Douze événements en échec contiennent des saisies potentiellement confidentielles. La purge annuelle en retirerait neuf et en laisserait trois dans le journal.

### Périmètre et résultats du contrôle

L’analyse porte exclusivement sur `crm_clients.csv` et `journal_connexions.csv`, au **14 décembre 2026**. Les chiffres ci-dessous distinguent les extraits bruts des résultats du test de tri. Ils ne décrivent pas l’état de la production. Une fiche ne correspond pas nécessairement à une personne distincte.

| Indicateur | CRM brut | Après dédoublonnage, avant les autres corrections |
|---|---:|---:|
| Fiches | 1 245 | 1 237 |
| Dernier contact antérieur au 14 décembre 2023 | 369 | 366 |
| Choix newsletter vide | 136 | 135 |
| « Oui » avant 15 ans | 5 | 5 |
| Choix à corriger selon la règle interne | 141 | 140 |

Les 45 paires partageant une adresse électronique comprennent huit paires retenues comme doublons lors du test. Leur traitement explique les écarts du tableau. Parmi les huit fiches retirées, trois dépassaient le délai et une comportait un choix vide. Sur les 37 paires restant à vérifier, neuf dépassent le délai. Leurs 18 fiches peuvent fausser les cumuls d’achats et de montants.

## 1. Sources

| Source et date | Pourquoi la retenir | Recoupement |
|---|---|---|
| S1 · CNIL, [Référentiel de gestion commerciale](https://www.cnil.fr/sites/default/files/atoms/files/referentiel_traitements-donnees-caractere-personnel_gestion-activites-commerciales.pdf), 23 septembre 2021 | L’autorité française précise les durées par usage. | [Questions-réponses de la CNIL](https://www.cnil.fr/fr/questions-reponses-sur-les-referentiels-relatifs-la-gestion-des-activites-commerciales-et-des) et principe de limitation de la conservation en S2. |
| S2 · Parlement européen et Conseil, [RGPD](https://eur-lex.europa.eu/eli/reg/2016/679/oj/fra), 27 avril 2016 | Le règlement fixe les obligations de conservation, de sécurité et de transfert. | S1 et S3 précisent leur application. S4 fixe le seuil français prévu à l’article 8. |
| S3 · CNIL, [Recommandation sur la journalisation](https://www.cnil.fr/sites/default/files/atoms/files/recommandation_-_journalisation.pdf), 14 octobre 2021 | L’autorité indique une durée adaptée aux traces de sécurité. | [Fiche pratique de la CNIL sur la traçabilité](https://www.cnil.fr/fr/securite-tracer-les-operations). |
| S4 · Législateur français, [article 45 de la loi Informatique et Libertés](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000037823135/), loi du 6 janvier 1978, version en vigueur depuis le 1er juin 2019 | Légifrance publie le texte applicable en France. | S2, article 8, et [fiche CNIL sur le consentement](https://www.cnil.fr/fr/les-bases-legales/consentement). |
| S5 · CNIL, [Adéquation des États-Unis](https://cnil.fr/fr/adequation-des-etats-unis-les-premieres-questions-reponses), mise à jour le 17 juillet 2024 | L’autorité explique comment vérifier la couverture du destinataire américain. | S2, articles 44 à 46, [décision de la Commission du 10 juillet 2023](https://eur-lex.europa.eu/eli/dec_impl/2023/1795/oj/fra) et [arrêt du Tribunal de l’Union européenne du 3 septembre 2025, affaire T-553/23](https://curia.europa.eu/juris/liste.jsf?num=T-553/23&language=fr). |
| S6 · data.gouv.fr, [Demandes de valeurs foncières géolocalisées](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees), mise à jour le 16 décembre 2026 | La plateforme publique des données ouvertes de l’État décrit le jeu et sa licence. | DGFiP, [fiche du fichier DVF d’origine](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres), mise à jour le 12 octobre 2026, qui rappelle les obligations de réutilisation, et Etalab, [Licence Ouverte 2.0](https://www.etalab.gouv.fr/wp-content/uploads/2017/04/ETALAB-Licence-Ouverte-v2.0.pdf), avril 2017. |

## 2. Ce que disent les sources

### Durée de conservation des clients et prospects

Pour la prospection commerciale, la CNIL distingue deux points de départ. Le RGPD impose de justifier la durée selon l’usage des données (S1 et S2, article 5).

| Population dans le CRM brut | Recommandation de la CNIL | Évaluation de la règle interne |
|---|---|---|
| 180 fiches sans achat déclaré, dont 103 anciennes | Trois ans après la collecte ou le dernier contact à l’initiative du prospect. Une relance de l’agence ou la simple ouverture d’un courriel ne suffit pas. | Les 180 dates de contact sont renseignées. Vérifier que le contact vient du prospect et que son statut est correct. |
| 1 065 fiches avec au moins un achat, dont 266 anciennes | Pendant la relation commerciale, puis trois ans après sa fin. Le dernier achat ou contact du client peut marquer cette fin. | Le délai est adapté si le dernier contact traduit la fin de la relation. Le CSV ne contient ni statut de mandat ni date de fin de contrat permettant de le confirmer. |

**Sept statuts à vérifier.** Parmi les 180 fiches sans achat déclaré, sept présentent une date d’achat et un montant positif. Toutes ont un contact récent. Cette incohérence ne change donc pas le nombre de fiches anciennes au 14 décembre 2026, mais elle peut modifier le traitement futur de ces dossiers.

**Résultat du test.** Après dédoublonnage, la règle interne a retiré 366 fiches sur 1 237 (29,6 %) et laissé 871 fiches actives. Ce calcul ne permet pas de conclure que les 366 suppressions seraient justifiées en production. Conserver séparément les pièces encore soumises à une obligation légale, avec accès restreint et échéance documentée. Vérifier le risque de réidentification avant de diffuser les statistiques historiques.

### Durée de conservation des journaux de connexion

La CNIL recommande généralement de conserver les traces de sécurité pendant six mois à un an à compter de chaque événement (S3). L’année retenue par Flandres-Immo se situe dans cette fourchette. Elle permet d’examiner les incidents signalés tardivement.

| Ancienneté au 14 décembre 2026 | Réussites | Échecs | Total |
|---|---:|---:|---:|
| Avant le 14 décembre 2025 | 1 702 | 248 | 1 950 |
| Depuis le 14 décembre 2025 inclus | 1 165 | 157 | 1 322 |
| **Ensemble du journal** | **2 867** | **405** | **3 272** |

La purge retire **59,6 % des événements**. Les 157 échecs récents restent disponibles pour détecter les accès suspects.

**Saisies confidentielles.** Douze échecs comportent six valeurs distinctes suspectes dans le champ `identifiant_saisi`. Le CSV ne permet pas d’établir qu’il s’agit de mots de passe valides. Dans le test, neuf événements ont expiré et les trois saisies restantes ont été masquées. Un filtre fondé sur la forme du texte peut laisser passer un secret ressemblant à une adresse électronique.

**Données nécessaires.** L’identifiant de l’événement, l’horodatage et le résultat permettent de reconstituer la chronologie. Pour rattacher une tentative à un compte, privilégier un identifiant contrôlé et éviter de recopier du texte libre. Justifier l’utilité de l’adresse IP et du navigateur pour les enquêtes de sécurité. Retirer les champs inutiles et réserver l’accès aux personnes habilitées (S2, articles 5 et 32).

### Consentement des mineurs et newsletter

Pour une newsletter proposée directement en ligne sur la base du consentement, un mineur peut consentir seul en France **à partir de 15 ans**. Avant cet âge, son accord et celui du ou des titulaires de l’autorité parentale sont nécessaires (S2, article 8, et S4). La règle interne exclut les moins de 15 ans et les choix vides des envois.

Sur les 1 245 fiches brutes, 691 indiquent « oui », 418 « non » et 136 ne renseignent aucun choix. Cinq « oui » concernent des moins de 15 ans. Après dédoublonnage, le test a passé à « non » les 135 choix vides restants et les cinq « oui » concernés.

| Choix enregistré sur les 369 fiches anciennes | Fiches |
|---|---:|
| Oui | 216 |
| Non | 109 |
| Vide | 44 |

Un des cinq mineurs ayant un « oui » figure aussi parmi les 216 fiches anciennes. Additionner les deux groupes compterait cette fiche deux fois.

**Preuve du consentement.** Le CSV ne fournit ni date de recueil, ni version du formulaire, ni preuve d’accord parental, ni historique des retraits. Vérifier si ces éléments existent dans l’outil de collecte avant d’utiliser les « oui ». Permettre le désabonnement à chaque envoi et respecter les retraits (S2, article 7). Une réponse vide interdit l’envoi selon la règle interne, sans prouver un refus explicite.

### Hébergement de l’application, du CRM et du journal

Selon la [documentation de Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/status), les applications de ce service sont hébergées aux États-Unis. Cette information concerne la plateforme. **Les deux CSV ne permettent pas de localiser leur stockage, leurs sauvegardes ni de prouver un transfert effectif.** Les adresses IP du journal ne permettent pas de localiser le serveur.

Si l’application en ligne reçoit les fiches ou écrit les identifiants de connexion sur son serveur américain, les données concernées sont transférées hors UE. Vérifier séparément le parcours du CRM et celui du journal, y compris les données transmises lors de l’authentification Google. Ne pas attendre la mise en ligne du CRM pour contrôler les connexions existantes.

Avant tout nouveau transfert, identifier le destinataire et vérifier que sa certification est active dans la [liste officielle UE–États-Unis](https://www.dataprivacyframework.gov/list) et couvre le service utilisé. À défaut, documenter une autre garantie applicable, par exemple des clauses contractuelles types accompagnées d’une évaluation du transfert. Consigner les conclusions dans le registre et informer les personnes (S2, articles 44 à 46, et S5).

### Licence du jeu de données ouvert

La Licence Ouverte 2.0 des **DVF géolocalisées** autorise la réutilisation, y compris commerciale, sous réserve de citer la source et la date de mise à jour de la version utilisée (S6). Les [règles propres aux données foncières](https://www.legifrance.gouv.fr/codes/id/LEGISCTA000038001647) interdisent la réidentification et l’indexation des données concernées par les moteurs de recherche externes.

Cette licence ne donne aucun droit de publier le CRM ou le journal. Ce rappel réglementaire ne porte pas sur le contenu des fichiers immobiliers.

## 3. Recommandations pour le produit

| Priorité et échéance | Responsable proposé | Action et contrôle attendu |
|---|---|---|
| 1 · Dès maintenant | Responsable technique | Empêcher l’enregistrement de saisies libres, protéger les trois événements récents concernés et vérifier l’exposition éventuelle de secrets réels. Automatiser la purge quotidienne au-delà d’un an. Sur l’extrait de référence, vérifier qu’il reste 1 322 événements et aucune des trois saisies en clair. |
| 2 · Avant la prochaine newsletter | Responsable des campagnes | Écarter les 216 fiches anciennes avec un « oui ». Contrôler l’âge, la preuve du consentement, les retraits et les doublons. Tester qu’un choix vide, un désabonnement et un accord donné seul avant 15 ans bloquent l’envoi. |
| 3 · Avant la prochaine purge du CRM | Responsable CRM | Vérifier les 369 fiches anciennes, les sept statuts incohérents et les 37 paires en attente, en priorité les neuf hors délai. Tester qu’un mandat encore actif est préservé et qu’une relance de l’agence ne prolonge pas le délai d’un prospect. Séparer les archives obligatoires de la prospection. |

## 4. Continuer la veille

- **Outil retenu.** Regrouper les [alertes Google](https://www.google.com/alerts) dans un dossier de messagerie partagé. Cibler les publications de la CNIL sur la prospection, les mineurs et la journalisation, ainsi que les changements du cadre UE–États-Unis. Les alertes permettent de suivre plusieurs sources et de retrouver chaque publication officielle.
- **Rythme et responsabilité.** Chaque vendredi, le référent RGPD vérifie les alertes auprès des autorités et des prestataires. Chaque trimestre, le responsable technique contrôle directement les régions d’hébergement et les garanties de transfert.
- **Partage.** Diffuser chaque mois une synthèse indiquant la source, la date, le changement, les traitements concernés, l’action, son responsable et son échéance. Alerter immédiatement la direction si un changement impose de suspendre une campagne ou un transfert.

---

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
