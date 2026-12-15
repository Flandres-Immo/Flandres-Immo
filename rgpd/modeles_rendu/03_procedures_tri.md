# 03 · Procédures de tri RGPD

**Groupe :**
**Membres :**
**À remplir : mercredi 16 (étape 11) et jeudi 17 (étapes 13 et 14)**

> Remplissez dans l'ordre. Remplacez chaque `…` par votre réponse.

---

<a id="procedures"></a>
## 1. Les procédures (étape 11)

Ces règles décrivent le traitement prévu pour l’étape 12. Les délais et le seuil d’âge viennent du brief de la PME. Les justifications s’appuient sur les [principes du RGPD, articles 5 et 9](https://www.cnil.fr/fr/reglement-europeen-protection-donnees/chapitre2). La date de référence est fournie au script par `--date` (14/12/2026 pour l’exercice).

À chaque passage, consigner dans `journal_tri` les actions et les effectifs sans recopier de données individuelles. À données et date identiques, P1 à P5 doivent modifier zéro ligne au second passage. P6 doit reproduire les mêmes données avec la même clé.

### P1 · Doublons

**Codée par :** Amaury

- Ce que la procédure détecte : Les fiches qui partagent une adresse e-mail non vide après suppression des espaces en bordure et passage en minuscules.
- Critère utilisé pour dire « même personne » : Confirmer la concordance du nom et du prénom après harmonisation de la casse et des accents. En cas de divergence ou de boîte partagée, suspendre la fusion et faire vérifier les fiches.
- Pourquoi pas le nom et le prénom : L’exploration a relevé 101 couples nom et prénom présents sur plusieurs fiches. Des homonymes peuvent avoir des adresses distinctes.
- Quelle fiche on garde, et pourquoi : Garder la fiche dont la date de dernier contact est la plus récente pour préserver le point de départ de la conservation. À égalité, retenir la création la plus récente puis le plus petit `id_client`.
- Règle appliquée : Supprimer les doublons confirmés dans `clients` sans additionner les achats. En cas de choix newsletter contradictoires, suspendre l’envoi et faire vérifier le dernier choix documenté.
- Justification RGPD : Éviter des informations contradictoires et des sollicitations multiples pour une même personne (exactitude et minimisation).
- Automatique ou manuelle : Détection automatique. Faire valider les conflits d’identité, de consentement ou d’historique avant toute suppression.
- Fréquence : À chaque import du CRM, avant le calcul des tranches d’âge.
- Fonction du script : `p1_doublons`

### P2 · Minimisation

**Codée par :** Amaury

- Ce que la procédure détecte : Les dates de naissance précises, les choix newsletter absents et les accords déclarés avant 15 ans.
- Tranches d'âge choisies : Moins de 15 ans, 15–17 ans, 18–24 ans, 25–34 ans, 35–49 ans, 50–64 ans, 65 ans et plus. Les deux premières classes distinguent le seuil de la PME et la majorité.
- Règle appliquée à la date de naissance : Calculer l’âge révolu au jour de référence en tenant compte de l’anniversaire. Remplir `tranche_age`, corriger les choix newsletter puis supprimer `date_naissance`. Si la colonne a déjà disparu, ne pas recalculer la tranche. Elle décrit l’âge à la date du traitement.
- Règle appliquée aux consentements : Selon la règle de la PME, passer à `non` les valeurs vides et les choix des moins de 15 ans. Ne compter que les valeurs modifiées. Une personne née le 14/12/2011 a déjà 15 ans au 14/12/2026.
- Justification RGPD : Une tranche suffit aux statistiques. La suppression de la date exacte réduit les possibilités de recoupement.
- Automatique ou manuelle : Automatique. Si une date est invalide ou future, bloquer l’envoi et demander une vérification avant de supprimer la date.
- Fréquence : À chaque import, avant toute sélection pour la newsletter.
- Fonction du script : `p2_minimisation`

### P3 · Commentaires

**Codée par :** Amaury

- Ce qui est masqué (et le motif utilisé) : Dans `commentaire_conseiller`, remplacer les e-mails (partie locale, @, domaine avec point), les téléphones français (0 ou +33 puis neuf chiffres, espaces, points ou tirets facultatifs) et les IBAN français (FR, deux chiffres puis 23 caractères alphanumériques, espaces admis) par des marqueurs distincts. Préserver le reste du texte.
- Ce qui est supprimé (et la liste de mots utilisée) : Vider le commentaire entier (`NULL`) en priorité si une expression sensible ou excessive est reconnue. Liste initiale issue du CRM, à comparer sans tenir compte de la casse ni des accents : « enceinte », « délégué syndical », « arrêt maladie », « ramadan », « shabbat », « militant écologiste », « malvoyante », « chimiothérapie », « diabétique », « désagréable », « pénible », « radin », « mauvais payeur », « se méfier ».
- Pourquoi masquer dans un cas et supprimer dans l'autre : Une coordonnée se retire sans perdre une demande de rappel. Retirer un seul mot peut laisser deviner une information sensible ou conserver un jugement. Compter séparément les notes vidées et les notes masquées.
- Justification RGPD : Limiter les notes au suivi de la relation client et écarter les mentions de santé, de convictions ou d’appartenance syndicale sans justification établie.
- Automatique ou manuelle : Détection automatique des motifs et expressions ciblés. Faire relire les cas ambigus et un échantillon de notes non détectées. Ne pas modifier les marqueurs existants.
- Fréquence : À chaque import ou nouvelle saisie, avec revue hebdomadaire des erreurs de détection.
- Fonction du script : `p3_commentaires`

### P4 · Clients et prospects inactifs

**Codée par :** Amaury

- Colonne de date utilisée, et pourquoi celle-ci : `date_dernier_contact` retrace une démarche de la personne. Une relance de la PME ne repousse pas l’échéance.
- Date limite calculée pour le 14/12/2026 : 14/12/2023. Traiter les contacts strictement antérieurs à cette date. Une fiche du 14/12/2023 reste conservée ce jour-là.
- Ce qui est supprimé : Après agrégation, supprimer les lignes concernées de `clients` dans la même transaction. Reconstruire ensuite `clients_analyse` avec P6 pour retirer les anciens pseudonymes.
- Ce qui est conservé, sous quelle forme : Cumuler dans une table statistique un effectif global, un nombre total d’achats et un montant total. Aucun détail par personne, date, commune ou identifiant. Ne rien ajouter si aucune ligne ne dépasse le délai.
- Pourquoi ce qui est conservé est réellement anonyme : Le cumul ne contient aucune ligne individuelle ni clé de rapprochement. Vérifier avant diffusion qu’une variation entre deux éditions ne révèle pas les achats d’une personne. Regrouper les périodes si nécessaire.
- Justification RGPD : Appliquer la limitation de conservation aux clients et prospects selon le délai de trois ans fixé par la PME.
- Automatique ou manuelle : Automatique pour les dates valides. Soumettre les dates incohérentes et les risques de réidentification à une revue humaine.
- Fréquence : Chaque jour et après chaque import, avant la reconstruction de la table d’analyse.
- Fonction du script : `p4_inactifs`

### P5 · Journal des connexions

**Codée par :** Amaury

- Ce qui est supprimé : Supprimer de `journal_connexions` les événements dont la date de `horodatage` est strictement antérieure au 14/12/2025 pour la référence du 14/12/2026. Calculer cette limite en retirant un an.
- Ce qui est masqué, et comment vous le détectez : Pour les lignes restantes, remplacer dans `identifiant_saisi` toute saisie non reconnue par `[masqué]`. Une saisie est reconnue si c'est une adresse e-mail (comptes connus, essais comme `direction@…`, e-mails transmis par Google pour les événements APP) ou un compte générique connu (`admin`, `root`, `test`). Tout le reste est considéré comme un mot de passe tapé dans le mauvais champ. Ignorer les marqueurs existants. Le chargeur ne masque rien : P5 traite les 12 mots de passe du CSV. 9 disparaissent déjà avec la purge (plus d'un an), les 3 récents sont masqués.
- Ce qui est conservé malgré tout, et pourquoi (sécurité) : Garder pendant la durée prévue l’identifiant d’événement, l’horodatage, le résultat et le rattachement au compte quand il existe. Préserver les échecs sans compte pour repérer les séries de tentatives. Réserver les traces techniques utiles aux personnes chargées de la sécurité.
- Justification RGPD : Limiter la conservation des traces et éviter qu’une saisie confidentielle reste lisible dans le journal.
- Automatique ou manuelle : Purge et masquage automatiques avec deux compteurs distincts. Faire réexaminer les règles de reconnaissance si la source évolue.
- Fréquence : Contrôler les saisies dès l’import ou l’écriture. Purger quotidiennement et après import.
- Fonction du script : `p5_journal`

