# Databricks notebook source
# Configura el catalogo y los esquemas base del lab.

dbutils.widgets.text("catalogo", "futbol_analytics")
dbutils.widgets.text("storage_base_uri", "s3://TU_BUCKET/TU_PREFIJO/lakehouse")

catalogo = dbutils.widgets.get("catalogo")
storage_base_uri = dbutils.widgets.get("storage_base_uri").rstrip("/")

spark.sql(f"CREATE CATALOG IF NOT EXISTS {catalogo}")
spark.sql(f"USE CATALOG {catalogo}")

for esquema, comentario in [
    ("bronze", "Datos raw aterrizados desde fuentes publicas de eventos de futbol."),
    ("silver", "Datos normalizados, tipados y deduplicados."),
    ("gold", "Marts deportivos por jugador, equipo, partido y temporada."),
]:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalogo}.{esquema} COMMENT '{comentario}'")

print(
    {
        "catalogo": catalogo,
        "schemas": ["bronze", "silver", "gold"],
        "storage_base_uri": storage_base_uri,
    }
)
