
--Analyse du marché immobilier local et des loyers 

CREATE OR REPLACE VIEW prix_moyenne AS

WITH mutations_valides AS (
    SELECT
        id_mutation,
        MAX(code_commune) AS code_commune,
        MAX(type_local) AS type_local,
        MAX(valeur_fonciere) AS valeur_fonciere,
        SUM(surface_reelle_bati) AS surface_totale

    FROM ventes

    WHERE nature_mutation = 'Vente'
      AND type_local IN ('Maison', 'Appartement')
      AND valeur_fonciere > 10000
      AND surface_reelle_bati > 0
      AND date_mutation >= DATE '2025-01-01'
      AND date_mutation < DATE '2026-01-01'

    GROUP BY id_mutation

    HAVING COUNT(DISTINCT code_commune) = 1
       AND COUNT(DISTINCT type_local) = 1
       AND COUNT(DISTINCT valeur_fonciere) = 1
       AND MAX(valeur_fonciere) / NULLIF(SUM(surface_reelle_bati), 0) >= 500
),

prix_communes AS (
    SELECT
        code_commune,

        ROUND(
            SUM(CASE WHEN type_local = 'Maison'
                THEN valeur_fonciere ELSE 0 END) * 1.0
            /
            NULLIF(SUM(CASE WHEN type_local = 'Maison'
                THEN surface_totale ELSE 0 END), 0),
            2
        ) AS prix_moyen_maisons,

        ROUND(
            SUM(CASE WHEN type_local = 'Appartement'
                THEN valeur_fonciere ELSE 0 END) * 1.0
            /
            NULLIF(SUM(CASE WHEN type_local = 'Appartement'
                THEN surface_totale ELSE 0 END), 0),
            2
        ) AS prix_moyen_appartements

    FROM mutations_valides
    GROUP BY code_commune
)

SELECT
    c.code_insee AS code_commune,
    c.nom_commune,
    p.prix_moyen_maisons,
    p.prix_moyen_appartements,
    lm.loypredm2 AS loyer_moyen_maisons,
    la.loypredm2 AS loyer_moyen_appartements

FROM communes c

LEFT JOIN prix_communes p
    ON CAST(c.code_insee AS VARCHAR) = CAST(p.code_commune AS VARCHAR)

LEFT JOIN Indicateurs_loyers_maison lm
    ON CAST(c.code_insee AS VARCHAR) = CAST(lm.INSEE_C AS VARCHAR)

LEFT JOIN Indicateurs_loyers_appartement la
    ON CAST(c.code_insee AS VARCHAR) = CAST(la.INSEE_C AS VARCHAR);




-- Analyse du rendement locatif par commune

CREATE OR REPLACE VIEW rendement_locatif AS

SELECT
    code_commune,
    nom_commune,

    ROUND(
        (loyer_moyen_maisons *12 / NULLIF(prix_moyen_maisons, 0)) * 100,
        2
    ) AS rendement_maisons,

    ROUND(
        (loyer_moyen_appartements * 12 / NULLIF(prix_moyen_appartements, 0)) * 100,
        2
    ) AS rendement_appartements

FROM prix_moyenne;

------------------------------------------------------------------------------------------