from __future__ import annotations
from django.db import transaction
from core.singleton import ConfiguracionGlobal#Ajustes generales del sistema
from .builder import EventoDraft#Importa el borrador que hice en el builder antes
from .models import Evento, ConfiguracionEvento#Trae las taablas para guardar el evento y us luces/sonidos


class EventoService:
    #Crea eventos reales en la BD
    @transaction.atomic #esto si he entendido bien se encarga de que si algo sale mal no guarde nada
    def crear_desde_draft(self, *, organizador_id: int, draft: EventoDraft) -> Evento:

        cfg = ConfiguracionGlobal().get()#Llama la s reglas generales de la empresa

        asistentes_max = min(draft.asistentes_max, cfg.max_asistentes)#no puede superar el max

        #Para guardar datos basicos
        evento = Evento.objects.create(
            organizador_id=organizador_id,
            nombre=draft.nombre,
            tipo_id=draft.tipo_id,
            ubicacion_id=draft.ubicacion_id,
            fecha=draft.fecha,
            asistentes_max=asistentes_max,
        )


        #Lo une con la lista de servicios contratadpos
        if draft.servicio_ids:
            evento.servicios.set(draft.servicio_ids)

        # OneToOne config
        ConfiguracionEvento.objects.create(
            evento=evento,
            catering=draft.catering,
            escenario=draft.escenario,
            iluminacion=draft.iluminacion,
            seguridad=draft.seguridad,
            streaming=draft.streaming,
            decoracion=draft.decoracion,
            servicios_adicionales=draft.servicios_adicionales,
        )

        return evento