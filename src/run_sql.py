"""Exécute toutes les requêtes de sql/ sur la base et affiche les résultats.
Usage : uv run python src/run_sql.py   (ou : uv run python src/run_sql.py 05)"""
import sqlite3
import sys

import pandas as pd

import config

pd.set_option("display.width", 200, "display.max_columns", 20)
filtre = sys.argv[1] if len(sys.argv) > 1 else ""
with sqlite3.connect(config.DB) as con:
    for f in sorted((config.BASE / "sql").glob(f"{filtre}*.sql")):
        print(f"\n=== {f.name} ===")
        print(pd.read_sql(f.read_text(encoding="utf-8"), con).to_string(index=False))
