# 03 · Procédures de tri RGPD

**Groupe : Taima, Amaury, Hassan, Franck**<br>
**Membres : Franck**<br>
**À remplir : mercredi 16 (étape 11) et jeudi 17 (étapes 13 et 14)**

> Remplissez dans l'ordre. Remplacez chaque `…` par votre réponse.

---

<a id="procedures"></a>
## 1. Les procédures (étape 11)

> Règle appliquée : supprimer / masquer / anonymiser / pseudonymiser / modifier. Soyez précis : quelles colonnes, quelles lignes.

### P1 · Doublons

**Codée par :** Taima
- Ce que la procédure détecte : `Les doublons dans la base clients`
- Critère utilisé pour dire « même personne » : `adresse mail`
- Pourquoi pas le nom et le prénom : `Parce qu'il peut y avoir des homonymes`
- Quelle fiche on garde, et pourquoi : `On conserve la fiche ayant le nombre d'achats le plus important et en cas d'égalité la fiche ayant un "commentaire conseillé" renseigné et en cas d'égalité la fiche la plus récente`
- Règle appliquée : `La règle appliquée ligne précédente`
- Justification RGPD : `On ne conserve pas inutilement des données en double`
- Automatique ou manuelle : `Automatique`
- Fréquence : `Tous les jours`
- Fonction du script : `p1_doublons`

### P2 · Minimisation

**Codée par :** Amaury
- Ce que la procédure détecte : `Les dates de naissance`
- Tranches d'âge choisies : `0-14, 15-17, 18-24, 25-34, 35-49, 50-64 et 65-199 ans`
- Règle appliquée à la date de naissance : `Calculer l'âge à la date de référence, remplir tranche_age puis supprimer la colonne date_naissance.`
- Règle appliquée aux consentements : `Passer à « non » les consentements vides et ceux des moins de 15 ans qui ne sont pas déjà « non ».`
- Justification RGPD : `Minimiser les données en ne gardant qu'une tranche d'âge utile aux analyses, et ne pas considérer comme valable le consentement newsletter d'un moins de 15 ans.`
- Automatique ou manuelle : `Automatique`
- Fréquence : `À chaque import de données et à chaque exécution du script de tri.`
- Fonction du script : `p2_minimisation`

### P3 · Commentaires

**Codée par :** Hassan
- Ce qui est masqué (et le motif utilisé) : `Les IBAN, adresses e-mail et numéros de téléphone sont remplacés par [IBAN_REMPLACE], [EMAIL_REMPLACE] et [TEL_REMPLACE], détectés par des expressions régulières.`
- Ce qui est supprimé (et la liste de mots utilisée) : `Le commentaire entier est vidé s'il contient un terme sensible (diabétique, enceinte, arrêt maladie, malvoyante, chimiothérapie, délégué syndical, militant écologiste, pratiquant, shabbat, ramadan) ou un jugement excessif (énervant, pénible, mauvais payeur, se méfier, radin, ne vaut pas la peine, très désagréable, à éviter).`
- Pourquoi masquer dans un cas et supprimer dans l'autre : `On peut retirer une coordonnée ou un IBAN tout en gardant le reste du commentaire utile. Si le texte révèle une donnée sensible ou contient un jugement, le script vide le commentaire entier pour éviter d'en conserver une partie problématique.`
- Justification RGPD : `Éviter de conserver dans les commentaires des données sensibles, des coordonnées en double, des données bancaires ou des jugements sur les personnes.`
- Automatique ou manuelle : `Automatique ; les commentaires non détectés correctement doivent aussi être contrôlés manuellement.`
- Fréquence : `À chaque import de données et à chaque exécution du script de tri.`
- Fonction du script : `p3_commentaires`

### P4 · Clients et prospects inactifs

**Codée par :** Franck
- Colonne de date utilisée, et pourquoi celle-ci : `date_dernier_contact, car la règle de la PME compte depuis le dernier contact émanant du client ou du prospect.`
- Date limite calculée pour le 14/12/2026 : `14/12/2023 (3 ans avant la date de référence) ; le script supprime les lignes dont date_dernier_contact est antérieure à cette date.`
- Ce qui est supprimé : `La fiche du client ou du prospect inactif dans la table clients, donc ses données identifiantes et les autres données de sa fiche.`
- Ce qui est conservé, sous quelle forme : `Dans clients_inactifs_anonymes : tranche_age, nb_achats, montant_total_eur et canal_acquisition, sans nom, coordonnées ni identifiant client.`
- Pourquoi ce qui est conservé est réellement anonyme : `Le script retire les identifiants directs, mais cela ne suffit pas à garantir l'anonymat : la combinaison de ces attributs ou un montant rare pourrait permettre une ré-identification. Il faut vérifier le risque de recoupement et agréger ou supprimer les valeurs trop rares si nécessaire.`
- Justification RGPD : `Respecter la durée de conservation fixée à 3 ans après le dernier contact tout en préservant, si elles sont réellement anonymes, des statistiques globales.`
- Automatique ou manuelle : `Automatique ; vérifier manuellement que les statistiques conservées ne permettent pas de ré-identifier une personne.`
- Fréquence : `À chaque exécution du script de tri, avec la date de référence prévue.`
- Fonction du script : `p4_inactifs`

