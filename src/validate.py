"""
Validación de calidad de datos con pandera, sobre el crudo ya tipado
(antes de calcular KPIs). Si falla, el pipeline se detiene: preferimos
no cargar datos sucios a dejarlos pasar silenciosamente.
"""
import pandas as pd
import pandera.pandas as pa
from pandera.pandas import Column, Check, DataFrameSchema

raw_schema = DataFrameSchema(
    {
        "vigenciadesde": Column(pa.DateTime, nullable=False),
        "vigenciahasta": Column(pa.DateTime, nullable=False),
        "valor": Column(
            float,
            checks=[
                Check.greater_than(0),
                Check.less_than(10000),  # guarda contra errores groseros de parseo
            ],
            nullable=False,
        ),
    },
    strict=False,  # permite columnas adicionales que traiga la API
    coerce=True,
)


def validate_raw(df: pd.DataFrame) -> pd.DataFrame:
    """Lanza pandera.errors.SchemaError si algo no cumple el contrato."""
    return raw_schema.validate(df, lazy=True)