### P6 · Table d'analyse pseudonymisée

**Codée par :** Amaury

- Colonnes gardées : Pour les fiches encore actives, produire `pseudo_client`, `tranche_age`, `canal_acquisition`, `nb_achats` et `montant_total_eur` afin de comparer les achats par tranche et par canal.
- Colonnes retirées : Exclure par défaut tout autre champ, notamment la clé CRM, la civilité, le nom, le prénom, l’e-mail, le téléphone, les données postales, les dates, le choix newsletter et le commentaire.
- Méthode de pseudonymisation : Calculer un HMAC-SHA256 de l’e-mail normalisé comme en P1 avec la clé secrète `SEL_PSEUDO`. Utiliser les 16 premiers caractères hexadécimaux selon le brief. Signaler les pseudonymes partagés avant de les utiliser pour compter des personnes.
- Où est rangé le secret : Fournir `SEL_PSEUDO` au processus par variable d’environnement, à partir d’un fichier local exclu de Git ou d’un gestionnaire de secrets. Le script ne charge pas automatiquement le fichier `.env`. Arrêter le traitement si la clé manque.
- Cette table est-elle anonyme ? Pourquoi : Non. Une personne ayant la clé et une adresse candidate peut recalculer le pseudonyme. Les achats peuvent aussi permettre des recoupements. Limiter l’accès à cette table et afficher des agrégats.
- Quelle page de l'application lit cette table : Aucune à ce stade. Prévoir une vue Streamlit de synthèse par tranche d’âge et canal, alimentée uniquement par `clients_analyse`.
- Fréquence : Après chaque exécution réussie de P1 à P5, reconstruire automatiquement la table au lieu d’ajouter des lignes.
- Justification RGPD : limiter les données accessibles aux analystes et réduire l’exposition des identifiants directs.
- Fonction du script : `p6_pseudonymisation`

