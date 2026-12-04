-- Question : le chargement est-il complet ? (nombre de lignes par table)
SELECT 'fait_resultats' AS table_name, COUNT(*) AS nb FROM fait_resultats
UNION ALL SELECT 'dim_etudiant', COUNT(*) FROM dim_etudiant
UNION ALL SELECT 'dim_famille', COUNT(*) FROM dim_famille
UNION ALL SELECT 'dim_ecole', COUNT(*) FROM dim_ecole
UNION ALL SELECT 'dim_environnement', COUNT(*) FROM dim_environnement
UNION ALL SELECT 'dim_mention', COUNT(*) FROM dim_mention;
