# en este modulo voy a unir Builder service y BD o intentarlo jaj

import pytest
from datetime import date
from django.contrib.auth import get_user_model
from core.models import GlobalSettings

#Imports para unirlo t0do ( Creo que el resto de imports ya se como van asi que ni me molesto en comentarlos)
from core.singleton import ConfiguracionGlobal
from events.builder import DirectorEvento, EventoConferenciaBuilder
from events.models import TipoEvento, Ubicacion, Servicio
from events.services import EventoService


@pytest.mark.django_db #Para crear una BD temporal.
def test_crear_evento_desde_builder_persistiendo_en_bd_aplica_singleton_max_asistentes():
    #Reglas singletom
    gs = GlobalSettings.load()
    gs.max_asistentes = 100
    gs.save()
    ConfiguracionGlobal().refresh()

    #BD
    User = get_user_model()
    user = User.objects.create_user(username="org_builder", password="x")

    tipo = TipoEvento.objects.create(nombre="Conferencia")
    ubi = Ubicacion.objects.create(nombre="Palacio Congresos", direccion="")

    #He creado un par de servicios para el evento pero se podrian crear los que quisiera.
    s1 = Servicio.objects.create(nombre="Descanso para el Cafe", descripcion="")
    s2 = Servicio.objects.create(nombre="Seguridad premium", descripcion="")


    #Diseño del builder
    director = DirectorEvento(EventoConferenciaBuilder())
    draft = director.construir_conferencia_completa(
        nombre="Conf Persistida",
        fecha=date(2026, 4, 1),
        asistentes_max=350,
        tipo_id=tipo.id,
        ubicacion_id=ubi.id,
        servicio_ids=[s1.id, s2.id],
        servicios_adicionales="VIPS",
    )

    #Guardado final (servicioos)
    evento = EventoService().crear_desde_draft(organizador_id=user.id, draft=draft)

    #Comprobaciones
    assert evento.id is not None
    assert evento.asistentes_max == 100  # aplicado por Singleton
    assert evento.configuracion.streaming is True
    assert set(evento.servicios.values_list("id", flat=True)) == {s1.id, s2.id}



