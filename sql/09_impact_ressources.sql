-- Question 4 : tutorat, accès internet et type d'école : quels leviers mettre en avant ?
-- LAG mesure le gain de score apporté par chaque séance de tutorat supplémentaire.
WITH tutorat AS (
    SELECT MIN(seances_tutorat, 5) AS seances,       -- 5 = "5 et plus"
           COUNT(*) AS nb, AVG(score_examen) AS score_moyen
    FROM fait_resultats GROUP BY 1
)
SELECT 'tutorat' AS levier, CAST(CAST(seances AS INTEGER) AS TEXT) AS modalite, nb,
       ROUND(score_moyen, 2) AS score_moyen,
       ROUND(score_moyen - LAG(score_moyen) OVER (ORDER BY seances), 2) AS gain
FROM tutorat
UNION ALL
SELECT 'acces_internet', v.acces_internet, COUNT(*), ROUND(AVG(f.score_examen), 2), NULL
FROM fait_resultats f JOIN dim_environnement v USING (environnement_id) GROUP BY v.acces_internet
UNION ALL
SELECT 'type_ecole', e.type_ecole, COUNT(*), ROUND(AVG(f.score_examen), 2), NULL
FROM fait_resultats f JOIN dim_ecole e USING (ecole_id) GROUP BY e.type_ecole;
