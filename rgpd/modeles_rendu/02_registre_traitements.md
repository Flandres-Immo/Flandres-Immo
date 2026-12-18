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
| `rôle_utilisateur` | Non personnel | Oui, pour déterminer le rôle de l'utilisateur quand il se connecte à l'application | Néant. |
| `email` | Directement identifiante | Oui, pour rapprocher l’identité Google du compte local | Conserver une adresse unique par compte. Un succès historique ne suffit pas à établir un droit d’accès actuel. Fait : le droit d’accès vient de la liste `rgpd/donnees/utilisateurs.csv`, tenue par l’administrateur et contrôlée à chaque connexion.|

### Table journal_connexions

| Colonne | Catégorie | Nécessaire pour l’usage prévu ? | Proposition |
|---|---|---|---|
| `id_evenement` | Indirectement identifiante | Oui, pour retrouver une tentative lors d’un contrôle | Conserver une référence unique pendant la durée du journal, fixée à un an. |
| `horodatage` | Indirectement identifiante | Oui, pour reconstituer une séquence de tentatives et purger le journal | Conserver la précision à la seconde. Fait : les événements de l’application sont horodatés à l’heure de Paris (`Europe/Paris` dans `rgpd/journal.py`), comme le CSV. |
| `identifiant_saisi` | Directement identifiante (e-mail), hautement personnelle (mots de passe dans le CSV). Certains essais génériques ne désignent personne à eux seuls | Le rattachement au compte suffit pour les accès connus. Les secrets sont inutiles | Les 12 saisies confidentielles sont masquées par la procédure P5, lancée juste après le chargement. Amélioration à venir : aujourd’hui, `rgpd/journal.py` enregistre encore l’e-mail Google à chaque connexion.|
| `adresse_ip` | Indirectement identifiante | Seulement si la recherche d’un incident le justifie | Limiter l’accès aux traces historiques et maintenir la valeur NULL pour les événements Streamlit. |
| `resultat` | Indirectement identifiante | Oui, pour distinguer les succès des échecs. Les échecs chez Google ne sont pas visibles dans Streamlit | Conserver les résultats observés. Signaler dans le registre que l’application enregistre les succès et les refus du contrôle des habilitations (`echec`), mais pas les échecs de saisie chez Google. |
| `navigateur` | Indirectement identifiante pour les détails techniques du CSV. La constante « application » est non personnelle isolément | La version détaillée est inutile pour le suivi courant | Réduire la précision des traces historiques et conserver uniquement la source pour les nouvelles sessions. |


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

### Fiche T2 · Envoi de la newsletter

**Rédigée par :** Franck

- Responsable du traitement et contact : la PME, représentée par sa direction. Contact : référent données personnelles de la PME (à désigner, avec une adresse dédiée).
- Finalité (en une phrase) : informer par e-mail de l'actualité de la PME les clients et prospects qui ont accepté de recevoir la newsletter.
- Base légale, et pourquoi celle-ci :
    - consentement (art. 6.1.a du RGPD), car la personne choisit elle-même de recevoir la newsletter et peut retirer ce choix à tout moment (art. 7) ;
    - un choix vide vaut refus : aucun envoi sans « oui » explicite ;
    - avant 15 ans, le « oui » du mineur seul ne suffit pas : il faut aussi l'accord du titulaire de l'autorité parentale (art. 8 du RGPD et art. 45 de la loi Informatique et Libertés). Le fichier ne contient aucune preuve d'un tel accord, donc ces « oui » sont passés à « non » (procédure P2).
- Personnes concernées : clients et prospects ayant répondu « oui ». Dans le CRM brut : 691 « oui », 418 « non » et 136 choix vides sur 1 245 fiches ; 5 « oui » concernent des moins de 15 ans.
- Catégories de données (signalez les données sensibles) :
    - adresse e-mail ;
    - choix newsletter (`consentement_newsletter`) ;
    - date de naissance, uniquement pour contrôler l'âge (remplacée par la tranche d'âge par P2) ;
    - aucune donnée sensible.
