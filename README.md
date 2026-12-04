# Projet BI : performances académiques des étudiants

Projet du module *Langages de programmation évolués – BI* (ISGB, 2026-2027).

Groupe : Mohamed Aziz Bensaada, Baraa Hedri, Khalil Jrab

## Objectifs

On part du jeu de données Kaggle *Student Performance Factors* (6 607 étudiants, 20 colonnes : heures d'étude, assiduité, sommeil, motivation, famille, école...) et on construit une chaîne BI complète, sur le modèle du TP fil rouge Online Retail :

données brutes → nettoyage → modèle en étoile (SQLite) → requêtes SQL → tableau de bord

Les questions auxquelles on veut répondre :

1. Quels facteurs sont le plus liés au score à l'examen ?
2. Quel est le niveau général (score moyen, taux de réussite, étudiants à risque) ?
3. Quel est le profil des étudiants à risque ?
4. Sur quoi l'établissement devrait agir en priorité ?

On considère qu'un étudiant réussit si son score est ≥ 70, et qu'il est à risque si son score est < 60.

## Architecture

```
CSV Kaggle
   -> data/raw      (Bronze : fichier brut)
   -> data/clean    (Silver : données nettoyées)
   -> data/marts + data/student.db   (Gold : modèle en étoile)
   -> dashboard Streamlit
```

Modèle en étoile, une ligne = un étudiant :

```
   dim_famille      dim_ecole
          \           /
dim_etudiant - fait_resultats - dim_environnement
                  |
             dim_mention
```

- `fait_resultats` : les mesures (heures d'étude, assiduité, sommeil, notes précédentes, tutorat, score, réussite, à risque)
- `dim_etudiant` : genre, troubles d'apprentissage
- `dim_famille` : implication des parents, revenu, niveau d'études des parents
- `dim_ecole` : type d'école, qualité des profs, accès aux ressources, distance
- `dim_environnement` : internet, activités, motivation, influence des pairs
- `dim_mention` : Insuffisant, Passable, Assez bien, Bien, Très bien

Il n'y a pas de dates dans les données, donc on a remplacé la `dim_temps` du TP par `dim_mention`.

## Organisation du dépôt

```
src/config.py       chemins et seuils
src/etl.py          extraction + nettoyage (Python)
src/warehouse.py    construction de l'étoile + chargement SQLite
src/pipeline.py     lance toutes les étapes + les tests
src/run_sql.py      exécute les requêtes du dossier sql/
src/dashboard.py    tableau de bord Streamlit
sql/                requêtes d'analyse (01 à 10)
sql/elt/            le même nettoyage écrit en SQL (ELT)
tests/              13 tests de qualité (pytest)
notebooks/          exploration et graphiques
docs/               provenance, rapport qualité, dictionnaire des KPI
bi/                 variante Power BI
run_pipeline.bat    pour lancer le pipeline avec le planificateur Windows
```

Le dossier `data/` n'est pas sur GitHub, il est recréé par le pipeline.

## Installation

Il faut Git et [uv](https://docs.astral.sh/uv/) (uv installe Python 3.13 tout seul).

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
git clone https://github.com/mohamedazizbensaadanippard/projet-bi-bro.git
cd projet-bi-bro
uv sync
```

Données : le pipeline essaie de télécharger le CSV depuis Kaggle. Si ça ne marche pas, le télécharger à la main depuis https://www.kaggle.com/datasets/lainguyn123/student-performance-factors et mettre `StudentPerformanceFactors.csv` dans `data/raw/`.

## Exécution

```powershell
uv run python src/pipeline.py           # tout le pipeline (affiche PIPELINE OK à la fin)
uv run pytest -q                        # les tests seuls
uv run python src/run_sql.py            # toutes les requêtes SQL (ou une seule : run_sql.py 05)
uv run streamlit run src/dashboard.py   # le tableau de bord dans le navigateur
```

Le notebook `notebooks/01_exploration_kpi.ipynb` s'ouvre dans VS Code avec le noyau `.venv`.

Quelques détails sur le pipeline :
- chaque étape est écrite dans `logs/pipeline.log` ;
- s'il y a moins de 6 000 lignes dans le fichier brut, il s'arrête (code de sortie 1) ;
- la base est d'abord écrite dans un fichier temporaire puis remplacée, donc on peut le relancer autant de fois qu'on veut ;
- pour le lancer tous les jours : `schtasks /Create /SC DAILY /ST 02:00 /TN "projet-bi" /TR "C:\chemin\projet-bi-bro\run_pipeline.bat"`.

## Nettoyage (ETL et ELT)

- doublons supprimés (il n'y en avait aucun) ;
- valeurs manquantes de `Teacher_Quality`, `Parental_Education_Level` et `Distance_from_Home` remplacées par "Inconnu" ;
- score > 100 supprimé (1 ligne), donc 6 606 étudiants gardés ;
- colonnes ajoutées : progression, réussite, à risque, mention.

On a fait ce nettoyage deux fois : en Python avant le chargement (ETL, `src/etl.py`) et en SQL directement dans la base (ELT, `sql/elt/etudiants_elt.sql`). Un test vérifie que les deux donnent les mêmes étudiants. Plus de détails dans `docs/rapport_qualite.md`.

## Requêtes SQL

| Fichier | Question |
|---|---|
| 01_verification | Est-ce que tout est bien chargé ? |
| 02_kpi_globaux | Score moyen, réussite, risque |
| 03_repartition_mentions | Répartition par mention |
| 04_score_par_facteur | Score moyen selon chaque facteur, classé (CTE, DENSE_RANK) |
| 05_heures_etude_quartiles | Effet des heures d'étude (NTILE, LAG) |
| 06_assiduite_tranches | Effet de l'assiduité (cumul avec SUM OVER) |
| 07_profil_risque | Étudiants à risque vs les autres |
| 08_classement_par_ecole | Classement dans chaque type d'école (ROW_NUMBER) |
| 09_impact_ressources | Tutorat, internet, type d'école |
| 10_comparaison_etl_elt | ETL et ELT donnent le même résultat ? |

## Résultats

Sur 6 606 étudiants :
- score moyen : 67,2 / 100
- taux de réussite : 24,6 %
- étudiants à risque : 1 % (68 étudiants)

Ce qu'on a trouvé :
- **L'assiduité** est le facteur le plus important : sous 70 % de présence, 2,5 % de réussite ; à 90 % et plus, 57 %.
- **Les heures d'étude** comptent aussi : le taux de réussite passe de 6,5 % (quartile le plus bas) à 48 % (le plus haut).
- Le tutorat, l'implication des parents et l'accès aux ressources aident un peu.
- Le genre et le type d'école (public / privé) ne changent presque rien.
- Les étudiants à risque étudient deux fois moins (10 h contre 20 h par semaine), sont moins présents (64 % contre 80 %) et sont plus souvent peu motivés.

Conseil pour l'établissement : surveiller l'assiduité en premier, puis proposer du tutorat. Attention, ce sont des corrélations, pas forcément des causes.

## Source

*Student Performance Factors*, Kaggle (lainguyn123), voir `docs/provenance.md`.
