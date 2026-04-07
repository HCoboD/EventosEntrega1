#Este modulo se encarga de ejecutar las pruebas
import pytest#Es el motror por asi decirlo
from core.singleton import ConfiguracionGlobal#logica
from core.models import GlobalSettings#modelo B.D

#Test que asegura que el singelton funciona correctamente.
@pytest.mark.django_db
def test_singleton_instance_is_unique():
    a = ConfiguracionGlobal()
    b = ConfiguracionGlobal()
    assert a is b

#Funcion que verifica que los cambios en la B.D se han hecho bien despues de el refresh
@pytest.mark.django_db
def test_singleton_returns_shared_config():
    GlobalSettings.load().save()

    cfg = ConfiguracionGlobal()
    dto1 = cfg.get()

    # Cambia en BD
    obj = GlobalSettings.load()
    obj.moneda = "USD"
    obj.save()

    # Sin el refresh puede seguir cacheado
    dto2 = cfg.get()
    assert dto2.moneda in ("EUR", "USD")

    # Con refresh lee el cambio
    cfg.refresh()
    dto3 = cfg.get()
    assert dto3.moneda == "USD"