### P5 · Journal des connexions

**Codée par :** Taima
- Ce qui est supprimé : `Les événements dont horodatage est antérieur au 14/12/2025 (un an avant la date de référence du 14/12/2026).`
- Ce qui est masqué, et comment vous le détectez : `Dans identifiant_saisi, toute valeur non vide qui ne correspond pas entièrement à une adresse e-mail est remplacée par [IDENTIFIANT_MASQUE].`
- Ce qui est conservé malgré tout, et pourquoi (sécurité) : `Les événements récents gardent leurs autres champs (par exemple horodatage, résultat, navigateur et adresse IP si présente) pour permettre le suivi de la sécurité. Attention : les identifiants au format e-mail ne sont pas masqués par le script et restent des données personnelles.`
- Justification RGPD : `Limiter la conservation des journaux à un an et masquer les identifiants saisis qui ne sont pas des adresses e-mail, tout en conservant les éléments nécessaires à la sécurité.`
- Automatique ou manuelle : `Automatique ; vérifier que la conservation des champs restants, notamment adresse IP et identifiant e-mail, est nécessaire et limitée.`
- Fréquence : `À chaque exécution du script de tri, avec la date de référence prévue.`
- Fonction du script : `p5_journal`

### P6 · Table d'analyse pseudonymisée

**Codée par :** Amaury
- Colonnes gardées : `email_pseudonyme, tranche_age, nb_achats, montant_total_eur, canal_acquisition et consentement_newsletter.`
- Colonnes retirées : `La colonne email en clair est retirée après calcul du pseudonyme ; les autres données client non sélectionnées ne sont pas copiées dans cette table.`
- Méthode de pseudonymisation : `Normaliser l'e-mail (espaces retirés, minuscules), calculer un HMAC-SHA256 avec le secret, puis ne conserver que les 16 premiers caractères hexadécimaux.`
- Où est rangé le secret : `Dans la variable d'environnement SEL_PSEUDO ou un stockage de secrets prévu à cet effet (.env non versionné / st.secrets), jamais dans le dépôt Git.`
- Cette table est-elle anonyme ? Pourquoi : `Non, elle est pseudonymisée : le secret permet de recalculer le pseudonyme d'un e-mail connu et de relier les lignes. Elle reste donc une donnée personnelle et doit avoir des accès restreints.`
- Quelle page de l'application lit cette table : `Le script indique qu'elle est lue par l'application, mais ne précise pas quelle page ; identifier la page effectivement concernée dans l'application.`
- Fréquence : `À chaque exécution du script de tri ; la table est recréée à partir des données clients.`
- Fonction du script : `p6_pseudonymisation`

---

<a id="preuves"></a>
## 2. Preuves (étape 13)

Commande exécutée : `py rgpd/scripts/tri_rgpd.py --base rgpd/SQL/franck_DB.db --date "$(date +%Y-%m-%d)"`

Sortie du premier passage (copiez-la) :

```
Tri RGPD au 2026-12-17 sur rgpd/SQL/franck_DB.db
  P1 doublons supprimés                                 45 ligne(s)
  P2 dates de naissance remplacées                    1200 ligne(s)
  P2 consentements invalides retirés                   132 ligne(s)
  P3 commentaires vidés                                 54 ligne(s)
  P3 commentaires masqués                              176 ligne(s)
  P4 clients inactifs anonymisés                       358 ligne(s)
  P5 événements trop anciens supprimés                1960 ligne(s)
  P5 saisies masquées                                   24 ligne(s)
  P6 table clients_analyse recréée                     842 ligne(s)
```

Sortie du second passage (copiez-la) :

```
Tri RGPD au 2026-12-17 sur rgpd/SQL/franck_DB.db
  P1 doublons supprimés                                  0 ligne(s)
  P2 date de naissance déjà remplacée                    0 ligne(s)
  P3 commentaires vidés                                  0 ligne(s)
  P3 commentaires masqués                                0 ligne(s)
  P4 clients inactifs anonymisés                         0 ligne(s)
  P5 événements trop anciens supprimés                   0 ligne(s)
  P5 saisies masquées                                    0 ligne(s)
  P6 table clients_analyse recréée                     842 ligne(s)
