"""
Extracción de la TRM histórica desde datos.gov.co usando la API SODA
(Socrata Open Data API). Es un endpoint público, no requiere scraping:
https://www.datos.gov.co/resource/ceyp-9c7c.json

Pagina con $limit/$offset porque el dataset completo supera el límite
por defecto de la API.
"""
from __future__ import annotations

import logging
import time
from datetime import date

import pandas as pd
import requests

from .config import SOCRATA, RAW_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_URL = f"https://{SOCRATA.domain}/resource/{SOCRATA.dataset_id}.json"


def _headers() -> dict:
    headers = {"Accept": "application/json"}
    if SOCRATA.app_token:
        headers["X-App-Token"] = SOCRATA.app_token
    return headers


def fetch_trm(start_date: str | None = None, end_date: str | None = None,
              max_retries: int = 3, backoff_seconds: float = 2.0) -> pd.DataFrame:
    """
    Descarga la TRM histórica paginando sobre la API SODA.

    start_date / end_date: strings 'YYYY-MM-DD'. Si no se pasan, trae todo
    el historial disponible.
    """
    records: list[dict] = []
    offset = 0

    where_clauses = []
    if start_date:
        where_clauses.append(f"vigenciadesde >= '{start_date}T00:00:00.000'")
    if end_date:
        where_clauses.append(f"vigenciadesde <= '{end_date}T23:59:59.000'")
    where = " AND ".join(where_clauses) if where_clauses else None

    while True:
        params = {
            "$limit": SOCRATA.page_size,
            "$offset": offset,
            "$order": "vigenciadesde ASC",
        }
        if where:
            params["$where"] = where

        for attempt in range(1, max_retries + 1):
            try:
                resp = requests.get(BASE_URL, params=params, headers=_headers(), timeout=30)
                resp.raise_for_status()
                break
            except requests.RequestException as exc:
                logger.warning("Intento %s/%s falló: %s", attempt, max_retries, exc)
                if attempt == max_retries:
                    raise
                time.sleep(backoff_seconds * attempt)

        page = resp.json()
        if not page:
            break

        records.extend(page)
        logger.info("Descargados %s registros (offset=%s)", len(page), offset)

        if len(page) < SOCRATA.page_size:
            break
        offset += SOCRATA.page_size

    df = pd.DataFrame.from_records(records)
    logger.info("Total descargado: %s filas", len(df))
    return df


def save_raw(df: pd.DataFrame, run_date: date | None = None) -> str:
    """Guarda el crudo tal cual llega de la API (append-only, para trazabilidad)."""
    import os

    run_date = run_date or date.today()
    os.makedirs(RAW_DIR, exist_ok=True)
    path = f"{RAW_DIR}/trm_raw_{run_date.isoformat()}.parquet"
    df.to_parquet(path, index=False)
    logger.info("Crudo guardado en %s", path)
    return path


if __name__ == "__main__":
    df = fetch_trm()
    save_raw(df)
