"""
Orquesta el pipeline completo: extract -> validate -> transform -> load.
Pensado para correrse manualmente, por cron o por GitHub Actions
(ver .github/workflows/etl.yml).
"""
from __future__ import annotations

import argparse
import logging
import sys

from .extract import fetch_trm, save_raw
from .load import apply_schema, get_engine, upsert_dim_fecha, upsert_fact_trm
from .transform import run_transform
from .validate import validate_raw

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run(start_date: str | None, end_date: str | None, skip_schema: bool = False) -> None:
    logger.info("1/4 Extrayendo datos de la API SODA (datos.gov.co)...")
    raw_df = fetch_trm(start_date=start_date, end_date=end_date)
    if raw_df.empty:
        logger.warning("No se obtuvieron registros para el rango solicitado. Abortando.")
        return
    save_raw(raw_df)

    logger.info("2/4 Validando calidad de datos...")
    valid_df = validate_raw(raw_df)

    logger.info("3/4 Transformando y calculando KPIs...")
    tables = run_transform(valid_df)

    logger.info("4/4 Cargando a PostgreSQL...")
    engine = get_engine()
    if not skip_schema:
        apply_schema(engine)
    upsert_dim_fecha(engine, tables["dim_fecha"])
    upsert_fact_trm(engine, tables["fact_trm"])

    n_alertas = int(tables["fact_trm"]["alerta_variacion"].sum())
    logger.info("Pipeline completo. %s días con variación fuera de umbral.", n_alertas)


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pipeline ETL de la TRM histórica")
    parser.add_argument("--start-date", help="YYYY-MM-DD")
    parser.add_argument("--end-date", help="YYYY-MM-DD")
    parser.add_argument("--skip-schema", action="store_true",
                         help="No reaplicar el DDL (útil si ya existe)")
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    try:
        run(args.start_date, args.end_date, args.skip_schema)
    except Exception:
        logger.exception("El pipeline falló")
        sys.exit(1)
