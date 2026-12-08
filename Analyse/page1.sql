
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

-- Prix médian au m²
CREATE OR REPLACE VIEW prix_median_m2 AS
SELECT
    MEDIAN(valeur_fonciere / NULLIF(surface_reelle_bati, 0))
        AS prix_median_au_m2
FROM ventes;

-- Prix médian au m² (maison)
-- CREATE OR REPLACE VIEW prix_median_m2_maison AS
--    SELECT
--        MEDIAN(prix_m2) AS prix_median_m2_maison
--    FROM ventes
--    WHERE type_local = 'Maison';

-- Prix médian au m² (appartement)
-- CREATE OR REPLACE VIEW prix_median_m2_appartement AS
--     SELECT
--         MEDIAN(prix_m2) AS prix_median_m2_appartement
--     FROM ventes
--     WHERE type_local = 'Appartement';

