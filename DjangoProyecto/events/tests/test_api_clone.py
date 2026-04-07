import pytest
from datetime import date
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from events.models import TipoEvento, Ubicacion, Evento, ConfiguracionEvento


@pytest.mark.django_db
def test_api_clone_evento_crea_copia_profunda():
    User = get_user_model()
    user = User.objects.create_user(username="hCoboD", password="123456")

    tipo = TipoEvento.objects.create(nombre="Conferencia")
    ubi = Ubicacion.objects.create(nombre="IFEMA", direccion="Madrid")

    original = Evento.objects.create(
        organizador=user,
        nombre="Original",
        tipo=tipo,
        ubicacion=ubi,
        fecha=date(2026, 3, 11),
        asistentes_max=50,
    )
    ConfiguracionEvento.objects.create(
        evento=original,
        streaming=True,
        escenario=True,
        iluminacion=False,
        seguridad=False,
        catering=False,
        decoracion=False,
        servicios_adicionales="",
    )


    client = APIClient()# herramienta que simula un cliente
    assert client.login(username="hCoboD", password="123456") is True

    resp = client.post(
        f"/api/eventos/{original.id}/clone/",#Llama al endpoint de clonacion que cree hace unos dias
        data={"nombre": "Copia", "asistentes_max": 70},#cambiios que quiero
        format="json",#pasarlo a estandar de APIs
    )


    assert resp.status_code == 201, resp.content # Verifica que se crea correctamente.
    clone_id = resp.data["id"]
    assert clone_id != original.id #Debe ser un ID nuevo.
    assert resp.data["nombre"] == "Copia"#Con el nombre nuevo
    assert resp.data["asistentes_max"] == 70

     #Al modificar el clon
    cloned = Evento.objects.get(pk=clone_id)
    cloned.configuracion.streaming = False
    cloned.configuracion.save()

    #El original no debe cambiar (creo que funciona correctamente y no hay ningun error)
    original.refresh_from_db()
    assert original.configuracion.streaming is True