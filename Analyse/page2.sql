
--
-- Analyse
--
CREATE OR REPLACE VIEW v_analyse_communes AS

WITH base AS (
    SELECT
        id_mutation,
        DATE_TRUNC('month', date_mutation)::DATE AS mois,
        CASE
            WHEN nom_commune LIKE 'Paris%' THEN 'Paris'
            WHEN nom_commune LIKE 'Lyon%' THEN 'Lyon'
            WHEN nom_commune LIKE 'Marseille%' THEN 'Marseille'
            ELSE nom_commune
        END AS nom_commune,
        code_departement,
        type_local,
        valeur_fonciere,
        surface_reelle_bati
    FROM ventes
    WHERE valeur_fonciere > 0
      AND nature_mutation = 'Vente'
      AND nature_mutation IS NOT NULL
),
periodes AS (
    SELECT 'Mois' AS periode_type, mois AS periode, *
    FROM base

    UNION ALL

    SELECT 'Cumulée' AS periode_type, NULL::DATE AS periode, *
    FROM base
),
categories AS (
    SELECT *, type_local AS categorie
    FROM periodes

    UNION ALL

    SELECT *, 'Maison + appartement' AS categorie
    FROM periodes
)
SELECT
    periode_type,
    periode,
    nom_commune,
    code_departement,
    categorie,
    COUNT(DISTINCT id_mutation) AS nombre_ventes,
    ROUND(AVG(valeur_fonciere), 2) AS prix_moyen,
    ROUND(
        PERCENTILE_CONT(0.5) 
        WITHIN GROUP (ORDER BY valeur_fonciere)::NUMERIC, 
        2
    ) AS prix_median,
    ROUND(
        SUM(CASE WHEN surface_reelle_bati > 0 THEN valeur_fonciere END) * 1.0
        / NULLIF(SUM(CASE WHEN surface_reelle_bati > 0
                         THEN surface_reelle_bati END), 0),
        2
    ) AS prix_m2_moyen,
    ROUND(
        PERCENTILE_CONT(0.5)
        WITHIN GROUP (
            ORDER BY valeur_fonciere / NULLIF(surface_reelle_bati, 0)
        ) FILTER (WHERE surface_reelle_bati > 0)::NUMERIC,
        2
    ) AS prix_m2_median,
    ROUND(
        AVG(CASE WHEN surface_reelle_bati > 0 
                 THEN surface_reelle_bati END), 
            2
        ) AS surface_moyenne,
    ROUND(
        PERCENTILE_CONT(0.5) 
        WITHIN GROUP (ORDER BY surface_reelle_bati)
        FILTER (WHERE surface_reelle_bati > 0)::NUMERIC, 
        2
    ) AS surface_mediane

FROM categories
GROUP BY
    periode_type, periode, nom_commune, code_departement, categorie;
