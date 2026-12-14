
PRAGMA foreign_keys = ON;


-- ==========================================
-- TABLE : clients
-- ==========================================

CREATE TABLE IF NOT EXISTS clients (
    id_client TEXT NOT NULL PRIMARY KEY,

    civilite TEXT NOT NULL
        CHECK (civilite IN ('Mme', 'M.')),

    nom TEXT NOT NULL,
    prénom TEXT NOT NULL,
    email TEXT NOT NULL,
    telephone TEXT NOT NULL,
    date_naissance DATE NOT NULL,
    code_postal INTEGER NOT NULL,
    ville TEXT NOT NULL,
    date_creation DATE NOT NULL,
    date_dernier_achat DATE,
    date_dernier_contact DATE NOT NULL,
    nb_achats INTEGER NOT NULL DEFAULT 0,
    montant_total_eur REAL NOT NULL DEFAULT 0,
    consentement_newsletter INTEGER,
    canal_acquisition TEXT NOT NULL,
    commentaire_conseiller TEXT
);


-- ==========================================
-- TABLE : connexions
-- ==========================================

CREATE TABLE IF NOT EXISTS connexions (
    id_evenement TEXT NOT NULL PRIMARY KEY,
    horodatage DATETIME NOT NULL,
    identifiant_saisi TEXT NOT NULL,
    adresse_ip TEXT NOT NULL,

    resultat TEXT NOT NULL
        CHECK (resultat IN ('succes', 'echec')),

    navigateur TEXT NOT NULL
);


-- ==========================================
-- TABLE : utilisateurs
-- ==========================================

CREATE TABLE IF NOT EXISTS utilisateurs (
    id_utilisateur INTEGER PRIMARY KEY,
    nom TEXT NOT NULL,
    prénom TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    MdP TEXT NOT NULL
);


-- ==========================================
-- CONTRAINTE DE CLE ETRANGERE
-- ==========================================

-- Attention : cette relation suppose que
-- connexions.identifiant_saisi est unique.

CREATE UNIQUE INDEX IF NOT EXISTS
    idx_connexions_identifiant
    ON connexions(identifiant_saisi);

CREATE INDEX IF NOT EXISTS
    idx_utilisateurs_email
    ON utilisateurs(email);
