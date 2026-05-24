# Setup Cloud

## Prerrequisitos

- Workspace Databricks en AWS con Unity Catalog habilitado.
- Databricks CLI configurado.
- Cuenta AWS con permisos para CloudFormation, S3 e IAM.
- AWS CLI configurado.
- Snapshot de StatsBomb Open Data copiado localmente.

## Pasos

1. Crear S3/IAM con CloudFormation.
2. Crear la storage credential en Databricks usando el output `UnityCatalogIamRoleArn`.
3. Copiar el External ID que devuelve Databricks y actualizar el stack CloudFormation con ese valor.
4. Crear la external location y catalogo con `sql/00_unity_catalog_external_location_template.sql`.
5. Copiar `config/lab.cloud.example.yml` a `config/lab.cloud.yml`.
6. Reemplazar `TU_BUCKET`, `TU_PREFIJO`, catalogo y URIs con los outputs reales.
7. Subir StatsBomb Open Data a S3.
8. Ejecutar Databricks Asset Bundle.

## Infraestructura AWS Con CloudFormation

El template recomendado es `infra/cloudformation/lakehouse-infra.yml`.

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

Consultar outputs:

```bash
aws cloudformation describe-stacks \
  --stack-name football-player-performance-lakehouse-dev \
  --query "Stacks[0].Outputs"
```

Mapeo de outputs:

- `UnityCatalogIamRoleArn`: reemplaza `TU_IAM_ROLE_ARN` en `sql/00_unity_catalog_external_location_template.sql`.
- `LakehouseBaseUri`: reemplaza `storage.base_uri` en `config/lab.cloud.yml`.
- `StatsbombBaseUri`: reemplaza `fuentes.statsbomb_base_uri`.

## Storage Credential En Databricks

Usar `UnityCatalogIamRoleArn` para crear la storage credential `credencial_s3_futbol_lakehouse` desde Catalog Explorer o Databricks CLI. Databricks devuelve un External ID. Actualizar CloudFormation con ese valor:

```bash
aws cloudformation deploy \
  --stack-name football-player-performance-lakehouse-dev \
  --template-file infra/cloudformation/lakehouse-infra.yml \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides \
    BucketName=mi-bucket-unico \
    LakehousePrefix=football-player-performance-lakehouse \
    ExternalId=EXTERNAL_ID_REAL
```

Luego validar la storage credential en Databricks y ejecutar `sql/00_unity_catalog_external_location_template.sql`.

## Variables Del Bundle

- `catalogo`
- `storage_base_uri`
- `statsbomb_base_uri`
- `spark_version`
- `node_type_id`

Ejemplo:

```bash
databricks bundle deploy -t dev \
  --var "catalogo=futbol_analytics" \
  --var "storage_base_uri=s3://mi-bucket/football/lakehouse" \
  --var "statsbomb_base_uri=s3://mi-bucket/football/raw/statsbomb"
```

## Layout Esperado En S3

```text
s3://TU_BUCKET/TU_PREFIJO/
  raw/
    statsbomb/
      competitions.json
      matches/*/*.json
      events/*.json
      lineups/*.json
      three-sixty/*.json
  lakehouse/
    bronze/
    silver/
    gold/
```

`three-sixty` es opcional. El notebook de ingesta intenta cargarlo si existe y continua si no esta disponible.

## Preparar StatsBomb Open Data

Si se clona el repo oficial, copiar el contenido de `open-data/data/` al prefijo `raw/statsbomb`:

```bash
git clone https://github.com/statsbomb/open-data.git data/raw/statsbomb_repo
aws s3 sync data/raw/statsbomb_repo/data/ s3://TU_BUCKET/TU_PREFIJO/raw/statsbomb/
```

El pipeline espera que `competitions.json` quede directamente en `raw/statsbomb/`.

## Notas

El repo no contiene secretos. `ExternalId`, tokens de Databricks y perfiles AWS deben vivir fuera del repo.
