# 01 · Documentation de la base

**Groupe :** Flandres-Immo
**Membres :** Amaury Ducoulombier, Franck Le Fur, Taïma Ouissi, Hassan Tahiri
**À remplir : lundi 14 (étapes 2 à 6)**

> Remplissez dans l'ordre. Remplacez chaque `...` par votre réponse. Ne supprimez pas les titres.

---

<a id="constats"></a>
## 1. Constats d'exploration (étape 2)

Nombre de lignes et de colonnes de `crm_clients.csv` : 1245 lignes et 18 colonnes
Nombre de lignes et de colonnes de `journal_connexions.csv` : 3272 lignes et 6 colonnes

Colonnes avec des valeurs manquantes, et combien :
- Pour le fichier journal de connexion, aucune colonne avec des valeurs manquantes.
- Pour le fichier CRM, il y a 3 colonnes avec des valeurs manquantes :  
    - `date_dernier_achat` = 173 valeurs manquantes
    - `consentement_newsletter` = 136 valeurs manquantes
    - `commentaire_conseiller` = 792 valeurs manquantes

Problèmes repérés dans le CRM (un par ligne, avec un exemple d'`id_client`) :

> Le brief prévient : « deux personnes peuvent avoir le même nom ». C'est donc l'e-mail qui permettra de repérer les doublons. Avant tout, on vérifie s'il est saisi proprement.

- civilite : seulement M. (634) et Mme (611), pas de vide. Rien à signaler.
- consentement_newsletter : oui (691), non (418) et 136 vides. On retrouve les 136 manquants. Le brief dit qu'un consentement vide vaut non. On le note comme constat.
- canal_acquisition : 6 valeurs propres, toutes bien orthographiées. Rien à signaler.
- Doublon probable. Les fiches CLI00017 et CLI01228 ont le même nom, le même prénom et la même adresse e-mail.
- Saisie des noms et prénoms hétérogène. Les fiches CLI00031 et CLI00234 partagent la même adresse e-mail, mais affichent Dupont / Cédric et DUPONT / Cedric.
- Formats de téléphone hétérogènes. Le numéro de CLI00001 est au format national avec des espaces, celui de CLI00002 commence par +33 et celui de CLI00005 utilise des points.
- Homonymes. 101 couples nom + prénom apparaissent sur plusieurs fiches, souvent avec des e-mails différents : ce sont des personnes différentes, à ne pas fusionner comme des doublons.
- Casse incohérente. 32 noms sont saisis tout en majuscules (ex. CLI00028) et 5 e-mails contiennent des majuscules (ex. CLI00478), ce qui masque des doublons.
- Codes postaux à lire en texte. Dans le CSV, les 1 245 codes postaux ont bien 5 chiffres, mais lus comme des nombres, 76 perdent leur zéro initial (ex. CLI00021 : 2100 au lieu de 02100 pour Saint-Quentin). La colonne doit donc être chargée en texte.
- Mineurs de moins de 15 ans. 12 clients ont moins de 15 ans au 14/12/2026, dont 5 avec un consentement newsletter à « oui » (ex. CLI00238), qui n'est pas valable seul.
- Prospects incohérents. 7 fiches ont nb_achats = 0 mais une date de dernier achat et un montant (ex. CLI00274) : c'est pourquoi on compte 180 prospects pour seulement 173 dates d'achat vides.
- Fiches conservées au-delà de la durée autorisée. 369 fiches n'ont eu aucun contact émanant de la personne depuis plus de 3 ans au 14/12/2026 (ex. CLI00001), dont 103 prospects.

Problèmes repérés dans les commentaires (au moins 50 lus) :
- Coordonnées dans le texte libre. Numéro de téléphone du conjoint sur CLI00011 et adresse e-mail professionnelle sur CLI00107.
- Données bancaires. Un IBAN figure dans le commentaire de CLI00021 et CLI00063.
- Données sensibles. Un arrêt maladie est mentionné sur CLI00081, un mandat syndical sur CLI00070 et le fait d'être enceinte sur CLI00008, CLI00040 et CLI00109.
- Jugement sur la personne. Le commentaire de CLI00069 contient une appréciation péjorative sur son comportement au téléphone.

Les coordonnées et les IBAN eux-mêmes ne sont pas recopiés ici : l'`id_client` suffit à documenter le constat.

Problèmes repérés dans le journal des connexions :
- Durée de conservation dépassée. Le journal contient 1 950 événements sur 3 272 antérieurs au 14 décembre 2025, soit environ 60 %. Par exemple, l’événement EVT00001 date du 1er juin 2024 à 08:07:42.
- Mots de passe saisis à la place de l'identifiant. 12 événements contiennent un mot de passe en clair dans `identifiant_saisi`, soit 6 mots de passe différents (ex. EVT00118).
- Tentatives sur des comptes génériques ou inconnus. 60 échecs sur `admin`, `root`, `test`, `direction@…` et `stagiaire@…` (ex. EVT00012), qui peuvent signaler une tentative d'intrusion.

---

<a id="modele"></a>
## 2. Modèle (étape 3)

Lien vers le MCD mis à jour (image ou fichier dans le dépôt) : …
Lien vers le MPD mis à jour : …

Entité CLIENT
- Identifiant : id_client
- Lien avec les tables de votre projet (oui/non, lequel, pourquoi) : Non. Les tables du projet décrivent le marché immobilier (ventes DVF, loyers, revenus), pas les clients de la PME. Le code postal ne permet pas de faire le lien : la table `communes` utilise le code INSEE, qui est différent du code postal.
- Associations : aucune. CLIENT n'est relié à aucune autre entité du modèle, car aucun e-mail du CRM n'apparaît dans le journal des connexions.

Entité UTILISATEUR
- Identifiant : id_utilisateur
- D'où viennent les utilisateurs : Comptes Google qui se connectent à l'application (authentification `st.login` dans `app.py`). La table a deux sources. D'une part, les 8 identifiants du journal qui ont au moins une connexion réussie : ce sont les comptes historiques des salariés de la PME (domaine `pme-exemple.fr`). D'autre part, les 5 comptes de l'équipe listés dans `rgpd/donnees/utilisateurs.csv`, la liste des personnes habilitées tenue par l'administrateur. Seule cette liste ouvre l'accès à l'application. Ce ne sont pas des clients : aucun des 19 identifiants du journal ne figure parmi les e-mails du CRM. Il n'y a donc pas d'association entre CLIENT et CONNEXION.
- Attribut de rattachement : `email`. Au chargement, on compare `identifiant_saisi` du journal à `utilisateur.email` pour rattacher chaque événement à un compte, ou le laisser sans compte (NULL).

Entité CONNEXION
- Identifiant : id_evenement

Association UTILISATEUR — CONNEXION

UTILISATEUR (0,N) ─── EST ASSOCIÉ À ─── (0,1) CONNEXION

- Cardinalité côté UTILISATEUR, avec la phrase qui la justifie : Un utilisateur peut avoir zéro à plusieurs tentatives de connexion. Les 8 comptes issus du journal ont tous au moins une connexion. En revanche, un compte habilité qui ne s'est pas encore connecté n'en a aucune : c'est le cas, au 16 décembre 2026, de 4 des 5 comptes de l'équipe.
- Cardinalité côté CONNEXION, avec la phrase qui la justifie : Une tentative est associée à zéro ou un utilisateur. Si l’identifiant saisi est inconnu, on conserve l’événement sans le rattacher à un compte. Les données le confirment : sur les 19 identifiants du journal, 11 ne correspondent à aucun utilisateur (`admin`, `root`, `test`, `direction@…`, `stagiaire@…` et 6 mots de passe différents saisis par erreur dans 12 événements), soit 72 événements sans compte.
- Que fait-on d'une tentative avec un identifiant inconnu : L'événement est conservé sans être rattaché à un compte : la clé étrangère `id_utilisateur` reste vide (NULL). On le garde car une série d'échecs avec des identifiants inconnus peut signaler une tentative d'intrusion.

---

<a id="scripts"></a>
## 3. Scripts (étape 4)

- [Script SQL de création](../scripts/Amaury_creation.sql)
- [Script Python de chargement](../scripts/Amaury_charger.py)

Depuis la racine du dépôt (`depot/`), avec Python 3 et sa bibliothèque standard :

```powershell
python rgpd/scripts/Amaury_charger.py
```

Le script crée `rgpd/donnees/projet.db` au format SQLite attendu par `tri_rgpd.py`. Il remplace les trois tables ci-dessous dans une seule transaction. En cas d’erreur, SQLite annule les changements. **Une relance réussie efface les événements ajoutés par l’application et rétablit les données des CSV avant tri.** La base DuckDB du tableau de bord reste indépendante.

Contraintes posées et justification :

- Les clés primaires `id_client`, `id_utilisateur` et `id_evenement` identifient chaque ligne. Seul l’e-mail utilisateur est unique. Les doublons du CRM restent disponibles pour le tri.
- Les identifiants ayant au moins un succès sont triés par ordre alphabétique pour attribuer des numéros stables sur les mêmes fichiers. Chaque tentative, même en échec, est rattachée par égalité exacte de l’e-mail. La clé étrangère reste à `NULL` pour un compte inconnu ou supprimé.
- Les champs obligatoires sont `NOT NULL`. Les cellules vides du CRM deviennent `NULL` pour la date du dernier achat, le consentement et le commentaire. Un consentement absent ne vaut pas accord. L’adresse IP est facultative pour les événements de l’application.
- Les contrôles `CHECK` limitent la civilité à M. ou Mme, le consentement renseigné à oui ou non et le résultat à succes ou echec. Le nombre d’achats doit être entier. Les quantités et montants doivent être positifs ou nuls. Les codes postaux restent en texte sur cinq chiffres pour conserver les zéros initiaux.

**Vérification du rechargement.** Deux exécutions successives sur la même base ont produit des exports SQL identiques (`iterdump()`). `PRAGMA foreign_key_check` n’a signalé aucune violation.

Nombre de lignes chargées :

- clients : 1 245
- utilisateurs : 13, soit 8 comptes issus du journal et 5 comptes habilités de `utilisateurs.csv`
- connexions : 3 272, dont 72 sans compte. Parmi ces 72 événements, 60 portent sur des identifiants génériques ou inconnus et 12 contiennent un mot de passe saisi par erreur (6 mots de passe différents). Ces 12 saisies sont chargées telles quelles : leur masquage est confié à la procédure P5 de `tri_rgpd.py`, lancée juste après le chargement.

### Journalisation depuis l'application (étape 5)

**Fichier et fonction modifiés.** Dans [journal.py](../journal.py), la fonction `journaliser(identifiant, succes)`, adaptée du brief et appelée par [`app.py`](../../app.py), écrit dans la table `journal_connexions` de `rgpd/donnees/projet.db`. L’application l’appelle dès qu’elle constate que la session Streamlit est authentifiée. Le témoin `st.session_state["connexion_journalisee"]` évite une nouvelle écriture lorsque l’utilisateur change de filtre dans la même session.

**Contrôle des habilitations.** Après la connexion Google, `app.py` vérifie avec `est_autorise(email)` de [journal.py](../journal.py) que l’adresse figure dans `rgpd/donnees/utilisateurs.csv`. La comparaison ignore la casse et les espaces. Le fichier est relu à chaque appel, ce qui applique un ajout ou un retrait sans redémarrer l’application. Une personne absente de la liste voit le message « Vous n’êtes pas habilité à accéder à cette application », avec un bouton de déconnexion. L’exécution s’arrête là (`st.stop()`) et aucun onglet n’est construit. Si le fichier manque ou est illisible, tout le monde est refusé. Le fichier contient aussi une colonne `role_utilisateur` (`Admin` ou `User`), que l’application n’exploite pas encore. Comme la base, ce fichier est exclu du dépôt (`*.csv`).

**Données enregistrées.** Chaque événement reçoit un identifiant préfixé par `APP`, un horodatage, l’e-mail fourni par Google et le résultat : `succes` pour un compte habilité, `echec` pour un compte refusé par le contrôle des habilitations. Le refus est noté une seule fois par session (témoin `st.session_state["refus_journalise"]`). Si cet e-mail correspond à un compte de la table `utilisateurs`, la fonction renseigne `id_utilisateur`. Sinon, cette clé reste à `NULL`. Le champ `navigateur` contient la mention `application` et `adresse_ip` reste à `NULL`.

**Limites de l’authentification Google.** Google vérifie le mot de passe. L’application ne le reçoit jamais et ne le conserve donc pas dans le journal. Elle ne voit pas non plus les échecs de saisie chez Google. Une nouvelle session Streamlit peut retrouver un compte déjà authentifié et produire un événement sans nouvelle saisie des identifiants. Le journal compte donc les sessions authentifiées observées par l’application.

**Vérifications du 15 décembre 2026.** Les changements de filtres testés n’ont ajouté aucune ligne. Lors du test de déconnexion, le compteur est resté à 3 277 événements. La reconnexion suivante a ajouté un seul succès à 13 h 16 min 07 s, portant le total à 3 278 événements, dont 6 préfixés par `APP`. L’origine des écritures supplémentaires observées lors des premiers essais reste indéterminée.

**Vérifications du 16 décembre 2026 (contrôle des habilitations).** Avec un compte présent dans `utilisateurs.csv`, l’application s’ouvre et un `succes` est enregistré. Après mise en commentaire de ce compte dans le fichier, plusieurs tentatives dans deux sessions ont affiché le message de refus et ajouté deux `echec`, un par session, rattachés au compte (`id_utilisateur` = 10). Une fois la ligne rétablie, la reconnexion a ajouté un `succes`.

**Hébergement et redéploiement.** Le journal est stocké dans un fichier SQLite local. Sur Streamlit Community Cloud, un redéploiement peut entraîner la perte des événements ajoutés depuis le dernier déploiement. De même, `utilisateurs.csv` n’étant pas dans le dépôt, il est absent de la version en ligne : tous les comptes y seraient refusés. Le mode de mise à disposition de la liste en ligne reste à décider.

---

<a id="dictionnaire"></a>
## 4. Dictionnaire des données (étape 6)

Le type indiqué est celui de SQLite. Les formats décrivent les valeurs observées ou produites par l’application. Les champs sont obligatoires sauf mention de `NULL`. Une valeur est dite brute lorsqu’elle est fournie par la source, même si le CRM a déjà calculé un total.

La qualification de donnée personnelle tient compte du lien avec la fiche ou l’événement. Par exemple, le montant des achats et le résultat d’une connexion renseignent sur l’activité d’une personne lorsqu’ils lui sont rattachés.

Les contraintes sont celles de [la définition SQL](../scripts/Amaury_creation.sql). Les formats observés, comme les dates `AAAA-MM-JJ`, ne sont contrôlés par SQLite que si une contrainte le prévoit. Les fonctions `charger()` et `journaliser()` se trouvent respectivement dans [Amaury_charger.py](../scripts/Amaury_charger.py) et [journal.py](../journal.py).

### Table : clients

**Colonne :** `id_client`
- Source : `crm_clients.csv`, champ `id_client`
- Contraintes SQL : `PRIMARY KEY`, `NOT NULL`
- Type : `TEXT`
- Signification : Identifiant unique de la fiche CRM (clé primaire)
- Brute ou calculée : Brute
- Valeurs possibles ou format : CLI suivi de cinq chiffres
- Donnée personnelle (oui/non) : oui

**Colonne :** `civilite`
- Source : `crm_clients.csv`, champ `civilite`
- Contraintes SQL : `NOT NULL` et `CHECK` limité à `M.` ou `Mme`
- Type : `TEXT`
- Signification : Civilité déclarée
- Brute ou calculée : Brute
- Valeurs possibles ou format : M. ou Mme
- Donnée personnelle (oui/non) : oui

**Colonne :** `nom`
- Source : `crm_clients.csv`, champ `nom`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Nom de famille
- Brute ou calculée : Brute
- Valeurs possibles ou format : Texte, casse et accents conservés
- Donnée personnelle (oui/non) : oui

**Colonne :** `prenom`
- Source : `crm_clients.csv`, champ `prenom`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Prénom
- Brute ou calculée : Brute
- Valeurs possibles ou format : Texte, casse et accents conservés
- Donnée personnelle (oui/non) : oui

**Colonne :** `email`
- Source : `crm_clients.csv`, champ `email`
- Contraintes SQL : `NOT NULL` sans unicité
- Type : `TEXT`
- Signification : Adresse électronique de contact
- Brute ou calculée : Brute
- Valeurs possibles ou format : Adresse e-mail, doublons admis
- Donnée personnelle (oui/non) : oui

**Colonne :** `telephone`
- Source : `crm_clients.csv`, champ `telephone`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Numéro de contact
- Brute ou calculée : Brute
- Valeurs possibles ou format : Format national ou international, séparateurs conservés
- Donnée personnelle (oui/non) : oui

**Colonne :** `date_naissance`
- Source : `crm_clients.csv`, champ `date_naissance`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Date de naissance de la personne
- Brute ou calculée : Brute
- Valeurs possibles ou format : AAAA-MM-JJ
- Donnée personnelle (oui/non) : oui

**Colonne :** `adresse`
- Source : `crm_clients.csv`, champ `adresse`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Numéro et voie de l’adresse postale
- Brute ou calculée : Brute
- Valeurs possibles ou format : Texte libre
- Donnée personnelle (oui/non) : oui

**Colonne :** `code_postal`
- Source : `crm_clients.csv`, champ `code_postal`
- Contraintes SQL : `NOT NULL` et `CHECK` imposant cinq chiffres
- Type : `TEXT`
- Signification : Code postal de l’adresse
- Brute ou calculée : Brute
- Valeurs possibles ou format : Cinq chiffres, zéro initial conservé
- Donnée personnelle (oui/non) : oui

**Colonne :** `ville`
- Source : `crm_clients.csv`, champ `ville`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Commune de résidence
- Brute ou calculée : Brute
- Valeurs possibles ou format : Nom de commune
- Donnée personnelle (oui/non) : oui

**Colonne :** `date_creation`
- Source : `crm_clients.csv`, champ `date_creation`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Date de création de la fiche CRM
- Brute ou calculée : Brute
- Valeurs possibles ou format : AAAA-MM-JJ
- Donnée personnelle (oui/non) : oui

**Colonne :** `date_dernier_achat`
- Source : `crm_clients.csv`, champ `date_dernier_achat`
- Contraintes SQL : `NULL` autorisé
- Type : `TEXT`
- Signification : Date du dernier achat renseigné
- Brute ou calculée : Brute
- Valeurs possibles ou format : AAAA-MM-JJ ou NULL
- Donnée personnelle (oui/non) : oui

**Colonne :** `date_dernier_contact`
- Source : `crm_clients.csv`, champ `date_dernier_contact`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Dernière démarche de la personne auprès de la PME, hors relances de la PME
- Brute ou calculée : Brute
- Valeurs possibles ou format : AAAA-MM-JJ
- Donnée personnelle (oui/non) : oui

**Colonne :** `nb_achats`
- Source : `crm_clients.csv`, champ `nb_achats`
- Contraintes SQL : `NOT NULL` et `CHECK` imposant un entier supérieur ou égal à zéro
- Type : `INTEGER`
- Signification : Nombre d’achats enregistré dans le CRM
- Brute ou calculée : Brute (total fourni par le CRM)
- Valeurs possibles ou format : Entier positif ou nul. Zéro désigne un prospect
- Donnée personnelle (oui/non) : oui

**Colonne :** `montant_total_eur`
- Source : `crm_clients.csv`, champ `montant_total_eur`
- Contraintes SQL : `NOT NULL` et `CHECK` imposant un réel supérieur ou égal à zéro
- Type : `REAL`
- Signification : Montant cumulé des achats en euros
- Brute ou calculée : Brute (total fourni par le CRM)
- Valeurs possibles ou format : Nombre positif ou nul, point décimal
- Donnée personnelle (oui/non) : oui

**Colonne :** `consentement_newsletter`
- Source : `crm_clients.csv`, champ `consentement_newsletter`
- Contraintes SQL : `NULL` autorisé, `CHECK` limité à `oui` ou `non` si renseigné
- Type : `TEXT`
- Signification : Choix concernant la réception de la newsletter
- Brute ou calculée : Brute
- Valeurs possibles ou format : oui, non ou NULL. Seul oui indique un accord déclaré
- Donnée personnelle (oui/non) : oui

**Colonne :** `canal_acquisition`
- Source : `crm_clients.csv`, champ `canal_acquisition`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Canal par lequel la personne a connu la PME
- Brute ou calculée : Brute
- Valeurs possibles ou format : magasin, recommandation, réseaux sociaux, salon, site web ou téléphone
- Donnée personnelle (oui/non) : oui

**Colonne :** `commentaire_conseiller`
- Source : `crm_clients.csv`, champ `commentaire_conseiller`
- Contraintes SQL : `NULL` autorisé
- Type : `TEXT`
- Signification : Notes du conseiller sur la fiche
- Brute ou calculée : Brute
- Valeurs possibles ou format : Texte libre ou NULL. Peut contenir des informations sensibles
- Donnée personnelle (oui/non) : oui

### Table : utilisateurs

**Colonne :** `id_utilisateur`
- Source : `Amaury_charger.py`, numérotation des comptes dans `charger()`
- Contraintes SQL : `INTEGER PRIMARY KEY` (unique, attribuée par SQLite si omise)
- Type : `INTEGER`
- Signification : Identifiant interne du compte (clé primaire)
- Brute ou calculée : Calculée par numérotation des e-mails triés du journal, suivis des comptes de `utilisateurs.csv` dans l’ordre du fichier
- Valeurs possibles ou format : Entier de 1 à 13 au chargement : 1 à 8 pour les comptes du journal, 9 à 13 pour les comptes habilités
- Donnée personnelle (oui/non) : oui

**Colonne :** `email`
- Source : `journal_connexions.csv`, champ `identifiant_saisi` des événements réussis, dédoublonné par `charger()`, puis colonne `email` de `utilisateurs.csv` (adresses absentes du journal)
- Contraintes SQL : `NOT NULL` et `UNIQUE`
- Type : `TEXT`
- Signification : Adresse d’un compte ayant au moins une connexion réussie dans le CSV du journal, ou d’un compte habilité par l’administrateur
- Brute ou calculée : Brute, extraite du journal après sélection des comptes ou reprise de la liste des habilitations
- Valeurs possibles ou format : Adresse e-mail unique
- Donnée personnelle (oui/non) : oui

### Table : journal_connexions

**Colonne :** `id_evenement`
- Source : `journal_connexions.csv` pour l’import. Pour les sessions Streamlit, identifiant généré à partir de l’horodatage dans `journaliser()`
- Contraintes SQL : `PRIMARY KEY`, `NOT NULL`
- Type : `TEXT`
- Signification : Identifiant unique de l’événement (clé primaire)
- Brute ou calculée : Brute dans le CSV, générée par l’application pour les nouvelles sessions
- Valeurs possibles ou format : EVT suivi de cinq chiffres ou APP suivi de la date, de l’heure et des microsecondes
- Donnée personnelle (oui/non) : oui

**Colonne :** `horodatage`
- Source : `journal_connexions.csv` pour l’import. Pour les sessions Streamlit, heure de Paris dans `journaliser()`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Date et heure de l’événement
- Brute ou calculée : Brute dans le CSV, générée à l’heure de Paris dans l’application
- Valeurs possibles ou format : AAAA-MM-JJ HH:MM:SS
- Donnée personnelle (oui/non) : oui

**Colonne :** `identifiant_saisi`
- Source : `journal_connexions.csv` pour l’import. Pour les sessions Streamlit, e-mail Google transmis par `app.py` dans `journaliser()`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Identifiant présenté ou adresse transmise par Google
- Brute ou calculée : Brute à l’import. Les mots de passe saisis par erreur sont masqués ensuite par P5
- Valeurs possibles ou format : Identifiant, e-mail ou [masqué] après P5
- Donnée personnelle (oui/non) : oui

**Colonne :** `adresse_ip`
- Source : `journal_connexions.csv` pour l’import. Pour les sessions Streamlit, champ laissé à `NULL` dans `journaliser()`
- Contraintes SQL : `NULL` autorisé
- Type : `TEXT`
- Signification : Adresse réseau d’origine de la tentative
- Brute ou calculée : Brute dans le CSV, non collectée par l’application
- Valeurs possibles ou format : Adresse IP ou NULL pour l’application
- Donnée personnelle (oui/non) : oui

**Colonne :** `resultat`
- Source : `journal_connexions.csv` pour l’import. Pour les sessions Streamlit, résultat transmis par `app.py` dans `journaliser()`
- Contraintes SQL : `NOT NULL` et `CHECK` limité à `succes` ou `echec`
- Type : `TEXT`
- Signification : Issue de la tentative
- Brute ou calculée : Brute dans le CSV, déterminée par l’application pour les sessions observées (succes)
- Valeurs possibles ou format : succes ou echec
- Donnée personnelle (oui/non) : oui

**Colonne :** `navigateur`
- Source : `journal_connexions.csv` pour l’import. Pour les sessions Streamlit, valeur fixe `application` dans `journaliser()`
- Contraintes SQL : `NOT NULL`
- Type : `TEXT`
- Signification : Navigateur et système déclarés dans le journal source
- Brute ou calculée : Brute dans le CSV, constante dans l’application
- Valeurs possibles ou format : Texte descriptif ou valeur fixe « application »
- Donnée personnelle (oui/non) : oui

**Colonne :** `id_utilisateur`
- Source : Recherche de `utilisateurs.email` par `charger()` à l’import et par `journaliser()` pour Streamlit
- Contraintes SQL : `NULL` autorisé, clé étrangère vers `utilisateurs.id_utilisateur` avec `ON DELETE SET NULL`
- Type : `INTEGER`
- Signification : Compte associé à la tentative (clé étrangère vers utilisateurs.id_utilisateur)
- Brute ou calculée : Calculée par correspondance exacte de l’e-mail
- Valeurs possibles ou format : Entier ou NULL si le compte est inconnu ou supprimé
- Donnée personnelle (oui/non) : oui

---

<a id="transformations"></a>
## 5. Transformations au chargement (étape 6)

Les chiffres portent sur les deux CSV, avant les écritures de Streamlit et les procédures de tri du fichier 03.

**Transformation 1 — Cellules vides**
- Ce qui est fait : Chaque chaîne vide devient `None` en Python puis `NULL` dans SQLite.
- Pourquoi : Distinguer une information absente d’une valeur renseignée. Un consentement absent ne vaut pas accord.
- Exemple avant/après : Pour `consentement_newsletter`, une cellule vide du CSV devient `NULL` dans SQLite.
- Colonnes concernées : Dans `clients`, `date_dernier_achat` (173), `consentement_newsletter` (136) et `commentaire_conseiller` (792).
- Nombre de lignes modifiées : 907 fiches distinctes sur 1 245, soit 1 101 cellules. Plusieurs champs peuvent manquer sur une même fiche.
- Où dans le code (fichier, fonction) : [Amaury_charger.py](../scripts/Amaury_charger.py), fonction `lire()`.

**Transformation 2 — Conversion numérique**
- Ce qui est fait : SQLite convertit les chaînes du CSV en entiers pour les quantités et en nombres réels pour les montants à l’insertion.
- Pourquoi : Permettre les calculs et contrôler le type et le signe des valeurs.
- Exemple avant/après : Pour `CLI00001`, les chaînes « 4 » et « 645.73 » deviennent respectivement l’entier `4` et le réel `645.73`.
- Colonnes concernées : `clients.nb_achats` et `clients.montant_total_eur`.
- Nombre de lignes modifiées : 1 245 fiches, soit 1 245 valeurs par colonne.
- Où dans le code (fichier, fonction) : [Amaury_charger.py](../scripts/Amaury_charger.py), fonction `charger()`, avec les types définis dans [Amaury_creation.sql](../scripts/Amaury_creation.sql).

**Transformation 3 — Création des comptes**
- Ce qui est fait : Le chargeur retient les 2 867 succès, extrait les adresses distinctes, les trie puis les numérote à partir de 1. Il ajoute ensuite, dans l’ordre du fichier, les adresses de `utilisateurs.csv` qui ne figurent pas déjà parmi ces comptes.
- Pourquoi : Créer un compte par adresse ayant réussi à se connecter, ajouter les comptes habilités par l’administrateur pour que leurs connexions soient rattachées, et reproduire les mêmes identifiants avec les mêmes fichiers.
- Exemple avant/après : La première adresse dans l’ordre alphabétique des comptes du journal reçoit `id_utilisateur = 1`, quel que soit son nombre de succès. La première ligne de `utilisateurs.csv` reçoit `id_utilisateur = 9`.
- Colonnes concernées : `journal_connexions.resultat` et `identifiant_saisi`, puis `email` de `utilisateurs.csv` en entrée ; `utilisateurs.email` et `id_utilisateur` en sortie.
- Nombre de lignes modifiées : 13 lignes créées dans `utilisateurs` (8 du journal, 5 de la liste des habilitations). Les 3 272 événements sources sont conservés.
- Où dans le code (fichier, fonction) : [Amaury_charger.py](../scripts/Amaury_charger.py), fonction `charger()`.

**Transformation 4 — Rattachement des tentatives**
- Ce qui est fait : Le chargeur recherche l’identifiant saisi parmi les e-mails des comptes, même en cas d’échec. Il inscrit la clé trouvée ou `NULL`.
- Pourquoi : Relier les tentatives aux comptes connus tout en conservant les essais inconnus.
- Exemple avant/après : Pour `EVT00339`, l’identifiant `admin` ne correspond à aucun compte. L’événement est conservé avec `id_utilisateur = NULL`.
- Colonnes concernées : `journal_connexions.identifiant_saisi`, `utilisateurs.email`, `utilisateurs.id_utilisateur` et `journal_connexions.id_utilisateur`.
- Nombre de lignes modifiées : 3 272 événements traités, dont 3 200 avec une clé renseignée et 72 avec `NULL`.
- Où dans le code (fichier, fonction) : [Amaury_charger.py](../scripts/Amaury_charger.py), fonction `charger()`.

### Données conservées en l’état à l’import

- **Codes postaux.** Les 76 codes commençant par zéro ont déjà cinq chiffres dans le CSV. Le stockage en `TEXT` préserve ce zéro, par exemple `02100` pour `CLI00021`.
- **Doublons et formats de saisie.** Le chargeur conserve les fiches distinctes, la casse des noms et des e-mails ainsi que les séparateurs des téléphones. Ces valeurs permettent de comparer les fiches et de justifier les rapprochements lors de P1.
- **Consentement.** Les 136 absences de réponse restent identifiables grâce à `NULL`. La règle de la PME les traite comme un refus pour l’envoi de la newsletter, sans les confondre avec un refus explicite dans la base.
- **Commentaires.** Le texte est conservé pour que P3 puisse repérer les mentions à examiner et mesurer les corrections.
- **Ancienneté.** Les dates de dernier contact et les horodatages du journal sont repris sans filtrage. P4 et P5 pourront ainsi appliquer leurs durées de conservation respectives à la date de référence du 14 décembre 2026.

### Masquage des mots de passe confié à P5

Le chargeur ne masque rien : les 12 événements contenant un mot de passe saisi par erreur (ex. EVT00118) sont chargés tels quels. C'est la procédure P5 de `tri_rgpd.py` qui les détecte et les remplace par `[masqué]`, ce qui permet de prouver son fonctionnement. Comme P5 supprime d'abord les événements de plus d'un an, elle ne masque que les saisies récentes. Le tri doit être lancé juste après chaque chargement, pour que les mots de passe ne restent pas en clair dans la base.
