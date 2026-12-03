
-- Nombre de ventes
CREATE OR REPLACE VIEW nombre_ventes AS
    SELECT
        COUNT(*) AS nb_ventes
    FROM ventes;

-- Nombre de ventes de maisons
CREATE OR REPLACE VIEW nombre_ventes_maison AS
    SELECT
        COUNT(*) AS nb_ventes_maison
    FROM ventes
    WHERE type_local = 'Maison';

-- Nombre de ventes d'appartements
CREATE OR REPLACE VIEW nombre_ventes_appartement AS
    SELECT
        COUNT(*) AS nb_ventes_appartement
    FROM ventes
    WHERE type_local = 'Appartement';
