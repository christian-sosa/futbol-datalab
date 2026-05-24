-- Databricks SQL dashboard starter.
-- Cambiar el catalogo si se despliega con otro nombre.
USE CATALOG futbol_analytics;

-- 1. Ranking de jugadores por temporada.
SELECT
  competicion,
  temporada,
  ranking_temporada,
  jugador,
  equipo,
  posicion_principal,
  partidos_con_eventos,
  minutos_jugados_estimados,
  acciones_por_90,
  xg,
  goles,
  goles_menos_xg,
  pases_progresivos,
  recuperaciones,
  indice_aporte_total
FROM gold.ranking_jugadores
ORDER BY competicion, temporada, ranking_temporada;

-- 2. Evolucion partido a partido de un jugador.
SELECT
  jugador,
  equipo,
  competicion,
  temporada,
  fecha_partido,
  partido_id,
  acciones,
  tiros,
  xg,
  goles,
  pases_progresivos,
  recuperaciones,
  acciones_acumuladas,
  xg_acumulado,
  goles_acumulados,
  indice_aporte_media_5_partidos
FROM gold.evolucion_jugador
ORDER BY jugador, fecha_partido, partido_id;

-- 3. Perfil por jugador y partido.
SELECT
  fecha_partido,
  competicion,
  temporada,
  jugador,
  equipo,
  posicion,
  minutos_jugados_estimados,
  acciones_por_90,
  tiros,
  xg,
  goles,
  precision_pase,
  pases_progresivos,
  presiones,
  conducciones_progresivas,
  recuperaciones,
  indice_aporte
FROM gold.metricas_jugador_partido
ORDER BY fecha_partido DESC, indice_aporte DESC;

-- 4. Resumen por jugador y temporada.
SELECT
  competicion,
  temporada,
  jugador,
  equipo,
  posicion_principal,
  partidos_con_eventos,
  acciones_por_90,
  tiros,
  xg,
  goles,
  goles_menos_xg,
  precision_pase,
  pases_progresivos,
  presiones,
  recuperaciones,
  indice_aporte_total
FROM gold.metricas_jugador_temporada
ORDER BY indice_aporte_total DESC;

-- 5. Produccion por equipo y partido.
SELECT
  fecha_partido,
  competicion,
  temporada,
  equipo,
  eventos,
  jugadores_con_eventos,
  tiros,
  xg,
  goles,
  pases,
  pases_completados,
  pases_progresivos,
  presiones
FROM gold.metricas_equipo_partido
ORDER BY fecha_partido DESC, xg DESC;

-- 6. Estado de calidad del ultimo run.
SELECT
  run_timestamp,
  capa,
  tabla,
  regla,
  accion,
  filas_invalidas,
  estado
FROM gold.calidad_datos_ejecucion
ORDER BY run_timestamp DESC, estado DESC, capa, tabla;
