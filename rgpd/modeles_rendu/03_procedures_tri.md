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

**Codée par :** à renseigner à l’étape 12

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

Commande exécutée : …

Sortie du premier passage (copiez-la) :

```
…
```

Sortie du second passage (copiez-la) :

```
…
```

Contrôle par procédure (avant → après, échantillon vérifié, faux positifs, oublis) :

- **P1** · avant : … · après : … · échantillon : … · faux positifs : … · oublis : …
- **P2** · avant : … · après : … · échantillon : … · faux positifs : … · oublis : …
- **P3** · avant : … · après : … · échantillon : … · faux positifs : … · oublis : …
- **P4** · avant : … · après : … · échantillon : … · faux positifs : … · oublis : …
- **P5** · avant : … · après : … · échantillon : … · faux positifs : … · oublis : …
- **P6** · lignes : … · vérification qu'aucune colonne identifiante ne reste : …

Extrait de la table `journal_tri` après les deux passages :

```
…
```

Ce que votre script ne détecte pas encore, et ce que vous proposez :
- …

---

<a id="planification"></a>
## 3. Planification (étape 14)

- À chaque import de nouvelles données, on lance : …
- Chaque semaine / chaque mois, on lance : …
- Ce qui reste manuel, qui le fait, comment c'est validé : …
- Qui est prévenu si le script échoue : …
- Bonus · outil de planification utilisé et lien vers sa configuration : …
