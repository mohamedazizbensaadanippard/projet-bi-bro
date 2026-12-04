-- Question 1 : la présence en cours (assiduité) influence-t-elle le score ?
-- CTE de tranches + cumul (SUM OVER) du nombre d'étudiants.
WITH tranches AS (
    SELECT CASE WHEN assiduite < 70 THEN '1. < 70 %'
                WHEN assiduite < 80 THEN '2. 70-79 %'
                WHEN assiduite < 90 THEN '3. 80-89 %'
                ELSE '4. >= 90 %' END AS tranche_assiduite,
           score_examen, reussite, a_risque
    FROM fait_resultats
)
SELECT tranche_assiduite, COUNT(*) AS nb,
       ROUND(AVG(score_examen), 2) AS score_moyen,
       ROUND(100.0 * AVG(reussite), 2) AS taux_reussite_pct,
       ROUND(100.0 * AVG(a_risque), 2) AS taux_risque_pct,
       SUM(COUNT(*)) OVER (ORDER BY tranche_assiduite) AS cumul_etudiants
FROM tranches GROUP BY tranche_assiduite ORDER BY tranche_assiduite;
