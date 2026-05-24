# Databricks notebook source
# Construye marts Gold deportivos para consumo en Databricks SQL o BI.

from datetime import datetime, timezone

dbutils.widgets.text("catalogo", "futbol_analytics")
dbutils.widgets.text("storage_base_uri", "s3://TU_BUCKET/TU_PREFIJO/lakehouse")

catalogo = dbutils.widgets.get("catalogo")
storage_base_uri = dbutils.widgets.get("storage_base_uri").rstrip("/")

spark.sql(f"USE CATALOG {catalogo}")

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.gold.metricas_partido
USING DELTA
LOCATION '{storage_base_uri}/gold/metricas_partido'
AS
WITH eventos AS (
  SELECT partido_id, COUNT(*) AS eventos
  FROM {catalogo}.silver.eventos
  GROUP BY partido_id
),
tiros AS (
  SELECT
    partido_id,
    COUNT(*) AS tiros,
    SUM(COALESCE(xg, 0)) AS xg_total,
    SUM(CASE WHEN resultado_tiro = 'Goal' THEN 1 ELSE 0 END) AS goles_evento
  FROM {catalogo}.silver.tiros
  GROUP BY partido_id
),
pases AS (
  SELECT
    partido_id,
    COUNT(*) AS pases,
    SUM(CASE WHEN resultado_pase IS NULL THEN 1 ELSE 0 END) AS pases_completados,
    SUM(CASE WHEN pase_progresivo THEN 1 ELSE 0 END) AS pases_progresivos
  FROM {catalogo}.silver.pases
  GROUP BY partido_id
),
presiones AS (
  SELECT partido_id, COUNT(*) AS presiones
  FROM {catalogo}.silver.presiones
  GROUP BY partido_id
)
SELECT
  p.partido_id,
  p.fecha_partido,
  p.competicion,
  p.temporada,
  p.equipo_local,
  p.equipo_visitante,
  p.goles_local,
  p.goles_visitante,
  COALESCE(e.eventos, 0) AS eventos,
  COALESCE(t.tiros, 0) AS tiros,
  ROUND(COALESCE(t.xg_total, 0), 3) AS xg_total,
  COALESCE(pa.pases, 0) AS pases,
  COALESCE(pa.pases_completados, 0) AS pases_completados,
  COALESCE(pa.pases_progresivos, 0) AS pases_progresivos,
  COALESCE(pr.presiones, 0) AS presiones,
  ROUND(COALESCE(e.eventos, 0) * 0.05 + COALESCE(t.tiros, 0) * 2 + COALESCE(t.xg_total, 0) * 6 + COALESCE(pr.presiones, 0) * 0.25, 2) AS indice_intensidad
FROM {catalogo}.silver.partidos p
LEFT JOIN eventos e ON p.partido_id = e.partido_id
LEFT JOIN tiros t ON p.partido_id = t.partido_id
LEFT JOIN pases pa ON p.partido_id = pa.partido_id
LEFT JOIN presiones pr ON p.partido_id = pr.partido_id
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.gold.metricas_equipo_partido
USING DELTA
LOCATION '{storage_base_uri}/gold/metricas_equipo_partido'
AS
WITH eventos AS (
  SELECT partido_id, equipo_id, equipo, COUNT(*) AS eventos, COUNT(DISTINCT jugador_id) AS jugadores_con_eventos
  FROM {catalogo}.silver.eventos
  WHERE equipo_id IS NOT NULL
  GROUP BY partido_id, equipo_id, equipo
),
tiros AS (
  SELECT partido_id, equipo_id, COUNT(*) AS tiros, SUM(COALESCE(xg, 0)) AS xg, SUM(CASE WHEN resultado_tiro = 'Goal' THEN 1 ELSE 0 END) AS goles
  FROM {catalogo}.silver.tiros
  GROUP BY partido_id, equipo_id
),
pases AS (
  SELECT partido_id, equipo_id, COUNT(*) AS pases, SUM(CASE WHEN resultado_pase IS NULL THEN 1 ELSE 0 END) AS pases_completados, SUM(CASE WHEN pase_progresivo THEN 1 ELSE 0 END) AS pases_progresivos
  FROM {catalogo}.silver.pases
  GROUP BY partido_id, equipo_id
),
presiones AS (
  SELECT partido_id, equipo_id, COUNT(*) AS presiones
  FROM {catalogo}.silver.presiones
  GROUP BY partido_id, equipo_id
)
SELECT
  e.partido_id,
  p.fecha_partido,
  p.competicion,
  p.temporada,
  e.equipo_id,
  e.equipo,
  e.eventos,
  e.jugadores_con_eventos,
  COALESCE(t.tiros, 0) AS tiros,
  ROUND(COALESCE(t.xg, 0), 3) AS xg,
  COALESCE(t.goles, 0) AS goles,
  COALESCE(pa.pases, 0) AS pases,
  COALESCE(pa.pases_completados, 0) AS pases_completados,
  COALESCE(pa.pases_progresivos, 0) AS pases_progresivos,
  COALESCE(pr.presiones, 0) AS presiones
