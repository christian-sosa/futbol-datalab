from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReglaCalidad:
    nombre: str
    capa: str
    tabla: str
    expresion_sql: str
    accion: str
    descripcion: str


def reglas_calidad() -> list[ReglaCalidad]:
    return [
        ReglaCalidad(
            nombre="bronze_evento_id_presente",
            capa="bronze",
            tabla="eventos_raw",
            expresion_sql="id IS NOT NULL",
            accion="alertar",
            descripcion="Los eventos raw deben traer identificador para trazabilidad.",
        ),
        ReglaCalidad(
            nombre="bronze_archivo_origen_presente",
            capa="bronze",
            tabla="eventos_raw",
            expresion_sql="source_file IS NOT NULL",
            accion="alertar",
            descripcion="Toda fila raw debe conservar el archivo fuente.",
        ),
        ReglaCalidad(
            nombre="partido_con_fecha_valida",
            capa="silver",
            tabla="partidos",
            expresion_sql="fecha_partido IS NOT NULL",
            accion="fallar",
            descripcion="Un partido sin fecha no puede usarse en series temporales.",
        ),
        ReglaCalidad(
            nombre="evento_con_partido",
            capa="silver",
            tabla="eventos",
            expresion_sql="partido_id IS NOT NULL",
            accion="fallar",
            descripcion="Todo evento normalizado debe asociarse a un partido.",
        ),
        ReglaCalidad(
            nombre="minuto_evento_en_rango",
            capa="silver",
            tabla="eventos",
            expresion_sql="minuto BETWEEN 0 AND 130",
            accion="descartar",
            descripcion="Minutos fuera de rango quedan fuera de metricas deportivas.",
        ),
        ReglaCalidad(
            nombre="jugador_id_presente",
            capa="silver",
            tabla="eventos",
            expresion_sql="tipo_evento IN ('Starting XI', 'Half Start', 'Half End') OR jugador_id IS NOT NULL",
            accion="alertar",
            descripcion="La mayoria de eventos analiticos deben estar atribuidos a jugador.",
        ),
        ReglaCalidad(
            nombre="xg_en_rango",
            capa="silver",
            tabla="tiros",
            expresion_sql="xg IS NULL OR (xg >= 0 AND xg <= 1)",
            accion="fallar",
            descripcion="La probabilidad xG debe estar entre 0 y 1.",
        ),
        ReglaCalidad(
            nombre="pase_largo_no_negativo",
            capa="silver",
            tabla="pases",
            expresion_sql="largo_pase IS NULL OR largo_pase >= 0",
            accion="fallar",
            descripcion="La longitud de un pase no puede ser negativa.",
        ),
        ReglaCalidad(
            nombre="alineacion_con_jugador",
            capa="silver",
            tabla="alineaciones",
            expresion_sql="jugador_id IS NOT NULL AND jugador IS NOT NULL",
            accion="fallar",
            descripcion="Las alineaciones deben identificar jugadores.",
        ),
        ReglaCalidad(
            nombre="aparicion_minutos_coherentes",
            capa="silver",
            tabla="apariciones",
            expresion_sql="minutos_jugados_estimados >= 0 AND minuto_fin >= minuto_inicio",
            accion="fallar",
            descripcion="Los minutos estimados por aparicion deben tener inicio y fin coherentes.",
        ),
        ReglaCalidad(
            nombre="gold_minutos_estimados_no_negativos",
            capa="gold",
            tabla="metricas_jugador_partido",
            expresion_sql="minutos_jugados_estimados >= 0",
            accion="fallar",
            descripcion="Los minutos estimados no pueden ser negativos.",
        ),
        ReglaCalidad(
            nombre="gold_acciones_por_90_no_negativas",
            capa="gold",
            tabla="metricas_jugador_partido",
            expresion_sql="acciones_por_90 >= 0",
            accion="fallar",
            descripcion="Las acciones por 90 deben ser no negativas.",
        ),
        ReglaCalidad(
            nombre="gold_ranking_positivo",
            capa="gold",
            tabla="ranking_jugadores",
            expresion_sql="ranking_temporada >= 1",
            accion="fallar",
            descripcion="Los rankings publicados deben empezar en 1.",
        ),
    ]
