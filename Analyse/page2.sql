
--
-- Ventes par ville
--
CREATE OR REPLACE VIEW v_ventes_par_ville AS
    SELECT
        code_commune,
        code_postal,
        nom_commune,
        COUNT(*) AS nombre_ventes,
        SUM(valeur_fonciere) AS montant_total_ventes,
        ROUND(AVG(valeur_fonciere), 2) AS prix_moyen,
        ROUND(AVG(surface_reelle_bati), 2) AS surface_moyenne
    FROM ventes
    WHERE
        nature_mutation = 'Vente'
    GROUP BY
        code_commune,
        code_postal,
        nom_commune;

--
--
--
