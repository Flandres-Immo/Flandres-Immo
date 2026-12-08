-- ============================================
-- 1. Création de la séquence des identifiants
-- ============================================

CREATE SEQUENCE IF NOT EXISTS ma_sequence
START 1
INCREMENT 1;

-- Tables d'indicateurs (loyers moyens)
CREATE TABLE IF NOT EXISTS Indicateurs_loyers_maison (
    id_zone INTEGER,
    INSEE_C INTEGER PRIMARY KEY,
    LIBGEO VARCHAR,
    EPCI INTEGER,
    DEP INTEGER,
    REG INTEGER,
    loypredm2 FLOAT,
    lwr_IPm2 FLOAT,
    upr_IPm2 FLOAT,
    TYPPRED VARCHAR,
    nbobs_com INTEGER,
    nbobs_mail INTEGER,
    R2_adj FLOAT
);

CREATE TABLE IF NOT EXISTS Indicateurs_loyers_appartement (
    id_zone INTEGER,
    INSEE_C INTEGER PRIMARY KEY,
    LIBGEO VARCHAR,
    EPCI INTEGER,
    DEP INTEGER,
    REG INTEGER,
    loypredm2 FLOAT,
    lwr_IPm2 FLOAT,
    upr_IPm2 FLOAT,
    TYPPRED VARCHAR,
    nbobs_com INTEGER,
    nbobs_mail INTEGER,
    R2_adj FLOAT
);

CREATE TABLE IF NOT EXISTS Indicateurs_loyers_appartement_1_ou_2_pieces (
    id_zone INTEGER,
    INSEE_C INTEGER PRIMARY KEY,
    LIBGEO VARCHAR,
    EPCI INTEGER,
    DEP INTEGER,
    REG INTEGER,
    loypredm2 FLOAT,
    lwr_IPm2 FLOAT,
    upr_IPm2 FLOAT,
    TYPPRED VARCHAR,
    nbobs_com INTEGER,
    nbobs_mail INTEGER,
    R2_adj FLOAT
);

CREATE TABLE IF NOT EXISTS Indicateurs_loyers_appartement_3_pieces_ou_plus (
    id_zone INTEGER,
    INSEE_C INTEGER PRIMARY KEY,
    LIBGEO VARCHAR,
    EPCI INTEGER,
    DEP INTEGER,
    REG INTEGER,
    loypredm2 FLOAT,    
    lwr_IPm2 FLOAT,
    upr_IPm2 FLOAT,
    TYPPRED VARCHAR,
    nbobs_com INTEGER,
    nbobs_mail INTEGER,
    R2_adj FLOAT
);


-- Tables des ventes pour les 11 départements
CREATE TABLE IF NOT EXISTS ventes (
    id_ventes INTEGER PRIMARY KEY DEFAULT nextval('ma_sequence'),
    id_mutation VARCHAR,
    date_mutation DATE,
    nature_mutation VARCHAR,
    valeur_fonciere INTEGER,
    code_postal INTEGER,
    code_commune INTEGER,
    nom_commune VARCHAR,
    code_departement INTEGER,
    type_local VARCHAR NOT NULL,
    surface_reelle_bati INTEGER,
    nombre_pieces_principales INTEGER,
    surface_terrain INTEGER
--    FOREIGN KEY (code_commune)
--        REFERENCES communes(code_insee)
);


-- Table des communes
CREATE TABLE IF NOT EXISTS communes (
    code_insee INTEGER PRIMARY KEY,
    nom_commune VARCHAR
--    code_postal INTEGER
);


-- Table des revenus
CREATE TABLE IF NOT EXISTS revenus (
    Code_INSEE INTEGER PRIMARY KEY,
    Nb_de_menages_fiscaux INTEGER,
    Nom_Commune VARCHAR,
    Nb_de_personnes_dans_les_menages INTEGER,
    Mediane INTEGER
);


-- Table des taux de crédits (d'emprunts)
CREATE TABLE IF NOT EXISTS taux_credit (
    date_taux DATE PRIMARY KEY,
    valeur_taux FLOAT
);






