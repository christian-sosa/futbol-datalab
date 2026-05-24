# Roadmap

## Fase 1 - Base Portfolio

- README profesional.
- Arquitectura Bronze/Silver/Gold.
- Configuracion cloud/local.
- CloudFormation para S3/IAM.
- Databricks Asset Bundle.
- Notebooks parametrizados.

## Fase 2 - Datos Publicos

- Snapshot de StatsBomb Open Data.
- Layout S3 reproducible.
- Documentacion de contratos.
- Validacion de licencia/atribucion.

## Fase 3 - Transformaciones

- Ingesta Bronze.
- Normalizacion Silver de competiciones, partidos, alineaciones y eventos.
- Tablas Silver especializadas para tiros, pases, presiones, conducciones y recuperaciones.
- Marts Gold por jugador, equipo, partido y temporada.

## Fase 4 - Calidad

- Reglas propias versionadas.
- Publicacion de resultados en Gold.
- Umbrales bloqueantes vs alertas.
- Posible migracion a DLT/Lakeflow expectations.

## Fase 5 - Consumo

- Databricks SQL dashboard.
- Filtros por jugador, equipo, competicion y temporada.
- Visualizaciones de evolucion temporal.

## Fase 6 - Hardening

- Incremental loads.
- CI para validar YAML, SQL y tests.
- Cost controls por ambiente.
- Grants mas finos por grupo.
- Tests de integracion en workspace real.
