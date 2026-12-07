
-- Nombre de ventes
CREATE OR REPLACE VIEW evolution_ventes AS
    SELECT
        DATE_TRUNC('month', date_mutation) as mois,
        COUNT(*) AS nb_ventes
    FROM ventes
    GROUP BY DATE_TRUNC('month', date_mutation)


    