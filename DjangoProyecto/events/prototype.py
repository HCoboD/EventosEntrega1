from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable, Optional# tipos para listas (Iterable) y valores que pueden ser None (Optional) aunque creo que el iterable no lo he uado
from django.db import transaction
from .models import Evento, ConfiguracionEvento


@dataclass
class EventoCloneOptions:# Para personalizar una copia de un evento (si es none se mantiene el valor original)
    nombre: Optional[str] = None
    fecha: Optional[str] = None
    asistentes_max: Optional[int] = None
    ubicacion_id: Optional[int] = None
    tipo_id: Optional[int] = None

#esta clase duplica eventos en la BD
class EventoPrototype:
    def __init__(self, evento: Evento):
        self.evento = evento#Lo que quiero copiar

    @transaction.atomic
    #Esta clase se encarga de llevar a cabo el duplicadpo correctamente(Es muy lioso o por lo menos para mi pero creo que funciona y se hace asi)
    def clonar(self, *, organizador_id: int, overrides: Optional[EventoCloneOptions] = None) -> Evento:
        overrides = overrides or EventoCloneOptions()

        original = self.evento
        original_config = getattr(original, "configuracion", None)

        # Clon Evento
        clone = Evento.objects.get(pk=original.pk)
        clone.pk = None
        clone.organizador_id = organizador_id

        if overrides.nombre is not None:
            clone.nombre = overrides.nombre
        if overrides.fecha is not None:
            clone.fecha = overrides.fecha
        if overrides.asistentes_max is not None:
            clone.asistentes_max = overrides.asistentes_max
        if overrides.ubicacion_id is not None:
            clone.ubicacion_id = overrides.ubicacion_id
        if overrides.tipo_id is not None:
            clone.tipo_id = overrides.tipo_id

        clone.save()

        # mira los servicios de la copia original y se lo pone a el otro
        clone.servicios.set(original.servicios.all())

        if original_config is not None:
            new_config = ConfiguracionEvento.objects.get(pk=original_config.pk)
            new_config.pk = None
            new_config.evento = clone
            new_config.save()

        return clone