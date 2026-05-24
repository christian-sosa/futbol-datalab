from __future__ import annotations

from futbol_lakehouse.configuracion import ConfiguracionLab


def nombre_tabla(config: ConfiguracionLab, capa: str, alias_tabla: str) -> str:
    return config.nombre_completo(capa, alias_tabla)
