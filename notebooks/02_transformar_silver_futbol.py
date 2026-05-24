# Databricks notebook source
# Normaliza datos futbolisticos publicos de Bronze a Silver.

dbutils.widgets.text("catalogo", "futbol_analytics")
dbutils.widgets.text("storage_base_uri", "s3://TU_BUCKET/TU_PREFIJO/lakehouse")

catalogo = dbutils.widgets.get("catalogo")
storage_base_uri = dbutils.widgets.get("storage_base_uri").rstrip("/")

spark.sql(f"USE CATALOG {catalogo}")

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.competencias
USING DELTA
LOCATION '{storage_base_uri}/silver/competencias'
AS
SELECT DISTINCT
  CAST(competition_id AS BIGINT) AS competicion_id,
  competition_name AS competicion,
  country_name AS pais,
  CAST(season_id AS BIGINT) AS temporada_id,
  season_name AS temporada,
  ingestion_timestamp
FROM {catalogo}.bronze.competencias_raw
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.temporadas
USING DELTA
LOCATION '{storage_base_uri}/silver/temporadas'
AS
SELECT DISTINCT
  CAST(season.season_id AS BIGINT) AS temporada_id,
  season.season_name AS temporada,
  CAST(competition.competition_id AS BIGINT) AS competicion_id,
  competition.competition_name AS competicion
FROM {catalogo}.bronze.partidos_raw
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.partidos
USING DELTA
LOCATION '{storage_base_uri}/silver/partidos'
AS
SELECT DISTINCT
  CAST(match_id AS BIGINT) AS partido_id,
  TO_DATE(match_date) AS fecha_partido,
  kick_off AS horario_inicio,
  CAST(competition.competition_id AS BIGINT) AS competicion_id,
  competition.competition_name AS competicion,
  CAST(season.season_id AS BIGINT) AS temporada_id,
  season.season_name AS temporada,
  CAST(home_team.home_team_id AS BIGINT) AS equipo_local_id,
  home_team.home_team_name AS equipo_local,
  CAST(away_team.away_team_id AS BIGINT) AS equipo_visitante_id,
  away_team.away_team_name AS equipo_visitante,
  CAST(home_score AS INT) AS goles_local,
  CAST(away_score AS INT) AS goles_visitante,
  match_status AS estado_partido
FROM {catalogo}.bronze.partidos_raw
WHERE match_id IS NOT NULL
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.equipos
USING DELTA
LOCATION '{storage_base_uri}/silver/equipos'
AS
SELECT DISTINCT equipo_id, equipo
FROM (
  SELECT CAST(home_team.home_team_id AS BIGINT) AS equipo_id, home_team.home_team_name AS equipo
  FROM {catalogo}.bronze.partidos_raw
  UNION ALL
  SELECT CAST(away_team.away_team_id AS BIGINT) AS equipo_id, away_team.away_team_name AS equipo
  FROM {catalogo}.bronze.partidos_raw
  UNION ALL
  SELECT CAST(team_id AS BIGINT) AS equipo_id, team_name AS equipo
  FROM {catalogo}.bronze.alineaciones_raw
)
WHERE equipo_id IS NOT NULL
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.alineaciones
USING DELTA
LOCATION '{storage_base_uri}/silver/alineaciones'
AS
SELECT
  CAST(match_id AS BIGINT) AS partido_id,
  CAST(team_id AS BIGINT) AS equipo_id,
  team_name AS equipo,
  CAST(jugador_lineup.player_id AS BIGINT) AS jugador_id,
  jugador_lineup.player_name AS jugador,
  jugador_lineup.player_nickname AS apodo,
  CAST(jugador_lineup.jersey_number AS INT) AS dorsal
FROM {catalogo}.bronze.alineaciones_raw
LATERAL VIEW explode(lineup) exploded AS jugador_lineup
WHERE jugador_lineup.player_id IS NOT NULL
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.eventos
USING DELTA
LOCATION '{storage_base_uri}/silver/eventos'
AS
SELECT
  id AS evento_id,
  CAST(match_id AS BIGINT) AS partido_id,
  CAST(`index` AS BIGINT) AS indice_evento,
  timestamp AS timestamp_partido,
  CAST(minute AS INT) AS minuto,
  CAST(second AS INT) AS segundo,
  `type`.name AS tipo_evento,
  play_pattern.name AS patron_juego,
  CAST(possession AS INT) AS posesion,
  possession_team.name AS equipo_posesion,
  CAST(team.id AS BIGINT) AS equipo_id,
  team.name AS equipo,
  CAST(player.id AS BIGINT) AS jugador_id,
  player.name AS jugador,
  position.name AS posicion,
  CAST(element_at(location, 1) AS DOUBLE) AS ubicacion_x,
  CAST(element_at(location, 2) AS DOUBLE) AS ubicacion_y,
  under_pressure AS bajo_presion,
  source_file
