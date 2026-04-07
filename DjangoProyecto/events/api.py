from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Evento
from .serializers import EventoSerializer, EventoCloneSerializer
from .prototype import EventoPrototype, EventoCloneOptions


class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return obj.organizador_id == request.user.id


class EventoViewSet(viewsets.ModelViewSet):
    queryset = (
        Evento.objects.all()
        .select_related("tipo", "ubicacion", "organizador")
        .prefetch_related("servicios")
    )#Trae tod0 del tiron
    serializer_class = EventoSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]#reglas de seguridad

    #Buscar por filtros
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["tipo", "ubicacion", "fecha"]

    def get_queryset(self):
        #cada usuario ve solo lo suyo
        return super().get_queryset().filter(organizador=self.request.user)

    @action(detail=True, methods=["post"])
    def clone(self, request, pk=None):#Clona lo que quieras
        evento = self.get_object()
        ser = EventoCloneSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        data = ser.validated_data
        overrides = EventoCloneOptions(
            nombre=data.get("nombre"),
            fecha=data.get("fecha"),
            asistentes_max=data.get("asistentes_max"),
            ubicacion_id=data.get("ubicacion"),
            tipo_id=data.get("tipo"),
        )

        clone = EventoPrototype(evento).clonar(
            organizador_id=request.user.id,
            overrides=overrides,
        )
        return Response(
            EventoSerializer(clone, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )