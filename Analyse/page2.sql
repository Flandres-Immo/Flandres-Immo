
-- Nombre de ventes
CREATE OR REPLACE VIEW volume_ventes_maisons AS
    SELECT
        COUNT(*) AS nb_ventes_maisons
    FROM ventes
    WHERE type_local = 'Maison'
