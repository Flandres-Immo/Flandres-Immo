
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

-- Revenus Filosofi 2021 et ventes DVF de juillet 2021 à juin 2022.
CREATE OR REPLACE VIEW prix_m2_et_revenus_par_commune AS
WITH mutations_une_ligne AS (
    SELECT id_mutation
    FROM ventes
    WHERE id_mutation IS NOT NULL
    GROUP BY id_mutation
    HAVING COUNT(*) = 1
)
SELECT
    v.code_departement,
    v.code_commune,
    r.Nom_Commune AS commune,
    v.type_local,
    r.Mediane AS revenu_median,
    ROUND(AVG(v.valeur_fonciere / v.surface_reelle_bati), 2) AS prix_moyen_m2,
    COUNT(*) AS nb_ventes_utilisables
FROM ventes AS v
JOIN mutations_une_ligne USING (id_mutation)
JOIN revenus AS r ON v.code_commune = r.Code_INSEE
WHERE v.nature_mutation = 'Vente'
  AND v.type_local IN ('Maison', 'Appartement')
  AND v.date_mutation >= DATE '2021-07-01'
  AND v.date_mutation < DATE '2022-07-01'
  AND v.valeur_fonciere > 0
  AND v.surface_reelle_bati > 0
  AND r.Mediane > 0
GROUP BY v.code_departement, v.code_commune, r.Nom_Commune, v.type_local, r.Mediane
HAVING COUNT(*) >= 20;

-- Écart au prix estimé d'après le revenu médian, par type de logement.
CREATE OR REPLACE VIEW ecarts_prix_revenus_par_commune AS
WITH tendances AS (
    SELECT
        type_local,
        REGR_SLOPE(LN(prix_moyen_m2), LN(revenu_median)) AS pente,
        REGR_INTERCEPT(LN(prix_moyen_m2), LN(revenu_median)) AS constante
    FROM prix_m2_et_revenus_par_commune
    WHERE prix_moyen_m2 > 0
    GROUP BY type_local
),
estimations AS (
    SELECT
        p.*,
        EXP(t.constante + t.pente * LN(p.revenu_median)) AS prix_estime_m2
    FROM prix_m2_et_revenus_par_commune AS p
    JOIN tendances AS t USING (type_local)
    WHERE p.prix_moyen_m2 > 0
)
SELECT
    *,
    100 * (prix_moyen_m2 / prix_estime_m2 - 1) AS ecart_pct
FROM estimations;

-- Zoom des dix villes, avec les arrondissements pour Paris, Lyon et Marseille.
CREATE OR REPLACE VIEW ecarts_prix_revenus_zoom_villes AS
SELECT
    *,
    CASE
        WHEN code_commune BETWEEN 75101 AND 75120 THEN 'Paris'
        WHEN code_commune BETWEEN 69381 AND 69389 THEN 'Lyon'
        WHEN code_commune BETWEEN 13201 AND 13216 THEN 'Marseille'
        ELSE commune
    END AS ville,
    CASE
        WHEN code_commune BETWEEN 75101 AND 75120
          OR code_commune BETWEEN 69381 AND 69389
          OR code_commune BETWEEN 13201 AND 13216 THEN 'Arrondissement'
        ELSE 'Commune'
    END AS niveau
FROM ecarts_prix_revenus_par_commune
WHERE code_commune BETWEEN 75101 AND 75120
   OR code_commune BETWEEN 69381 AND 69389
   OR code_commune BETWEEN 13201 AND 13216
   OR code_commune IN (33063, 59350, 34172, 44109, 6088, 35238, 31555);