FROM {catalogo}.bronze.eventos_raw
WHERE id IS NOT NULL
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.jugadores
USING DELTA
LOCATION '{storage_base_uri}/silver/jugadores'
AS
SELECT DISTINCT jugador_id, jugador, equipo_id, equipo
FROM (
  SELECT jugador_id, jugador, equipo_id, equipo
  FROM {catalogo}.silver.eventos
  WHERE jugador_id IS NOT NULL
  UNION ALL
  SELECT jugador_id, jugador, equipo_id, equipo
  FROM {catalogo}.silver.alineaciones
  WHERE jugador_id IS NOT NULL
)
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.apariciones
USING DELTA
LOCATION '{storage_base_uri}/silver/apariciones'
AS
WITH duracion_partido AS (
  SELECT partido_id, GREATEST(MAX(minuto), 90) AS minuto_final
  FROM {catalogo}.silver.eventos
  GROUP BY partido_id
),
titulares AS (
  SELECT
    CAST(match_id AS BIGINT) AS partido_id,
    CAST(team.id AS BIGINT) AS equipo_id,
    team.name AS equipo,
    CAST(jugador_tactica.player.id AS BIGINT) AS jugador_id,
    jugador_tactica.player.name AS jugador,
    jugador_tactica.position.name AS posicion,
    0 AS minuto_inicio
  FROM {catalogo}.bronze.eventos_raw
  LATERAL VIEW explode(tactics.lineup) exploded AS jugador_tactica
  WHERE `type`.name = 'Starting XI'
),
salidas AS (
  SELECT
    CAST(match_id AS BIGINT) AS partido_id,
    CAST(player.id AS BIGINT) AS jugador_id,
    MIN(CAST(minute AS INT)) AS minuto_salida
  FROM {catalogo}.bronze.eventos_raw
  WHERE `type`.name = 'Substitution'
    AND player.id IS NOT NULL
  GROUP BY CAST(match_id AS BIGINT), CAST(player.id AS BIGINT)
),
entradas AS (
  SELECT
    CAST(match_id AS BIGINT) AS partido_id,
    CAST(team.id AS BIGINT) AS equipo_id,
    team.name AS equipo,
    CAST(substitution.replacement.id AS BIGINT) AS jugador_id,
    substitution.replacement.name AS jugador,
    position.name AS posicion,
    CAST(minute AS INT) AS minuto_inicio
  FROM {catalogo}.bronze.eventos_raw
  WHERE `type`.name = 'Substitution'
    AND substitution.replacement.id IS NOT NULL
),
apariciones_titulares AS (
  SELECT
    t.partido_id,
    t.equipo_id,
    t.equipo,
    t.jugador_id,
    t.jugador,
    t.posicion,
    t.minuto_inicio,
    COALESCE(s.minuto_salida, d.minuto_final) AS minuto_fin
  FROM titulares t
  JOIN duracion_partido d ON t.partido_id = d.partido_id
  LEFT JOIN salidas s
    ON t.partido_id = s.partido_id
   AND t.jugador_id = s.jugador_id
),
apariciones_suplentes AS (
  SELECT
    e.partido_id,
    e.equipo_id,
    e.equipo,
    e.jugador_id,
    e.jugador,
    e.posicion,
    e.minuto_inicio,
    COALESCE(s.minuto_salida, d.minuto_final) AS minuto_fin
  FROM entradas e
  JOIN duracion_partido d ON e.partido_id = d.partido_id
  LEFT JOIN salidas s
    ON e.partido_id = s.partido_id
   AND e.jugador_id = s.jugador_id
)
SELECT
  partido_id,
  equipo_id,
  equipo,
  jugador_id,
  jugador,
  posicion,
  minuto_inicio,
  minuto_fin,
  GREATEST(minuto_fin - minuto_inicio, 0) AS minutos_jugados_estimados
FROM (
  SELECT * FROM apariciones_titulares
  UNION ALL
  SELECT * FROM apariciones_suplentes
)
WHERE jugador_id IS NOT NULL
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.tiros
USING DELTA
LOCATION '{storage_base_uri}/silver/tiros'
AS
SELECT
  id AS evento_id,
  CAST(match_id AS BIGINT) AS partido_id,
  CAST(team.id AS BIGINT) AS equipo_id,
  team.name AS equipo,
  CAST(player.id AS BIGINT) AS jugador_id,
  player.name AS jugador,
  position.name AS posicion,
  CAST(minute AS INT) AS minuto,
  CAST(shot.statsbomb_xg AS DOUBLE) AS xg,
  shot.outcome.name AS resultado_tiro,
  shot.body_part.name AS parte_cuerpo,
  shot.technique.name AS tecnica,
  shot.type.name AS tipo_tiro,
  CAST(element_at(location, 1) AS DOUBLE) AS ubicacion_x,
  CAST(element_at(location, 2) AS DOUBLE) AS ubicacion_y
