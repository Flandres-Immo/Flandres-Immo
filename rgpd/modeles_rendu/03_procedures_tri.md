# 03 · Procédures de tri RGPD

**Groupe :** Flandres-Immo
**Membres :** Amaury Ducoulombier, Franck Le Fur, Taïma Ouissi, Hassan Tahiri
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
- Critère utilisé pour dire « même personne » : Pour un même e-mail normalisé, vérifier que les noms et prénoms concordent après harmonisation de la casse et des accents et que les dates de naissance sont identiques. En cas de doute sur l’identité ou de boîte partagée, conserver les deux fiches pour vérification.
- Pourquoi pas le nom et le prénom : L’exploration a relevé 101 couples nom et prénom présents sur plusieurs fiches. Des homonymes peuvent avoir des adresses distinctes.
- Quelle fiche on garde, et pourquoi : Retenir le dernier contact le plus récent pour préserver le point de départ de la conservation. À date de contact égale, garder la fiche créée la première pour préserver l’ancienneté du client. Si les deux dates de création sont aussi identiques, garder le plus petit `id_client`.
- Règle appliquée : Ne jamais additionner automatiquement les achats ou les montants. Si les compteurs, les montants ou les commentaires divergent, conserver les deux fiches jusqu’à validation des informations à reprendre. En cas de consentements contradictoires, suspendre les envois et vérifier le dernier choix documenté. Supprimer uniquement la fiche en double après résolution des conflits.
- Justification RGPD : Éviter des informations contradictoires et des sollicitations multiples pour une même personne (exactitude et minimisation).
- Automatique ou manuelle : Détection automatique et suppression automatique des seuls doublons confirmés sans conflit. Pour les autres paires, transmettre les deux identifiants et les champs en conflit au conseiller chargé du dossier. Consigner sa décision avant toute suppression.
- Fréquence : À chaque import du CRM, avant le calcul des tranches d’âge.
- Fonction du script : `p1_doublons`

**Contrôle préalable sur le CSV.** Les 1 245 fiches donnent 1 200 e-mails distincts après normalisation. Les 45 paires repérées ont toutes la même date de dernier contact au sein de chaque paire. Les noms et prénoms normalisés, les dates de naissance et les consentements concordent.

| Écart dans la paire | Paires | Traitement prévu |
|---|---:|---|
| Aucun conflit après vérification | 8 | Supprimer une fiche par paire |
| Nombre d’achats uniquement | 17 | Vérifier le compteur |
| Commentaire uniquement | 10 | Vérifier les informations utiles au suivi |
| Nombre d’achats et commentaire | 10 | Vérifier les deux champs |

Le test de P1 sur une base SQLite en mémoire a laissé **1 237 fiches** dans `clients` avant P2, dont les deux fiches de chacune des **37 paires à examiner**. La table `p1_a_verifier` conserve, pour chaque paire, les deux identifiants et les noms des champs en conflit (sans leurs valeurs). Transmettre cette liste au conseiller. Après P2, la date de naissance n’est plus disponible pour confirmer une identité. P1 ne supprime donc plus de fiche sur cette base déjà traitée.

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

**Contrôle de P2 après P1 au 14/12/2026.** Ce test en mémoire porte sur les 1 237 fiches restantes avant le traitement des inactifs. Les paires en attente de vérification comptent chacune pour deux fiches.

| Tranche d’âge | Fiches |
|---|---:|
| Moins de 15 ans | 12 |
| 15–17 ans | 0 |
| 18–24 ans | 104 |
| 25–34 ans | 190 |
| 35–49 ans | 264 |
| 50–64 ans | 310 |
| 65 ans et plus | 357 |
| **Total** | **1 237** |

| Choix newsletter | Avant P2 | Après P2 |
|---|---:|---:|
| `oui` | 688 | 683 |
| `non` | 414 | 554 |
| `NULL` | 135 | 0 |

Les **140 corrections** correspondent aux 135 choix absents et aux 5 accords déclarés pour des moins de 15 ans. Les 7 autres fiches de cette tranche indiquaient déjà `non`.

**Seuil d’âge.** Deux cas fictifs avec un choix initial `oui` ont été testés séparément. Pour une naissance le 14/12/2011, la personne atteint 15 ans le jour de référence et le choix reste `oui`. Pour une naissance le 15/12/2011, elle a encore 14 ans et le choix passe à `non`.

