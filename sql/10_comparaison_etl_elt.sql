-- Question : l'ELT en SQL donne-t-il le même résultat que l'ETL en Python ?
-- raw_etudiants = brut conservé (ELT) ; etudiants = Silver Python (ETL).
SELECT (SELECT COUNT(*) FROM raw_etudiants) AS lignes_brutes,
       (SELECT COUNT(*) FROM etudiants_elt) AS retenues_elt_sql,
       (SELECT COUNT(*) FROM etudiants)     AS retenues_etl_python,
       (SELECT ROUND(AVG(score_examen), 2) FROM etudiants_elt) AS score_moyen_elt,
       (SELECT ROUND(AVG(score_examen), 2) FROM etudiants)     AS score_moyen_etl;
