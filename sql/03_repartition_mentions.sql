-- Question 2 (suite) : comment les étudiants se répartissent-ils par mention ?
-- Fonction de fenêtre : part de chaque mention dans le total, sans GROUP BY supplémentaire.
SELECT m.mention,
       COUNT(*) AS nb,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS part_pct
FROM fait_resultats f
JOIN dim_mention m USING (mention_id)
GROUP BY m.mention_id, m.mention
ORDER BY m.mention_id;
