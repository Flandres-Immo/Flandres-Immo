-- ============================================
-- 1. Création de la séquence des identifiants
-- ============================================

CREATE SEQUENCE IF NOT EXISTS ma_sequence
START 1
INCREMENT 1;


CREATE TABLE IF NOT EXISTS loyer_moyen_maison (
    id_zone INTEGER NOT NULL,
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

CREATE TABLE IF NOT EXISTS loyer_moyen_appt (
    id_zone INTEGER NOT NULL,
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

CREATE TABLE IF NOT EXISTS loyer_moyen_appt_1_2_pieces (
    id_zone INTEGER NOT NULL,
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

CREATE TABLE IF NOT EXISTS loyer_moyen_appt_3_pieces (
    id_zone INTEGER NOT NULL,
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
)
--    id_ventes VARCHAR PRIMARY KEY,
