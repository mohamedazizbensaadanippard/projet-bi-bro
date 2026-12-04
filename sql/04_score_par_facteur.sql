-- Question 1 : quels facteurs sont associés aux meilleurs scores ?
-- CTE : on aplatit l'étoile une fois, puis on agrège chaque facteur.
-- Fenêtre : écart (max - min) des moyennes par facteur => plus l'écart est grand,
-- plus le facteur "fait la différence". Le classement final est fait avec RANK().
WITH base AS (
    SELECT f.score_examen, fa.implication_parentale, fa.revenu_familial,
           fa.niveau_education_parents, e.type_ecole, e.qualite_enseignants,
           e.acces_ressources, e.distance_domicile, v.acces_internet,
           v.activites_extra, v.motivation, v.influence_pairs,
           d.genre, d.troubles_apprentissage
    FROM fait_resultats f
    JOIN dim_famille fa USING (famille_id)
    JOIN dim_ecole e USING (ecole_id)
    JOIN dim_environnement v USING (environnement_id)
    JOIN dim_etudiant d USING (etudiant_id)
),
par_modalite AS (
    SELECT 'implication_parentale' AS facteur, implication_parentale AS modalite, AVG(score_examen) AS moy, COUNT(*) AS nb FROM base GROUP BY 2
    UNION ALL SELECT 'revenu_familial', revenu_familial, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'niveau_education_parents', niveau_education_parents, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'type_ecole', type_ecole, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'qualite_enseignants', qualite_enseignants, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'acces_ressources', acces_ressources, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'distance_domicile', distance_domicile, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'acces_internet', acces_internet, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'activites_extra', activites_extra, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'motivation', motivation, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'influence_pairs', influence_pairs, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'genre', genre, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
    UNION ALL SELECT 'troubles_apprentissage', troubles_apprentissage, AVG(score_examen), COUNT(*) FROM base GROUP BY 2
),
ecarts AS (
    SELECT facteur, modalite, nb, ROUND(moy, 2) AS score_moyen,
           ROUND(MAX(moy) OVER (PARTITION BY facteur)
                 - MIN(moy) OVER (PARTITION BY facteur), 2) AS ecart_facteur
    FROM par_modalite
)
SELECT DENSE_RANK() OVER (ORDER BY ecart_facteur DESC) AS rang_facteur,
       facteur, modalite, nb, score_moyen, ecart_facteur
FROM ecarts
ORDER BY rang_facteur, score_moyen DESC;
