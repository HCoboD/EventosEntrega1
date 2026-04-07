from rest_framework.routers import DefaultRouter
from .api import EventoViewSet

router = DefaultRouter()#Enrutador
router.register(r"eventos", EventoViewSet, basename="eventos")

#Para que Django use las direcciones que el enrutador crea
urlpatterns = router.urls