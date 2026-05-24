from pathlib import Path

from futbol_lakehouse.configuracion import cargar_configuracion


def test_config_cloud_example_usa_tablas_en_espanol() -> None:
    config = cargar_configuracion(Path("config/lab.cloud.example.yml"))

    assert config.storage.tipo == "s3"
    assert config.capas == {"bronze": "bronze", "silver": "silver", "gold": "gold"}
    assert not hasattr(config.fuentes, "negocio_base_uri")
    assert config.nombre_completo("bronze", "eventos_raw").endswith(".bronze.eventos_raw")
    assert config.nombre_completo("silver", "partidos").endswith(".silver.partidos")
    assert config.nombre_completo("silver", "apariciones").endswith(".silver.apariciones")
    assert config.nombre_completo("gold", "metricas_jugador_partido").endswith(
        ".gold.metricas_jugador_partido"
    )


def test_config_local_example_mantiene_mismos_alias_de_tablas() -> None:
    cloud = cargar_configuracion(Path("config/lab.cloud.example.yml"))
    local = cargar_configuracion(Path("config/lab.local.example.yml"))

    assert cloud.tablas == local.tablas
    assert local.storage.tipo == "local"
