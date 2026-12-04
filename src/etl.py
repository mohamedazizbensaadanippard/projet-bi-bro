"""Extraction et transformation : Bronze (data/raw) -> Silver (data/clean)."""
import io
import logging
import zipfile

import pandas as pd
import requests

from config import (CLEAN, INCONNU, MENTIONS, RAW, RAW_CSV, SEUIL_REUSSITE,
                    SEUIL_RISQUE, URL)

log = logging.getLogger(__name__)

# Colonnes source -> noms français utilisés dans tout le projet
COLONNES = {
    "Hours_Studied": "heures_etude",
    "Attendance": "assiduite",
    "Parental_Involvement": "implication_parentale",
    "Access_to_Resources": "acces_ressources",
    "Extracurricular_Activities": "activites_extra",
    "Sleep_Hours": "heures_sommeil",
    "Previous_Scores": "notes_precedentes",
    "Motivation_Level": "motivation",
    "Internet_Access": "acces_internet",
    "Tutoring_Sessions": "seances_tutorat",
    "Family_Income": "revenu_familial",
    "Teacher_Quality": "qualite_enseignants",
    "School_Type": "type_ecole",
    "Peer_Influence": "influence_pairs",
    "Physical_Activity": "activite_physique",
    "Learning_Disabilities": "troubles_apprentissage",
    "Parental_Education_Level": "niveau_education_parents",
    "Distance_from_Home": "distance_domicile",
    "Gender": "genre",
    "Exam_Score": "score_examen",
}
CATEGORIELLES = [
    "implication_parentale", "acces_ressources", "activites_extra", "motivation",
    "acces_internet", "revenu_familial", "qualite_enseignants", "type_ecole",
    "influence_pairs", "troubles_apprentissage", "niveau_education_parents",
    "distance_domicile", "genre",
]
# Règles de validité : (colonne, min, max). None = pas de borne.
BORNES = [
    ("score_examen", 0, 100), ("notes_precedentes", 0, 100), ("assiduite", 0, 100),
    ("heures_etude", 0, None), ("heures_sommeil", 0, 24),
    ("seances_tutorat", 0, None), ("activite_physique", 0, None),
]


def _telecharger() -> None:
    """Télécharge le zip Kaggle et en extrait le CSV (écriture atomique)."""
    log.info("téléchargement : %s", URL)
    try:
        r = requests.get(URL, timeout=120)
        r.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            nom = next(n for n in z.namelist() if n.lower().endswith(".csv"))
            contenu = z.read(nom)
    except Exception as e:
        raise RuntimeError(
            f"Téléchargement impossible ({e}). Téléchargez le fichier à la main sur "
            "https://www.kaggle.com/datasets/lainguyn123/student-performance-factors "
            f"et placez-le ici : {RAW_CSV}") from e
    tmp = RAW_CSV.with_suffix(".tmp")
    tmp.write_bytes(contenu)
    tmp.replace(RAW_CSV)


def extract() -> pd.DataFrame:
    """Bronze : télécharge une seule fois, puis relit toujours le CSV brut."""
    RAW.mkdir(parents=True, exist_ok=True)
    if not RAW_CSV.exists() or RAW_CSV.stat().st_size == 0:
        _telecharger()
    df = pd.read_csv(RAW_CSV)
    df.columns = df.columns.str.strip()
    manquantes = set(COLONNES) - set(df.columns)
    if manquantes:
        raise ValueError(f"colonnes absentes du fichier brut : {sorted(manquantes)}")
    log.info("extract : %d lignes lues (%s)", len(df), RAW_CSV.name)
    return df


def mention(score: float) -> str:
    for nom, bmin, bmax in MENTIONS:
        if bmin <= score <= bmax:
            return nom
    raise ValueError(f"score hors barème : {score}")


def transform(df: pd.DataFrame) -> pd.DataFrame:
    """Silver : nettoyage pas à pas, une ligne de log par décision."""
    df = df.rename(columns=COLONNES)[list(COLONNES.values())].copy()
    # Le fichier n'a pas d'identifiant : on numérote selon l'ordre du fichier brut
    # (etudiant_id = n° de ligne), ce qui permet de retrouver la ligne source.
    df.insert(0, "etudiant_id", range(1, len(df) + 1))

    n = len(df)
    df = df[~df.drop(columns="etudiant_id").duplicated()]
    log.info("doublons retirés : %d (reste %d)", n - len(df), len(df))

    for c in CATEGORIELLES:
        s = df[c].astype("string").str.strip()
        nb = (s.isna() | (s == "")).sum()
        df[c] = s.fillna(INCONNU).replace("", INCONNU)
        if nb:
            log.info("%s : %d valeurs manquantes -> '%s'", c, nb, INCONNU)

    for c, bmin, bmax in BORNES:
        n = len(df)
        df[c] = pd.to_numeric(df[c], errors="coerce")
        ok = df[c].notna() & (df[c] >= bmin)
        if bmax is not None:
            ok &= df[c] <= bmax
        df = df[ok]
        if n - len(df):
            log.info("%s hors [%s, %s] ou vide : %d lignes retirées (reste %d)",
                     c, bmin, bmax, n - len(df), len(df))

    df = df.copy()
    df["progression"] = df["score_examen"] - df["notes_precedentes"]
    df["reussite"] = (df["score_examen"] >= SEUIL_REUSSITE).astype(int)
    df["a_risque"] = (df["score_examen"] < SEUIL_RISQUE).astype(int)
    df["mention"] = df["score_examen"].map(mention)
    log.info("transform : %d étudiants retenus", len(df))
    return df.reset_index(drop=True)


def save_silver(etudiants: pd.DataFrame) -> None:
    CLEAN.mkdir(parents=True, exist_ok=True)
    etudiants.to_csv(CLEAN / "etudiants.csv", index=False)
    log.info("silver écrit : %s", CLEAN / "etudiants.csv")
