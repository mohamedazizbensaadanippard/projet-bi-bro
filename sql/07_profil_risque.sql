-- Question 3 : quel est le profil des étudiants à risque (score < 60) ?
-- Comparaison des moyennes des étudiants à risque et des autres.
WITH profils AS (
    SELECT CASE a_risque WHEN 1 THEN 'À risque' ELSE 'Autres' END AS groupe,
           f.*, v.motivation, fa.implication_parentale
    FROM fait_resultats f
    JOIN dim_environnement v USING (environnement_id)
    JOIN dim_famille fa USING (famille_id)
)
SELECT groupe, COUNT(*) AS nb,
       ROUND(AVG(heures_etude), 2) AS heures_etude_moy,
       ROUND(AVG(assiduite), 2) AS assiduite_moy,
       ROUND(AVG(heures_sommeil), 2) AS sommeil_moy,
       ROUND(AVG(notes_precedentes), 2) AS notes_precedentes_moy,
       ROUND(AVG(seances_tutorat), 2) AS tutorat_moy,
       ROUND(100.0 * AVG(motivation = 'Low'), 2) AS pct_motivation_faible,
       ROUND(100.0 * AVG(implication_parentale = 'Low'), 2) AS pct_implication_faible
FROM profils GROUP BY groupe;
