# Notas Para Entrevista

## Pitch Corto

Construí un lakehouse de analytics futbolistico en Databricks sobre AWS que ingiere datos publicos de eventos, los modela en Bronze/Silver/Gold y publica metricas de rendimiento por jugador, equipo, partido y temporada.

## Decisiones Defendibles

- Bronze conserva raw y trazabilidad para reprocesar.
- Silver separa entidades deportivas y eventos especializados.
- Gold publica indicadores accionables para scouting y analisis de rendimiento.
- No se agregan registros ficticios ni datos privados.
- Las credenciales quedan fuera del repo.
- CloudFormation crea S3/IAM de manera reproducible; Unity Catalog se completa con SQL porque depende del metastore y del workspace real.

## Preguntas Que Puede Hacer Un Entrevistador

**Por que StatsBomb Open Data?**
Porque ofrece eventos publicos con detalle suficiente para construir metricas de tiros, pases, presiones, conducciones, xG y coordenadas.

**Por que no streaming?**
Porque el caso trabaja con snapshots historicos. Si la fuente cambiara a feeds vivos, Bronze podria migrarse a Auto Loader.

**Como evitas inventar datos?**
Solo se usan eventos publicos. Las tablas Gold derivan metricas desde esos eventos y documentan cuando una metrica es aproximada.

**Que limitacion tiene acciones por 90?**
Usa minutos estimados desde `Starting XI` y sustituciones. Es util para comparar volumen, pero no reemplaza una fuente oficial enriquecida con tiempo agregado y eventos disciplinarios.

**Como lo llevarias a produccion?**
Agregaria CI/CD del bundle, permisos UC por grupo, jobs incrementales, monitoreo de costos, alertas de calidad y tests de integracion en Databricks.

## Demo Recomendada

1. Mostrar `databricks.yml`.
2. Mostrar `config/lab.cloud.example.yml`.
3. Abrir notebooks Bronze/Silver/Gold.
4. Explicar `gold.metricas_jugador_partido`.
5. Mostrar `gold.evolucion_jugador`.
6. Mostrar `gold.calidad_datos_ejecucion`.
7. Cerrar con trade-offs y roadmap.
