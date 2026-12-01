
-- Nombre de ventes
CREATE OR REPLACE VIEW volume_ventes_appartements AS
    SELECT
        COUNT(*) AS nb_ventes_appartements
    FROM ventes
    WHERE type_local = 'Appartement'