**Second passage.** P1 et P2 ont modifié zéro fiche. La comparaison de toutes les colonnes de `clients`, dans l’ordre des identifiants, confirme un contenu identique après les deux passages. Ce contrôle ciblé sera complété par le test de la chaîne P1 à P6 à l’étape 13.

### P3 · Commentaires

**Codée par :** Amaury

- Ce qui est masqué (et le motif utilisé) : Dans `commentaire_conseiller`, remplacer les e-mails (partie locale, @, domaine avec point), les téléphones français (0 ou +33 puis neuf chiffres, espaces, points ou tirets facultatifs) et les IBAN français (FR, deux chiffres puis 23 caractères alphanumériques, espaces admis) par des marqueurs distincts. Préserver le reste du texte.
- Ce qui est supprimé (et la liste de mots utilisée) : Vider le commentaire entier (`NULL`) en priorité si une expression sensible ou excessive est reconnue. Liste initiale issue du CRM, à comparer sans tenir compte de la casse ni des accents : « enceinte », « délégué syndical », « arrêt maladie », « ramadan », « shabbat », « militant écologiste », « malvoyante », « chimiothérapie », « diabétique », « désagréable », « pénible », « radin », « mauvais payeur », « se méfier ».
- Pourquoi masquer dans un cas et supprimer dans l'autre : Une coordonnée se retire sans perdre une demande de rappel. Retirer un seul mot peut laisser deviner une information sensible ou conserver un jugement. Compter séparément les notes vidées et les notes masquées.
- Justification RGPD : Limiter les notes au suivi de la relation client et écarter les mentions de santé, de convictions ou d’appartenance syndicale sans justification établie.
- Automatique ou manuelle : Détection automatique des motifs et expressions ciblés. Faire relire les cas ambigus et un échantillon de notes non détectées. Ne pas modifier les marqueurs existants.
- Fréquence : À chaque import ou nouvelle saisie, avec revue hebdomadaire des erreurs de détection.
- Fonction du script : `p3_commentaires`

**Contrôle en mémoire après P1 et P2.** Sur 1 237 fiches, 784 n’avaient aucun commentaire. Les 453 notes renseignées ont été contrôlées par famille de formulations du CSV, indépendamment des expressions régulières de P3.

| Contenu repéré | Action | Commentaires |
|---|---|---:|
| Mention sensible | Vider la note | 35 |
| Jugement sur la personne | Vider la note | 19 |
| Téléphone | Remplacer par `[téléphone supprimé]` | 100 |
| E-mail | Remplacer par `[e-mail supprimé]` | 64 |
| IBAN | Remplacer par `[IBAN supprimé]` | 12 |
| Note de suivi sans motif ciblé | Conserver le texte à l’identique | 223 |

Au premier passage, **54 notes ont été vidées et 176 masquées**. Le second passage a compté zéro modification dans les deux catégories. La comparaison des commentaires par `id_client` confirme que leur contenu est resté identique entre les passages.

**Cas limites.** Cinq essais fictifs ont vérifié la conservation du mot « gradin » malgré la présence des lettres « radin », le masquage d’un IBAN en minuscules, celui d’un numéro avec tiret après `+33`, la priorité donnée à la suppression d’une note sensible contenant un e-mail et le masquage de deux coordonnées dans une même note.

**Limites.** Aucun écart relevé sur les formulations contrôlées. La recherche par mots entiers accepte un « s » final (« diabétiques », « radins ») mais peut manquer d’autres variantes comme « délégués syndicaux » ou interpréter « enceinte » au sens médical dans une demande concernant une enceinte audio. Lors de la revue, examiner le contexte avant de valider les suppressions et compléter les tests avec les nouvelles formulations.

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

**Contrôle en mémoire au 14/12/2026.** Après P1 à P3, la table contient 1 237 fiches. Le décompte initial de 369 fiches hors délai dans le CSV passe à 366 après les trois suppressions de doublons concernant cette population en P1.

| Indicateur | Résultat |
|---|---:|
| Fiches avec au moins un achat retirées | 266 |
| Fiches de prospects retirées | 100 |
| Fiches restantes dans `clients` | 871 |
| Nombre d’achats cumulé sur les fiches retirées | 1 298 |
| Montant cumulé sur les fiches retirées | 174 822,00 € |

