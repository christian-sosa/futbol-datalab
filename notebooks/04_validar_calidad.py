# Databricks notebook source
# Ejecuta reglas de calidad y publica el resultado en gold.calidad_datos_ejecucion.

from datetime import datetime, timezone

dbutils.widgets.text("catalogo", "futbol_analytics")
dbutils.widgets.text("storage_base_uri", "s3://TU_BUCKET/TU_PREFIJO/lakehouse")

catalogo = dbutils.widgets.get("catalogo")
storage_base_uri = dbutils.widgets.get("storage_base_uri").rstrip("/")
run_timestamp = datetime.now(timezone.utc).isoformat()

reglas = [
    ("bronze", "eventos_raw", "bronze_evento_id_presente", "id IS NOT NULL", "alertar"),
    ("bronze", "eventos_raw", "bronze_archivo_origen_presente", "source_file IS NOT NULL", "alertar"),
    ("silver", "partidos", "partido_con_fecha_valida", "fecha_partido IS NOT NULL", "fallar"),
    ("silver", "eventos", "evento_con_partido", "partido_id IS NOT NULL", "fallar"),
    ("silver", "eventos", "minuto_evento_en_rango", "minuto BETWEEN 0 AND 130", "descartar"),
    (
        "silver",
        "eventos",
        "jugador_id_presente",
        "tipo_evento IN ('Starting XI', 'Half Start', 'Half End') OR jugador_id IS NOT NULL",
        "alertar",
    ),
    ("silver", "tiros", "xg_en_rango", "xg IS NULL OR (xg >= 0 AND xg <= 1)", "fallar"),
    ("silver", "pases", "pase_largo_no_negativo", "largo_pase IS NULL OR largo_pase >= 0", "fallar"),
    (
        "silver",
        "alineaciones",
        "alineacion_con_jugador",
        "jugador_id IS NOT NULL AND jugador IS NOT NULL",
        "fallar",
    ),
    (
        "silver",
        "apariciones",
        "aparicion_minutos_coherentes",
        "minutos_jugados_estimados >= 0 AND minuto_fin >= minuto_inicio",
        "fallar",
    ),
]

reporte = []
fallas_bloqueantes = []

for capa, tabla, regla, expresion, accion in reglas:
    df = spark.table(f"{catalogo}.{capa}.{tabla}")
    filas_invalidas = df.where(f"NOT COALESCE(({expresion}), false)").count()
    estado = "ok" if filas_invalidas == 0 else accion
    reporte.append(
        {
            "run_timestamp": run_timestamp,
            "capa": capa,
            "tabla": tabla,
            "regla": regla,
            "expresion_sql": expresion,
            "accion": accion,
            "filas_invalidas": filas_invalidas,
            "estado": estado,
        }
    )
    if accion == "fallar" and filas_invalidas > 0:
        fallas_bloqueantes.append(f"{capa}.{tabla}.{regla}={filas_invalidas}")

(
    spark.createDataFrame(reporte)
    .write.format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .option("path", f"{storage_base_uri}/gold/calidad_datos_ejecucion")
    .saveAsTable(f"{catalogo}.gold.calidad_datos_ejecucion")
)

if fallas_bloqueantes:
    raise ValueError("Reglas bloqueantes fallaron: " + ", ".join(fallas_bloqueantes))

print({"run_timestamp": run_timestamp, "reglas": len(reglas), "estado": "ok"})
