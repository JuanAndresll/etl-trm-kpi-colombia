"""
Carga idempotente a PostgreSQL: usa upsert (INSERT ... ON CONFLICT) para que
correr el pipeline dos veces sobre el mismo rango de fechas no duplique filas.
"""
from __future__ import annotations

import logging

import pandas as pd
from sqlalchemy import create_engine, text

from .config import DB

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_engine():
    return create_engine(DB.dsn)


def apply_schema(engine, schema_path: str = "sql/schema.sql") -> None:
    with open(schema_path, encoding="utf-8") as f:
        ddl = f.read()
    with engine.begin() as conn:
        conn.execute(text(ddl))
    logger.info("Esquema aplicado desde %s", schema_path)


def upsert_dim_fecha(engine, dim_fecha: pd.DataFrame) -> None:
    rows = dim_fecha.to_dict(orient="records")
    stmt = text(
        """
        INSERT INTO dim_fecha (fecha, anio, mes, dia, dia_semana, es_fin_de_semana, trimestre)
        VALUES (:fecha, :anio, :mes, :dia, :dia_semana, :es_fin_de_semana, :trimestre)
        ON CONFLICT (fecha) DO NOTHING
        """
    )
    with engine.begin() as conn:
        conn.execute(stmt, rows)
    logger.info("dim_fecha: %s filas procesadas", len(rows))


def upsert_fact_trm(engine, fact: pd.DataFrame) -> None:
    fact = fact.where(pd.notnull(fact), None)
    rows = fact.to_dict(orient="records")
    stmt = text(
        """
        INSERT INTO fact_trm (
            fecha, trm, variacion_pct, media_movil_7d,
            media_movil_30d, volatilidad_30d, alerta_variacion
        )
        VALUES (
            :fecha, :trm, :variacion_pct, :media_movil_7d,
            :media_movil_30d, :volatilidad_30d, :alerta_variacion
        )
        ON CONFLICT (fecha) DO UPDATE SET
            trm = EXCLUDED.trm,
            variacion_pct = EXCLUDED.variacion_pct,
            media_movil_7d = EXCLUDED.media_movil_7d,
            media_movil_30d = EXCLUDED.media_movil_30d,
            volatilidad_30d = EXCLUDED.volatilidad_30d,
            alerta_variacion = EXCLUDED.alerta_variacion,
            cargado_en = now()
        """
    )
    with engine.begin() as conn:
        conn.execute(stmt, rows)
    logger.info("fact_trm: %s filas procesadas", len(rows))
