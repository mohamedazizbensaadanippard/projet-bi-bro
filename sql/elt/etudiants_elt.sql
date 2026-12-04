-- ELT (TP 3.2) : le même nettoyage que src/etl.py, mais écrit en SQL, DANS la base,
-- à partir du brut conservé tel quel (table raw_etudiants).
-- Exécuté automatiquement par le pipeline ; le test test_elt_identique_etl vérifie
-- que l'ELT (SQL) et l'ETL (Python) retiennent exactement les mêmes étudiants.
DROP TABLE IF EXISTS etudiants_elt;
CREATE TABLE etudiants_elt AS
SELECT DISTINCT
    Hours_Studied            AS heures_etude,
    Attendance               AS assiduite,
    TRIM(Parental_Involvement) AS implication_parentale,
    TRIM(Access_to_Resources)  AS acces_ressources,
    TRIM(Extracurricular_Activities) AS activites_extra,
    Sleep_Hours              AS heures_sommeil,
    Previous_Scores          AS notes_precedentes,
    TRIM(Motivation_Level)   AS motivation,
    TRIM(Internet_Access)    AS acces_internet,
    Tutoring_Sessions        AS seances_tutorat,
    TRIM(Family_Income)      AS revenu_familial,
    COALESCE(NULLIF(TRIM(Teacher_Quality), ''), 'Inconnu')          AS qualite_enseignants,
    TRIM(School_Type)        AS type_ecole,
    TRIM(Peer_Influence)     AS influence_pairs,
    Physical_Activity        AS activite_physique,
    TRIM(Learning_Disabilities) AS troubles_apprentissage,
    COALESCE(NULLIF(TRIM(Parental_Education_Level), ''), 'Inconnu') AS niveau_education_parents,
    COALESCE(NULLIF(TRIM(Distance_from_Home), ''), 'Inconnu')       AS distance_domicile,
    TRIM(Gender)             AS genre,
    Exam_Score               AS score_examen
FROM raw_etudiants
WHERE Exam_Score BETWEEN 0 AND 100
  AND Previous_Scores BETWEEN 0 AND 100
  AND Attendance BETWEEN 0 AND 100
  AND Hours_Studied >= 0
  AND Sleep_Hours BETWEEN 0 AND 24
  AND Tutoring_Sessions >= 0
  AND Physical_Activity >= 0;
