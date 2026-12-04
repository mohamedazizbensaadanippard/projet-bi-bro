"""Configuration centrale : chemins, source et seuils (un seul endroit à modifier)."""
import os
from pathlib import Path

# Chemins absolus : le pipeline fonctionne quel que soit le dossier de lancement
# (piège classique des planificateurs de tâches comme schtasks ou cron).
BASE = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("STUDENT_DATA_DIR", BASE / "data"))
RAW, CLEAN, MARTS = DATA / "raw", DATA / "clean", DATA / "marts"
RAW_CSV = RAW / "StudentPerformanceFactors.csv"
DB = DATA / "student.db"
LOGS = BASE / "logs"

# Source : Kaggle, "Student Performance Factors" (lainguyn123).
URL = "https://www.kaggle.com/api/v1/datasets/download/lainguyn123/student-performance-factors"

# Le fichier brut contient 6 607 étudiants. Sous ce seuil, le fichier est
# considéré comme tronqué et le pipeline s'arrête (contrôle de volumes).
MIN_ETUDIANTS = int(os.environ.get("STUDENT_MIN_ETUDIANTS", 6_000))

# Règles métier (documentées dans docs/dictionnaire_kpi.md)
SEUIL_REUSSITE = 70      # Exam_Score >= 70  -> "bonne performance"
SEUIL_RISQUE = 60        # Exam_Score < 60   -> "étudiant à risque"
MENTIONS = [             # (mention, borne_min incluse, borne_max incluse)
    ("Insuffisant", 0, 59),
    ("Passable", 60, 64),
    ("Assez bien", 65, 69),
    ("Bien", 70, 79),
    ("Très bien", 80, 100),
]
INCONNU = "Inconnu"      # valeur de remplacement pour les catégories manquantes