**Limite des statistiques.** Parmi les 37 paires signalées par P1, 9 dépassent le délai de conservation. Dans cet essai sans arbitrage manuel, leurs 18 fiches entrent dans le cumul. Les chiffres portent donc sur des fiches et les achats peuvent être comptés deux fois. Examiner ces paires en priorité avant le traitement réel, sans prolonger la conservation pour attendre une décision.

**Vérifications.** Un calcul indépendant a confirmé les identifiants retirés et les trois totaux. La table `clients_inactifs_stats` contient une seule ligne avec `effectif`, `total_achats` et `montant_total_eur`. Au second passage, aucune suppression supplémentaire, aucun changement des fiches restantes ni du cumul. Ce contrôle suppose que le CSV initial n’a pas été réimporté entre les passages.

**Cas limites testés sur des fiches fictives.** Au 14/12/2026, P4 retire le contact du 13/12/2023 et conserve ceux des 14 et 15 décembre 2023. En avançant la référence d’un jour, seule la fiche du 14 franchit le seuil. Les dates absentes, futures, mal formées ou impossibles comme le 31/02/2020 sont signalées pour vérification et exclues de la suppression automatique.

### P5 · Journal des connexions

**Codée par :** Amaury

- Ce qui est supprimé : Supprimer de `journal_connexions` les événements dont la date de `horodatage` est strictement antérieure au 14/12/2025 pour la référence du 14/12/2026. Calculer cette limite en retirant un an.
- Ce qui est masqué, et comment vous le détectez : Pour les événements conservés, remplacer `identifiant_saisi` par `[masqué]` sauf si le champ contient déjà ce marqueur, correspond entièrement au motif d’e-mail ou figure parmi les comptes génériques `admin`, `root` et `test`. Ce filtre ne garantit pas qu’une chaîne au format e-mail soit réellement une adresse. Le chargeur actuel importe les saisies brutes. Lancer P5 immédiatement après l’import et restreindre l’accès au CSV et à la base pendant le traitement.
- Ce qui est conservé malgré tout, et pourquoi (sécurité) : Garder pendant la durée prévue l’identifiant d’événement, l’horodatage, le résultat et le rattachement au compte quand il existe. Préserver les échecs sans compte pour repérer les séries de tentatives. Réserver les traces techniques utiles aux personnes chargées de la sécurité.
- Justification RGPD : Limiter la conservation des traces et éviter qu’une saisie confidentielle reste lisible dans le journal.
- Automatique ou manuelle : Purge et masquage automatiques avec deux compteurs distincts. Faire réexaminer les règles de reconnaissance si la source évolue.
- Fréquence : Contrôler les saisies dès l’import ou l’écriture. Purger quotidiennement et après import.
- Fonction du script : `p5_journal`

**Contrôle en mémoire au 14/12/2026.** Le test porte sur les 3 272 événements du CSV, sans les sessions Streamlit ajoutées localement. Parmi les 12 saisies confidentielles signalées à l’exploration, 9 appartiennent à des événements expirés. Les 3 autres sont masquées sans supprimer les traces d’échec.

| Contrôle | Premier passage | Second passage |
|---|---:|---:|
| Événements supprimés | 1 950 | 0 |
| Saisies nouvellement masquées | 3 | 0 |
| Événements restants | 1 322 | 1 322 |

Les 1 322 lignes restantes comprennent 1 165 succès et 157 échecs, dont 31 sans compte associé. Leur contenu a été comparé aux lignes attendues du CSV en utilisant les huit comptes et les cinq identifiants d’essai connus comme référence indépendante. Aucun écart ni violation de clé étrangère n’a été relevé.

**Cas limites testés.** Un événement fictif du 13/12/2025 à 23 h 59 min 59 s est supprimé. Celui du 14/12/2025 à minuit est conservé. Un horodatage impossible ou postérieur à la date de référence est signalé par son identifiant pour vérification. La saisie reste soumise au masquage. Un marqueur existant ne déclenche aucune nouvelle correction.

### P6 · Table d'analyse pseudonymisée

**Codée par :** Amaury

