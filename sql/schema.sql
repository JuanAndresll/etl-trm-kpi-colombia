-- Modelo dimensional simple (estrella) para la TRM histórica.

CREATE TABLE IF NOT EXISTS dim_fecha (
    fecha            DATE PRIMARY KEY,
    anio             INT NOT NULL,
    mes              INT NOT NULL,
    dia              INT NOT NULL,
    dia_semana       TEXT NOT NULL,
    es_fin_de_semana BOOLEAN NOT NULL,
    trimestre        INT NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_trm (
    fecha             DATE PRIMARY KEY REFERENCES dim_fecha(fecha),
    trm               NUMERIC(12, 2) NOT NULL,
    variacion_pct     NUMERIC(8, 4),
    media_movil_7d    NUMERIC(12, 4),
    media_movil_30d   NUMERIC(12, 4),
    volatilidad_30d   NUMERIC(12, 4),
    alerta_variacion  BOOLEAN NOT NULL DEFAULT FALSE,
    cargado_en        TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_fact_trm_alerta
    ON fact_trm (alerta_variacion)
    WHERE alerta_variacion = TRUE;

-- Vista de conveniencia para el dashboard: últimos 90 días.
CREATE OR REPLACE VIEW v_trm_ultimos_90d AS
SELECT f.*, d.dia_semana, d.es_fin_de_semana
FROM fact_trm f
JOIN dim_fecha d ON d.fecha = f.fecha
WHERE f.fecha >= (CURRENT_DATE - INTERVAL '90 days')
ORDER BY f.fecha;
