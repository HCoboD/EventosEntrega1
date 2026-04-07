from django.contrib import admin, messages
from django.http import HttpRequest

from .models import (
    TipoEvento,
    Ubicacion,
    Servicio,
    Evento,
    ConfiguracionEvento,
)
from .prototype import EventoPrototype, EventoCloneOptions


@admin.register(TipoEvento)
class TipoEventoAdmin(admin.ModelAdmin):
    search_fields = ("nombre",)


@admin.register(Ubicacion)
class UbicacionAdmin(admin.ModelAdmin):
    search_fields = ("nombre", "direccion")


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    search_fields = ("nombre",)


class ConfiguracionEventoInline(admin.StackedInline):
    model = ConfiguracionEvento
    extra = 0
    can_delete = False


@admin.action(description="Clonar evento(s) seleccionado(s)")
def clonar_eventos(modeladmin, request: HttpRequest, queryset):
    clonados = 0
    for evento in queryset:
        EventoPrototype(evento).clonar(
            organizador_id=evento.organizador_id,
            overrides=EventoCloneOptions(nombre=f"{evento.nombre} (copia)"),
        )
        clonados += 1

    messages.success(request, f"Se han clonado {clonados} evento(s).")


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "organizador", "tipo", "ubicacion", "fecha", "asistentes_max")
    list_filter = ("tipo", "fecha", "ubicacion")
    search_fields = ("nombre", "organizador__username")
    filter_horizontal = ("servicios",)
    inlines = [ConfiguracionEventoInline]
    actions = [clonar_eventos]


@admin.register(ConfiguracionEvento)
class ConfiguracionEventoAdmin(admin.ModelAdmin):
    list_display = ("id", "evento", "streaming", "seguridad", "catering")
