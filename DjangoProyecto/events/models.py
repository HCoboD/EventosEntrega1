from django.conf import settings
from django.db import models

#Todas las funciones de aqui son sencillas y las he hecho bastante rapido y se entienden solo con leerlas por eso no comento nada.

class TipoEvento(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self) -> str:
        return self.nombre


class Ubicacion(models.Model):
    nombre = models.CharField(max_length=150)
    direccion = models.CharField(max_length=200, blank=True)

    def __str__(self) -> str:
        return self.nombre


class Servicio(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    descripcion = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.nombre


class Evento(models.Model):
    organizador = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="eventos",
    )
    nombre = models.CharField(max_length=200)
    tipo = models.ForeignKey(TipoEvento, on_delete=models.PROTECT)
    ubicacion = models.ForeignKey(Ubicacion, on_delete=models.PROTECT)
    fecha = models.DateField()
    asistentes_max = models.PositiveIntegerField(default=0)

    servicios = models.ManyToManyField(Servicio, blank=True)

    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.nombre} ({self.fecha})"


class ConfiguracionEvento(models.Model):
    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name="configuracion")

    catering = models.BooleanField(default=False)
    escenario = models.BooleanField(default=False)
    iluminacion = models.BooleanField(default=False)
    seguridad = models.BooleanField(default=False)
    streaming = models.BooleanField(default=False)
    decoracion = models.BooleanField(default=False)

    servicios_adicionales = models.TextField(blank=True)