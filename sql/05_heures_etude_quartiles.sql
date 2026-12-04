-- Question 1 : étudier plus fait-il vraiment monter le score ?
-- NTILE(4) découpe les étudiants en 4 groupes égaux selon les heures d'étude,
-- LAG compare chaque quartile au précédent.
WITH quartiles AS (
    SELECT heures_etude, score_examen, reussite,
           NTILE(4) OVER (ORDER BY heures_etude) AS quartile
    FROM fait_resultats
),
par_quartile AS (
    SELECT quartile, MIN(heures_etude) AS h_min, MAX(heures_etude) AS h_max,
           COUNT(*) AS nb, AVG(score_examen) AS score_moyen,
           100.0 * AVG(reussite) AS taux_reussite
    FROM quartiles GROUP BY quartile
)
SELECT quartile, h_min, h_max, nb,
       ROUND(score_moyen, 2) AS score_moyen,
       ROUND(taux_reussite, 2) AS taux_reussite_pct,
       ROUND(score_moyen - LAG(score_moyen) OVER (ORDER BY quartile), 2) AS gain_vs_quartile_precedent
FROM par_quartile ORDER BY quartile;
