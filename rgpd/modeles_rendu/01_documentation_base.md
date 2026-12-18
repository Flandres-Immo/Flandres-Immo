# 01 · Documentation de la base

**Groupe :**
**Membres :**
**À remplir : lundi 14 (étapes 2 à 6)**

> Remplissez dans l'ordre. Remplacez chaque `…` par votre réponse. Ne supprimez pas les titres.

---

<a id="constats"></a>
## 1. Constats d'exploration (étape 2)

Nombre de lignes et de colonnes de `crm_clients.csv` : 1245 lignes et 18 colonnes<br>
Nombre de lignes et de colonnes de `journal_connexions.csv` : 3272 lignes et 6 colonnes

Colonnes avec des valeurs manquantes, et combien :

`crm_clients.csv` :<br>
- date_dernier_achat :        173
- consentement_newsletter :   136
- commentaire_conseiller :    792

`journal_connexions.csv` :<br>
- Aucune valeur manquante.

Problèmes repérés dans le CRM (un par ligne, avec un exemple d'`id_client`) :
- Les téléphones ne sont pas tous au même format (01 99 00 72 88, +33 6 39 98 61 33, 06.39.98.32.71)
- Certains email contiennent des majuscules
- …

Problèmes repérés dans les commentaires (au moins 50 lus) :
- Certains commentaires sont vides.
- Certains commentaires contiennent des numéros de téléphone, des emails, des informations confidentielles (tout ça constitue des données personnelles)

Problèmes repérés dans le journal des connexions :
- Certains "identifiant_saisi" sont manquantes (ligne 2424)

---

<a id="modele"></a>
## 2. Modèle (étape 3)

Lien vers le MCD mis à jour (image ou fichier dans le dépôt) :<br>
[Lien_image_MCD](../../Images/franck_MCD.png)<br>
![MCD](../../Images/franck_MCD.png) <br>

Lien vers le MPD mis à jour :<br>
[Lien_image_MPD](../../Images/franck_MCD.png)<br>
![MPD](../../Images/franck_MPD.png) <br>

Entité CLIENT
- Identifiant : `id_client`
- Lien avec les tables de votre projet (oui/non, lequel, pourquoi) : `non nous ne faisons pas de liens entre la table clients et la table utilisateurs. Selon les problématiques métiers, les clients pourraient être liés (ou non) aux utilisateurs.`

Entité UTILISATEUR
- Identifiant : `email`
- D'où viennent les utilisateurs : `Ce sont les comptes pouvant se connecter à notre application (la liste est déterminée par les responsables de l'application qui choisissent qui peut accéder à l'application, par exemple si les clients doivent avoir accès à l'application alors on demandera au SI d'ajouter les clients dans la table utilisateurs), dans notre cas nous avons mis les 4 développeurs du projet (Taima, Amaury, Hassan et Franck) ainsi que Guillaume.`

Entité CONNEXION
- Identifiant : `id_evenement`

Association UTILISATEUR — CONNEXION
- Cardinalité côté UTILISATEUR, avec la phrase qui la justifie : `N, car un utilisateur peut avoir plusieurs connexions`
- Cardinalité côté CONNEXION, avec la phrase qui la justifie : `1, car à une connexion correspond 1 seul utilisateur`
- Que fait-on d'une tentative avec un identifiant inconnu : `On rejette la connexion`

---

<a id="scripts"></a>
## 3. Scripts (étape 4)

Chemin du script SQL de création : [../SQL/franck_DB.sql](../SQL/franck_DB.sql)<br>
Chemin du script de chargement : [../SQL/franck_script.sql](../SQL/franck_script.sql)<br>
Commande pour tout recréer depuis zéro : ```py rgpd/SQL/franck_script.py``` <br>

Contraintes posées (clé primaire, clé étrangère, NOT NULL, CHECK…) et pourquoi :
- `PK table clients : id_client`<br>
- `PK table connexions : id_evenement`<br>
- `PK table utilisateurs : id_utilisateur`<br>
- `FK table connexions : identifiant_saisi`

- `civilite TEXT NOT NULL CHECK (civilite IN ('Mme', 'M.'))` pour vérifier que "civilité" appartient à l'ENUM {Mme, M.}
- `resultat TEXT NOT NULL CHECK (resultat IN ('succes', 'echec'))` pour vérifier que "resultat" appartient à {succes, echec}
- `role_utilisateur TEXT NOT NULL CHECK (role_utilisateur IN ('User', 'Manager', 'Admin'))` pour vérifier que "role_utilisateur" appartient à {user, Manager, Admin}

- `nom, prenom, email, telephone, date_naissance, adresse, code_postal, ville, date_creation, date_dernier_achat, date_dernier_contact, nb_achats, montant_total_eur,  consentement_newsletter, canal_acquisition, commentaire_conseiller` sont `NOT NULL` parce qu'ils sont tous présents dans le CSV clients.

Le script est-il rejouable ? Comment l'avez-vous vérifié : `OUI si on le rejoue il supprime le ficher .DB et recommence la création des tables puis le remplissage`

Nombre de lignes chargées :
- clients : 1245
- utilisateurs : 5
- connexions : 3272

Journalisation depuis l'application (étape 5)
- Fichier et fonction modifiés : `Fichier app.py`, `Fonction : journaliser`
- Ce qui est enregistré à chaque tentative : `Un id_evenement est créé, on eregistre : l'horodatage, l'identifiant_saisi, l'adresse_ip, le résultat (échec ou succès), et le navigateur`
- Ce qui n'est jamais enregistré, et pourquoi : `Les informations personnelles ne sont pas enregistrées pour des raisons RGPD`
- Limite connue (hébergement, redéploiement) : `...`

---

<a id="dictionnaire"></a>
## 4. Dictionnaire des données (étape 6)

> Une fiche par colonne. Copiez le bloc autant de fois que nécessaire.

### Table : clients

**Colonne :** `id_client`
- Type : `VARCHAR`
- Signification : `Identifiant unique d'un client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format : CLI + numéro à 5 chiffres`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `civilite`
- Type : `ENUM (Mme ou M.)` 
- Signification : `Civilité du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format : Mme ou M.`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `nom`
- Type : `VARCHAR` 
- Signification : `Nom du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Chaine de caractères`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `prenom`
- Type : `VARCHAR` 
- Signification : `Prénom du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Chaine de caractères`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `email`
- Type : `VARCHAR` 
- Signification : `Email du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format email`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `telephone`
- Type : `VARCHAR` 
- Signification : `téléphone du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Il y a plusieurs formats différents dans le fichier CSV (parfois avec des espaces, parfois avec des points)`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `date_naissance`
- Type : `DATE` 
- Signification : `Date de naissance du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Date`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `adresse`
- Type : `VARCHAR` 
- Signification : `Adresse du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Chaine de caractères`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `code postal`
- Type : `INTEGER` 
- Signification : `Code postal de l'adresse du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Numérique`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `ville`
- Type : `INTEGER` 
- Signification : `Ville dans l'adresse du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Chaine de caractère`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `date_creation`
- Type : `DATE` 
- Signification : `Date de création de la fiche client dans le registre`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format Date`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `date_dernier_achat`
- Type : `DATE` 
- Signification : `Date de dernier achat du client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format Date`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `date_dernier_contact`
- Type : `DATE` 
- Signification : `Date de dernier contact avec le client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format Date`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `nb_achats`
- Type : `INTEGER` 
- Signification : `Nombre d'achats effectués par le client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Entier (0 par défaut)`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `montant_total_euro`
- Type : `FLOAT` 
- Signification : `Montant total des achats effectués`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Numérique décimal (positif)`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `consentement_newsletter`
- Type : `BOOLEAN` 
- Signification : `Détermine si le client a autorisé l'envoi de la newsletter`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `True ou False`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `canal_acquisition`
- Type : `VARCHAR` 
- Signification : `Détermine comment le client a découvert la société (salon, recommandation etc.)`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format texte`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `commentaire_conseiller`
- Type : `TEXT` 
- Signification : `Commentaire textes écrit par un conseiller (ou plusieurs conseillers) qui ont eu affaire au client`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Texte libre pour écrire ce que l'on souhaite`
- Donnée personnelle (oui/non) : `Non`


### Table : utilisateurs

**Colonne :** `email`
- Type : `VARCHAR` 
- Signification : `email de l'utilisateur`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format email`
- Donnée personnelle (oui/non) : `Oui`

**Colonne :** `role_utilisateur`
- Type : `ENUM parmi : (User, Manager, Admin)` 
- Signification : `Détermine le rôle de l'utilisateur lorsqu'il se connecte à l'application, selon le rôle il n'aura pas accès aux mêmes fonctionnalités`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format ENUM (choix dans une liste)`
- Donnée personnelle (oui/non) : `Non`


### Table : journal_connexions

**Colonne :** `id_evenement`
- Type : `VARCHAR` 
- Signification : `ID unique de l'évènement de connexion`
- Brute ou calculée : `Brute (fournie dans le fichier CSV)`
- Valeurs possibles ou format : `Format EVT + numéro`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `horodatage`
- Type : `DATETIME` 
- Signification : `Heure + date de la tentative de connexion`
- Brute ou calculée : `Brute (fournie dans le fichier CSV) puis lors de nouvelle connexion on le génère automatiquement pour l'ajouter en base`
- Valeurs possibles ou format : `Format EVT + numéro à 6 chiffres`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `identifiant_saisi`
- Type : `VARCHAR` 
- Signification : `Email saisi par la personne qui a essayé de se connecter à l'applicasion`
- Brute ou calculée : `Brute (fournie dans le fichier CSV) puis lors de nouvelle connexion on le récupère du portail Google pour l'ajouter en base`
- Valeurs possibles ou format : `Format EVT + numéro`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `adresse_ip`
- Type : `VARCHAR` 
- Signification : `Adresse IP de l'ordinateur de la personne ayant tenté de se connecter`
- Brute ou calculée : `Brute (fournie dans le fichier CSV) puis récupérer lors d'une tentative de connexion pour être ajouté en base`
- Valeurs possibles ou format : `XXX.XXX.XXX.XXX`
- Donnée personnelle (oui/non) : `Non`

**Colonne :** `resultat`
- Type : `ENUM (echec, succes)` 
- Signification : `détermine si la connexion est autorisée ou non`
- Brute ou calculée : `Brute (fournie dans le fichier CSV) puis déterminer par l'application pour autoriser ou non l'accès et finalement enregistré en base`
- Valeurs possibles ou format : `Parmi (succes, echec)`
- Donnée personnelle (oui/non) : `Non`

---

<a id="transformations"></a>
## 5. Transformations au chargement (étape 6)

> Une fiche par transformation. Les transformations des procédures de tri (mercredi) vont dans le fichier 03.

**Transformation 1 - Cellules vides**

- Ce qui est fait : Chaque chaîne vide devient ```None``` en Python puis ```NULL``` dans SQLite.
- Pourquoi : Distinguer une information absente d’une valeur renseignée. Un consentement absent ne vaut pas accord.
- Exemple avant/après : Pour consentement_newsletter, une cellule vide du CSV devient NULL dans SQLite.
- Colonnes concernées : Dans clients, date_dernier_achat (173), consentement_newsletter (136) et commentaire_conseiller (792).
- Nombre de lignes modifiées : 907 fiches distinctes sur 1 245, soit 1 101 cellules. Plusieurs champs peuvent manquer sur une même fiche.
- Où dans le code (fichier, fonction) : [Amaury_charger.py](https://github.com/Flandres-Immo/Flandres-Immo-RGPD/blob/amaury/rgpd/scripts/Amaury_charger.py), fonction lire().

**Transformation 2 - Conversion numérique**
- Ce qui est fait : SQLite convertit les chaînes du CSV en entiers pour les quantités et en nombres réels pour les montants à l’insertion.
- Pourquoi : Permettre les calculs et contrôler le type et le signe des valeurs.
- Exemple avant/après : Pour ```CLI00001```, les chaînes « 4 » et « 645.73 » deviennent respectivement l’entier ```4``` et le réel ```645.73```.
- Colonnes concernées : ```clients.nb_achats``` et ```clients.montant_total_eur```.
- Nombre de lignes modifiées : 1 245 fiches, soit 1 245 valeurs par colonne.
- Où dans le code (fichier, fonction) : [Amaury_charger.py](https://github.com/Flandres-Immo/Flandres-Immo-RGPD/blob/amaury/rgpd/scripts/Amaury_charger.py), fonction charger(), avec les types définis dans [Amaury_creation.sql](https://github.com/Flandres-Immo/Flandres-Immo-RGPD/blob/amaury/rgpd/scripts/Amaury_creation.sql).

**Transformation 3 - Création des comptes**
- Ce qui est fait : Le chargeur retient les 2 867 succès, extrait les adresses distinctes, les trie puis les numérote à partir de 1.
- Pourquoi : Créer un compte par adresse ayant réussi à se connecter et reproduire les mêmes identifiants avec les mêmes fichiers.
- Exemple avant/après : La première adresse dans l’ordre alphabétique des comptes retenus reçoit ```id_utilisateur = 1```, quel que soit son nombre de succès.
- Colonnes concernées : ```journal_connexions.resultat``` et ```identifiant_saisi``` en entrée, ```utilisateurs.email``` en sortie.
- Nombre de lignes modifiées : 8 lignes créées dans utilisateurs. Les 3 272 événements sources sont conservés.
- Où dans le code (fichier, fonction) : [Amaury_charger.py](https://github.com/Flandres-Immo/Flandres-Immo-RGPD/blob/amaury/rgpd/scripts/Amaury_charger.py), fonction ```charger()```.

**Transformation 4 - Rattachement des tentatives**
- Ce qui est fait : Le chargeur recherche l’identifiant saisi parmi les e-mails des comptes, même en cas d’échec. Il inscrit la clé trouvée ou ```NULL```.
- Pourquoi : Relier les tentatives aux comptes connus tout en conservant les essais inconnus.
- Exemple avant/après : Pour ```EVT00339```, on rattache l’événement à l'identifiant saisi.
- Colonnes concernées : ```journal_connexions.identifiant_saisi``` et ```utilisateurs.email```.
- Nombre de lignes modifiées : 3 272 événements traités, dont 3 200 avec une clé renseignée et 72 avec NULL.
- Où dans le code (fichier, fonction) : [Amaury_charger.py](https://github.com/Flandres-Immo/Flandres-Immo-RGPD/blob/amaury/rgpd/scripts/Amaury_charger.py), fonction ```charger()```.

## Données conservées en l’état à l’import
- Codes postaux. Les 76 codes commençant par zéro ont déjà cinq chiffres dans le CSV. Le stockage en ```TEXT``` préserve ce zéro, par exemple 02100 pour ```CLI00021```.
- Doublons et formats de saisie. Le chargeur conserve les fiches distinctes, la casse des noms et des e-mails ainsi que les séparateurs des téléphones. Ces valeurs permettent de comparer les fiches et de justifier les rapprochements lors de P1.
- Consentement. Les 136 absences de réponse restent identifiables grâce à ```NULL```. La règle de la PME les traite comme un refus pour l’envoi de la newsletter, sans les confondre avec un refus explicite dans la base.
- Commentaires. Le texte est conservé pour que P3 puisse repérer les mentions à examiner et mesurer les corrections.
- Ancienneté. Les dates de dernier contact et les horodatages du journal sont repris sans filtrage. P4 et P5 pourront ainsi appliquer leurs durées de conservation respectives à la date de référence du 14 décembre 2026.

## Masquage des mots de passe confié à P5
Le chargeur ne masque rien : les 12 événements contenant un mot de passe saisi par erreur (ex. EVT00118) sont chargés tels quels. C'est la procédure P5 de tri_rgpd.py qui les détecte et les remplace par ```[masqué]```, ce qui permet de prouver son fonctionnement. Comme P5 supprime d'abord les événements de plus d'un an, elle ne masque que les saisies récentes. Le tri doit être lancé juste après chaque chargement, pour que les mots de passe ne restent pas en clair dans la base.