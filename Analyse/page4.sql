
-- Nombre de ventes
CREATE OR REPLACE VIEW evolution_ventes AS
    SELECT
        DATE_TRUNC('month', date_mutation) as mois,
        COUNT(*) AS nb_ventes
    FROM ventes
    GROUP BY DATE_TRUNC('month', date_mutation);

-- Taux de crédit et nombre de transactions par mois.
CREATE OR REPLACE VIEW taux_et_transactions_mensuels AS
WITH transactions AS (
    SELECT
        DATE_TRUNC('month', date_mutation)::DATE AS mois,
        COUNT(DISTINCT id_mutation) AS nb_transactions
    FROM ventes
    WHERE nature_mutation = 'Vente'
      AND type_local IN ('Maison', 'Appartement')
      AND date_mutation IS NOT NULL
    GROUP BY 1
),
taux AS (
    SELECT
        DATE_TRUNC('month', date_taux)::DATE AS mois,
        AVG(valeur_taux) AS taux_credit_pct
    FROM taux_credit
    GROUP BY 1
)
SELECT transactions.mois, transactions.nb_transactions, taux.taux_credit_pct
FROM transactions
LEFT JOIN taux USING (mois);

-- Nombre de transactions et taux de crédit par mois pour les dix villes sélectionnées.
CREATE OR REPLACE VIEW taux_et_transactions_mensuels_par_ville AS
WITH transactions_villes As (
    SELECT 
        CASE
            WHEN code_commune BETWEEN 75101 AND 75120 THEN 'Paris'
            WHEN code_commune BETWEEN 69381 AND 69389 THEN 'Lyon'
            WHEN code_commune BETWEEN 13201 AND 13216 THEN 'Marseille'
            ELSE nom_commune
        END AS ville,
        DATE_TRUNC('month', date_mutation)::DATE
        AS mois,
        COUNT(DISTINCT id_mutation) AS
        nb_transactions
    FROM ventes
    WHERE (code_commune BETWEEN 75101 AND 75120
       OR code_commune BETWEEN 69381 AND 69389
       OR code_commune BETWEEN 13201 AND 13216
       OR code_commune IN (33063, 59350, 34172, 44109, 6088, 35238, 31555))
    AND nature_mutation = 'Vente'
    AND type_local IN ('Maison', 'Appartement')
    AND date_mutation IS NOT NULL
    GROUP BY ville, mois
    ),
taux_mensuels AS (
    SELECT
        DATE_TRUNC('month', date_taux)::DATE AS mois,
        CAST(ROUND(AVG(valeur_taux), 2) AS DECIMAL(5, 2)) AS taux_credit_pct
    FROM taux_credit
    GROUP BY mois
)
SELECT
    v.ville,
    v.mois,
    v.nb_transactions,
    t.taux_credit_pct
FROM transactions_villes AS v
LEFT JOIN taux_mensuels AS t ON v.mois = t.mois;

-- Prix moyen au m² par mois et type de logement, et taux de crédit.
CREATE OR REPLACE VIEW taux_et_prix_m2_mensuels AS
WITH mutations_une_ligne AS (
    SELECT id_mutation
    FROM ventes
    WHERE id_mutation IS NOT NULL
    GROUP BY id_mutation
    HAVING COUNT(*) = 1
),
prix_mensuels AS (
    SELECT
        DATE_TRUNC('month', v.date_mutation)::DATE AS mois,
        v.type_local,
        ROUND(AVG(v.valeur_fonciere / v.surface_reelle_bati), 2) AS prix_moyen_m2,
        COUNT(*) AS nb_ventes_utilisables
    FROM ventes AS v
    JOIN mutations_une_ligne USING (id_mutation)
    WHERE v.nature_mutation = 'Vente'
      AND v.type_local IN ('Maison', 'Appartement')
      AND v.date_mutation IS NOT NULL
      AND v.valeur_fonciere > 0
      AND v.surface_reelle_bati > 0
    GROUP BY mois, v.type_local
)
SELECT
    p.mois,
    p.type_local,
    p.prix_moyen_m2,
    p.nb_ventes_utilisables,
    CAST(ROUND(t.taux_credit_pct, 2) AS DECIMAL(5, 2)) AS taux_credit_pct
FROM prix_mensuels AS p
LEFT JOIN taux_et_transactions_mensuels AS t ON p.mois = t.mois;

CREATE OR REPLACE VIEW taux_et_prix_m2_mensuels_par_ville AS
WITH mutations_une_ligne AS (
    SELECT id_mutation
    FROM ventes
    WHERE id_mutation IS NOT NULL
    GROUP BY id_mutation
    HAVING COUNT(*) = 1
),
prix_mensuels_villes AS (
    SELECT
        CASE
            WHEN v.code_commune BETWEEN 75101 AND 75120 THEN 'Paris'
            WHEN v.code_commune BETWEEN 69381 AND 69389 THEN 'Lyon'
            WHEN v.code_commune BETWEEN 13201 AND 13216 THEN 'Marseille'
            ELSE v.nom_commune
        END AS ville,
        DATE_TRUNC('month', v.date_mutation)::DATE AS mois,
        v.type_local,
        ROUND(AVG(v.valeur_fonciere / v.surface_reelle_bati), 2) AS prix_moyen_m2,
        COUNT(*) AS nb_ventes_utilisables
    FROM ventes AS v
    JOIN mutations_une_ligne USING (id_mutation)
    WHERE (
        v.code_commune BETWEEN 75101 AND 75120
        OR v.code_commune BETWEEN 69381 AND 69389
        OR v.code_commune BETWEEN 13201 AND 13216
        OR v.code_commune IN (33063, 59350, 34172, 44109, 6088, 35238, 31555)
    )
      AND v.nature_mutation = 'Vente'
      AND v.type_local IN ('Maison', 'Appartement')
      AND v.date_mutation IS NOT NULL
      AND v.valeur_fonciere > 0
      AND v.surface_reelle_bati > 0
    GROUP BY ville, mois, v.type_local
)
SELECT
    p.ville,
    p.mois,
    p.type_local,
    p.prix_moyen_m2,
    p.nb_ventes_utilisables,
    CAST(ROUND(t.taux_credit_pct, 2) AS DECIMAL(5, 2)) AS taux_credit_pct
FROM prix_mensuels_villes AS p
LEFT JOIN taux_et_transactions_mensuels AS t ON p.mois = t.mois;
