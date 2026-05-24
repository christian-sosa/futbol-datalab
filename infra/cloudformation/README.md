# CloudFormation AWS Infrastructure

Este es el camino recomendado para crear la infraestructura AWS del lab.

El template `lakehouse-infra.yml` crea:

- Bucket S3 privado.
- Cifrado SSE-S3.
- Versionado.
- Bloqueo de acceso publico.
- IAM role para Databricks Unity Catalog.
- IAM policy limitada al prefijo del lab.
- Outputs para completar Unity Catalog y `config/lab.cloud.yml`.

## Deploy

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

## Outputs

```bash
aws cloudformation describe-stacks \
  --stack-name football-player-performance-lakehouse-dev \
  --query "Stacks[0].Outputs"
```

Usar `UnityCatalogIamRoleArn` en `sql/00_unity_catalog_external_location_template.sql`.

Usar `LakehouseBaseUri` y `StatsbombBaseUri` en `config/lab.cloud.yml` o como variables del Databricks Asset Bundle.

## External ID De Unity Catalog

El setup manual de Unity Catalog es de dos pasos:

1. Crear este stack con `ExternalId=0000`.
2. Crear la storage credential en Databricks apuntando a `UnityCatalogIamRoleArn`.
3. Copiar el External ID que devuelve Databricks.
4. Actualizar este stack reemplazando `ExternalId=0000` por el valor real.
5. Validar la storage credential y crear la external location.

El role incluye self-assume trust porque Unity Catalog lo requiere para storage credentials basadas en IAM role.