-- Prix au m2 rapporte au revenu median 2021, sur cinq periodes completes.
CREATE OR REPLACE VIEW prix_m2_annuels_par_territoire AS
WITH mutations_une_ligne AS (
    SELECT id_mutation
    FROM ventes
    WHERE id_mutation IS NOT NULL
    GROUP BY id_mutation
    HAVING COUNT(*) = 1
),
prix_par_periode AS (
    SELECT
        CASE
            WHEN v.code_commune BETWEEN 75101 AND 75120 THEN 'Paris'
            WHEN v.code_commune BETWEEN 69381 AND 69389 THEN 'Lyon'
            WHEN v.code_commune BETWEEN 13201 AND 13216 THEN 'Marseille'
            ELSE r.Nom_Commune
        END AS ville,
        v.code_commune,
        r.Nom_Commune AS territoire,
        v.type_local,
        YEAR(v.date_mutation - INTERVAL '6 months') AS annee_debut,
        r.Mediane AS revenu_median_2021,
        AVG(v.valeur_fonciere / v.surface_reelle_bati) AS prix_moyen_m2,
        COUNT(*) AS nb_ventes
    FROM ventes AS v
    JOIN mutations_une_ligne USING (id_mutation)
    JOIN revenus AS r ON v.code_commune = r.Code_INSEE
    WHERE (
        v.code_commune BETWEEN 75101 AND 75120
        OR v.code_commune BETWEEN 69381 AND 69389
        OR v.code_commune BETWEEN 13201 AND 13216
        OR v.code_commune IN (33063, 59350, 34172, 44109, 6088, 35238, 31555)
    )
      AND v.nature_mutation = 'Vente'
      AND v.type_local IN ('Maison', 'Appartement')
      AND v.date_mutation >= DATE '2021-07-01'
      AND v.date_mutation < DATE '2026-07-01'
      AND v.valeur_fonciere > 0
      AND v.surface_reelle_bati > 0
      AND r.Mediane > 0
    GROUP BY ville, v.code_commune, r.Nom_Commune, v.type_local, annee_debut, r.Mediane
    HAVING COUNT(*) >= 20
)
SELECT *,
       100.0 * prix_moyen_m2 / revenu_median_2021 AS part_revenu_pour_1_m2_pct
FROM prix_par_periode;

CREATE OR REPLACE VIEW trajectoires_prix_revenu_fixe AS
WITH series_completes AS (
    SELECT
        *,
        FIRST_VALUE(part_revenu_pour_1_m2_pct) OVER (
            PARTITION BY code_commune, type_local ORDER BY annee_debut
        ) AS part_initiale_pct
    FROM prix_m2_annuels_par_territoire
    QUALIFY COUNT(*) OVER (PARTITION BY code_commune, type_local) = 5
)
SELECT
    *,
    part_revenu_pour_1_m2_pct - part_initiale_pct AS ecart_depuis_depart_points
FROM series_completes;