- Colonnes gardées : Pour les fiches encore actives, produire `pseudo_client`, `tranche_age`, `canal_acquisition`, `nb_achats` et `montant_total_eur` afin de comparer les achats par tranche et par canal.
- Colonnes retirées : Exclure par défaut tout autre champ, notamment la clé CRM, la civilité, le nom, le prénom, l’e-mail, le téléphone, les données postales, les dates, le choix newsletter et le commentaire.
- Méthode de pseudonymisation : Calculer un HMAC-SHA256 de l’e-mail normalisé comme en P1 avec la clé secrète `SEL_PSEUDO`. Utiliser les 16 premiers caractères hexadécimaux selon le brief. Signaler les pseudonymes partagés avant de les utiliser pour compter des personnes.
- Où est rangé le secret : Fournir `SEL_PSEUDO` au processus par variable d’environnement, à partir d’un fichier local exclu de Git ou d’un gestionnaire de secrets. Le script ne charge pas automatiquement le fichier `.env`. Arrêter le traitement si la clé manque.
- Cette table est-elle anonyme ? Pourquoi : Non. Une personne ayant la clé et une adresse candidate peut recalculer le pseudonyme. Les achats peuvent aussi permettre des recoupements. Limiter l’accès à cette table et afficher des agrégats.
- Quelle page de l'application lit cette table : L’onglet **Clients** de [l’application](../../app.py) appelle [`afficher_clients()`](../../vues/clients.py). Deux tableaux présentent les fiches, les personnes (pseudonymes distincts), les achats et les montants par tranche d’âge puis par canal d’acquisition. La requête SQLite en lecture seule agrège les données de `clients_analyse` sans renvoyer les pseudonymes à Streamlit. La vue ne consulte pas la table nominative si P6 n’a pas encore été exécutée.
- Fréquence : Après chaque exécution réussie de P1 à P5, reconstruire automatiquement la table au lieu d’ajouter des lignes.
- Justification RGPD : limiter les données accessibles aux analystes et réduire l’exposition des identifiants directs.
- Fonction du script : `p6_pseudonymisation`

---

<a id="preuves"></a>
## 2. Preuves (étape 13)

### Essai reproductible sur un fichier SQLite neuf

Depuis `depot/`, avec l’environnement Python du projet activé, lancer le [contrôle de l’étape 13](../scripts/verifier_tri.py) :

```powershell
python -B rgpd/scripts/verifier_tri.py
```

Le contrôle crée un dossier temporaire, charge les CSV une seule fois et lance deux processus `tri_rgpd.py --base controle.db --date 2026-12-14` avec la même clé aléatoire. Le fichier temporaire est supprimé à la fin. La base locale `projet.db` et le secret du projet restent intacts. Les compteurs de référence correspondent aux CSV fournis. Sorties ci-dessous : essai relancé le 16/12/2026, identique à celui du 15/12/2026 hormis l’heure des traces et le nombre de comptes de la table `utilisateurs` (13 au lieu de 8, après l’ajout des comptes habilités).

**Sorties des deux passages.** La liste des paires à examiner n’est plus affichée : elle est enregistrée dans la table `p1_a_verifier`.

```text
clients 1245
utilisateurs 13
journal_connexions 3272
Passage 1
Tri RGPD au 2026-12-14 sur controle.db
  P1 doublons supprimés                                  8 ligne(s)
  P1 à vérifier manuellement : 37 groupe(s), liste dans la table p1_a_verifier
  P2 dates de naissance remplacées                    1237 ligne(s)
  P2 consentements invalides retirés                   140 ligne(s)
  P3 commentaires vidés                                 54 ligne(s)
  P3 commentaires masqués                              176 ligne(s)
  P4 clients inactifs anonymisés                       366 ligne(s)
  P5 événements trop anciens supprimés                1950 ligne(s)
  P5 saisies masquées                                    3 ligne(s)
  P6 attention : 56 fiche(s) partagent un pseudonyme
  P6 table clients_analyse recréée                     871 ligne(s)
Passage 2
Tri RGPD au 2026-12-14 sur controle.db
  P1 doublons supprimés                                  0 ligne(s)
  P2 date de naissance déjà remplacée                    0 ligne(s)
  P3 commentaires vidés                                  0 ligne(s)
  P3 commentaires masqués                                0 ligne(s)
  P4 clients inactifs anonymisés                         0 ligne(s)
  P5 événements trop anciens supprimés                   0 ligne(s)
  P5 saisies masquées                                    0 ligne(s)
  P6 attention : 56 fiche(s) partagent un pseudonyme
  P6 table clients_analyse recréée                     871 ligne(s)
```

