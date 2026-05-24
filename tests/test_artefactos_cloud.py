from pathlib import Path

import yaml


def test_databricks_bundle_declara_workflow_parametrizado() -> None:
    bundle = yaml.safe_load(Path("databricks.yml").read_text(encoding="utf-8"))
    job = bundle["resources"]["jobs"]["football_player_performance_lakehouse"]
    task_keys = [task["task_key"] for task in job["tasks"]]

    assert "catalogo" in bundle["variables"]
    assert "statsbomb_base_uri" in bundle["variables"]
    assert "storage_base_uri" in bundle["variables"]
    assert "bucket_s3" not in bundle["variables"]
    assert "ruta_config" not in bundle["variables"]
    assert "negocio_base_uri" not in bundle["variables"]
    assert task_keys == [
        "configurar_catalogo",
        "ingestar_bronze",
        "transformar_silver_futbol",
        "validar_calidad",
        "construir_gold",
    ]
    for task in job["tasks"]:
        notebook_path = task["notebook_task"]["notebook_path"].removeprefix("./")
        assert Path(notebook_path).exists()


def test_queries_dashboard_usen_tablas_gold_en_espanol() -> None:
    sql = Path("sql/gold_dashboard_queries.sql").read_text(encoding="utf-8")

    assert "gold.metricas_jugador_partido" in sql
    assert "gold.metricas_jugador_temporada" in sql
    assert "gold.evolucion_jugador" in sql
    assert "gold.ranking_jugadores" in sql
    assert "gold.metricas_equipo_partido" in sql


def test_template_unity_catalog_external_location_documenta_setup_cloud() -> None:
    sql = Path("sql/00_unity_catalog_external_location_template.sql").read_text(encoding="utf-8")

    assert "CREATE EXTERNAL LOCATION" in sql
    assert "credencial_s3_futbol_lakehouse" in sql
    assert "TU_BUCKET" in sql
