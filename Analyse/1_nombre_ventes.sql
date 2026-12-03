
-- Nombre de ventes
CREATE OR REPLACE VIEW nombre_ventes AS
    SELECT
        COUNT(*) AS nb_ventes
    FROM ventes;
    