-- Capacité d'emprunt selon la durée, pour les dix villes sélectionnées.
CREATE OR REPLACE VIEW capacite_emprunt_par_territoire AS
WITH taux_mensuels AS (
    SELECT DATE_TRUNC('month', date_taux)::DATE AS mois,
           AVG(valeur_taux::DOUBLE) AS taux_annuel_pct
    FROM taux_credit
    WHERE date_taux >= DATE '2021-07-01' AND date_taux < DATE '2026-07-01'
    GROUP BY mois
),
taux_par_periode AS (
    SELECT YEAR(mois - INTERVAL '6 months') AS annee_debut,
           COUNT(taux_annuel_pct) AS nb_mois,
           AVG(taux_annuel_pct) AS taux_annuel_moyen_pct
    FROM taux_mensuels
    GROUP BY annee_debut
),
territoires AS (
    SELECT
        CASE
            WHEN Code_INSEE BETWEEN 75101 AND 75120 THEN 'Paris'
            WHEN Code_INSEE BETWEEN 69381 AND 69389 THEN 'Lyon'
            WHEN Code_INSEE BETWEEN 13201 AND 13216 THEN 'Marseille'
            ELSE Nom_Commune
        END AS ville,
        Code_INSEE AS code_commune,
        Nom_Commune AS territoire,
        Mediane AS revenu_median_2021
    FROM revenus
    WHERE (
        Code_INSEE BETWEEN 75101 AND 75120
        OR Code_INSEE BETWEEN 69381 AND 69389
        OR Code_INSEE BETWEEN 13201 AND 13216
        OR Code_INSEE IN (33063, 59350, 34172, 44109, 6088, 35238, 31555)
    )
      AND Mediane > 0
),
conditions_emprunt AS (
    SELECT
        territoires.*,
        taux_par_periode.*,
        revenu_median_2021 / 12.0 AS revenu_mensuel_reference_eur,
        revenu_median_2021 * 0.33 / 12.0 AS mensualite_eur,
        taux_annuel_moyen_pct / 1200.0 AS taux_mensuel,
        d.duree_annees,
        d.duree_annees * 12 AS nb_mensualites
    FROM territoires
    CROSS JOIN taux_par_periode
    CROSS JOIN (VALUES (10), (12), (15), (20), (25)) AS d(duree_annees)
)
SELECT
    ville, code_commune, territoire, revenu_median_2021, annee_debut,
    duree_annees, nb_mois, taux_annuel_moyen_pct, revenu_mensuel_reference_eur,
    ROUND(mensualite_eur, 2) AS mensualite_max_eur,
    ROUND(mensualite_eur * CASE
        WHEN taux_mensuel = 0 THEN nb_mensualites
        ELSE (1 - POWER(1 + taux_mensuel, -nb_mensualites)) / taux_mensuel
    END, 2) AS capital_empruntable_eur
FROM conditions_emprunt;

-- Surface financable au meme taux et prix de la periode selectionnee.
CREATE OR REPLACE VIEW surface_achetable_par_territoire AS
SELECT
    c.ville, c.code_commune, c.territoire, c.annee_debut, c.duree_annees,
    t.type_local, c.taux_annuel_moyen_pct, c.capital_empruntable_eur,
    p.prix_moyen_m2, p.nb_ventes,
    c.capital_empruntable_eur / NULLIF(p.prix_moyen_m2, 0) AS surface_achetable_m2
FROM capacite_emprunt_par_territoire AS c
CROSS JOIN (VALUES ('Appartement'), ('Maison')) AS t(type_local)
LEFT JOIN prix_m2_annuels_par_territoire AS p
    ON c.code_commune = p.code_commune
   AND c.annee_debut = p.annee_debut
   AND t.type_local = p.type_local;

-- Simulation mensuelle avec les prix et les taux du meme mois.
CREATE OR REPLACE VIEW prix_m2_mensuels_par_territoire AS
WITH mutations_une_ligne AS (
    SELECT id_mutation
    FROM ventes
    WHERE id_mutation IS NOT NULL
    GROUP BY id_mutation
    HAVING COUNT(*) = 1
),
prix_par_periode AS (
    SELECT
        CASE
            WHEN v.code_commune BETWEEN 75101 AND 75120 THEN 'Paris'
            WHEN v.code_commune BETWEEN 69381 AND 69389 THEN 'Lyon'
            WHEN v.code_commune BETWEEN 13201 AND 13216 THEN 'Marseille'
            ELSE r.Nom_Commune
        END AS ville,
        v.code_commune,
        r.Nom_Commune AS territoire,
        v.type_local,
        DATE_TRUNC('month', v.date_mutation)::DATE AS mois,
        r.Mediane AS revenu_median_2021,
        AVG(v.valeur_fonciere / v.surface_reelle_bati) AS prix_moyen_m2,
        COUNT(*) AS nb_ventes
    FROM ventes AS v
    JOIN mutations_une_ligne USING (id_mutation)
    JOIN revenus AS r ON v.code_commune = r.Code_INSEE
    WHERE (
        v.code_commune BETWEEN 75101 AND 75120
        OR v.code_commune BETWEEN 69381 AND 69389
        OR v.code_commune BETWEEN 13201 AND 13216
        OR v.code_commune IN (33063, 59350, 34172, 44109, 6088, 35238, 31555)
    )
      AND v.nature_mutation = 'Vente'
      AND v.type_local IN ('Maison', 'Appartement')
      AND v.date_mutation >= DATE '2021-07-01'
      AND v.date_mutation < DATE '2026-07-01'
      AND v.valeur_fonciere > 0
      AND v.surface_reelle_bati > 0
      AND r.Mediane > 0
    GROUP BY ville, v.code_commune, r.Nom_Commune, v.type_local, mois, r.Mediane
    HAVING COUNT(*) >= 20
)
SELECT *,
       100.0 * prix_moyen_m2 / revenu_median_2021 AS part_revenu_pour_1_m2_pct
