# Arquitectura

## Decision Principal

El lab usa un lakehouse por capas sobre Delta Lake:

- `bronze`: aterrizaje raw de JSON publicos.
- `silver`: normalizacion, tipado, deduplicacion y claves deportivas consistentes.
- `gold`: marts deportivos listos para SQL/dashboard.

La prioridad es explicar criterio de data engineering: contratos, lineage, calidad, gobierno, parametrizacion cloud y consumo analitico.

## Flujo De Datos

1. StatsBomb Open Data se copia a `s3://.../raw/statsbomb`.
2. Databricks ingesta JSON raw a tablas Delta Bronze.
3. Silver separa entidades deportivas: partidos, jugadores, equipos, alineaciones y eventos.
4. Silver especializa eventos en tiros, pases, presiones, conducciones y recuperaciones.
5. Gold calcula indicadores por jugador, equipo, partido y temporada.

## Trade-Offs

- Se evita streaming real porque los datos fuente son snapshots publicos de competiciones historicas.
- Se usa CloudFormation para S3/IAM porque es declarativo y facil de ejecutar con AWS CLI.
- Las reglas de calidad son propias para que se puedan leer y defender en entrevista. Podrian migrarse a Lakeflow/DLT expectations si el workspace lo justifica.
- Las metricas por 90 usan minutos estimados desde `Starting XI` y sustituciones. Es una aproximacion transparente que evita depender de datos privados.

## Modelo De Gobierno

Unity Catalog separa:

- Catalogo: `futbol_analytics`.
- Esquemas: `bronze`, `silver`, `gold`.
- External location: prefijo S3 del lab.
- Storage credential: IAM role dedicado.

Permisos sugeridos:

- `data-engineer`: write en `bronze`, `silver`, `gold`.
- `analytics-engineer`: read en `silver`, write en `gold`.
- `dashboard-reader`: read en `gold`.