**Journal des deux passages et résultat du contrôle.** Le contrôle compare les lignes des six tables (dont `p1_a_verifier`) indépendamment de leur ordre. Il vérifie séparément que les neuf premières traces restent intactes et que huit nouvelles traces sont ajoutées. Au second passage, P2 sort dès qu’elle constate l’absence de la colonne de naissance.

```text
2026-12-16T12:12:53 | P1 doublons supprimés | 8
2026-12-16T12:12:53 | P2 dates de naissance remplacées | 1237
2026-12-16T12:12:53 | P2 consentements invalides retirés | 140
2026-12-16T12:12:53 | P3 commentaires vidés | 54
2026-12-16T12:12:53 | P3 commentaires masqués | 176
2026-12-16T12:12:53 | P4 clients inactifs anonymisés | 366
2026-12-16T12:12:53 | P5 événements trop anciens supprimés | 1950
2026-12-16T12:12:53 | P5 saisies masquées | 3
2026-12-16T12:12:53 | P6 table clients_analyse recréée | 871
2026-12-16T12:12:55 | P1 doublons supprimés | 0
2026-12-16T12:12:55 | P2 date de naissance déjà remplacée | 0
2026-12-16T12:12:55 | P3 commentaires vidés | 0
2026-12-16T12:12:55 | P3 commentaires masqués | 0
2026-12-16T12:12:55 | P4 clients inactifs anonymisés | 0
2026-12-16T12:12:55 | P5 événements trop anciens supprimés | 0
2026-12-16T12:12:55 | P5 saisies masquées | 0
2026-12-16T12:12:55 | P6 table clients_analyse recréée | 871
OK : six tables identiques, HMAC, intégrité et clés étrangères vérifiés.
```

### Contrôle par procédure (avant → après, échantillon vérifié, faux positifs, oublis)

Contrôles faits sur la base de travail `projet.db`, reconstruite le 15/12/2026 avec les règles actuelles (chargement des CSV puis deux passages du tri au 14/12/2026). Les vérifications ciblées en mémoire décrites en section 1 complètent ces contrôles pour les étapes intermédiaires.

- **P1** · avant : 1 245 fiches, 45 adresses e-mail partagées par deux fiches · après : 1 237 fiches, 8 doublons supprimés, 37 paires conservées et listées dans `p1_a_verifier` · échantillon : CLI00153 et CLI00209 (aucun écart) → CLI00209 supprimée ; CLI00017 et CLI01228 conservées toutes deux (`nb_achats` différent) · faux positifs : 0, les 8 paires supprimées concordent sur l’identité, la date de naissance et toutes les valeurs comparées · oublis : une même personne avec deux e-mails n’est pas détectée (aucun cas trouvé sur le nom, le prénom et la date de naissance).
- **P2** · avant : 1 237 dates de naissance, 135 choix vides, 5 « oui » de moins de 15 ans · après : `date_naissance` supprimée, `tranche_age` remplie, 0 choix vide, 0 « oui » avant 15 ans (140 corrections) · échantillon : CLI00380, CLI00752, CLI00945 et CLI01042 (« oui » → « non ») · faux positifs : 0, seuil du 14/12/2011 vérifié (15 ans, choix conservé) · oublis : 0 date invalide ou future.
- **P3** · avant : 453 notes renseignées · après : 54 vidées, 176 masquées, 223 inchangées · échantillon : CLI00021 « IBAN communiqué par téléphone : [IBAN supprimé] », CLI00011 « Portable du conjoint : [téléphone supprimé] », CLI00107 « Adresse pro : [e-mail supprimé] », CLI00081 (arrêt maladie) vidée · faux positifs : 0 dans le CSV ; un cas fictif « enceinte audio » serait vidé à tort · oublis : 0 dans le CSV ; un cas fictif « hospitalisé » serait conservé à tort.
- **P4** · avant : 1 237 fiches, dont 366 avec un dernier contact antérieur au 14/12/2023 · après : 871 fiches, contact le plus ancien le 15/12/2023 ; `clients_inactifs_stats` : 366 fiches, 1 298 achats, 174 822,00 € · échantillon : CLI00001 (contact du 23/03/2022) supprimée ; CLI00031 et CLI00234 (Dupont Cédric, contact de 2019) : une fiche supprimée par P1, l’autre par P4 · faux positifs : 0, aucune fiche contactée le 14/12/2023 pile · oublis : 0 date invalide ; les 9 paires non arbitrées hors délai comptent pour 18 fiches dans le cumul.
- **P5** · avant : 3 272 événements, dont 1 950 antérieurs au 14/12/2025, et 12 mots de passe saisis · après : 1 322 événements, le plus ancien le 14/12/2025 à 02:09:52 ; 3 saisies masquées (EVT02175, EVT02547, EVT02721) · échantillon : EVT00001 (01/06/2024) supprimé, EVT02175 → `[masqué]` · faux positifs : 0, `admin`, `root` et `test` sont conservés volontairement · oublis : un mot de passe au format e-mail ne serait pas masqué.
- **P6** · lignes : 871 fiches actives, 843 pseudonymes distincts (28 paires en attente d’arbitrage) · vérification qu’aucune colonne identifiante ne reste : seules `pseudo_client`, `tranche_age`, `canal_acquisition`, `nb_achats` et `montant_total_eur` sont présentes ; recalcul indépendant du HMAC concordant.