FROM {catalogo}.bronze.eventos_raw
WHERE `type`.name = 'Shot'
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.pases
USING DELTA
LOCATION '{storage_base_uri}/silver/pases'
AS
SELECT
  id AS evento_id,
  CAST(match_id AS BIGINT) AS partido_id,
  CAST(team.id AS BIGINT) AS equipo_id,
  team.name AS equipo,
  CAST(player.id AS BIGINT) AS jugador_id,
  player.name AS jugador,
  position.name AS posicion,
  CAST(minute AS INT) AS minuto,
  CAST(`pass`.length AS DOUBLE) AS largo_pase,
  CAST(`pass`.angle AS DOUBLE) AS angulo_pase,
  `pass`.height.name AS altura_pase,
  `pass`.outcome.name AS resultado_pase,
  `pass`.recipient.name AS receptor,
  CAST(element_at(location, 1) AS DOUBLE) AS origen_x,
  CAST(element_at(location, 2) AS DOUBLE) AS origen_y,
  CAST(element_at(`pass`.end_location, 1) AS DOUBLE) AS destino_x,
  CAST(element_at(`pass`.end_location, 2) AS DOUBLE) AS destino_y,
  CASE
    WHEN element_at(`pass`.end_location, 1) IS NULL OR element_at(location, 1) IS NULL THEN false
    ELSE CAST(element_at(`pass`.end_location, 1) AS DOUBLE) - CAST(element_at(location, 1) AS DOUBLE) >= 10
  END AS pase_progresivo
FROM {catalogo}.bronze.eventos_raw
WHERE `type`.name = 'Pass'
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.presiones
USING DELTA
LOCATION '{storage_base_uri}/silver/presiones'
AS
SELECT
  id AS evento_id,
  CAST(match_id AS BIGINT) AS partido_id,
  CAST(team.id AS BIGINT) AS equipo_id,
  team.name AS equipo,
  CAST(player.id AS BIGINT) AS jugador_id,
  player.name AS jugador,
  position.name AS posicion,
  CAST(minute AS INT) AS minuto,
  CAST(element_at(location, 1) AS DOUBLE) AS ubicacion_x,
  CAST(element_at(location, 2) AS DOUBLE) AS ubicacion_y
FROM {catalogo}.bronze.eventos_raw
WHERE `type`.name = 'Pressure'
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.conducciones
USING DELTA
LOCATION '{storage_base_uri}/silver/conducciones'
AS
SELECT
  id AS evento_id,
  CAST(match_id AS BIGINT) AS partido_id,
  CAST(team.id AS BIGINT) AS equipo_id,
  team.name AS equipo,
  CAST(player.id AS BIGINT) AS jugador_id,
  player.name AS jugador,
  position.name AS posicion,
  CAST(minute AS INT) AS minuto,
  CAST(element_at(location, 1) AS DOUBLE) AS origen_x,
  CAST(element_at(location, 2) AS DOUBLE) AS origen_y,
  CAST(element_at(carry.end_location, 1) AS DOUBLE) AS destino_x,
  CAST(element_at(carry.end_location, 2) AS DOUBLE) AS destino_y,
  CASE
    WHEN element_at(carry.end_location, 1) IS NULL OR element_at(location, 1) IS NULL THEN false
    ELSE CAST(element_at(carry.end_location, 1) AS DOUBLE) - CAST(element_at(location, 1) AS DOUBLE) >= 10
  END AS conduccion_progresiva
FROM {catalogo}.bronze.eventos_raw
WHERE `type`.name = 'Carry'
"""
)

spark.sql(
    f"""
CREATE OR REPLACE TABLE {catalogo}.silver.recuperaciones
USING DELTA
LOCATION '{storage_base_uri}/silver/recuperaciones'
AS
SELECT
  evento_id,
  partido_id,
  equipo_id,
  equipo,
  jugador_id,
  jugador,
  posicion,
  minuto,
  tipo_evento
FROM {catalogo}.silver.eventos
WHERE tipo_evento IN ('Ball Recovery', 'Interception', 'Duel')
"""
)

print("Silver futbol actualizado")
