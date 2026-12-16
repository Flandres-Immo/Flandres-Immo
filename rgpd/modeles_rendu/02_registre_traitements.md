# 02 · Inventaire des données personnelles et registre des traitements

**Groupe :** Flandres-Immo
**Membres :** Amaury Ducoulombier, Franck Le Fur, Taïma Ouissi, Hassan Tahiri
**À remplir : mardi 15 (étapes 7 à 10)**

> Remplissez dans l'ordre. Remplacez chaque `…` par votre réponse.

---

<a id="inventaire"></a>
## 1. Inventaire colonne par colonne (étape 7)

Les 27 colonnes sont examinées dans leur contexte. Une date ou un montant peut renseigner sur une personne par son rattachement à une fiche. La nécessité dépend de l’usage prévu. Les mesures proposées ci-dessous restent à appliquer, sauf mention contraire.

Le classement reprend les catégories du brief et les définitions de la CNIL sur les [données personnelles](https://www.cnil.fr/fr/definition/donnee-personnelle) et les [données sensibles](https://www.cnil.fr/fr/definition/donnee-sensible). Les durées et le seuil d’âge retenus ici sont les règles de la PME à examiner lors de la veille.

### Table clients

| Colonne | Catégorie | Nécessaire pour l’usage prévu ? | Proposition |
|---|---|---|---|
| `id_client` | Indirectement identifiante | Oui, pour distinguer les fiches et suivre les fusions | Conserver la clé dans le CRM et la remplacer par un pseudonyme pour les analyses individuelles. |
| `civilite` | Indirectement identifiante | Non, une formule neutre suffit | Supprimer le champ des formulaires et des fiches. |
| `nom` | Directement identifiante avec le prénom | Oui, pour retrouver le dossier d’un client | Réserver le nom au suivi commercial. Ne jamais fusionner deux fiches sur le seul nom. |
| `prenom` | Directement identifiante avec le nom | Oui, pour distinguer les interlocuteurs | Conserver dans le CRM et exclure des analyses. |
| `email` | Directement identifiante | Oui, pour les échanges par courriel ou la newsletter | Limiter l’usage à la finalité prévue. Vérifier le choix newsletter avant chaque envoi. |
| `telephone` | Directement identifiante | Seulement si un rappel est demandé | Rendre le champ facultatif et éviter toute copie dans les commentaires. |
| `date_naissance` | Indirectement identifiante | La date exacte est inutile pour les statistiques | Contrôler l’âge (moins de 15 ans) et calculer la tranche d’âge, puis supprimer la date exacte. Bloquer les envois aux moins de 15 ans en l’absence d’autorisation vérifiée. |
| `adresse` | Indirectement identifiante | Seulement pour un envoi ou une prestation à domicile | En l’absence de besoin établi, supprimer le numéro et la voie. |
| `code_postal` | Indirectement identifiante | Seulement si une analyse géographique est justifiée | Utiliser le département pour les statistiques et regrouper les zones à faible effectif. |
| `ville` | Indirectement identifiante | Non si le département suffit | Écarter la commune des analyses et la conserver seulement pour un besoin postal établi. |
| `date_creation` | Indirectement identifiante | Utile pour mesurer l’ancienneté de la relation | Conserver le mois si cette précision suffit. Ne pas l’utiliser comme date du dernier contact. |
| `date_dernier_achat` | Indirectement identifiante | Oui, pour le suivi des achats | Vérifier les 7 fiches avec une date d’achat malgré un compteur nul avant toute correction. |
| `date_dernier_contact` | Indirectement identifiante | Oui, pour calculer la durée de conservation | Retenir uniquement les contacts venant de la personne. Après trois ans, retirer la fiche nominative et ne garder que des statistiques anonymes. |
| `nb_achats` | Indirectement identifiante | Oui, pour distinguer clients et prospects | Conserver le compteur pour le suivi et utiliser des classes de fréquence dans les statistiques. |
| `montant_total_eur` | Indirectement identifiante, information financière individuelle | Un total individuel précis est inutile pour les statistiques globales | Agréger les montants et éviter les groupes permettant d’isoler un client. |
| `consentement_newsletter` | Indirectement identifiante | Oui, pour contrôler les envois | Traiter les 136 valeurs absentes comme des refus d’envoi. Prévoir la date et la source du choix pour en garder la preuve. |
| `canal_acquisition` | Indirectement identifiante | Le lien nominatif est inutile pour comparer les canaux | Compter les fiches par canal puis conserver les totaux agrégés. |
| `commentaire_conseiller` | Directement identifiante (coordonnées), hautement personnelle (IBAN), sensible (santé, appartenance syndicale) et jugements subjectifs sur la personne (interdits par la règle de la PME) | Seules les notes factuelles utiles au suivi sont nécessaires | Retirer les coordonnées en double ou de tiers, les IBAN, les mentions sensibles et les jugements. Faire relire les cas ambigus. |

### Table utilisateurs

| Colonne | Catégorie | Nécessaire pour l’usage prévu ? | Proposition |
|---|---|---|---|
| `id_utilisateur` | Indirectement identifiante | Oui, pour relier les événements au compte | Utiliser la clé interne dans le journal et limiter l’accès à la correspondance avec l’e-mail. |
| `email` | Directement identifiante | Oui, pour rapprocher l’identité Google du compte local | Conserver une adresse unique par compte. Un succès historique ne suffit pas à établir un droit d’accès actuel. Fait : le droit d’accès vient de la liste `rgpd/donnees/utilisateurs.csv`, tenue par l’administrateur et contrôlée à chaque connexion. Les 5 comptes de l’équipe y figurent et sont chargés dans la table (`id_utilisateur` 9 à 13), leurs connexions sont donc rattachées. |

### Table journal_connexions

| Colonne | Catégorie | Nécessaire pour l’usage prévu ? | Proposition |
|---|---|---|---|
| `id_evenement` | Indirectement identifiante | Oui, pour retrouver une tentative lors d’un contrôle | Conserver une référence unique pendant la durée du journal, fixée à un an. |
| `horodatage` | Indirectement identifiante | Oui, pour reconstituer une séquence de tentatives et purger le journal | Conserver la précision à la seconde. Fait : les événements de l’application sont horodatés à l’heure de Paris (`Europe/Paris` dans `rgpd/journal.py`), comme le CSV. |
| `identifiant_saisi` | Directement identifiante (e-mail), hautement personnelle (mots de passe dans le CSV). Certains essais génériques ne désignent personne à eux seuls | Le rattachement au compte suffit pour les accès connus. Les secrets sont inutiles | Les 12 saisies confidentielles sont masquées par la procédure P5, lancée juste après le chargement. Amélioration à venir : aujourd’hui, `rgpd/journal.py` enregistre encore l’e-mail Google à chaque connexion. Pour les nouveaux événements, ne plus recopier l’e-mail quand la clé `id_utilisateur` suffit et limiter les identifiants inconnus à un marqueur. |
| `adresse_ip` | Indirectement identifiante | Seulement si la recherche d’un incident le justifie | Limiter l’accès aux traces historiques et maintenir la valeur NULL pour les événements Streamlit. |
| `resultat` | Indirectement identifiante | Oui, pour distinguer les succès des échecs. Les échecs chez Google ne sont pas visibles dans Streamlit | Conserver les résultats observés. Signaler dans le registre que l’application enregistre les succès et les refus du contrôle des habilitations (`echec`), mais pas les échecs de saisie chez Google. |
| `navigateur` | Indirectement identifiante pour les détails techniques du CSV. La constante « application » est non personnelle isolément | La version détaillée est inutile pour le suivi courant | Réduire la précision des traces historiques et conserver uniquement la source pour les nouvelles sessions. |
| `id_utilisateur` | Indirectement identifiante | Oui, si le compte est connu | Conserver la clé étrangère facultative. Laisser NULL pour un compte inconnu ou supprimé. |

### Les trois colonnes les plus risquées

1. **`clients.commentaire_conseiller`** mêle des informations de santé, des mentions syndicales, des données bancaires et des coordonnées de tiers. Le texte libre rend les omissions possibles lors du tri automatique.
2. **`journal_connexions.identifiant_saisi`** contient dans le CSV 12 saisies susceptibles de compromettre des comptes. Elles restent en clair dans SQLite entre le chargement et le tri : P5 doit donc être lancée juste après chaque chargement. Le masquage laisse en outre le fichier source inchangé.
3. **`clients.date_naissance`** facilite la réidentification par croisement avec la commune. Parmi les 12 personnes de moins de 15 ans au 14 décembre 2026, 5 ont un « oui » à la newsletter. Ce seul indicateur ne permet pas de vérifier une autorisation parentale.

---

<a id="liste"></a>
## 2. Liste des traitements (étape 8)

> Un traitement = un usage avec un but. Pensez à la base **et** à l'application.

- T1 : **Gestion de la relation client.** Suivre les achats, les demandes et les échanges des clients et prospects avec les conseillers. Où : table `clients` (CRM). Base légale : contrat (clients), intérêt légitime (prospects).
- T2 : **Envoi de la newsletter.** Informer par e-mail les clients et prospects qui l'ont accepté. Où : `email` et `consentement_newsletter` de la table `clients`. Base légale : consentement (un consentement vide vaut non ; pas de consentement seul avant 15 ans).
- T3 : **Statistiques de la direction.** Analyser l'activité (tranches d'âge, canaux d'acquisition, montants, anciens clients) sans viser une personne. Où : table d'analyse pseudonymisée (P6) et statistiques anonymes après la durée de conservation (P4). Base légale : intérêt légitime.
- T4 : **Gestion des accès à l'application.** Authentifier les salariés qui consultent le tableau de bord Streamlit et n'ouvrir l'application qu'aux comptes habilités. Où : connexion Google (`st.login` dans `app.py`), liste des habilitations `rgpd/donnees/utilisateurs.csv` contrôlée par `est_autorise()` de `rgpd/journal.py`, et table `utilisateurs`. Base légale : intérêt légitime (réserver l'accès aux personnes autorisées) et obligation de sécurité (art. 32 du RGPD).
- T5 : **Journalisation des connexions.** Garder la trace des tentatives de connexion pour détecter les intrusions et enquêter sur un incident. Où : table `journal_connexions`, alimentée par le CSV et par `rgpd/journal.py`. Base légale : obligation de sécurité (art. 32 du RGPD) et intérêt légitime. Conservation : 1 an.

---

<a id="fiches"></a>
## 3. Fiches du registre (étape 9)

> Une fiche par traitement. Chaque membre rédige au moins une fiche seul et la signe.

### Fiche T1 · Gestion de la relation client

**Rédigée par :** Amaury

- Responsable du traitement et contact : la PME, représentée par sa direction. Contact : référent données personnelles de la PME (à désigner, avec une adresse dédiée).
- Finalité (en une phrase) : suivre la relation commerciale avec chaque client et prospect (achats, demandes, échanges avec les conseillers) dans le CRM.
- Base légale, et pourquoi celle-ci :
    - clients : exécution du contrat (art. 6.1.b du RGPD), car les données servent à traiter leurs achats et à les suivre ;
    - prospects (`nb_achats = 0`, 180 fiches) : intérêt légitime (art. 6.1.f), car ils ont eux-mêmes pris contact avec la PME (demande de devis, appel entrant) et peuvent s'attendre à être recontactés sur ce sujet.
    - Le consentement n'est pas la bonne base ici : il ne concerne que la newsletter, qui est un traitement distinct.
- Personnes concernées : clients (1 065 fiches) et prospects (180 fiches), soit 1 245 fiches. Parmi elles, 12 mineurs de moins de 15 ans.
- Catégories de données (signalez les données sensibles) :
    - identité : civilité, nom, prénom, date de naissance ;
    - coordonnées : e-mail, téléphone, adresse, code postal, ville ;
    - vie commerciale : dates de création, de dernier achat et de dernier contact, nombre d'achats, montant total, canal d'acquisition ;
    - commentaires des conseillers.
    - **Données sensibles présentes à tort** dans les commentaires : santé (arrêt maladie CLI00081, grossesse CLI00008, CLI00040, CLI00109) et appartenance syndicale (CLI00070). Elles sont interdites par l'article 9 et seront supprimées par la procédure P3, de même que les IBAN (CLI00021, CLI00063), données hautement personnelles.
- Destinataires (qui y accède) : les conseillers commerciaux, pour le suivi de leurs clients ; la direction, uniquement par des statistiques agrégées (traitement distinct). Aucune transmission à un tiers.
- Hébergement et transferts hors UE (vérifié comment ?) : le CRM est chargé dans une base SQLite locale (`rgpd/donnees/projet.db`), sur le poste de travail. La base et le CSV source sont exclus du dépôt public (vérifié avec `git check-ignore`, règles `*.db` et `*.csv`). La base du tableau de bord (DuckDB, synchronisée vers Snowflake) ne contient aucune table clients. Pas de transfert hors UE pour ce traitement tant que le CRM reste local.
- Durée de conservation et point de départ : 3 ans à compter du dernier contact émanant de la personne (`date_dernier_contact`), règle fixée par la PME. Au 14/12/2026, 369 fiches dépassent cette durée, dont 103 prospects.
- Ce qui se passe à la fin de la durée : plus aucune donnée identifiante ne reste dans la base (procédure P4). Seules des statistiques globales, anonymes, sont conservées pour la direction.
- Mesures de sécurité :
    - base et fichiers sources hors du dépôt Git public (`.gitignore`) ;
    - secrets (sel de pseudonymisation) dans `.env`, jamais dans le code ;
    - nettoyage des commentaires (P3), suppression des doublons (P1) et minimisation (P2) ;
    - table d'analyse pseudonymisée pour l'application, sans nom, e-mail ni téléphone (P6) ;
    - accès à l'application protégé par l'authentification Google, réservé aux comptes de la liste des habilitations et journalisé.

### Fiche T2 · …

**Rédigée par :** …

- Responsable du traitement et contact : …
- Finalité (en une phrase) : …
- Base légale, et pourquoi celle-ci : …
- Personnes concernées : …
- Catégories de données (signalez les données sensibles) : …
- Destinataires (qui y accède) : …
- Hébergement et transferts hors UE (vérifié comment ?) : …
- Durée de conservation et point de départ : …
- Ce qui se passe à la fin de la durée : …
- Mesures de sécurité : …

### Fiche T3 · …

**Rédigée par :** …

- Responsable du traitement et contact : …
- Finalité (en une phrase) : …
- Base légale, et pourquoi celle-ci : …
- Personnes concernées : …
- Catégories de données (signalez les données sensibles) : …
- Destinataires (qui y accède) : …
- Hébergement et transferts hors UE (vérifié comment ?) : …
- Durée de conservation et point de départ : …
- Ce qui se passe à la fin de la durée : …
- Mesures de sécurité : …

### Fiche T4 · …

**Rédigée par :** …

- Responsable du traitement et contact : …
- Finalité (en une phrase) : …
- Base légale, et pourquoi celle-ci : …
- Personnes concernées : …
- Catégories de données (signalez les données sensibles) : …
- Destinataires (qui y accède) : …
- Hébergement et transferts hors UE (vérifié comment ?) : …
- Durée de conservation et point de départ : …
- Ce qui se passe à la fin de la durée : …
- Mesures de sécurité : …

---

## 4. Relecture croisée interne (étape 10)

- … a relu la fiche … · question posée : …
- … a relu la fiche … · question posée : …
- … a relu la fiche … · question posée : …