---

<a id="preuves"></a>
## 2. Preuves (étape 13)

Commande exécutée, depuis `depot/`, sur une base neuve (fichier `projet.db` supprimé puis rechargé à partir des CSV), le secret étant chargé depuis `.env` :

```powershell
python rgpd/scripts/Amaury_charger.py
$env:SEL_PSEUDO = ((Get-Content .env -Encoding UTF8 | Select-String '^SEL_PSEUDO=').Line -split '=', 2)[1]
python rgpd/scripts/tri_rgpd.py --base rgpd/donnees/projet.db --date 2026-12-14   # premier passage
python rgpd/scripts/tri_rgpd.py --base rgpd/donnees/projet.db --date 2026-12-14   # second passage
```

Sortie du premier passage (copiez-la) :

```
Tri RGPD au 2026-12-14 sur rgpd/donnees/projet.db
  P1 doublons supprimés                                 45 ligne(s)
  P2 dates de naissance remplacées                    1200 ligne(s)
  P2 consentements invalides retirés                   132 ligne(s)
  P3 commentaires vidés                                 53 ligne(s)
  P3 commentaires masqués                              166 ligne(s)
  P4 clients inactifs anonymisés                       357 ligne(s)
  P5 événements trop anciens supprimés                1950 ligne(s)
  P5 saisies masquées                                    3 ligne(s)
  P6 table clients_analyse recréée                     843 ligne(s)
```

