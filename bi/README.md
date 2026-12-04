# Tableau de bord

**Version Streamlit (prête à l'emploi) :** `uv run streamlit run src/dashboard.py` ouvre le tableau de bord dans le navigateur (filtres type d'école, genre, motivation, revenu ; KPI ; une section par question métier).

## Variante Power BI

1. Lancer le pipeline : `uv run python src/pipeline.py` (crée `data/marts/*.csv`).
2. Power BI Desktop → **Obtenir des données → Texte/CSV** → importer les 6 fichiers de `data/marts/`.
3. **Vue Modèle** : relier `fait_resultats` à chaque dimension (relation 1 → plusieurs, sens unique) :
   - `dim_etudiant[etudiant_id]` → `fait_resultats[etudiant_id]`
   - `dim_famille[famille_id]` → `fait_resultats[famille_id]`
   - `dim_ecole[ecole_id]` → `fait_resultats[ecole_id]`
   - `dim_environnement[environnement_id]` → `fait_resultats[environnement_id]`
   - `dim_mention[mention_id]` → `fait_resultats[mention_id]`
4. Créer les mesures DAX de `docs/dictionnaire_kpi.md`.
5. Pages proposées :
   - **Vue d'ensemble** : cartes (Nb étudiants, Score moyen, Taux réussite, Taux à risque), répartition des mentions.
   - **Facteurs** : score moyen par heures d'étude, assiduité, motivation, implication parentale, qualité des enseignants.
   - **Étudiants à risque** : tableau filtré `a_risque = 1`, segments genre / type d'école / revenu.
   - **Leviers** : tutorat, accès internet, type d'école.
6. Enregistrer le rapport ici : `bi/student_performance.pbix`.
