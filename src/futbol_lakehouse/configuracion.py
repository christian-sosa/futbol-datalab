from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


CAPAS_VALIDAS = ("bronze", "silver", "gold")


@dataclass(frozen=True)
class StorageConfig:
    tipo: str
    base_uri: str


@dataclass(frozen=True)
class FuentesConfig:
    statsbomb_base_uri: str


@dataclass(frozen=True)
class ConfiguracionLab:
    ambiente: str
    catalogo: str
    storage: StorageConfig
    capas: dict[str, str]
    fuentes: FuentesConfig
    tablas: dict[str, dict[str, str]]

    def ruta_capa(self, capa: str) -> str:
        if capa not in CAPAS_VALIDAS:
            raise ValueError(f"Capa no soportada: {capa}")
        nombre_capa = self.capas[capa].strip("/")
        return f"{self.storage.base_uri.rstrip('/')}/{nombre_capa}"

    def nombre_completo(self, capa: str, alias_tabla: str) -> str:
        if capa not in CAPAS_VALIDAS:
            raise ValueError(f"Capa no soportada: {capa}")
        try:
            esquema = self.capas[capa]
            tabla = self.tablas[capa][alias_tabla]
        except KeyError as exc:
            raise KeyError(f"No existe la tabla {capa}.{alias_tabla} en la configuracion") from exc
        return f"{self.catalogo}.{esquema}.{tabla}"


def cargar_configuracion(path: str | Path) -> ConfiguracionLab:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    _validar_configuracion(raw)
    return ConfiguracionLab(
        ambiente=raw["ambiente"],
        catalogo=raw["catalogo"],
        storage=StorageConfig(**raw["storage"]),
        capas=raw["capas"],
        fuentes=FuentesConfig(**raw["fuentes"]),
        tablas=raw["tablas"],
    )


def _validar_configuracion(raw: dict[str, Any]) -> None:
    requeridos = {"ambiente", "catalogo", "storage", "capas", "fuentes", "tablas"}
    faltantes = requeridos.difference(raw)
    if faltantes:
        raise KeyError(f"Faltan claves de configuracion: {sorted(faltantes)}")

    for capa in CAPAS_VALIDAS:
        if capa not in raw["capas"]:
            raise KeyError(f"Falta la capa {capa} en capas")
        if capa not in raw["tablas"]:
            raise KeyError(f"Falta la capa {capa} en tablas")

    storage = raw["storage"]
    if storage["tipo"] not in {"local", "s3"}:
        raise ValueError("storage.tipo debe ser local o s3")
    if not storage["base_uri"]:
        raise ValueError("storage.base_uri no puede estar vacio")
