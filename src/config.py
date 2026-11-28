"""
Configuración central del pipeline.
Todo lo sensible (credenciales de BD, token de Socrata) se lee de variables
de entorno, nunca se hardcodea.
"""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class SocrataConfig:
    domain: str = "www.datos.gov.co"
    dataset_id: str = "ceyp-9c7c"  # TRM histórica - Superintendencia Financiera
    app_token: str | None = os.getenv("SOCRATA_APP_TOKEN")  # opcional, mejora rate limit
    page_size: int = 5000


@dataclass(frozen=True)
class DBConfig:
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    name: str = os.getenv("DB_NAME", "etl_trm")
    user: str = os.getenv("DB_USER", "etl_user")
    password: str = os.getenv("DB_PASSWORD", "etl_password")

    @property
    def dsn(self) -> str:
        return (
            f"postgresql://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.name}"
        )


SOCRATA = SocrataConfig()
DB = DBConfig()

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"
