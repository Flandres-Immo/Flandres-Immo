-- Réinitialisation des seules tables d'import, dans la transaction du chargeur.
DROP TABLE IF EXISTS journal_connexions;
DROP TABLE IF EXISTS utilisateurs;
DROP TABLE IF EXISTS clients;

CREATE TABLE clients (
    id_client TEXT PRIMARY KEY NOT NULL,
    civilite TEXT NOT NULL CHECK (civilite IN ('M.', 'Mme')),
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    email TEXT NOT NULL,
    telephone TEXT NOT NULL,
    date_naissance TEXT NOT NULL,
    adresse TEXT NOT NULL,
    code_postal TEXT NOT NULL CHECK (code_postal GLOB '[0-9][0-9][0-9][0-9][0-9]'),
    ville TEXT NOT NULL,
    date_creation TEXT NOT NULL,
    date_dernier_achat TEXT,
    date_dernier_contact TEXT NOT NULL,
    nb_achats INTEGER NOT NULL CHECK (typeof(nb_achats) = 'integer' AND nb_achats >= 0),
    montant_total_eur REAL NOT NULL CHECK (typeof(montant_total_eur) = 'real' AND montant_total_eur >= 0),
    consentement_newsletter TEXT CHECK (consentement_newsletter IN ('oui', 'non')),
    canal_acquisition TEXT NOT NULL,
    commentaire_conseiller TEXT
);

CREATE TABLE utilisateurs (
    id_utilisateur INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE journal_connexions (
    id_evenement TEXT PRIMARY KEY NOT NULL,
    horodatage TEXT NOT NULL,
    identifiant_saisi TEXT NOT NULL,
    adresse_ip TEXT,
    resultat TEXT NOT NULL CHECK (resultat IN ('succes', 'echec')),
    navigateur TEXT NOT NULL,
    id_utilisateur INTEGER REFERENCES utilisateurs(id_utilisateur) ON DELETE SET NULL
);
