"""Orchestrateur : extract -> transform -> contrôles -> gold -> SQLite -> tests.
Code de sortie : 0 = succès, 1 = échec (c'est ce que lit le planificateur)."""
import logging
import subprocess
import sys
import time
from logging.handlers import RotatingFileHandler

import config
import etl
import warehouse

log = logging.getLogger("pipeline")


def setup_logging() -> None:
    config.LOGS.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        handlers=[RotatingFileHandler(config.LOGS / "pipeline.log", maxBytes=1_000_000,
                                      backupCount=5, encoding="utf-8"),
                  logging.StreamHandler()],
    )


def main() -> int:
    setup_logging()
    t0 = time.time()
    try:
        log.info("=== démarrage du pipeline ===")
        brut = etl.extract()
        if len(brut) < config.MIN_ETUDIANTS:   # fichier tronqué : on n'écrase rien
            raise ValueError(f"volume suspect : {len(brut)} lignes < {config.MIN_ETUDIANTS}")
        etudiants = etl.transform(brut)
        etl.save_silver(etudiants)
        marts = warehouse.build_marts(etudiants)
        warehouse.save_marts_csv(marts)
        warehouse.load_sqlite(marts, etudiants, brut)
        r = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=config.BASE)
        if r.returncode != 0:
            raise RuntimeError("tests de qualité en échec")
    except Exception:
        log.exception("PIPELINE EN ÉCHEC")
        return 1
    log.info("PIPELINE OK en %.1f s", time.time() - t0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