Sortie du second passage (copiez-la) :

```
Tri RGPD au 2026-12-14 sur rgpd/donnees/projet.db
  P1 doublons supprimés                                  0 ligne(s)
  P2 date de naissance déjà remplacée                    0 ligne(s)
  P3 commentaires vidés                                  0 ligne(s)
  P3 commentaires masqués                                0 ligne(s)
  P4 clients inactifs anonymisés                         0 ligne(s)
  P5 événements trop anciens supprimés                   0 ligne(s)
  P5 saisies masquées                                    0 ligne(s)
  P6 table clients_analyse recréée                     843 ligne(s)
```

P1 à P5 affichent 0 au second passage : le script est rejouable. P6 affiche toujours 843, car la table `clients_analyse` est reconstruite entièrement à chaque passage. `PRAGMA foreign_key_check` ne signale aucune violation après les deux passages.

Contrôle par procédure (avant → après, échantillon vérifié, faux positifs, oublis) :

- **P1** · avant : 1 245 fiches, 45 adresses e-mail partagées par 2 fiches (40 seulement sans normaliser la casse) · après : 1 200 fiches, 0 e-mail en double · échantillon : CLI00017 et CLI01228 (Henry Antoine) → CLI01228 gardée (dernier contact identique, création plus récente) ; CLI00031 « Dupont Cédric » et CLI00234 « DUPONT Cedric » reconnus comme la même personne · faux positifs : 0, les 45 paires ont la même identité, la même date de naissance et le même choix newsletter · oublis : 0 fiche avec même nom, prénom et date de naissance mais un e-mail différent.
- **P2** · avant : 1 200 dates de naissance exactes, 127 consentements vides, 5 « oui » de moins de 15 ans · après : colonne `date_naissance` supprimée, `tranche_age` remplie pour 1 200 fiches, 0 consentement vide, 0 « oui » chez les moins de 15 ans · échantillon : CLI00380, CLI00752, CLI00945 et CLI01042 (moins de 15 ans, « oui » → « non ») · faux positifs : 0, cas limites testés (né le 14/12/2011 → 15 ans, consentement conservé ; né le 15/12/2011 → 14 ans) · oublis : 0 date invalide ou future.
- **P3** · avant : 433 commentaires non vides, dont 53 avec une expression sensible ou un jugement et 166 avec une coordonnée ou un IBAN · après : 380 commentaires, 0 `@`, 0 IBAN, 0 numéro de téléphone (275 après la suppression des inactifs par P4) · échantillon : CLI00021 « IBAN communiqué par téléphone : [IBAN supprimé] », CLI00011 « Portable du conjoint : [téléphone supprimé] », CLI00107 « Adresse pro : [e-mail supprimé] », CLI00081 (arrêt maladie) vidé · faux positifs : 0, les 214 commentaires ordinaires (10 formulations, ex. « Rappeler après le 15 du mois ») sont intacts · oublis : 0 dans ce fichier, les 189 formulations distinctes ont toutes été relues ; la liste de mots reste fermée (voir ci-dessous).
- **P4** · avant : 1 200 fiches, dont 357 avec un dernier contact antérieur au 14/12/2023 (369 avant P1, 12 étaient des doublons) · après : 843 fiches, dernier contact le plus ancien le 15/12/2023 ; une ligne dans `clients_inactifs_stats` : 357 personnes, 1 280 achats, 172 401,34 € · échantillon : CLI00234 (dernier contact le 29/05/2019) supprimée · faux positifs : 0, aucune fiche n'a un contact le 14/12/2023 pile · oublis : 0 date invalide ; la procédure dépend de la bonne saisie de `date_dernier_contact` (une relance de la PME ne doit pas y être reportée).
- **P5** · avant : 3 272 événements, dont 1 950 antérieurs au 14/12/2025 ; 12 mots de passe saisis dans `identifiant_saisi` · après : 1 322 événements, le plus ancien le 14/12/2025 à 02:09:52 ; 3 saisies masquées (EVT02175, EVT02547, EVT02721), les 9 autres ont disparu avec la purge · échantillon : EVT00001 (01/06/2024) supprimé, EVT02175 → `[masqué]` · faux positifs : 0, les essais `admin` (7), `root` (6) et `test` (8) sont volontairement conservés pour la sécurité · oublis : un mot de passe qui ressemblerait à un e-mail ou à `admin` ne serait pas masqué.
- **P6** · lignes : 843, une par fiche active, 843 pseudonymes distincts · vérification qu'aucune colonne identifiante ne reste : la table ne contient que `pseudo_client`, `tranche_age`, `canal_acquisition`, `nb_achats` et `montant_total_eur`. Un SHA-256 de l'e-mail sans le secret ne retrouve aucun pseudonyme ; avec le secret, on retrouve la personne : la table est pseudonymisée, pas anonyme.