FROM eventos e
JOIN {catalogo}.silver.partidos p ON e.partido_id = p.partido_id
LEFT JOIN tiros t ON e.partido_id = t.partido_id AND e.equipo_id = t.equipo_id
LEFT JOIN pases pa ON e.partido_id = pa.partido_id AND e.equipo_id = pa.equipo_id
LEFT JOIN presiones pr ON e.partido_id = pr.partido_id AND e.equipo_id = pr.equipo_id
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.gold.metricas_jugador_partido
USING DELTA
LOCATION '{storage_base_uri}/gold/metricas_jugador_partido'
AS
WITH eventos AS (
  SELECT
    partido_id,
    jugador_id,
    jugador,
    equipo_id,
    equipo,
    MAX(posicion) AS posicion,
    COUNT(*) AS acciones
  FROM {catalogo}.silver.eventos
  WHERE jugador_id IS NOT NULL
  GROUP BY partido_id, jugador_id, jugador, equipo_id, equipo
),
tiros AS (
  SELECT
    partido_id,
    jugador_id,
    COUNT(*) AS tiros,
    SUM(COALESCE(xg, 0)) AS xg,
    SUM(CASE WHEN resultado_tiro = 'Goal' THEN 1 ELSE 0 END) AS goles
  FROM {catalogo}.silver.tiros
  WHERE jugador_id IS NOT NULL
  GROUP BY partido_id, jugador_id
),
pases AS (
  SELECT
    partido_id,
    jugador_id,
    COUNT(*) AS pases,
    SUM(CASE WHEN resultado_pase IS NULL THEN 1 ELSE 0 END) AS pases_completados,
    SUM(CASE WHEN pase_progresivo THEN 1 ELSE 0 END) AS pases_progresivos
  FROM {catalogo}.silver.pases
  WHERE jugador_id IS NOT NULL
  GROUP BY partido_id, jugador_id
),
presiones AS (
  SELECT partido_id, jugador_id, COUNT(*) AS presiones
  FROM {catalogo}.silver.presiones
  WHERE jugador_id IS NOT NULL
  GROUP BY partido_id, jugador_id
),
conducciones AS (
  SELECT partido_id, jugador_id, COUNT(*) AS conducciones, SUM(CASE WHEN conduccion_progresiva THEN 1 ELSE 0 END) AS conducciones_progresivas
  FROM {catalogo}.silver.conducciones
  WHERE jugador_id IS NOT NULL
  GROUP BY partido_id, jugador_id
),
recuperaciones AS (
  SELECT partido_id, jugador_id, COUNT(*) AS recuperaciones
  FROM {catalogo}.silver.recuperaciones
  WHERE jugador_id IS NOT NULL
  GROUP BY partido_id, jugador_id
),
base AS (
  SELECT
    a.partido_id,
    a.jugador_id,
    a.jugador,
    a.equipo_id,
    a.equipo,
    COALESCE(a.posicion, e.posicion) AS posicion,
    COALESCE(e.acciones, 0) AS acciones,
    GREATEST(COALESCE(a.minutos_jugados_estimados, 0), 1) AS minutos_jugados_estimados,
    COALESCE(t.tiros, 0) AS tiros,
    ROUND(COALESCE(t.xg, 0), 3) AS xg,
    COALESCE(t.goles, 0) AS goles,
    COALESCE(p.pases, 0) AS pases,
    COALESCE(p.pases_completados, 0) AS pases_completados,
    COALESCE(p.pases_progresivos, 0) AS pases_progresivos,
    COALESCE(pr.presiones, 0) AS presiones,
    COALESCE(c.conducciones, 0) AS conducciones,
    COALESCE(c.conducciones_progresivas, 0) AS conducciones_progresivas,
    COALESCE(r.recuperaciones, 0) AS recuperaciones
  FROM {catalogo}.silver.apariciones a
  LEFT JOIN eventos e ON a.partido_id = e.partido_id AND a.jugador_id = e.jugador_id
  LEFT JOIN tiros t ON a.partido_id = t.partido_id AND a.jugador_id = t.jugador_id
  LEFT JOIN pases p ON a.partido_id = p.partido_id AND a.jugador_id = p.jugador_id
  LEFT JOIN presiones pr ON a.partido_id = pr.partido_id AND a.jugador_id = pr.jugador_id
  LEFT JOIN conducciones c ON a.partido_id = c.partido_id AND a.jugador_id = c.jugador_id
  LEFT JOIN recuperaciones r ON a.partido_id = r.partido_id AND a.jugador_id = r.jugador_id
)
SELECT
  b.partido_id,
  p.fecha_partido,
  p.competicion,
  p.temporada,
  b.jugador_id,
  b.jugador,
  b.equipo_id,
  b.equipo,
  b.posicion,
  b.minutos_jugados_estimados,
  b.acciones,
  ROUND(b.acciones / b.minutos_jugados_estimados * 90, 2) AS acciones_por_90,
  b.tiros,
  b.xg,
  b.goles,
  ROUND(b.goles - b.xg, 3) AS goles_menos_xg,
  b.pases,
  b.pases_completados,
  CASE WHEN b.pases = 0 THEN 0 ELSE ROUND(b.pases_completados / b.pases, 4) END AS precision_pase,
  b.pases_progresivos,
  b.presiones,
  b.conducciones,
  b.conducciones_progresivas,
  b.recuperaciones,
  ROUND(b.xg * 4 + b.tiros * 1.5 + b.pases_progresivos * 0.75 + b.conducciones_progresivas * 0.75 + b.recuperaciones * 0.5 + b.presiones * 0.25, 2) AS indice_aporte
