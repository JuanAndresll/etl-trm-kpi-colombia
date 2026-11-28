# ETL + Monitoreo de KPI: Tasa Representativa del Mercado (TRM) de Colombia

## Problema de negocio

El área financiera necesita monitorear la tasa de cambio (TRM) con KPIs listos
para consumir (variación diaria, medias móviles, volatilidad) y una alerta
automática cuando el mercado se mueve de forma anómala, sin depender de una
hoja de cálculo actualizada a mano.

## Resultado

- Pipeline reproducible que trae **~8 años de histórico diario** de la TRM
  directamente desde la API pública de datos.gov.co.
- Modelo dimensional en PostgreSQL (`dim_fecha` + `fact_trm`) listo para
  conectar a Power BI / Streamlit.
- Validación de calidad de datos con `pandera`: el pipeline se detiene si
  llegan datos corruptos, en vez de cargarlos silenciosamente.
- Ejecución diaria automática vía GitHub Actions, con pruebas corriendo en
  cada push.

## Arquitectura

```
datos.gov.co (API SODA) -> extract.py -> validate.py (pandera)
    -> transform.py (KPIs) -> load.py (upsert) -> PostgreSQL
                                                     |
                                                 Power BI / Streamlit
```

## Fuente de datos

API pública **SODA (Socrata)** de datos.gov.co, dataset `ceyp-9c7c`
("Tasa de Cambio Representativa del Mercado - TRM", publicado por la
Superintendencia Financiera de Colombia). Es de solo lectura y anónima;
un `SOCRATA_APP_TOKEN` gratuito es opcional y solo mejora los límites de
tasa, no es obligatorio.

## Cómo correrlo

```bash
# 1. Levantar Postgres local
docker compose up -d

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Correr el pipeline completo
python -m src.main

# Rango de fechas específico:
python -m src.main --start-date 2024-01-01 --end-date 2024-12-31
```

Variables de entorno (opcionales, con valores por defecto para desarrollo
local en `src/config.py`):

| Variable            | Uso                                   |
|---------------------|----------------------------------------|
| `DB_HOST/PORT/NAME/USER/PASSWORD` | Conexión a PostgreSQL     |
| `SOCRATA_APP_TOKEN`  | Token opcional de Socrata              |

## Pruebas

```bash
pytest -q
```

## Próximos pasos

- Dashboard en Streamlit sobre `v_trm_ultimos_90d`.
- Notificación (email/Slack) cuando `alerta_variacion = TRUE`.
- Agregar otros indicadores de Superfinanciera al mismo modelo dimensional.
