import pytest
from datetime import date
from django.contrib.auth import get_user_model # Me lo ha sugerido pero no lo he usado igual luego lo uso asi que no lo borro
from events.builder import DirectorEvento, EventoConferenciaBuilder, EventoBodaBuilder
from events.models import TipoEvento, Ubicacion

#PRUEBA SENCILLA DEL BUILDER
@pytest.mark.django_db
def test_builder_conferencia_completa():
    tipo = TipoEvento.objects.create(nombre="Conferencia")
    ubi = Ubicacion.objects.create(nombre="Auditorio", direccion="Las Rozas")#He puesto eso por que soy de ahi y asi lo hago mas personal

    director = DirectorEvento(EventoConferenciaBuilder())

    draft = director.construir_conferencia_completa(
        nombre="Conf 2026",
        fecha=date(2026, 3, 5),
        asistentes_max=300,
        tipo_id=tipo.id,
        ubicacion_id=ubi.id,
        servicio_ids=[],
        servicios_adicionales="Café y networking",
    )

    assert draft.streaming is True
    assert draft.escenario is True
    assert draft.iluminacion is True
    assert draft.seguridad is True
    assert draft.tipo_id == tipo.id
    assert draft.ubicacion_id == ubi.id


@pytest.mark.django_db
def test_builder_boda_sin_streaming():
    tipo = TipoEvento.objects.create(nombre="Boda")
    ubi = Ubicacion.objects.create(nombre="Finca", direccion="La Cañada")# Como nuestro campus.

    director = DirectorEvento(EventoBodaBuilder())

    draft = director.construir_boda_sin_streaming(
        nombre="Boda Ana y Luis",
        fecha=date(2026, 6, 1),
        asistentes_max=120,
        tipo_id=tipo.id,
        ubicacion_id=ubi.id,
        servicio_ids=[],
    )

    assert draft.catering is True
    assert draft.decoracion is True
    assert draft.streaming is False