import pytest
from datetime import date
from django.contrib.auth import get_user_model
from events.models import TipoEvento, Ubicacion, Servicio, Evento, ConfiguracionEvento
from events.prototype import EventoPrototype, EventoCloneOptions

#PRUEBA DE CLONACION COMPLETA
@pytest.mark.django_db
def test_prototype_clona_evento_deep_copy():
    User = get_user_model()
    user = User.objects.create_user(username="org1", password="x")
    user2 = User.objects.create_user(username="org2", password="x")

    tipo = TipoEvento.objects.create(nombre="Concierto")
    ubi = Ubicacion.objects.create(nombre="Wizink", direccion="Madrid")
    s1 = Servicio.objects.create(nombre="Seguridad", descripcion="") # De momento estas dos las dejo en vacio luego si eso las cambio
    s2 = Servicio.objects.create(nombre="Iluminación", descripcion="")

    evento = Evento.objects.create(
        organizador=user,
        nombre="Concierto Original",
        tipo=tipo,
        ubicacion=ubi,
        fecha=date(2026, 7, 10),
        asistentes_max=1000,
    )
    evento.servicios.set([s1, s2])

    ConfiguracionEvento.objects.create(
        evento=evento,
        catering=False,
        escenario=True,
        iluminacion=True,
        seguridad=True,
        streaming=True,
        decoracion=False,
        servicios_adicionales="Backstage",
    )

    clone = EventoPrototype(evento).clonar(
        organizador_id=user2.id,
        overrides=EventoCloneOptions(nombre="Concierto Clonado"),
    )

    assert clone.id != evento.id
    assert clone.nombre == "Concierto Clonado"
    assert clone.organizador_id == user2.id


    assert set(clone.servicios.values_list("id", flat=True)) == set(evento.servicios.values_list("id", flat=True))

    # Config clonada y no es la misma fila
    assert clone.configuracion.id != evento.configuracion.id
    assert clone.configuracion.streaming == evento.configuracion.streaming

    # Modificar copia NO altera original
    clone.configuracion.streaming = False
    clone.configuracion.save()
    evento.refresh_from_db()
    assert evento.configuracion.streaming is True