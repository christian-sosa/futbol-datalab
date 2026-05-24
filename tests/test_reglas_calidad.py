from futbol_lakehouse.calidad.reglas import reglas_calidad


def test_reglas_calidad_incluyen_capas_y_acciones_operables() -> None:
    reglas = reglas_calidad()

    assert len(reglas) >= 10
    assert {regla.capa for regla in reglas} == {"bronze", "silver", "gold"}
    assert {regla.accion for regla in reglas}.issubset({"alertar", "descartar", "fallar"})


def test_reglas_calidad_expresan_validaciones_deportivas() -> None:
    expresiones = {regla.nombre: regla.expresion_sql for regla in reglas_calidad()}

    assert "partido_con_fecha_valida" in expresiones
    assert "xg_en_rango" in expresiones
    assert "pase_largo_no_negativo" in expresiones
    assert "aparicion_minutos_coherentes" in expresiones
    assert "gold_minutos_estimados_no_negativos" in expresiones
    assert "gold_acciones_por_90_no_negativas" in expresiones
