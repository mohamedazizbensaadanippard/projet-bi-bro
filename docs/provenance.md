# Provenance des données

| Élément | Valeur |
|---|---|
| Nom | Student Performance Factors |
| Source | Kaggle : https://www.kaggle.com/datasets/lainguyn123/student-performance-factors |
| Auteur du jeu | lainguyn123 (Kaggle) |
| Fichier | `StudentPerformanceFactors.csv` (≈ 6 607 lignes, 20 colonnes) |
| Récupération | automatique par `src/etl.py` (API publique Kaggle), sinon téléchargement manuel dans `data/raw/` |
| Licence | voir la page Kaggle du jeu de données (à citer dans tout rendu) |
| Nature | données synthétiques / d'enquête : **une ligne = un étudiant**, sans identifiant ni date |

## Colonnes

| Colonne source | Nom dans le projet | Type | Description |
|---|---|---|---|
| Hours_Studied | heures_etude | entier | Heures d'étude par semaine |
| Attendance | assiduite | entier (%) | Pourcentage de cours suivis |
| Parental_Involvement | implication_parentale | Low/Medium/High | Implication des parents |
| Access_to_Resources | acces_ressources | Low/Medium/High | Accès aux ressources éducatives |
| Extracurricular_Activities | activites_extra | Yes/No | Activités extrascolaires |
| Sleep_Hours | heures_sommeil | entier | Heures de sommeil par nuit |
| Previous_Scores | notes_precedentes | entier (/100) | Score aux examens précédents |
| Motivation_Level | motivation | Low/Medium/High | Niveau de motivation |
| Internet_Access | acces_internet | Yes/No | Accès à internet |
| Tutoring_Sessions | seances_tutorat | entier | Séances de tutorat par mois |
| Family_Income | revenu_familial | Low/Medium/High | Revenu de la famille |
| Teacher_Quality | qualite_enseignants | Low/Medium/High | Qualité des enseignants |
| School_Type | type_ecole | Public/Private | Type d'établissement |
| Peer_Influence | influence_pairs | Positive/Neutral/Negative | Influence des camarades |
| Physical_Activity | activite_physique | entier | Heures d'activité physique par semaine |
| Learning_Disabilities | troubles_apprentissage | Yes/No | Troubles d'apprentissage |
| Parental_Education_Level | niveau_education_parents | High School/College/Postgraduate | Niveau d'études des parents |
| Distance_from_Home | distance_domicile | Near/Moderate/Far | Distance domicile-école |
| Gender | genre | Male/Female | Genre |
| Exam_Score | score_examen | entier (/100) | **Score à l'examen final (mesure cible)** |
