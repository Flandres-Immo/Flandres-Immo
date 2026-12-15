# 01 · Documentation de la base

**Groupe :**
**Membres :**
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
- D'où viennent les utilisateurs : Comptes Google autorisés à se connecter à l'application (authentification `st.login` dans `app.py`). La table est chargée avec les 8 identifiants du journal qui ont au moins une connexion réussie. Ce sont les comptes des salariés de la PME (domaine `pme-exemple.fr`), pas des clients : aucun des 19 identifiants du journal ne figure parmi les e-mails du CRM. Il n'y a donc pas d'association entre CLIENT et CONNEXION.
- Attribut de rattachement : `email`. Au chargement, on compare `identifiant_saisi` du journal à `utilisateur.email` pour rattacher chaque événement à un compte, ou le laisser sans compte (NULL).

Entité CONNEXION
- Identifiant : id_evenement

Association UTILISATEUR — CONNEXION

UTILISATEUR (0,N) ─── EST ASSOCIÉ À ─── (0,1) CONNEXION

- Cardinalité côté UTILISATEUR, avec la phrase qui la justifie : Un utilisateur peut avoir zéro à plusieurs tentatives de connexion. Aujourd'hui, les 8 utilisateurs chargés ont tous au moins une connexion, mais un compte qui vient d'être créé peut n'en avoir encore aucune.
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
- utilisateurs : 8
- connexions : 3 272, dont 72 sans compte. Parmi ces 72 événements, les cinq identifiants inconnus reconnus lors de l’exploration sont conservés. Les 12 autres saisies (6 mots de passe différents) sont remplacées par `[masqué]` dès l’import pour éviter de stocker des mots de passe dans SQLite. Ce masquage est à distinguer du futur contrôle P5.

### Journalisation depuis l'application (étape 5)

**Fichier et fonction modifiés.** Dans [`app.py`](../../app.py), la fonction `journaliser(identifiant, succes)`, adaptée du brief, écrit dans la table `journal_connexions` de `rgpd/donnees/projet.db`. L’application l’appelle dès qu’elle constate que la session Streamlit est authentifiée. Le témoin `st.session_state["connexion_journalisee"]` évite une nouvelle écriture lorsque l’utilisateur change de filtre dans la même session.

**Données enregistrées.** Chaque événement reçoit un identifiant préfixé par `APP`, un horodatage, l’e-mail fourni par Google et le résultat `succes`. Si cet e-mail correspond à un compte de la table `utilisateurs`, la fonction renseigne `id_utilisateur`. Sinon, cette clé reste à `NULL`. Le champ `navigateur` contient la mention `application` et `adresse_ip` reste à `NULL`.

**Limites de l’authentification Google.** Google vérifie le mot de passe. L’application ne le reçoit jamais et ne le conserve donc pas dans le journal. Elle ne voit pas non plus les échecs de saisie chez Google. Une nouvelle session Streamlit peut retrouver un compte déjà authentifié et produire un événement sans nouvelle saisie des identifiants. Le journal compte donc les sessions authentifiées observées par l’application.

**Vérifications du 15 décembre 2026.** Les changements de filtres testés n’ont ajouté aucune ligne. Lors du test de déconnexion, le compteur est resté à 3 277 événements. La reconnexion suivante a ajouté un seul succès à 13 h 16 min 07 s, portant le total à 3 278 événements, dont 6 préfixés par `APP`. L’origine des écritures supplémentaires observées lors des premiers essais reste indéterminée.

**Hébergement et redéploiement.** Le journal est stocké dans un fichier SQLite local. Sur Streamlit Community Cloud, un redéploiement peut entraîner la perte des événements ajoutés depuis le dernier déploiement.

---

<a id="dictionnaire"></a>
## 4. Dictionnaire des données (étape 6)

> Une fiche par colonne. Copiez le bloc autant de fois que nécessaire.

### Table : clients

**Colonne :** …
- Type : …
- Signification : …
- Brute ou calculée : …
- Valeurs possibles ou format : …
- Donnée personnelle (oui/non) : …

### Table : utilisateurs

**Colonne :** …
- Type : …
- Signification : …
- Brute ou calculée : …
- Valeurs possibles ou format : …
- Donnée personnelle (oui/non) : …

### Table : journal_connexions

**Colonne :** …
- Type : …
- Signification : …
- Brute ou calculée : …
- Valeurs possibles ou format : …
- Donnée personnelle (oui/non) : …

---

<a id="transformations"></a>
## 5. Transformations au chargement (étape 6)

> Une fiche par transformation. Les transformations des procédures de tri (mercredi) vont dans le fichier 03.

**Transformation 1**
- Ce qui est fait : …
- Pourquoi : …
- Colonnes concernées : …
- Nombre de lignes modifiées : …
- Où dans le code (fichier, fonction) : …

**Transformation 2**
- Ce qui est fait : …
- Pourquoi : …
- Colonnes concernées : …
- Nombre de lignes modifiées : …
- Où dans le code (fichier, fonction) : …