FROM prix_par_periode;

CREATE OR REPLACE VIEW capacite_emprunt_mensuelle_par_territoire AS
WITH taux_mensuels AS (
    SELECT DATE_TRUNC('month', date_taux)::DATE AS mois,
           AVG(valeur_taux::DOUBLE) AS taux_annuel_pct
    FROM taux_credit
    WHERE date_taux >= DATE '2021-07-01' AND date_taux < DATE '2026-07-01'
    GROUP BY mois
),
territoires AS (
    SELECT
        CASE
            WHEN Code_INSEE BETWEEN 75101 AND 75120 THEN 'Paris'
            WHEN Code_INSEE BETWEEN 69381 AND 69389 THEN 'Lyon'
            WHEN Code_INSEE BETWEEN 13201 AND 13216 THEN 'Marseille'
            ELSE Nom_Commune
        END AS ville,
        Code_INSEE AS code_commune,
        Nom_Commune AS territoire,
        Mediane AS revenu_median_2021
    FROM revenus
    WHERE (
        Code_INSEE BETWEEN 75101 AND 75120
        OR Code_INSEE BETWEEN 69381 AND 69389
        OR Code_INSEE BETWEEN 13201 AND 13216
        OR Code_INSEE IN (33063, 59350, 34172, 44109, 6088, 35238, 31555)
    )
      AND Mediane > 0
),
conditions_emprunt AS (
    SELECT
        territoires.*,
        taux_mensuels.*,
        revenu_median_2021 / 12.0 AS revenu_mensuel_reference_eur,
        revenu_median_2021 * 0.33 / 12.0 AS mensualite_eur,
        taux_annuel_pct / 1200.0 AS taux_mensuel,
        d.duree_annees,
        d.duree_annees * 12 AS nb_mensualites
    FROM territoires
    CROSS JOIN taux_mensuels
    CROSS JOIN (VALUES (10), (12), (15), (20), (25)) AS d(duree_annees)
)
SELECT
    ville, code_commune, territoire, revenu_median_2021, mois,
    duree_annees, taux_annuel_pct, revenu_mensuel_reference_eur,
    ROUND(mensualite_eur, 2) AS mensualite_max_eur,
    ROUND(mensualite_eur * CASE
        WHEN taux_mensuel = 0 THEN nb_mensualites
        ELSE (1 - POWER(1 + taux_mensuel, -nb_mensualites)) / taux_mensuel
    END, 2) AS capital_empruntable_eur
FROM conditions_emprunt;

CREATE OR REPLACE VIEW surface_achetable_mensuelle_par_territoire AS
SELECT
    c.ville, c.code_commune, c.territoire, c.mois, c.duree_annees,
    t.type_local, c.taux_annuel_pct, c.capital_empruntable_eur,
    p.prix_moyen_m2, p.nb_ventes,
    c.capital_empruntable_eur / NULLIF(p.prix_moyen_m2, 0) AS surface_achetable_m2
FROM capacite_emprunt_mensuelle_par_territoire AS c
CROSS JOIN (VALUES ('Appartement'), ('Maison')) AS t(type_local)
LEFT JOIN prix_m2_mensuels_par_territoire AS p
    ON c.code_commune = p.code_commune
   AND c.mois = p.mois
   AND t.type_local = p.type_local;
