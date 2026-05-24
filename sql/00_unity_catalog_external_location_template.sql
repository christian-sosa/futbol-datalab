-- Template de setup admin para Unity Catalog + S3.
-- Ejecutar despues de crear/validar la storage credential en Databricks.
-- Reemplazar placeholders antes de ejecutar. No guardar credenciales en el repo.

-- La storage credential `credencial_s3_futbol_lakehouse` se crea desde Catalog Explorer
-- o Databricks CLI usando el output `UnityCatalogIamRoleArn` de CloudFormation.
-- Luego se actualiza el stack CloudFormation con el External ID real que devuelve Databricks.

CREATE EXTERNAL LOCATION IF NOT EXISTS ubicacion_s3_futbol_lakehouse
URL 's3://TU_BUCKET/TU_PREFIJO/'
WITH (STORAGE CREDENTIAL credencial_s3_futbol_lakehouse)
COMMENT 'External location del Modern Analytics Stack Lab de futbol';

CREATE CATALOG IF NOT EXISTS futbol_analytics
COMMENT 'Catalogo del Football Player Performance Lakehouse';

GRANT USE CATALOG ON CATALOG futbol_analytics TO `data_engineers`;
GRANT CREATE SCHEMA ON CATALOG futbol_analytics TO `data_engineers`;
GRANT READ FILES ON EXTERNAL LOCATION ubicacion_s3_futbol_lakehouse TO `data_engineers`;
GRANT WRITE FILES ON EXTERNAL LOCATION ubicacion_s3_futbol_lakehouse TO `data_engineers`;
GRANT USE CATALOG ON CATALOG futbol_analytics TO `analytics_engineers`;
GRANT READ FILES ON EXTERNAL LOCATION ubicacion_s3_futbol_lakehouse TO `analytics_engineers`;
GRANT USE CATALOG ON CATALOG futbol_analytics TO `dashboard_readers`;
