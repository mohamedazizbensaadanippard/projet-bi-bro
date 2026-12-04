"""Gold : modèle en étoile (6 tables), export CSV (Power BI) et chargement SQLite."""
import logging
import sqlite3

import pandas as pd

from config import BASE, DB, MARTS, MENTIONS

log = logging.getLogger(__name__)
ORDRE = ["dim_etudiant", "dim_famille", "dim_ecole", "dim_environnement",
         "dim_mention", "fait_resultats"]

# Attributs de chaque dimension (clé naturelle = combinaison des attributs)
ATTR = {
    "dim_famille": ["implication_parentale", "revenu_familial", "niveau_education_parents"],
    "dim_ecole": ["type_ecole", "qualite_enseignants", "acces_ressources", "distance_domicile"],
    "dim_environnement": ["acces_internet", "activites_extra", "motivation", "influence_pairs"],
}
CLE = {"dim_famille": "famille_id", "dim_ecole": "ecole_id",
       "dim_environnement": "environnement_id"}
MESURES = ["heures_etude", "assiduite", "heures_sommeil", "notes_precedentes",
           "seances_tutorat", "activite_physique", "score_examen", "progression",
           "reussite", "a_risque"]


def build_dim_profil(etudiants: pd.DataFrame, nom: str) -> pd.DataFrame:
    """Dimension = combinaisons distinctes, triées : ids stables d'une exécution à l'autre."""
    d = (etudiants[ATTR[nom]].drop_duplicates()
         .sort_values(ATTR[nom]).reset_index(drop=True))
    d.insert(0, CLE[nom], range(1, len(d) + 1))
    return d


def build_dim_etudiant(etudiants):
    return etudiants[["etudiant_id", "genre", "troubles_apprentissage"]].copy()


def build_dim_mention():
    return pd.DataFrame(
        [(i, nom, bmin, bmax) for i, (nom, bmin, bmax) in enumerate(MENTIONS, 1)],
        columns=["mention_id", "mention", "borne_min", "borne_max"])


def build_fait_resultats(etudiants, dims):
    """Grain : un étudiant (une ligne = un résultat d'examen)."""
    f = etudiants[["etudiant_id"]].copy()
    for nom in ATTR:
        m = etudiants[ATTR[nom]].merge(dims[nom], on=ATTR[nom], how="left")
        if m[CLE[nom]].isna().any():
            raise ValueError(f"fait_resultats : clé orpheline vers {nom}")
        f[CLE[nom]] = m[CLE[nom]].astype("int64").values
    ids = dict(zip(dims["dim_mention"]["mention"], dims["dim_mention"]["mention_id"]))
    f["mention_id"] = etudiants["mention"].map(ids)
    if f["mention_id"].isna().any():
        raise ValueError("fait_resultats : mention inconnue")
    for c in MESURES:
        f[c] = etudiants[c].values
    return f


def build_marts(etudiants: pd.DataFrame) -> dict:
    dims = {nom: build_dim_profil(etudiants, nom) for nom in ATTR}
    dims["dim_etudiant"] = build_dim_etudiant(etudiants)
    dims["dim_mention"] = build_dim_mention()
    marts = {**dims, "fait_resultats": build_fait_resultats(etudiants, dims)}
    for nom in ORDRE:
        log.info("mart %s : %d lignes", nom, len(marts[nom]))
    return marts


def save_marts_csv(marts: dict) -> None:
    MARTS.mkdir(parents=True, exist_ok=True)
    for nom in ORDRE:
        marts[nom].to_csv(MARTS / f"{nom}.csv", index=False)
    log.info("6 CSV écrits dans %s", MARTS)


DDL = """
CREATE TABLE dim_etudiant (etudiant_id INTEGER PRIMARY KEY,
    genre TEXT NOT NULL, troubles_apprentissage TEXT NOT NULL);
CREATE TABLE dim_famille (famille_id INTEGER PRIMARY KEY,
    implication_parentale TEXT NOT NULL, revenu_familial TEXT NOT NULL,
    niveau_education_parents TEXT NOT NULL);
CREATE TABLE dim_ecole (ecole_id INTEGER PRIMARY KEY, type_ecole TEXT NOT NULL,
    qualite_enseignants TEXT NOT NULL, acces_ressources TEXT NOT NULL,
    distance_domicile TEXT NOT NULL);
CREATE TABLE dim_environnement (environnement_id INTEGER PRIMARY KEY,
    acces_internet TEXT NOT NULL, activites_extra TEXT NOT NULL,
    motivation TEXT NOT NULL, influence_pairs TEXT NOT NULL);
CREATE TABLE dim_mention (mention_id INTEGER PRIMARY KEY, mention TEXT NOT NULL UNIQUE,
    borne_min INTEGER NOT NULL, borne_max INTEGER NOT NULL);
CREATE TABLE fait_resultats (
    etudiant_id INTEGER PRIMARY KEY, famille_id INTEGER NOT NULL,
    ecole_id INTEGER NOT NULL, environnement_id INTEGER NOT NULL,
    mention_id INTEGER NOT NULL,
    heures_etude REAL, assiduite REAL, heures_sommeil REAL, notes_precedentes REAL,
    seances_tutorat REAL, activite_physique REAL,
    score_examen REAL NOT NULL CHECK (score_examen BETWEEN 0 AND 100),
    progression REAL, reussite INTEGER NOT NULL, a_risque INTEGER NOT NULL,
    FOREIGN KEY (etudiant_id) REFERENCES dim_etudiant(etudiant_id),
    FOREIGN KEY (famille_id) REFERENCES dim_famille(famille_id),
    FOREIGN KEY (ecole_id) REFERENCES dim_ecole(ecole_id),
    FOREIGN KEY (environnement_id) REFERENCES dim_environnement(environnement_id),
    FOREIGN KEY (mention_id) REFERENCES dim_mention(mention_id));
CREATE INDEX idx_fr_famille ON fait_resultats(famille_id);
CREATE INDEX idx_fr_ecole ON fait_resultats(ecole_id);
CREATE INDEX idx_fr_env ON fait_resultats(environnement_id);
CREATE INDEX idx_fr_mention ON fait_resultats(mention_id);
"""


def load_sqlite(marts: dict, etudiants: pd.DataFrame, brut: pd.DataFrame) -> None:
    """Reconstruction complète dans un fichier temporaire vérifié, puis
    remplacement atomique : rejouable, et jamais de base à moitié écrite."""
    DB.parent.mkdir(parents=True, exist_ok=True)
    tmp = DB.with_suffix(".tmp")
    tmp.unlink(missing_ok=True)
    con = sqlite3.connect(tmp)
    try:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript(DDL)
        for nom in ORDRE:                       # dimensions d'abord, fait ensuite
            marts[nom].to_sql(nom, con, if_exists="append", index=False)
        # Table Silver à plat, pratique pour les requêtes de la partie 2
        etudiants.to_sql("etudiants", con, if_exists="replace", index=False)
        # ELT : le brut est aussi conservé dans la base, puis nettoyé en SQL
        brut.to_sql("raw_etudiants", con, if_exists="replace", index=False)
        con.executescript((BASE / "sql" / "elt" / "etudiants_elt.sql").read_text(encoding="utf-8"))
        log.info("ELT SQL : %d lignes dans etudiants_elt",
                 con.execute("SELECT COUNT(*) FROM etudiants_elt").fetchone()[0])
        if con.execute("PRAGMA foreign_key_check").fetchall():
            raise RuntimeError("clés étrangères orphelines dans SQLite")
        con.commit()
    finally:
        con.close()
    tmp.replace(DB)
    log.info("SQLite reconstruit : %s", DB)