FROM base b
JOIN {catalogo}.silver.partidos p ON b.partido_id = p.partido_id
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.gold.metricas_jugador_temporada
USING DELTA
LOCATION '{storage_base_uri}/gold/metricas_jugador_temporada'
AS
SELECT
  competicion,
  temporada,
  jugador_id,
  jugador,
  equipo,
  MAX(posicion) AS posicion_principal,
  COUNT(DISTINCT partido_id) AS partidos_con_eventos,
  SUM(minutos_jugados_estimados) AS minutos_jugados_estimados,
  SUM(acciones) AS acciones,
  ROUND(SUM(acciones) / SUM(minutos_jugados_estimados) * 90, 2) AS acciones_por_90,
  SUM(tiros) AS tiros,
  ROUND(SUM(xg), 3) AS xg,
  SUM(goles) AS goles,
  ROUND(SUM(goles) - SUM(xg), 3) AS goles_menos_xg,
  SUM(pases) AS pases,
  SUM(pases_completados) AS pases_completados,
  CASE WHEN SUM(pases) = 0 THEN 0 ELSE ROUND(SUM(pases_completados) / SUM(pases), 4) END AS precision_pase,
  SUM(pases_progresivos) AS pases_progresivos,
  SUM(presiones) AS presiones,
  SUM(conducciones_progresivas) AS conducciones_progresivas,
  SUM(recuperaciones) AS recuperaciones,
  ROUND(SUM(indice_aporte), 2) AS indice_aporte_total
