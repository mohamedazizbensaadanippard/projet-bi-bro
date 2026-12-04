-- Question 3 (suite) : qui sont les 5 étudiants les plus en difficulté par type d'école,
-- et de combien sont-ils sous la moyenne de leur groupe ?
-- PARTITION BY : classement et moyenne calculés séparément pour Public et Private.
WITH classement AS (
    SELECT f.etudiant_id, e.type_ecole, f.score_examen, f.assiduite, f.heures_etude,
           ROW_NUMBER() OVER (PARTITION BY e.type_ecole
                              ORDER BY f.score_examen ASC, f.assiduite ASC) AS rang,
           ROUND(f.score_examen - AVG(f.score_examen) OVER (PARTITION BY e.type_ecole), 2)
               AS ecart_moyenne_groupe
    FROM fait_resultats f JOIN dim_ecole e USING (ecole_id)
)
SELECT * FROM classement WHERE rang <= 5 ORDER BY type_ecole, rang;