Extrait de la table `journal_tri` après les deux passages :

```
horodatage          | procedure                            | lignes_modifiees
2026-12-15T15:24:12 | P1 doublons supprimés                | 45
2026-12-15T15:24:12 | P2 dates de naissance remplacées     | 1200
2026-12-15T15:24:12 | P2 consentements invalides retirés   | 132
2026-12-15T15:24:12 | P3 commentaires vidés                | 53
2026-12-15T15:24:12 | P3 commentaires masqués              | 166
2026-12-15T15:24:12 | P4 clients inactifs anonymisés       | 357
2026-12-15T15:24:12 | P5 événements trop anciens supprimés | 1950
2026-12-15T15:24:12 | P5 saisies masquées                  | 3
2026-12-15T15:24:12 | P6 table clients_analyse recréée     | 843
2026-12-15T15:24:14 | P1 doublons supprimés                | 0
2026-12-15T15:24:14 | P2 date de naissance déjà remplacée  | 0
2026-12-15T15:24:14 | P3 commentaires vidés                | 0
2026-12-15T15:24:14 | P3 commentaires masqués              | 0
2026-12-15T15:24:14 | P4 clients inactifs anonymisés       | 0
2026-12-15T15:24:14 | P5 événements trop anciens supprimés | 0
2026-12-15T15:24:14 | P5 saisies masquées                  | 0
2026-12-15T15:24:14 | P6 table clients_analyse recréée     | 843
```

Ce que votre script ne détecte pas encore, et ce que vous proposez :
- **Liste de mots fermée (P3).** Un synonyme, une faute de frappe ou une nouvelle pathologie (« hospitalisé », « dépression ») ne sera pas détecté. Proposition : relire chaque semaine un échantillon de commentaires non vidés et compléter `MOTS_SENSIBLES` et `MOTS_EXCESSIFS`.
- **Doublons à e-mails différents (P1).** Une même personne avec deux adresses n'est pas détectée (aucun cas dans ce fichier). Proposition : lister pour vérification manuelle les fiches qui ont le même nom, prénom et tranche d'âge.
- **Informations non fusionnées (P1).** Les valeurs divergentes de la fiche supprimée sont perdues : `nb_achats` (27 paires), commentaire (20), téléphone (7). Proposition : faire valider ces paires par un conseiller avant la suppression.
- **Mot de passe déguisé (P5).** Une saisie qui ressemble à un e-mail n'est pas masquée. Proposition : ne garder en clair que les e-mails présents dans `utilisateurs` et une liste fermée d'identifiants génériques.
- **Rechargement d'une base déjà triée.** Le chargeur ne supprime que ses trois tables : `journal_tri`, `clients_inactifs_stats` et `clients_analyse` restent, et le cumul de P4 serait compté deux fois. Proposition : ajouter ces tables aux `DROP` de `Amaury_creation.sql`, ou toujours repartir d'un fichier neuf.
- **E-mails Google en clair dans le journal.** `rgpd/journal.py` enregistre l'e-mail complet à chaque connexion. Proposition : n'enregistrer que `id_utilisateur` quand le compte est connu.

