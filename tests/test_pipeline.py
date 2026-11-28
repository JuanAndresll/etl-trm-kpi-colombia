"""
Pruebas mínimas: no golpean la API real (se usan datos sintéticos),
para que el CI sea rápido y determinista.
"""
import pandas as pd
import pytest

from src.transform import build_fact_trm, clean_raw
from src.validate import validate_raw


def _synthetic_raw(n: int = 40) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    return pd.DataFrame(
        {
            "vigenciadesde": dates.astype(str),
            "vigenciahasta": (dates + pd.Timedelta(days=1)).astype(str),
            "valor": [3900.0 + i * 2.5 for i in range(n)],
        }
    )


def test_validate_raw_accepts_well_formed_data():
    df = _synthetic_raw()
    validated = validate_raw(df)
    assert len(validated) == len(df)


def test_validate_raw_rejects_negative_value():
    df = _synthetic_raw()
    df.loc[0, "valor"] = -100.0
    with pytest.raises(Exception):
        validate_raw(df)


def test_build_fact_trm_computes_kpis():
    df = clean_raw(_synthetic_raw())
    fact = build_fact_trm(df)
    assert "media_movil_7d" in fact.columns
    assert "alerta_variacion" in fact.columns
    # El primer día no tiene variación previa
    assert pd.isna(fact.loc[0, "variacion_pct"])
