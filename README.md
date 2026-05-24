# Football Player Performance Lakehouse

Modern Analytics Stack Lab para demostrar data engineering end-to-end con Databricks, AWS S3, Delta Lake y Unity Catalog usando **solo datos publicos de eventos de futbol**.

El proyecto ingiere StatsBomb Open Data, normaliza eventos de partido y publica indicadores deportivos por jugador, equipo, partido, competicion y temporada. No agrega registros ficticios ni datos privados: las metricas Gold son derivaciones de eventos publicos.

## Problema Deportivo

Un area de analytics o scouting necesita responder:

- Como evoluciona el rendimiento de un jugador partido a partido.
- Que jugadores producen mas acciones ofensivas por 90 minutos.
- Que jugadores finalizan por encima o por debajo de su xG.
- Que mediocampistas progresan mas la pelota con pases o conducciones.
- Que equipos generan mayor volumen de tiros, xG, pases progresivos y presion.
- Si la calidad de datos permite confiar en rankings y series temporales.

## Fuente De Datos

Fuente principal: [StatsBomb Open Data](https://github.com/statsbomb/open-data).

Datos usados:

- competiciones
- temporadas
- partidos
- alineaciones
- equipos
- jugadores
- eventos
- tiros
- pases
- presiones
- conducciones
- recuperaciones
- xG
- coordenadas del campo

## Stack

- Databricks Workflows y notebooks versionados.
- PySpark y Spark SQL para transformaciones.
- Delta Lake para tablas `bronze`, `silver` y `gold`.
- AWS S3 como storage principal.
- Unity Catalog como catalogo/gobierno.
- IAM role + storage credential + external location para acceso a S3.
- Reglas propias de data quality publicadas en `gold.calidad_datos_ejecucion`.
- Databricks SQL como consumo principal.
- CloudFormation para crear S3/IAM de forma reproducible.

## Arquitectura

```mermaid
flowchart LR
  A["StatsBomb Open Data JSON"] --> B["bronze.*_raw"]
  B --> C["silver.partidos / alineaciones"]
  B --> D["silver.eventos / tiros / pases / presiones / conducciones"]
  C --> E["gold.metricas_jugador_partido"]
  D --> E
  E --> F["gold.metricas_jugador_temporada"]
  E --> G["gold.evolucion_jugador"]
  F --> H["gold.ranking_jugadores"]
  D --> I["gold.metricas_equipo_partido"]
  E --> J["Databricks SQL dashboard"]
  G --> J
  H --> J
  I --> J
```

## Tablas Principales

Las capas se llaman `bronze`, `silver` y `gold`; los nombres de tablas estan en espanol.

- Bronze: `competencias_raw`, `partidos_raw`, `eventos_raw`, `alineaciones_raw`, `tres_sesenta_raw`.
- Silver: `competencias`, `temporadas`, `partidos`, `equipos`, `jugadores`, `alineaciones`, `eventos`, `tiros`, `pases`, `presiones`, `conducciones`, `recuperaciones`.
- Gold: `metricas_partido`, `metricas_equipo_partido`, `metricas_jugador_partido`, `metricas_jugador_temporada`, `evolucion_jugador`, `ranking_jugadores`, `calidad_datos_ejecucion`.

## Como Levantarlo En Cloud

1. Crear S3/IAM con CloudFormation usando `infra/cloudformation/lakehouse-infra.yml`.
2. Tomar los outputs `UnityCatalogIamRoleArn`, `LakehouseBaseUri` y `StatsbombBaseUri`.
3. Ejecutar `sql/00_unity_catalog_external_location_template.sql` en Databricks con valores reales.
4. Copiar `config/lab.cloud.example.yml` a `config/lab.cloud.yml` y reemplazar bucket, prefijo, catalogo y URIs.
5. Copiar StatsBomb Open Data a S3 respetando el layout esperado.

```bash
aws cloudformation deploy \
  --stack-name football-player-performance-lakehouse-dev \
  --template-file infra/cloudformation/lakehouse-infra.yml \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides \
    BucketName=mi-bucket-unico \
    LakehousePrefix=football-player-performance-lakehouse \
    ExternalId=0000
```

```bash
git clone https://github.com/statsbomb/open-data.git data/raw/statsbomb_repo
aws s3 sync data/raw/statsbomb_repo/data/ s3://TU_BUCKET/TU_PREFIJO/raw/statsbomb/
```

6. Validar y desplegar el bundle:

```bash
databricks bundle validate -t dev
databricks bundle deploy -t dev
databricks bundle run -t dev football_player_performance_lakehouse
```

Si no se usa el nombre de catalogo/rutas por defecto, pasar variables al bundle o editar `databricks.yml`.

## Workflow Databricks

El bundle define un job con estas tareas:

1. `configurar_catalogo`
2. `ingestar_bronze`
3. `transformar_silver_futbol`
4. `validar_calidad`
5. `construir_gold`

Cada notebook recibe parametros por widgets. No hay credenciales hardcodeadas.

## Calidad De Datos

Las reglas cubren:

- Trazabilidad raw (`source_file`, IDs).
- Fechas de partido obligatorias.
- Eventos asociados a partido.
- Minutos entre 0 y 130.
- `xg` entre 0 y 1.
- Largo de pase no negativo.
- Alineaciones con jugador identificado.
- Minutos observados y acciones por 90 no negativos.
- Ranking de jugadores con posiciones validas.

El resultado se publica en `gold.calidad_datos_ejecucion`.

## Dashboard

Las queries base estan en `sql/gold_dashboard_queries.sql`.

Vistas sugeridas:

- Ranking de jugadores por temporada.
- Evolucion partido a partido de un jugador.
- Perfil por jugador y partido.
- Resumen por jugador y temporada.
- Produccion por equipo y partido.
- Estado de calidad del ultimo run.

## Estructura

```text
config/                 Configuracion cloud/local parametrizada
docs/                   Arquitectura, contratos, setup cloud y talking points
infra/cloudformation/   Template CloudFormation S3/IAM
notebooks/              Notebooks Databricks del workflow
sql/                    Setup Unity Catalog y queries dashboard
src/                    Codigo Python reusable y testeado
tests/                  Tests locales de contrato
databricks.yml          Databricks Asset Bundle
```

## Limitaciones Declaradas

- Este repo no crea ni guarda credenciales.
- CloudFormation cubre la infraestructura AWS del lab; Unity Catalog se completa desde Databricks porque depende del metastore/workspace real.
- StatsBomb Open Data requiere respetar su licencia/atribucion.
- Los minutos por jugador son una estimacion derivada de `Starting XI` y eventos de sustitucion de StatsBomb; no reemplazan planillas oficiales si una competicion tuviera datos disciplinarios o tiempos agregados mas precisos.

## Documentacion

- [Arquitectura](docs/architecture.md)
- [Setup cloud](docs/cloud_setup.md)
- [Contratos de datos](docs/data_contracts.md)
- [Roadmap](docs/roadmap.md)
- [Notas para entrevista](docs/interview_notes.md)
