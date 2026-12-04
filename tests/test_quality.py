"""Règles de qualité : une règle métier = un test. Test rouge = pipeline arrêté."""
import sqlite3

import pandas as pd
import pytest

import config
import warehouse

DIMS = [("dim_etudiant", "etudiant_id"), ("dim_famille", "famille_id"),
        ("dim_ecole", "ecole_id"), ("dim_environnement", "environnement_id"),
        ("dim_mention", "mention_id")]


@pytest.fixture(scope="module")
def etudiants():
    return pd.read_csv(config.CLEAN / "etudiants.csv")


@pytest.fixture(scope="module")
def marts():
    return {n: pd.read_csv(config.MARTS / f"{n}.csv") for n in warehouse.ORDRE}


# --- Silver ---
def test_aucun_doublon(etudiants):
    assert etudiants["etudiant_id"].is_unique
    assert not etudiants.drop(columns="etudiant_id").duplicated().any()

def test_score_entre_0_et_100(etudiants):
    assert etudiants["score_examen"].between(0, 100).all()

def test_assiduite_et_notes_precedentes_en_pourcentage(etudiants):
    assert etudiants["assiduite"].between(0, 100).all()
    assert etudiants["notes_precedentes"].between(0, 100).all()

def test_sommeil_realiste(etudiants):
    assert etudiants["heures_sommeil"].between(0, 24).all()

def test_valeurs_positives(etudiants):
    for c in ("heures_etude", "seances_tutorat", "activite_physique"):
        assert (etudiants[c] >= 0).all(), c

def test_aucune_valeur_manquante(etudiants):
    assert not etudiants.isna().any().any()

def test_indicateurs_coherents(etudiants):
    assert (etudiants["progression"]
            == etudiants["score_examen"] - etudiants["notes_precedentes"]).all()
    assert (etudiants["reussite"] == (etudiants["score_examen"] >= config.SEUIL_REUSSITE)).all()
    assert (etudiants["a_risque"] == (etudiants["score_examen"] < config.SEUIL_RISQUE)).all()


# --- Gold ---
def test_cles_dimensions_uniques(marts):
    for dim, cle in DIMS:
        assert marts[dim][cle].is_unique, dim

def test_cles_etrangeres(marts):
    for dim, cle in DIMS:
        assert marts["fait_resultats"][cle].isin(marts[dim][cle]).all(), f"{cle} orpheline"

def test_mention_coherente_avec_score(marts):
    f = marts["fait_resultats"].merge(marts["dim_mention"], on="mention_id")
    assert f["score_examen"].between(f["borne_min"], f["borne_max"]).all()

def test_grain_un_etudiant_par_ligne(marts, etudiants):
    assert len(marts["fait_resultats"]) == len(etudiants)
    assert marts["fait_resultats"]["etudiant_id"].is_unique

def test_sqlite_complet(etudiants):
    with sqlite3.connect(config.DB) as con:
        for nom in warehouse.ORDRE:
            n = con.execute(f"SELECT COUNT(*) FROM {nom}").fetchone()[0]
            assert n > 0, nom
        n = con.execute("SELECT COUNT(*) FROM fait_resultats").fetchone()[0]
    assert n == len(etudiants)


def test_elt_identique_etl(etudiants):
    """ELT (SQL dans la base) et ETL (Python) doivent retenir les mêmes étudiants."""
    with sqlite3.connect(config.DB) as con:
        n_elt, moy_elt = con.execute(
            "SELECT COUNT(*), AVG(score_examen) FROM etudiants_elt").fetchone()
    assert n_elt == len(etudiants)
    assert abs(moy_elt - etudiants["score_examen"].mean()) < 1e-9
