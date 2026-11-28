"""
Transforma el crudo de la TRM en un modelo dimensional simple
(dim_fecha + fact_trm) y calcula KPIs derivados:
- variación diaria (%)
- promedio móvil de 7 y 30 días
- volatilidad (desviación estándar móvil de 30 días)
- bandera de alerta cuando la variación diaria excede un umbral
"""
from __future__ import annotations

import pandas as pd

ALERT_THRESHOLD_PCT = 1.5  # % de variación diaria considerado anómalo


def clean_raw(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["vigenciadesde"] = pd.to_datetime(df["vigenciadesde"])
    df["vigenciahasta"] = pd.to_datetime(df["vigenciahasta"])
    df["valor"] = df["valor"].astype(float)
    df = df.drop_duplicates(subset=["vigenciadesde"]).sort_values("vigenciadesde")
    return df.reset_index(drop=True)


def build_fact_trm(df: pd.DataFrame) -> pd.DataFrame:
    fact = df[["vigenciadesde", "valor"]].rename(
        columns={"vigenciadesde": "fecha", "valor": "trm"}
    )
    fact["variacion_pct"] = fact["trm"].pct_change() * 100
    fact["media_movil_7d"] = fact["trm"].rolling(7).mean()
    fact["media_movil_30d"] = fact["trm"].rolling(30).mean()
    fact["volatilidad_30d"] = fact["trm"].rolling(30).std()
    fact["alerta_variacion"] = fact["variacion_pct"].abs() > ALERT_THRESHOLD_PCT
    return fact


def build_dim_fecha(fact: pd.DataFrame) -> pd.DataFrame:
    dim = pd.DataFrame({"fecha": fact["fecha"].unique()})
    dim["anio"] = dim["fecha"].dt.year
    dim["mes"] = dim["fecha"].dt.month
    dim["dia"] = dim["fecha"].dt.day
    dim["dia_semana"] = dim["fecha"].dt.day_name()
    dim["es_fin_de_semana"] = dim["fecha"].dt.dayofweek >= 5
    dim["trimestre"] = dim["fecha"].dt.quarter
    return dim


def run_transform(raw_df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    clean = clean_raw(raw_df)
    fact = build_fact_trm(clean)
    dim_fecha = build_dim_fecha(fact)
    return {"fact_trm": fact, "dim_fecha": dim_fecha}