FROM {catalogo}.gold.metricas_jugador_partido
GROUP BY competicion, temporada, jugador_id, jugador, equipo
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.gold.evolucion_jugador
USING DELTA
LOCATION '{storage_base_uri}/gold/evolucion_jugador'
AS
SELECT
  jugador_id,
  jugador,
  equipo,
  competicion,
  temporada,
  partido_id,
  fecha_partido,
  acciones,
  tiros,
  xg,
  goles,
  pases_progresivos,
  recuperaciones,
  SUM(acciones) OVER (PARTITION BY jugador_id, competicion, temporada ORDER BY fecha_partido, partido_id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS acciones_acumuladas,
  ROUND(SUM(xg) OVER (PARTITION BY jugador_id, competicion, temporada ORDER BY fecha_partido, partido_id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 3) AS xg_acumulado,
  SUM(goles) OVER (PARTITION BY jugador_id, competicion, temporada ORDER BY fecha_partido, partido_id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS goles_acumulados,
  ROUND(AVG(indice_aporte) OVER (PARTITION BY jugador_id, competicion, temporada ORDER BY fecha_partido, partido_id ROWS BETWEEN 4 PRECEDING AND CURRENT ROW), 2) AS indice_aporte_media_5_partidos
FROM {catalogo}.gold.metricas_jugador_partido
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.gold.ranking_jugadores
USING DELTA
LOCATION '{storage_base_uri}/gold/ranking_jugadores'
AS
SELECT
  competicion,
  temporada,
  jugador_id,
  jugador,
  equipo,
  posicion_principal,
  partidos_con_eventos,
  minutos_jugados_estimados,
  acciones_por_90,
  xg,
  goles,
  goles_menos_xg,
  precision_pase,
  pases_progresivos,
  recuperaciones,
  indice_aporte_total,
  DENSE_RANK() OVER (PARTITION BY competicion, temporada ORDER BY indice_aporte_total DESC) AS ranking_temporada
FROM {catalogo}.gold.metricas_jugador_temporada
WHERE minutos_jugados_estimados >= 90
"""
)

reglas_gold = [
    (
        "gold",
        "metricas_jugador_partido",
        "gold_minutos_estimados_no_negativos",
        "minutos_jugados_estimados >= 0",
        "fallar",
    ),
    (
        "gold",
        "metricas_jugador_partido",
        "gold_acciones_por_90_no_negativas",
        "acciones_por_90 >= 0",
        "fallar",
    ),
    (
        "gold",
        "ranking_jugadores",
        "gold_ranking_positivo",
        "ranking_temporada >= 1",
        "fallar",
    ),
]

run_timestamp = datetime.now(timezone.utc).isoformat()
reporte = []
fallas_bloqueantes = []

for capa, tabla, regla, expresion, accion in reglas_gold:
    df = spark.table(f"{catalogo}.{capa}.{tabla}")
    filas_invalidas = df.where(f"NOT COALESCE(({expresion}), false)").count()
    estado = "ok" if filas_invalidas == 0 else accion
    reporte.append(
        {
            "run_timestamp": run_timestamp,
            "capa": capa,
            "tabla": tabla,
            "regla": regla,
            "expresion_sql": expresion,
            "accion": accion,
            "filas_invalidas": filas_invalidas,
            "estado": estado,
        }
    )
    if accion == "fallar" and filas_invalidas > 0:
        fallas_bloqueantes.append(f"{capa}.{tabla}.{regla}={filas_invalidas}")

(
    spark.createDataFrame(reporte)
    .write.format("delta")
    .mode("append")
    .saveAsTable(f"{catalogo}.gold.calidad_datos_ejecucion")
)

if fallas_bloqueantes:
    raise ValueError("Reglas Gold bloqueantes fallaron: " + ", ".join(fallas_bloqueantes))

print("Gold deportivo actualizado")
