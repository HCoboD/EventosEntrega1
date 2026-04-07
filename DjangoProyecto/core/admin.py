from django.contrib import admin
from .models import GlobalSettings


@admin.register(GlobalSettings)
class GlobalSettingsAdmin(admin.ModelAdmin):

    list_display = ("moneda", "impuestos_pct", "max_asistentes", "notificaciones", "mantenimiento", "actualizado_en")

    def has_add_permission(self, request):

        return False