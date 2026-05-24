from pathlib import Path


def test_silver_crea_apariciones_desde_starting_xi_y_sustituciones() -> None:
    notebook = Path("notebooks/02_transformar_silver_futbol.py").read_text(encoding="utf-8")

    assert "CREATE OR REPLACE TABLE {catalogo}.silver.apariciones" in notebook
    assert "`type`.name = 'Starting XI'" in notebook
    assert "`type`.name = 'Substitution'" in notebook
    assert "minutos_jugados_estimados" in notebook


def test_gold_usa_apariciones_como_base_de_metricas_jugador() -> None:
    notebook = Path("notebooks/05_construir_gold.py").read_text(encoding="utf-8")

    assert "FROM {catalogo}.silver.apariciones a" in notebook
    assert "minutos_jugados_estimados" in notebook
    assert "minuto_maximo - minuto_minimo" not in notebook
    assert "event_span" not in notebook.lower()