**Recherche d’erreurs dans les commentaires.** Deux notes fictives ont été ajoutées uniquement dans une table temporaire, hors des compteurs précédents. « Devis pour une enceinte audio » a été vidé à tort à cause du mot « enceinte ». « Client hospitalisé » a été conservé à tort car le terme manque dans la liste. Prévoir une revue des termes ambigus et tester les variantes de « hospitalisé » avant de généraliser la règle.

### Contrôle de P6 et de l’application

**Contrôle de P6.** Les cinq colonnes attendues ont été vérifiées et toutes les lignes comparées après les deux passages. Les 871 fiches actives correspondent à 843 pseudonymes distincts. Sur les 37 paires conservées pour examen en P1, 9 ont dépassé le délai de P4. Les 28 paires restantes représentent 56 fiches qui partagent deux à deux un pseudonyme. Les achats peuvent donc être surévalués avant arbitrage. Le nombre de pseudonymes distincts ne prouve pas le nombre de personnes.

Un recalcul indépendant du HMAC a confirmé les pseudonymes. Avec une seconde clé temporaire, aucun pseudonyme du premier jeu n’est réapparu. Le contrôle des clés étrangères n’a révélé aucune violation. La vue Streamlit testée isolément a produit deux tableaux totalisant chacun 871 fiches. Ces deux répartitions décrivent la même population et ne doivent pas être additionnées.

L’ancien essai, qui supprimait les 45 doublons potentiels (843 fiches restantes), est conservé dans l’historique Git (commit `acbabec`).

### Limites et pistes d’amélioration
- **Liste de mots fermée (P3).** Un synonyme, une faute de frappe ou une nouvelle pathologie (« hospitalisé », « dépression ») ne sera pas détecté. Proposition : relire chaque semaine un échantillon de commentaires non vidés et compléter `MOTS_SENSIBLES` et `MOTS_EXCESSIFS`.
- **Doublons à e-mails différents (P1).** Une même personne avec deux adresses n'est pas détectée (aucun cas dans ce fichier). Proposition : lister pour vérification manuelle les fiches qui ont le même nom, prénom et tranche d'âge.
- **Paires non arbitrées (P1).** Les 37 paires avec des compteurs ou des notes divergents restent présentes après P1. Leur liste est conservée dans `p1_a_verifier`, mais aucun outil n’enregistre encore la décision du conseiller. Examiner en priorité celles qui arrivent à échéance avant P4. Les écarts de format téléphonique observés disparaissent après normalisation pour comparaison.
- **Mot de passe déguisé (P5).** Une saisie qui ressemble à un e-mail n'est pas masquée. Proposition : ne garder en clair que les e-mails présents dans `utilisateurs` et une liste fermée d'identifiants génériques.
- **Rechargement d'une base déjà triée.** Le chargeur ne supprime que ses trois tables : `journal_tri`, `p1_a_verifier`, `clients_inactifs_stats` et `clients_analyse` restent, et le cumul de P4 serait compté deux fois. Proposition : ajouter ces tables aux `DROP` de `Amaury_creation.sql`, ou toujours repartir d'un fichier neuf.
- **E-mails Google en clair dans le journal.** `rgpd/journal.py` enregistre l'e-mail complet à chaque connexion. Proposition : n'enregistrer que `id_utilisateur` quand le compte est connu.

