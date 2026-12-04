-- Question 2 : quel est le niveau général, quel taux de réussite, combien d'étudiants à risque ?
SELECT COUNT(*)                          AS nb_etudiants,
       ROUND(AVG(score_examen), 2)       AS score_moyen,
       ROUND(100.0 * AVG(reussite), 2)   AS taux_reussite_pct,
       ROUND(100.0 * AVG(a_risque), 2)   AS taux_risque_pct,
       ROUND(AVG(progression), 2)        AS progression_moyenne
FROM fait_resultats;
