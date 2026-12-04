# Rapport de qualité — Student Performance Factors

Chaque décision de nettoyage est appliquée dans `src/etl.py` (fonction `transform`)
et tracée dans `logs/pipeline.log` (une ligne de log par décision).

## 1. Traitements réalisés

| # | Problème | Décision | Justification |
|---|---|---|---|
| 1 | Pas d'identifiant étudiant | `etudiant_id` = n° de ligne du fichier brut | Clé stable qui permet de retrouver la ligne source |
| 2 | Doublons exacts | Suppression | Un étudiant ne doit compter qu'une fois |
| 3 | Valeurs manquantes dans `Teacher_Quality`, `Parental_Education_Level`, `Distance_from_Home` | Remplacées par **« Inconnu »** (pas supprimées) | On garde l'étudiant et son score ; « Inconnu » reste visible et filtrable dans le tableau de bord |
| 4 | Espaces superflus dans les catégories | `strip()` | Évite des modalités fantômes (« Low » ≠ « Low ») |
| 5 | `Exam_Score` > 100 (au moins une ligne à 101) | Ligne **retirée** | Hors barème : valeur impossible, on ne la corrige pas au hasard |
| 6 | Bornes des autres mesures | Retrait si hors bornes : assiduité et notes précédentes ∈ [0, 100], sommeil ∈ [0, 24], heures d'étude / tutorat / activité ≥ 0 | Règles de vraisemblance |
| 7 | Noms de colonnes en anglais | Renommés en français (`snake_case`) | Cohérence du projet, voir `docs/provenance.md` |

## 2. Colonnes calculées

| Colonne | Formule |
|---|---|
| `progression` | `score_examen − notes_precedentes` |
| `reussite` | 1 si `score_examen ≥ 70` |
| `a_risque` | 1 si `score_examen < 60` |
| `mention` | barème de `config.MENTIONS` (Insuffisant < 60, Passable 60-64, Assez bien 65-69, Bien 70-79, Très bien ≥ 80) |

## 3. Volumes (exécution sur le fichier réel)

| Étape | Lignes |
|---|---|
| Fichier brut | 6 607 |
| Doublons retirés | 0 |
| Valeurs manquantes → « Inconnu » | 78 (qualité enseignants), 90 (niveau d'études parents), 67 (distance) |
| Score hors barème (> 100) retiré | 1 |
| **Étudiants retenus (Silver)** | **6 606** |

## 4. Contrôles automatiques
13 tests `pytest` (`tests/test_quality.py`) vérifient ces règles à chaque exécution.
Si un test échoue, le pipeline s'arrête avec le code de sortie 1.

## 5. Limites
- Données déclaratives et sans date : pas d'analyse temporelle possible.
- Les écarts de score observés sont des **corrélations**, pas des causes.
- Les seuils 60 / 70 sont des choix du projet, modifiables dans `src/config.py`.