```

Contrôle par procédure (avant → après, échantillon vérifié, faux positifs, oublis) :

- **P1** · avant : 1245 · après : 1200 · échantillon : 10 paires de fiches clients ont été contrôlées. La fiche conservée est celle qui possède le plus grand nombre d'achats. En cas d'égalité, on privilégie celle qui contient un commentaire conseiller renseigné. Si l'égalité persiste, on conserve celle dont la date de création est la plus récente. · faux positifs : 0 détecté dans l'échantillon. Les fiches conservées respectent les critères définis. · oublis : 0 détecté. Aucun doublon restant n'a été retrouvé après le traitement.
- **P2** · avant : 1200 · après :1200 Consentements corrigés : 132. · échantillon : 10 consentements vides passés à « non » et 5 mineurs ayant initialement « oui » contrôlés. · faux positifs : aucun détecté dans les vérifications effectuées. · oublis : aucun détecté parmi les clients encore présents.
- **P3** · avant : commentaires conseillers contenant des informations personnelles, sensibles ou des jugements.· après :54 commentaires vidés et 176 commentaires masqués. · échantillon : 10 commentaires vidés et 10 commentaires masqués. · faux positifs : aucun détecté dans les 20 exemples vérifiés. · oublis : aucun détecté par les expressions régulières utilisées.
- **P4** · avant : 1 200 fiches clients après P1, P2 et P3. · après :842 fiches restantes.· échantillon : 10 client · faux positifs : 0 client inactif restant. · oublis : 0 client inactif restant.
- **P5** · avant : 3 272 événements. · après : 1 312 événements.· échantillon : vérification de 10 événements masqués et 10 non masqués. · faux positifs : aucun détecté dans l'échantillon. · oublis : aucun détecté dans l'échantillon.
- **P6** · lignes : 842 · vérification qu'aucune colonne identifiante ne reste : conforme. L'adresse e-mail a été remplacée par un pseudonyme calculé avec HMAC-SHA256 (email_pseudo). Les colonnes nom, prénom, téléphone et adresse sont absentes de la table d'analyse.

Extrait de la table `journal_tri` après les deux passages :

```
	horodatage	procedure	lignes_modifiees
0	2026-12-16T15:12:07	P1 doublons supprimés	0
1	2026-12-16T15:13:55	P1 doublons supprimés	0
2	2026-12-16T15:13:55	P2 dates de naissance remplacées	0
3	2026-12-16T15:13:55	P2 consentements invalides retirés	0
4	2026-12-16T15:13:55	P3 commentaires vidés	0
221	2026-12-17T15:56:01	P3 commentaires masqués	0
222	2026-12-17T15:56:01	P4 clients inactifs anonymisés	0
223	2026-12-17T15:56:01	P5 événements trop anciens supprimés	0
224	2026-12-17T15:56:01	P5 autres saisies masquées	0
```

Ce que votre script ne détecte pas encore, et ce que vous proposez :
Notre script permet de détecter et de traiter plusieurs données personnelles, mais certaines situations restent difficiles à identifier automatiquement.

- Les variantes de numéros de téléphone : certains formats inhabituels peuvent ne pas être détectés par notre expression régulière. Nous proposons d'améliorer les règles de détection.
- Les données sensibles dans les commentaires : certains mots ou expressions peuvent ne pas être présents dans notre liste de mots sensibles. Nous proposons d'enrichir cette liste et de vérifier régulièrement les commentaires.
- Les informations personnelles indirectes : certaines informations peuvent permettre d'identifier une personne sans contenir directement son nom ou son adresse e-mail. Nous proposons de renforcer les contrôles.
- Les nouvelles formes de saisies dans les journaux : notre procédure P5 repose sur des règles de détection qui peuvent ne pas reconnaître toutes les saisies non autorisées. Nous proposons de compléter ces règles et de contrôler régulièrement les résultats.

Ces améliorations permettraient de rendre le traitement des données personnelles plus fiable et de limiter les risques d'oubli.

---

<a id="planification"></a>
## 3. Planification (étape 14)

- À chaque import de nouvelles données, on lance : On lance le script python `py rgpd/SQL/franck_script.py` permet d'importer les nouvelles données dans la base SQLite.
- Chaque semaine / chaque mois, on lance : `Un script PowerShell qui exécute le script python suivant : `<br>
`py rgpd/scripts/tri_rgpd.py --base rgpd/SQL/franck_DB.db --date "$(date +%Y-%m-%d)"`
- Ce qui reste manuel, qui le fait, comment c'est validé : `L'importation des nouvelles données et la vérification des résultats restent manuels.Responsable du projet contrôle les résultats dans la base DuckDB et consulte la table journal_tri pour vérifier l'exécution des procédures.`
- Qui est prévenu si le script échoue : `En cas d'échec du script, un message d'erreur sera affiché dans le Planificateur de tâches Windows. On peut également mettre un système d'alerting dans le script tri_rgpd qui envoie un email à la personne responsable du script. La personne responsable devra alors relancer manuellement la tâche après avoir identifié et corrigé le problème.`
- Bonus · outil de planification utilisé et lien vers sa configuration : `outil de planification utilisé et lien vers sa configuration : Outil utilisé : Planificateur de tâches Windows. Configuration : exécution automatique chaque lundi à 7 h du script rgpd/scripts/tri_rgpd.py`

![task_scheduler](../../Images/task_scheduler.png)