---

<a id="planification"></a>
## 3. Planification (étape 14)

On part de la question du brief : à quel moment la donnée devient-elle non conforme ?

- **Dès l'arrivée de nouvelles données** : doublons (P1), date de naissance exacte et consentement invalide (P2), coordonnées ou mentions sensibles dans un commentaire (P3), mot de passe tapé dans le champ identifiant (P5).
- **Avec le temps qui passe** : une fiche dépasse 3 ans sans contact (P4), un événement du journal dépasse 1 an (P5).

Planification retenue :

- À chaque import de nouvelles données, on lance : le chargement (`Amaury_charger.py`) **immédiatement suivi** du tri complet `tri_rgpd.py` (P1 à P6), avec la date du jour en paramètre `--date`. Le tri doit suivre le chargement sans délai, car les mots de passe saisis par erreur restent en clair dans la base tant que P5 n'est pas passée. L'ordre P1 → P6 est imposé par le script : les doublons sont retirés avant le calcul des tranches, et `clients_analyse` est reconstruite en dernier, sans les fiches supprimées.
- Chaque semaine / chaque mois, on lance :
    - **chaque jour** (planifié, la nuit) : le tri complet avec la date du jour. P4 et P5 dépendent du temps qui passe : une fiche ou un événement devient non conforme le lendemain de sa date limite. P1 à P3 affichent alors 0 s'il n'y a pas eu d'import, ce qui sert de contrôle. Une fréquence journalière garde au plus un jour de retard sur la durée de conservation ;
    - **chaque semaine** : la relecture d'un échantillon de commentaires non vidés pour compléter les listes de mots de P3, et la lecture de la table `journal_tri` de la semaine ;
    - **chaque mois** : la revue des limites connues (doublons à e-mails différents, mots de passe déguisés) et la vérification que les règles de la PME (durées, âge du consentement) n'ont pas changé, en lien avec la veille.
- Ce qui reste manuel, qui le fait, comment c'est validé :
    - **les conflits de P1** (même e-mail mais identité ou choix newsletter différents) et les paires dont les achats, téléphones ou commentaires divergent : un conseiller commercial vérifie la fiche à garder, puis le référent données personnelles valide avant suppression ;
    - **les dates invalides ou futures** signalées par P2 et P4 : le conseiller corrige la date à partir du dossier client, puis le tri est relancé ;
    - **la relecture des commentaires** (faux positifs et oublis de P3) : le référent données personnelles, chaque semaine, sur un échantillon ; il met à jour `MOTS_SENSIBLES` et `MOTS_EXCESSIFS` par un commit relu par un autre membre de l'équipe ;
    - **la validation** se fait sur la table `journal_tri` : chaque passage y laisse l'horodatage, la procédure et le nombre de lignes. Un chiffre anormal (par exemple des centaines de doublons d'un coup) déclenche une vérification avant le passage suivant.
- Qui est prévenu si le script échoue : le script annule toutes ses modifications (`rollback`), affiche « Erreur : aucune modification enregistrée » et se termine avec un code d'erreur. Il s'arrête aussi sans rien modifier si le secret `SEL_PSEUDO` est absent. La personne qui a lancé l'import, ou le référent données personnelles pour le passage planifié de la nuit, est prévenue par l'outil de planification, qui signale le code d'erreur. Tant que le tri n'a pas réussi, la base n'est pas utilisée pour la newsletter ni pour l'application.
- Bonus · outil de planification utilisé et lien vers sa configuration : non mis en place à ce stade. Proposition pour un poste Windows : le Planificateur de tâches, avec une tâche quotidienne qui exécute, depuis `depot/`, un script PowerShell qui charge `SEL_PSEUDO` depuis `.env` puis lance `python rgpd/scripts/tri_rgpd.py --base rgpd/donnees/projet.db --date (Get-Date -Format yyyy-MM-dd)`. La date du jour est calculée par la tâche, jamais écrite dans le script. Sur un serveur Linux, l'équivalent serait une ligne `cron`.
