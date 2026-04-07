from __future__ import annotations #Para referenciar una clase dentro de si misma (me lo ha sugerido python para solucionar un error que me daba)
from dataclasses import dataclass, field # Me parece que ya lo he comentado en otro lado que la uso pero basicamente ayuda a generar metodos mas facilmente
from datetime import date #Para fechas
from typing import Iterable, Optional


@dataclass
class EventoDraft:
    #Obligatorios
    nombre: str
    fecha: date
    asistentes_max: int

    #Datos opcionales
    tipo_id: int | None = None
    ubicacion_id: int | None = None

    #(en esta linea hago que cada evento tenga su propia lista)
    servicio_ids: list[int] = field(default_factory=list)

    catering: bool = False
    escenario: bool = False
    iluminacion: bool = False
    seguridad: bool = False
    streaming: bool = False
    decoracion: bool = False

    servicios_adicionales: str = ""


class EventoBuilder:

    def __init__(self) -> None:
        #Guarda aqui el evento mientras lo estas haciendo
        self._draft: EventoDraft | None = None

    #Nuevo evento desde cero
    def reset(self, *, nombre: str, fecha: date, asistentes_max: int) -> "EventoBuilder":
        self._draft = EventoDraft(nombre=nombre, fecha=fecha, asistentes_max=asistentes_max)
        return self

    def set_tipo(self, tipo_id: int) -> "EventoBuilder":
        self._require_draft()
        self._draft.tipo_id = tipo_id
        return self

    def set_ubicacion(self, ubicacion_id: int) -> "EventoBuilder":
        self._require_draft()
        self._draft.ubicacion_id = ubicacion_id
        return self

    #Para añadir servicios y eliminar duplicados
    def add_servicios(self, servicio_ids: Iterable[int]) -> "EventoBuilder":
        self._require_draft()
        self._draft.servicio_ids.extend(list(servicio_ids))
        # evitar duplicados manteniendo orden
        seen = set()
        self._draft.servicio_ids = [x for x in self._draft.servicio_ids if not (x in seen or seen.add(x))]
        return self

    # Flags (config)(activan las caracteristicas opcionaales
    def with_catering(self, enabled: bool = True) -> "EventoBuilder":
        self._require_draft()
        self._draft.catering = enabled
        return self

    def with_escenario(self, enabled: bool = True) -> "EventoBuilder":
        self._require_draft()
        self._draft.escenario = enabled
        return self

    def with_iluminacion(self, enabled: bool = True) -> "EventoBuilder":
        self._require_draft()
        self._draft.iluminacion = enabled
        return self

    def with_seguridad(self, enabled: bool = True) -> "EventoBuilder":
        self._require_draft()
        self._draft.seguridad = enabled
        return self

    def with_streaming(self, enabled: bool = True) -> "EventoBuilder":
        self._require_draft()
        self._draft.streaming = enabled
        return self

    def with_decoracion(self, enabled: bool = True) -> "EventoBuilder":
        self._require_draft()
        self._draft.decoracion = enabled
        return self

    def set_servicios_adicionales(self, text: str) -> "EventoBuilder":
        self._require_draft()
        self._draft.servicios_adicionales = text
        return self

    #Valida datos y devuelve t0do terminado
    def build(self) -> EventoDraft:
        self._require_draft()
        # Validaciones mínimas
        if self._draft.tipo_id is None:
            raise ValueError("Falta tipo_id")
        if self._draft.ubicacion_id is None:
            raise ValueError("Falta ubicacion_id")
        return self._draft

    #Para validar que el borrador exista
    def _require_draft(self) -> None:
        if self._draft is None:
            raise RuntimeError("Debes llamar a reset() antes de configurar el evento.")

#HEREEDA DE EVENTOBUILDER
class EventoConferenciaBuilder(EventoBuilder):

    def defaults(self) -> "EventoConferenciaBuilder":
        return (#Activa los servicios tipicos
            self.with_escenario(True)
            .with_iluminacion(True)
            .with_seguridad(True)
            .with_streaming(True)
        )

#TAMBIEN HEREDA DE LO MISMO QUE LA DE ARRIBA
class EventoBodaBuilder(EventoBuilder):

    def defaults(self) -> "EventoBodaBuilder":
        return (#Hace lo mismo que el de arriba pero SOLO Para bodas
            self.with_catering(True)
            .with_decoracion(True)
            .with_iluminacion(True)
            .with_streaming(False)
        )


class DirectorEvento:

    def __init__(self, builder: EventoBuilder) -> None:
        self.builder = builder#Asigno un construcor al director

    def construir_conferencia_completa(
        self,
        *,#Obliga a pasarlo por nombre
        nombre: str,
        fecha: date,
        asistentes_max: int,
        tipo_id: int,
        ubicacion_id: int,
        servicio_ids: Optional[Iterable[int]] = None,
        servicios_adicionales: str = "",
    ) -> EventoDraft:
        #Iniciar borrador
        b = self.builder.reset(nombre=nombre, fecha=fecha, asistentes_max=asistentes_max)
        if isinstance(b, EventoConferenciaBuilder):
            b.defaults()#aplica sus defaults.
        b.set_tipo(tipo_id).set_ubicacion(ubicacion_id)
        if servicio_ids:
            b.add_servicios(servicio_ids)
        b.set_servicios_adicionales(servicios_adicionales)
        return b.build()

    def construir_boda_sin_streaming(
        self,
        *,
        nombre: str,
        fecha: date,
        asistentes_max: int,
        tipo_id: int,
        ubicacion_id: int,
        servicio_ids: Optional[Iterable[int]] = None,
        servicios_adicionales: str = "",
    ) -> EventoDraft:
        b = self.builder.reset(nombre=nombre, fecha=fecha, asistentes_max=asistentes_max)
        if isinstance(b, EventoBodaBuilder):
            b.defaults()
        # Sobrescribe el streaming a False por si acaso el default lo activo
        b.with_streaming(False).set_tipo(tipo_id).set_ubicacion(ubicacion_id)
        if servicio_ids:
            b.add_servicios(servicio_ids)
        b.set_servicios_adicionales(servicios_adicionales)
        return b.build()

#Me ha costado un monton entender como funciona un builder e implementarlo en este trabajo.
