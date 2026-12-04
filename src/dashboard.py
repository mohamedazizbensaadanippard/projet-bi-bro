"""Tableau de bord interactif (Streamlit) branché sur le modèle en étoile SQLite.
Lancer : uv run streamlit run src/dashboard.py"""
import sqlite3
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

st.set_page_config(page_title="Performances étudiantes", page_icon="🎓", layout="wide")

REQUETE = """
SELECT f.*, m.mention, d.genre, d.troubles_apprentissage,
       fa.implication_parentale, fa.revenu_familial, fa.niveau_education_parents,
       e.type_ecole, e.qualite_enseignants, e.acces_ressources, e.distance_domicile,
       v.acces_internet, v.activites_extra, v.motivation, v.influence_pairs
FROM fait_resultats f
JOIN dim_mention m USING (mention_id)
JOIN dim_etudiant d USING (etudiant_id)
JOIN dim_famille fa USING (famille_id)
JOIN dim_ecole e USING (ecole_id)
JOIN dim_environnement v USING (environnement_id)
"""
FACTEURS = {
    "Implication parentale": "implication_parentale", "Accès aux ressources": "acces_ressources",
    "Motivation": "motivation", "Revenu familial": "revenu_familial",
    "Qualité des enseignants": "qualite_enseignants", "Type d'école": "type_ecole",
    "Influence des pairs": "influence_pairs", "Accès internet": "acces_internet",
    "Activités extrascolaires": "activites_extra", "Études des parents": "niveau_education_parents",
    "Distance domicile": "distance_domicile", "Troubles d'apprentissage": "troubles_apprentissage",
    "Genre": "genre",
}


@st.cache_data
def charger() -> pd.DataFrame:
    with sqlite3.connect(config.DB) as con:
        return pd.read_sql(REQUETE, con)


if not config.DB.exists():
    st.error("Base introuvable : lancez d'abord `uv run python src/pipeline.py`.")
    st.stop()

df = charger()

# --- Filtres ---
st.sidebar.header("Filtres")
filtres = {}
for libelle, col in [("Type d'école", "type_ecole"), ("Genre", "genre"),
                     ("Motivation", "motivation"), ("Revenu familial", "revenu_familial")]:
    choix = sorted(df[col].unique())
    filtres[col] = st.sidebar.multiselect(libelle, choix, default=choix)
for col, valeurs in filtres.items():
    df = df[df[col].isin(valeurs)]
if df.empty:
    st.warning("Aucun étudiant ne correspond aux filtres.")
    st.stop()

# --- KPI (Q2) ---
st.title("🎓 Performances académiques et facteurs de réussite")
st.caption(f"{len(df):,} étudiants sélectionnés · réussite = score ≥ {config.SEUIL_REUSSITE}"
           f" · à risque = score < {config.SEUIL_RISQUE}".replace(",", " "))
k = st.columns(4)
k[0].metric("Score moyen", f"{df['score_examen'].mean():.2f}")
k[1].metric("Taux de réussite", f"{100 * df['reussite'].mean():.1f} %")
k[2].metric(f"Étudiants à risque ({int(df['a_risque'].sum())})",
            f"{100 * df['a_risque'].mean():.1f} %")
k[3].metric("Progression moyenne", f"{df['progression'].mean():+.2f} pts")

# --- Q1 : assiduité et heures d'étude ---
st.subheader("Q1 · Assiduité et heures d'étude")
c1, c2 = st.columns(2)
tr = pd.cut(df["assiduite"], [-1, 69, 79, 89, 100],
            labels=["< 70 %", "70-79 %", "80-89 %", "≥ 90 %"])
c1.markdown("**Taux de réussite (%) selon l'assiduité**")
c1.bar_chart((100 * df.groupby(tr, observed=True)["reussite"].mean()).rename("réussite %"))
q = pd.qcut(df["heures_etude"].rank(method="first"), 4, labels=["Q1", "Q2", "Q3", "Q4"])
c2.markdown("**Taux de réussite (%) par quartile d'heures d'étude**")
c2.bar_chart((100 * df.groupby(q, observed=True)["reussite"].mean()).rename("réussite %"))

# --- Q1 : facteurs catégoriels ---
st.subheader("Q1 · Score moyen selon un facteur")
libelle = st.selectbox("Facteur", list(FACTEURS))
col = FACTEURS[libelle]
st.bar_chart(df.groupby(col)["score_examen"].mean().sort_values(ascending=False)
             .rename("score moyen"))

# --- Q2 : mentions ---
c3, c4 = st.columns(2)
c3.subheader("Q2 · Répartition des mentions")
ordre = [m for m, _, _ in config.MENTIONS]
c3.bar_chart(df["mention"].value_counts().reindex(ordre, fill_value=0).rename("étudiants"))

# --- Q4 : tutorat ---
c4.subheader("Q4 · Score moyen selon le tutorat")
c4.line_chart(df.groupby(df["seances_tutorat"].clip(upper=5))["score_examen"].mean()
              .rename("score moyen (5 = 5 et plus)"))

# --- Q3 : profil à risque ---
st.subheader("Q3 · Profil des étudiants à risque")
mesures = ["heures_etude", "assiduite", "heures_sommeil", "notes_precedentes", "seances_tutorat"]
profil = (df.groupby("a_risque")[mesures].mean().T
          .rename(columns={0: "Autres", 1: "À risque"}).round(2))
st.dataframe(profil, width="stretch")
with st.expander("Liste des étudiants à risque"):
    st.dataframe(df[df["a_risque"] == 1][["etudiant_id", "score_examen", "assiduite",
                                          "heures_etude", "motivation", "type_ecole"]]
                 .sort_values("score_examen"), width="stretch", hide_index=True)