- Destinataires (qui y accède) : la personne chargée des campagnes à la PME. L'outil d'envoi n'est pas identifié dans le projet : s'il s'agit d'un prestataire, il devient sous-traitant et doit être inscrit ici avec son contrat (art. 28).
- Hébergement et transferts hors UE (vérifié comment ?) : les adresses et les choix sont dans la base SQLite locale (`rgpd/donnees/projet.db`), exclue du dépôt Git (vérifié avec `git check-ignore`). Aucun envoi n'est fait depuis l'application. Le lieu d'hébergement de l'outil d'envoi reste à vérifier avant la première campagne.
- Durée de conservation et point de départ : jusqu'au retrait du consentement, et au plus tard 3 ans après le dernier contact émanant de la personne (même règle que T1). Au 14/12/2026, 216 des 691 « oui » dépassent ce délai et ne doivent plus recevoir la newsletter.
- Ce qui se passe à la fin de la durée : la fiche est supprimée par la procédure P4 avec le reste des données du client. En cas de désabonnement, le choix passe à « non » et l'adresse n'est plus utilisée pour la newsletter.
- Mesures de sécurité :
    - choix vides et « oui » des moins de 15 ans passés à « non » par P2 (132 fiches corrigées lors du test du 16/12) ;
    - lien de désabonnement dans chaque envoi et prise en compte des retraits ;
    - liste des destinataires contrôlée avant chaque envoi (âge, délai de 3 ans, doublons) ;
    - à prévoir : conserver la date et la source de chaque consentement pour pouvoir en apporter la preuve.

### Fiche T3 · Statistiques de la direction

**Rédigée par :** Taïma

