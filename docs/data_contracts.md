# Contratos De Datos

## Bronze

Todas las tablas Bronze mantienen columnas raw y agregan:

- `source_file`
- `ingestion_timestamp`
- `run_id`

Tablas:

- `bronze.competencias_raw`
- `bronze.partidos_raw`
- `bronze.eventos_raw`
- `bronze.alineaciones_raw`
- `bronze.tres_sesenta_raw`

## Silver

- `silver.competencias`: competiciones y pais.
- `silver.temporadas`: temporada por competicion.
- `silver.partidos`: calendario, equipos y resultado.
- `silver.equipos`: dimension de equipos.
- `silver.jugadores`: dimension de jugadores observados.
- `silver.apariciones`: minutos estimados desde `Starting XI` y sustituciones.
- `silver.alineaciones`: jugadores listados por partido y equipo.
- `silver.eventos`: eventos normalizados con jugador, equipo, minuto y ubicacion.
- `silver.tiros`: tiros, xG, resultado y ubicacion.
- `silver.pases`: pases, resultado, receptor, ubicacion y progresividad.
- `silver.presiones`: eventos de presion.
- `silver.conducciones`: conducciones y progresividad.
- `silver.recuperaciones`: recuperaciones, intercepciones y duelos.

## Gold

- `gold.metricas_partido`: resumen deportivo por partido.
- `gold.metricas_equipo_partido`: produccion por equipo y partido.
- `gold.metricas_jugador_partido`: perfil de jugador por partido.
- `gold.metricas_jugador_temporada`: agregados por jugador y temporada.
- `gold.evolucion_jugador`: serie temporal por jugador.
- `gold.ranking_jugadores`: ranking por competicion y temporada.
- `gold.calidad_datos_ejecucion`: observabilidad de data quality.

## Metricas Derivadas

- `acciones_por_90`: acciones divididas por minutos estimados y normalizadas a 90.
- `goles_menos_xg`: diferencia entre goles y xG acumulado.
- `precision_pase`: pases completados sobre pases intentados.
- `pases_progresivos`: pases con avance horizontal de al menos 10 unidades.
- `conducciones_progresivas`: conducciones con avance horizontal de al menos 10 unidades.
- `indice_aporte`: score interpretable construido desde acciones observables.
