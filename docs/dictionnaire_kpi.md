# Dictionnaire des KPI

| KPI | Définition | Formule (SQL sur `fait_resultats`) | Question métier |
|---|---|---|---|
| Nombre d'étudiants | Étudiants retenus après nettoyage | `COUNT(*)` | — |
| Score moyen | Moyenne du score à l'examen | `AVG(score_examen)` | Q1, Q2 |
| Taux de réussite | Part des étudiants avec score ≥ 70 | `100 * AVG(reussite)` | Q2 |
| Taux d'étudiants à risque | Part des étudiants avec score < 60 | `100 * AVG(a_risque)` | Q2, Q3 |
| Progression moyenne | Évolution par rapport aux notes précédentes | `AVG(score_examen - notes_precedentes)` | Q2 |
| Écart par facteur | Différence entre la meilleure et la pire moyenne des modalités d'un facteur | `MAX(moy) - MIN(moy)` par facteur (`sql/04`) | Q1 |
| Gain par quartile d'étude | Score moyen d'un quartile d'heures d'étude moins le quartile précédent | `LAG` (`sql/05`) | Q1, Q4 |
| Répartition des mentions | Part de chaque mention | `COUNT(*) / SUM(COUNT(*)) OVER ()` (`sql/03`) | Q2 |

## Mesures DAX équivalentes (Power BI)
```
Nb étudiants      = COUNTROWS(fait_resultats)
Score moyen       = AVERAGE(fait_resultats[score_examen])
Taux réussite     = DIVIDE(SUM(fait_resultats[reussite]), [Nb étudiants])
Taux à risque     = DIVIDE(SUM(fait_resultats[a_risque]), [Nb étudiants])
Progression moy   = AVERAGE(fait_resultats[progression])
```
