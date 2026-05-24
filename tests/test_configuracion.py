from pathlib import Path

from futbol_lakehouse.configuracion import cargar_configuracion
from futbol_lakehouse.nombres import nombre_tabla


def test_cargar_configuracion_cloud_expande_capas_y_tablas(tmp_path: Path) -> None:
    config_path = tmp_path / "lab.yml"
    config_path.write_text(
        """
ambiente: cloud
catalogo: futbol_analytics_dev
storage:
  tipo: s3
  base_uri: s3://mi-bucket/lakehouse
capas:
  bronze: bronze
  silver: silver
  gold: gold
fuentes:
  statsbomb_base_uri: s3://mi-bucket/raw/statsbomb
tablas:
  bronze:
    eventos_raw: eventos_raw
  silver:
    partidos: partidos
  gold:
    metricas_jugador_partido: metricas_jugador_partido
""",
        encoding="utf-8",
    )

    config = cargar_configuracion(config_path)

    assert config.ambiente == "cloud"
    assert config.catalogo == "futbol_analytics_dev"
    assert config.ruta_capa("bronze") == "s3://mi-bucket/lakehouse/bronze"
    assert config.nombre_completo("silver", "partidos") == "futbol_analytics_dev.silver.partidos"


def test_nombre_tabla_rechaza_capas_no_soportadas(tmp_path: Path) -> None:
    config_path = tmp_path / "lab.yml"
    config_path.write_text(
        """
ambiente: local
catalogo: futbol_analytics_local
storage:
  tipo: local
  base_uri: ./lakehouse
capas:
  bronze: bronze
  silver: silver
  gold: gold
fuentes:
  statsbomb_base_uri: ./data/raw/statsbomb
tablas:
  bronze:
    eventos_raw: eventos_raw
  silver:
    partidos: partidos
  gold:
    metricas_jugador_partido: metricas_jugador_partido
""",
        encoding="utf-8",
    )
    config = cargar_configuracion(config_path)

    assert (
        nombre_tabla(config, "gold", "metricas_jugador_partido")
        == "futbol_analytics_local.gold.metricas_jugador_partido"
    )
