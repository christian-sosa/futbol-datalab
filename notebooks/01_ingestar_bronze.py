# Databricks notebook source
# Ingesta raw hacia Bronze. Espera JSON de StatsBomb Open Data.

from pyspark.sql.functions import current_timestamp, input_file_name, lit, regexp_extract

dbutils.widgets.text("catalogo", "futbol_analytics")
dbutils.widgets.text("storage_base_uri", "s3://TU_BUCKET/TU_PREFIJO/lakehouse")
dbutils.widgets.text("statsbomb_base_uri", "s3://TU_BUCKET/TU_PREFIJO/raw/statsbomb")

catalogo = dbutils.widgets.get("catalogo")
storage_base_uri = dbutils.widgets.get("storage_base_uri").rstrip("/")
statsbomb_base_uri = dbutils.widgets.get("statsbomb_base_uri").rstrip("/")
run_id = spark.sql("SELECT uuid() AS run_id").first()["run_id"]


def escribir_delta(df, tabla: str) -> None:
    destino = f"{storage_base_uri}/bronze/{tabla}"
    (
        df.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .option("path", destino)
        .saveAsTable(f"{catalogo}.bronze.{tabla}")
    )


def enriquecer_raw(df):
    return (
        df.withColumn("source_file", input_file_name())
        .withColumn("ingestion_timestamp", current_timestamp())
        .withColumn("run_id", lit(run_id))
    )


json_sources = {
    "competencias_raw": f"{statsbomb_base_uri}/competitions.json",
    "partidos_raw": f"{statsbomb_base_uri}/matches/*/*.json",
    "eventos_raw": f"{statsbomb_base_uri}/events/*.json",
    "alineaciones_raw": f"{statsbomb_base_uri}/lineups/*.json",
}

for tabla, path in json_sources.items():
    df = spark.read.option("multiLine", "true").json(path)
    df = enriquecer_raw(df)
    if tabla == "eventos_raw":
        df = df.withColumn("match_id", regexp_extract(input_file_name(), r"events/([0-9]+)\.json", 1))
    if tabla == "alineaciones_raw":
        df = df.withColumn("match_id", regexp_extract(input_file_name(), r"lineups/([0-9]+)\.json", 1))
    escribir_delta(df, tabla)

try:
    df_360 = spark.read.option("multiLine", "true").json(f"{statsbomb_base_uri}/three-sixty/*.json")
    df_360 = (
        enriquecer_raw(df_360)
        .withColumn("match_id", regexp_extract(input_file_name(), r"three-sixty/([0-9]+)\.json", 1))
    )
    escribir_delta(df_360, "tres_sesenta_raw")
    tabla_360 = ["tres_sesenta_raw"]
except Exception as exc:
    print(f"three-sixty opcional no disponible: {exc}")
    tabla_360 = []

print({"run_id": run_id, "tablas_bronze": list(json_sources) + tabla_360})
