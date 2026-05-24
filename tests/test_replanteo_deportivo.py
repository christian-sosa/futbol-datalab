from pathlib import Path


ARCHIVOS_PRODUCTO = [
    Path("README.md"),
    Path("databricks.yml"),
    Path("config/lab.cloud.example.yml"),
    Path("config/lab.local.example.yml"),
    Path("sql/gold_dashboard_queries.sql"),
    Path("docs/architecture.md"),
    Path("docs/cloud_setup.md"),
    Path("docs/data_contracts.md"),
    Path("docs/interview_notes.md"),
    Path("docs/roadmap.md"),
    Path("dashboards/README.md"),
]


def test_repo_no_expone_datos_comerciales_ni_sinteticos() -> None:
    contenido = "\n".join(path.read_text(encoding="utf-8").lower() for path in ARCHIVOS_PRODUCTO)

    terminos_no_deseados = [
        "negocio_base_uri",
        "raw/negocio",
        "fans",
        "ordenes",
        "suscripciones",
        "campanias",
        "revenue",
        "roi",
        "datos sinteticos",
        "generar_datos_negocio",
        "bucket_s3",
        "DatabricksAwsAccountId",
    ]
    assert [termino for termino in terminos_no_deseados if termino in contenido] == []


def test_archivos_de_generacion_sintetica_no_existen() -> None:
    assert not Path("src/futbol_lakehouse/sintetico.py").exists()
    assert not Path("scripts/generar_datos_negocio.py").exists()
    assert not Path("tests/test_sintetico.py").exists()
