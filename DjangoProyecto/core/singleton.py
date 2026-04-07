from __future__ import annotations
from dataclasses import dataclass #para utilizar @dataclass que ayuda a no escribir algunas clases y metodos ya que lo hace automaticamente por asii decirlo(ejemplo: __init__(), y varios mas)
from django.core.cache import cache # para guardar datos temporalmente.
from .models import GlobalSettings


@dataclass(frozen=True) #Para hacerlo inmutable (no cambia)
class GlobalConfigDTO:
    moneda: str
    impuestos_pct: float
    max_asistentes: int
    notificaciones: bool
    mantenimiento: bool


class ConfiguracionGlobal:
    _instance: "ConfiguracionGlobal | None" = None # Solopuedde existir una instancia y es o none o ConfiguracionGlobal(si es none aun no se ha creado)
    _cache_key = "global_config_dto_v1"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

#Busca memoria del cache y si esta ahi no busca en la base de datos.
    def get(self) -> GlobalConfigDTO:
        dto = cache.get(self._cache_key)
        if dto is not None:
            return dto

        obj = GlobalSettings.load()
        dto = GlobalConfigDTO(
            moneda=obj.moneda,
            impuestos_pct=float(obj.impuestos_pct),
            max_asistentes=obj.max_asistentes,
            notificaciones=obj.notificaciones,
            mantenimiento=obj.mantenimiento,
        )
        cache.set(self._cache_key, dto, timeout=60)
        return dto

    def refresh(self) -> None:
        cache.delete(self._cache_key)
#te iba a comentar que tod0 lo que hay aquí es singleton pero he preferido llamar a el modulo asi.
#Si ves que nunca o casi nunca pongo tod0 bien en los comentarios es por que se me pone en verde el texto y me da toc