- Responsable du traitement et contact : la PME, représentée par sa direction. Contact : référent données personnelles de la PME (à désigner, avec une adresse dédiée).
- Finalité (en une phrase) : analyser l'activité commerciale (tranches d'âge, canaux d'acquisition, nombre d'achats, montants) sans viser une personne en particulier.
- Base légale, et pourquoi celle-ci : intérêt légitime (art. 6.1.f du RGPD), car la PME a besoin de piloter son activité et l'atteinte aux personnes est faible : la table d'analyse ne contient ni nom, ni e-mail, ni téléphone, et l'application n'affiche que des totaux par groupe.
- Personnes concernées : clients et prospects encore présents dans le CRM après le tri (842 fiches lors du test du 16/12) ; les fiches supprimées par P4 ne comptent plus que dans un total anonyme.
- Catégories de données (signalez les données sensibles) :
    - table `clients_analyse` (P6) : pseudonyme `pseudo_client`, tranche d'âge, canal d'acquisition, nombre d'achats, montant total ;
    - table `clients_inactifs_stats` (P4) : un seul total anonyme (effectif, nombre d'achats, montant) ;
    - aucune donnée sensible. Les commentaires des conseillers ne sont pas copiés.
    - **`clients_analyse` n'est pas anonyme** : tant que le sel `SEL_PSEUDO` et la table `clients` existent, le pseudonyme peut être recalculé à partir d'un e-mail connu. La table reste une donnée personnelle (art. 4.5 et considérant 26 du RGPD).
- Destinataires (qui y accède) : la direction et les salariés habilités à l'application, par l'onglet « Clients » (`vues/clients.py`), qui n'affiche que des totaux par tranche d'âge et par canal. Personne ne consulte les lignes une à une.
- Hébergement et transferts hors UE (vérifié comment ?) : les deux tables sont dans la base SQLite locale (`rgpd/donnees/projet.db`), exclue du dépôt Git (vérifié avec `git check-ignore`). L'application déployée sur Streamlit Community Cloud, hébergée aux États-Unis, ne reçoit pas cette base : l'onglet « Clients » y affiche « Synthèse indisponible » (vérifié dans `vues/clients.py`). Pas de transfert hors UE tant que la base reste locale. Les données immobilières de Snowflake et DuckDB ne contiennent aucune donnée client.
- Durée de conservation et point de départ : `clients_analyse` est recréée à chaque passage du tri. Une fiche en sort dès qu'elle est supprimée du CRM, donc au plus tard 3 ans après le dernier contact (même règle que T1). Le total anonyme de P4 n'a pas de durée limitée, car il ne permet plus d'identifier personne.
- Ce qui se passe à la fin de la durée : la ligne pseudonymisée disparaît au tri suivant. Seul le total anonyme reste.
- Mesures de sécurité :
    - pseudonyme HMAC-SHA256 calculé avec un secret rangé dans `.env` ou `st.secrets`, jamais dans le dépôt Git ; sans secret, le script s'arrête sans rien modifier ;
    - aucune colonne directement identifiante dans `clients_analyse` (vérifié par `verifier_tri.py`) ;
    - lecture seule de la base par l'application et affichage limité à deux répartitions séparées, pour éviter les croisements trop fins ;
    - accès à l'application réservé aux comptes habilités (T4) et journalisé (T5).

### Fiche T4 · Gestion des accès à l'application

**Rédigée par :** Hassan

- Responsable du traitement et contact : la PME, représentée par sa direction. Contact : référent données personnelles de la PME (à désigner, avec une adresse dédiée) ; l'administrateur de l'application tient la liste des habilitations.
- Finalité (en une phrase) : authentifier les salariés qui se connectent au tableau de bord Streamlit et n'ouvrir l'application qu'aux comptes habilités.
- Base légale, et pourquoi celle-ci :
    - intérêt légitime (art. 6.1.f du RGPD), car la PME doit réserver ses données aux personnes autorisées, et les salariés s'attendent à devoir s'identifier pour accéder à un outil de travail ;
    - obligation de sécurité (art. 32 du RGPD), qui impose de contrôler les accès.
- Personnes concernées : les salariés habilités, soit les 5 comptes de l'équipe inscrits dans `rgpd/donnees/utilisateurs.csv`, et toute personne qui tente de se connecter avec un compte Google.
- Catégories de données (signalez les données sensibles) :
    - adresse e-mail du compte Google ;
    - nom affiché par Google (visible dans la barre latérale, non enregistré) ;
    - rôle dans l'application (`role_utilisateur` : User, Manager ou Admin) ;
    - aucun mot de passe : il est saisi chez Google et n'est jamais reçu par l'application ;
    - aucune donnée sensible.
- Destinataires (qui y accède) : l'administrateur de l'application, qui tient la liste des habilitations ; Google, qui fournit l'authentification.
- Hébergement et transferts hors UE (vérifié comment ?) :
    - la liste des habilitations et la table `utilisateurs` sont sur le poste local, exclues du dépôt Git (vérifié avec `git check-ignore`) ;
    - l'authentification passe par Google, et l'application en ligne est hébergée par Streamlit Community Cloud aux États-Unis (documentation de Streamlit, voir la note 04) : l'e-mail du salarié est donc transféré hors UE ;
    - à vérifier : la certification de Google et de Streamlit dans la liste officielle UE–États-Unis (Data Privacy Framework), ou à défaut des clauses contractuelles types ;
    - la liste `utilisateurs.csv` n'est pas versionnée : sur l'application en ligne, elle reste à déployer par un moyen sûr (par exemple `st.secrets`), sinon tous les accès sont refusés.
- Durée de conservation et point de départ : tant que le salarié est habilité, à compter de son inscription dans la liste. Les traces de connexion relèvent de T5 (1 an).
- Ce qui se passe à la fin de la durée : au départ du salarié ou à la fin de son habilitation, l'administrateur retire son adresse de `utilisateurs.csv`. Le fichier est relu à chaque connexion, donc le refus s'applique sans redémarrer l'application.
- Mesures de sécurité :
    - authentification déléguée à Google, sans mot de passe stocké par la PME ;
    - contrôle de la liste à chaque connexion par `est_autorise()` (`rgpd/journal.py`) ; en l'absence de liste ou en cas d'erreur de lecture, l'accès est refusé ;
    - succès et refus enregistrés dans le journal des connexions (T5) ;
    - paramètres d'authentification fournis par le responsable du projet, hors du dépôt Git.



### Fiche T5 · Journalisation des connexions et sécurité du système d'information

**Rédigée par :** Hassan

- **Responsable du traitement et contact :** la PME Flandres-Immo, représentée par sa direction. Contact : référent données personnelles de la PME (à désigner, avec une adresse dédiée).
- **Finalité (en une phrase) :** Enregistrer et analyser les tentatives de connexion réussies et échouées à l'application afin d'assurer la traçabilité des accès et détecter les tentatives d'intrusion ou d'usurpation de compte.
- **Base légale, et pourquoi celle-ci :** **Intérêt légitime de la PME (art. 6.1.f RGPD)** à assurer la sécurité de son système d'information et prévenir les accès non autorisés, en lien direct avec l'obligation de sécurité prévue à l'**article 32 du RGPD** (et recommandation CNIL n° 2021-122 relative à la journalisation).
- **Personnes concernées :** Utilisateurs autorisés de l'application (les 5 comptes de l'équipe inscrits dans `rgpd/donnees/utilisateurs.csv` et chargés dans la table `utilisateurs`) ainsi que toute personne ou système tiers effectuant une tentative de connexion : dans le CSV historique, identifiants inconnus et sondes automatisées (ex. `python-requests/2.32`) ; dans l'application, tout compte Google qui se connecte.
- **Catégories de données (signalez les données sensibles) :** Identifiant d'événement (`id_evenement`), `horodatage` (heure de Paris), `identifiant_saisi`, `adresse_ip`, `resultat` (`succes`/`echec`), `navigateur`. Dans le CSV historique, `adresse_ip` et `navigateur` (`User-Agent`) sont renseignés ; pour les connexions enregistrées par l'application, `identifiant_saisi` est l'e-mail Google, `adresse_ip` reste `NULL` et `navigateur` vaut seulement « application ». **Aucune donnée sensible (art. 9)**, mais **anomalie identifiée dans l'historique CSV** : **12 saisies potentiellement confidentielles** dans `identifiant_saisi` (le CSV ne permet pas de prouver qu'il s'agit de mots de passe valides). **P5** en supprime 9, trop anciennes, et masque les 3 restantes par `[masqué]`.
- **Destinataires (qui y accède) :** l'administrateur de l'application et le référent données personnelles. La restriction de l'accès en lecture au journal reste à mettre en place. **Interdiction stricte de détournement de finalité** (les journaux ne doivent pas servir à surveiller le temps de travail des salariés).
- **Hébergement et transferts hors UE (vérifié comment ?) :** Table `journal_connexions` dans la base **SQLite locale** `rgpd/donnees/projet.db`, sur le poste de travail, exclue du dépôt Git (vérifié avec `git check-ignore`, règle `*.db`) ; les écritures sont faites par `journaliser()` dans `rgpd/journal.py`. Sur Streamlit Community Cloud, hébergé aux États-Unis, la base n'est pas déployée et `journaliser()` n'écrit rien : le journal ne quitte pas le poste local. En revanche, l'e-mail utilisé pour se connecter transite par Google et par Streamlit hors UE (voir la fiche T4 et la note 04). *(Limite documentée : en cas de déploiement en ligne du journal, prévoir une base hébergée dans l'UE pour garantir la persistance des journaux lors des redéploiements.)*
- **Durée de conservation et point de départ :** **1 an glissant** à compter de la date de l'événement (`horodatage`), selon la règle fixée par la PME. *(Point analysé en veille, étape 15 : la recommandation CNIL n° 2021-122 préconise une durée de **6 mois à 1 an** ; la note `04_note_veille.md` conclut que l'année retenue se situe dans cette fourchette et permet d'examiner les incidents signalés tardivement.)*
- **Ce qui se passe à la fin de la durée :** Exécution de la procédure **P5** : **suppression définitive** de tous les événements antérieurs à `date_ref - 1 an` (**1 950 lignes** purgées au 14/12/2026) et masquage par `[masqué]` des saisies restantes qui ne sont pas des adresses e-mail (3 au 14/12/2026).
- **Mesures de sécurité :** Aucun mot de passe ni jeton OAuth jamais enregistré par `rgpd/journal.py` (le mot de passe est saisi chez Google), contrainte SQL `CHECK (resultat IN ('succes', 'echec'))`, garde `st.session_state` dans `app.py` évitant la saturation des logs sur les reruns Streamlit, erreur d'écriture tracée sans bloquer l'application, purge et masquage par P5 à chaque exécution du tri, tracés dans `journal_tri` ; planification quotidienne préparée par `planifier_tri.py`.


---

## 4. Relecture croisée interne (étape 10)

- Franck a relu la fiche T1 · question posée : parmi les 369 fiches anciennes, 266 comptent au moins un achat ; comment vérifier qu'aucun contrat ou mandat n'est encore en cours avant que P4 ne les supprime ?
- Taïma a relu la fiche T2 · question posée : quel outil envoie la newsletter, où est-il hébergé, et comment prouver la date et la source de chaque « oui » si une personne conteste son inscription ?
- Hassan a relu la fiche T3 · question posée : l'onglet « Clients » affiche des totaux par tranche d'âge et par canal ; faut-il fixer un effectif minimal par groupe pour qu'un petit groupe ne permette pas de reconnaître un client ?
- Amaury a relu la fiche T4 · question posée : comment la liste des habilitations sera-t-elle fournie à l'application en ligne sans publier les adresses dans Git, et qui retire l'accès le jour du départ d'un salarié ?
