
--
-- Analyse
--
CREATE OR REPLACE VIEW v_analyse_communes AS

WITH base AS (
    SELECT
        id_mutation,
        DATE_TRUNC('month', date_mutation)::DATE AS mois,
        nom_commune,
        type_local,
        valeur_fonciere,
        surface_reelle_bati
    FROM ventes
    WHERE valeur_fonciere > 0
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
    categorie,
    COUNT(DISTINCT id_mutation) AS nombre_ventes,
    ROUND(AVG(valeur_fonciere), 2) AS prix_moyen,
    ROUND(
        SUM(CASE WHEN surface_reelle_bati > 0 THEN valeur_fonciere END) * 1.0
        / NULLIF(SUM(CASE WHEN surface_reelle_bati > 0
                         THEN surface_reelle_bati END), 0),
        2
    ) AS prix_m2_moyen
FROM categories
GROUP BY
    periode_type, periode, nom_commune, categorie;