---

<a id="planification"></a>
## 3. Planification (étape 14)

### Fréquence et responsabilités

| Procédure | Quand intervenir | Pourquoi et qui contrôle |
|---|---|---|
| P1 · Doublons | À chaque import, avant P2 | Le rapprochement exige la date de naissance. Le conseiller examine les conflits et le référent valide les décisions. Relever les identifiants signalés dès le premier passage. |
| P2 · Minimisation | Dès l’import, avant toute sélection newsletter | Corriger les choix et calculer la tranche avant de supprimer la date de naissance. Le conseiller vérifie les dates invalides. La tranche reste celle calculée à l’import. |
| P3 · Commentaires | Dès la saisie ou l’import, puis contrôle hebdomadaire | Réduire le temps d’exposition du texte libre. Le référent examine des notes modifiées et inchangées en environnement restreint et fait tester toute modification des motifs. |
| P4 · Inactifs | À l’import puis chaque jour | Le seuil de trois ans évolue chaque jour. Vérifier les dates douteuses et les paires en attente avant agrégation. |
| P5 · Connexions | Immédiatement après import, puis chaque jour | Les saisies brutes peuvent contenir des secrets. Le contrôle quotidien retire les traces qui viennent de dépasser un an. |
| P6 · Analyse | À la fin de chaque tri réussi | Reconstruire la table pour retirer les fiches expirées et répercuter les corrections. Contrôler le nombre de fiches et les pseudonymes partagés. |

**Import et entretien quotidien.** Pour un nouvel extrait complet, charger les CSV dans une base de préparation neuve et lancer immédiatement P1 à P6. Le chargeur réinitialise les tables sources. Le relancer sur la base de travail effacerait les événements Streamlit et pourrait doubler les cumuls. La tâche quotidienne traite uniquement la base existante. Les contrôles à la saisie restent à intégrer aux outils de collecte.

**Suivi manuel.** Chaque semaine, le référent vérifie les volumes de `journal_tri` et les erreurs de classement de P3. Chaque mois, il réexamine les règles de conservation, les doublons à e-mails différents et les éventuels secrets déguisés en adresses. Une évolution du script doit être testée sur une base isolée et relue par un autre membre.

### Automatisation Windows proposée

Le [lanceur quotidien](../scripts/planifier_tri.py) prépare la tâche `Flandres-Immo-RGPD-Tri` à **2 h, heure locale du poste**. Il utilise le Python qui l’a lancé, calcule la date à Paris et lit `SEL_PSEUDO` dans l’environnement ou le fichier local `depot/.env`. La clé ne figure pas dans la commande planifiée. La tâche exige une session Windows ouverte. Si le poste est éteint ou la session fermée, vérifier le passage manqué et relancer après contrôle.

Depuis `depot/`, avec l’environnement virtuel actif :

```powershell
# Vérifier la configuration sans enregistrer la tâche ni lancer le tri
python -B rgpd/scripts/planifier_tri.py

# Tester sur un fichier temporaire neuf avec une clé aléatoire
python -B rgpd/scripts/planifier_tri.py --tester
```

**État du test.** Configuration vérifiée et essai isolé réussi le 15/12/2026. P5 a retiré 1 954 événements à cette date, contre 1 950 avec la référence fixe du 14/12/2026 utilisée à l’étape 13. La tâche n’est pas installée. Son déclenchement à 2 h reste à vérifier après activation.

**Activation facultative.** La commande `python -B rgpd/scripts/planifier_tri.py --installer` enregistre la tâche. Elle déclenchera le tri sur `rgpd/donnees/projet.db`, avec suppressions définitives. Le mode `--executer` applique ce tri immédiatement. Pour retirer la tâche, utiliser `schtasks /Delete /TN Flandres-Immo-RGPD-Tri` et confirmer la suppression de la tâche.

**En cas d’échec.** Après un import, la personne qui lance le tri contrôle la sortie. Pour le passage quotidien, le référent vérifie chaque matin l’heure et le résultat de la dernière exécution dans le Planificateur, puis les compteurs dans `journal_tri`. Aucun courriel automatique n’est configuré. Si la tâche manque, échoue ou signale des anomalies, prévenir le référent, suspendre les usages concernés, vérifier l’état de la base et corriger la cause avant de relancer. Un code de sortie nul ne remplace pas la revue des conflits.
